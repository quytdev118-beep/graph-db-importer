import logging
import pandas as pd
from typing import Dict, List, Any
from app.schemas.graph import GraphSchema
from app.db.neo4j import Neo4jRepository
from app.utils.file_reader import FileReader

logger = logging.getLogger(__name__)

class GraphBatchImporter:
    """
    High-performance batch importer for Neo4j.
    Normalizes data using pandas and uses UNWIND for bulk database operations.
    """

    def __init__(self, repo: Neo4jRepository, file_reader: FileReader, schema: GraphSchema):
        self.repo = repo
        self.file_reader = file_reader
        self.schema = schema
        # Precompute identifier columns
        self._id_cols = {n.id_property for n in schema.nodes} | \
                        {e.from_id_col for e in schema.edges} | \
                        {e.to_id_col for e in schema.edges}

    def execute_folder_import(self) -> Dict[str, Any]:
        """Entry point for the folder import process."""
        results = {"success": [], "failed": []}
        
        try:
            self.repo.execute_query("MATCH (n) DETACH DELETE n", {})
            logger.info("Database reset.")
        except Exception as e:
            logger.error(f"Reset failed: {e}")
            return results

        for file in self.file_reader.get_files():
            try:
                df = self.file_reader.read_to_dataframe(file)
                if not df.empty:
                    self._import_dataframe(df)
                    results["success"].append(file.name)
            except Exception as e:
                logger.error(f"Error in {file.name}: {e}")
                results["failed"].append({"file": file.name, "error": str(e)})

        return results

    def _import_dataframe(self, df: pd.DataFrame) -> None:
        """Processes and imports a whole dataframe in bulk batches."""
        df = self._normalize_df(df)
        
        # 1. Bulk Node Import
        for node in self.schema.nodes:
            # Ensure unique columns to avoid UserWarning: DataFrame columns are not unique
            cols = list(dict.fromkeys([node.id_property] + (node.properties or [])))
            # Filter columns that actually exist in the dataframe to avoid KeyError
            existing_cols = [c for c in cols if c in df.columns]
            
            if node.id_property not in existing_cols:
                logger.warning(f"ID property '{node.id_property}' not found in file. Skipping label '{node.label}'.")
                continue

            # Filter rows with empty or None ID properties to avoid creating 'None' nodes
            batch_df = df[existing_cols].dropna(subset=[node.id_property])
            # Further filter to remove empty strings or whitespace-only IDs
            batch_df = batch_df[batch_df[node.id_property].astype(str).str.strip() != ""]
            batch_df = batch_df[batch_df[node.id_property].astype(str).str.lower() != "none"]
            
            batch = batch_df.to_dict('records')
            if not batch: continue
            
            # Simple SET clause for properties
            set_clause = ", ".join([f"n.`{p}` = row.`{p}`" for p in node.properties if p != node.id_property]) if node.properties else ""
            query = f"UNWIND $batch AS row MERGE (n:`{node.label}` {{ `{node.id_property}`: row.`{node.id_property}` }})"
            if set_clause: query += f" SET {set_clause}"
            
            self.repo.execute_query(query, {"batch": batch})

        # 2. Bulk Edge Import
        for edge in self.schema.edges:
            # Ensure columns exist
            if edge.from_id_col not in df.columns or edge.to_id_col not in df.columns:
                continue

            # Drop rows with None values in relationship columns
            batch_df = df[[edge.from_id_col, edge.to_id_col]].dropna()
            
            # Further filter to remove empty strings or 'none' literals
            for col in [edge.from_id_col, edge.to_id_col]:
                batch_df = batch_df[batch_df[col].astype(str).str.strip() != ""]
                batch_df = batch_df[batch_df[col].astype(str).str.lower() != "none"]

            batch = batch_df.to_dict('records')
            if not batch: continue

            # Resolve ID properties
            f_prop = next((n.id_property for n in self.schema.nodes if n.label == edge.from_label), edge.from_id_col)
            t_prop = next((n.id_property for n in self.schema.nodes if n.label == edge.to_label), edge.to_id_col)

            query = f"""
            UNWIND $batch AS row
            MATCH (a:`{edge.from_label}` {{ `{f_prop}`: row.`{edge.from_id_col}` }})
            MERGE (b:`{edge.to_label}` {{ `{t_prop}`: row.`{edge.to_id_col}` }})
            MERGE (a)-[r:`{edge.type}`]->(b)
            """
            self.repo.execute_query(query, {"batch": batch})

    def _normalize_df(self, df: pd.DataFrame) -> pd.DataFrame:
        """Vectorized normalization using pandas."""
        # Clean all string columns: strip and lowercase identifiers
        for col in df.columns:
            if df[col].dtype == 'object':
                df[col] = df[col].astype(str).str.strip()
                if col in self._id_cols or any(h in col.lower() for h in ['ad', 'id', 'code']):
                    df[col] = df[col].str.lower()
        return df.replace({'nan': None, '': None})

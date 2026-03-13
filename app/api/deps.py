import yaml
from functools import lru_cache
from fastapi import Depends
from app.core.config import settings
from app.schemas.graph import GraphSchema
from app.db.neo4j import Neo4jRepository
from app.utils.file_reader import FileReader
from app.services.importer import GraphBatchImporter

@lru_cache()
def get_schema() -> GraphSchema:
    """Load and cache the graph schema from YAML."""
    with open("app/core/config.yml", "r") as f:
        return GraphSchema(**yaml.safe_load(f))

def get_neo4j_repo() -> Neo4jRepository:
    """Dependency for Neo4j repository with proper resource management."""
    repo = Neo4jRepository(
        uri=settings.neo4j_uri,
        user=settings.neo4j_user,
        password=settings.neo4j_password,
        database=settings.neo4j_database
    )
    try:
        yield repo
    finally:
        repo.close()

def get_file_reader() -> FileReader:
    """Dependency for file system utility."""
    return FileReader(settings.input_folder_path)

def get_importer_use_case(
        repo: Neo4jRepository = Depends(get_neo4j_repo),
        file_reader: FileReader = Depends(get_file_reader),
        schema: GraphSchema = Depends(get_schema)
) -> GraphBatchImporter:
    """Injects the importer service."""
    return GraphBatchImporter(repo, file_reader, schema)

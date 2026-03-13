import logging
from neo4j import GraphDatabase

logger = logging.getLogger(__name__)

class Neo4jRepository:
    def __init__(self, uri: str, user: str, password: str, database: str = "neo4j"):
        self._driver = GraphDatabase.driver(uri, auth=(user, password))
        self.database = database

    def close(self):
        self._driver.close()

    def execute_query(self, query: str, params: dict):
        """Executes a query in a write session."""
        with self._driver.session(database=self.database) as session:
            try:
                session.execute_write(lambda tx: tx.run(query, params))
            except Exception as e:
                logger.error(f"Neo4j Query Error: {e}")
                raise

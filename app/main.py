from fastapi import FastAPI
import logging
from app.api.v1.api import api_router

# Configure basic logging for console output
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

app = FastAPI(
    title="GraphDB Importer API",
    openapi_url="/api/v1/openapi.json"
)

app.include_router(api_router, prefix="/api/v1")

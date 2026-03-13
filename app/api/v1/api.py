from fastapi import APIRouter
from app.api.v1.endpoints import imports

api_router = APIRouter()
api_router.include_router(imports.router, tags=["Graph Import"])

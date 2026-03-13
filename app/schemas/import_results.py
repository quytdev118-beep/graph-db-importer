from pydantic import BaseModel
from typing import List

class ImportErrorDetail(BaseModel):
    file: str
    error: str

class ImportResponse(BaseModel):
    status: str
    imported: List[str]
    failed: List[ImportErrorDetail]

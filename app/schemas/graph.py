from pydantic import BaseModel
from typing import List, Optional

class NodeSchema(BaseModel):
    label: str
    id_property: str
    properties: Optional[List[str]] = []

class EdgeSchema(BaseModel):
    type: str
    from_label: str
    from_id_col: str
    to_label: str
    to_id_col: str

class GraphSchema(BaseModel):
    nodes: List[NodeSchema]
    edges: List[EdgeSchema]

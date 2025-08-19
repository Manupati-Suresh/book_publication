
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class Document(BaseModel):
    id: str
    content: str
    metadata: dict = Field(default_factory=dict)
    version: int = 1
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class SearchResult(BaseModel):
    id: str
    content: str
    metadata: dict
    score: float
    version: int
    timestamp: datetime


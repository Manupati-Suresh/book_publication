
from pydantic import BaseModel, Field
from typing import List, Optional


class RLSearchRequest(BaseModel):
    query_text: str = Field(..., description="The query text for the RL search algorithm.")
    n_results: int = Field(default=5, description="Number of search results to retrieve.")
    chapter_title_filter: Optional[str] = Field(None, description="Optional filter for chapter title.")
    status_filter: Optional[str] = Field(None, description="Optional filter for chapter status.")


class RLSearchResult(BaseModel):
    document_id: str
    chapter_title: str
    content: str
    status: str
    version: int
    score: float
    timestamp: str

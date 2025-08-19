
from enum import Enum
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class ChapterStatus(str, Enum):
    SCRAPED = "scraped"
    AI_WRITING_IN_PROGRESS = "ai_writing_in_progress"
    AI_WRITTEN = "ai_written"
    AI_REVIEW_IN_PROGRESS = "ai_review_in_progress"
    AI_REVIEWED = "ai_reviewed"
    HUMAN_REVIEW_PENDING = "human_review_pending"
    HUMAN_REVIEWED = "human_reviewed"
    EDITOR_REVIEW_PENDING = "editor_review_pending"
    FINALIZED = "finalized"
    PUBLISHED = "published"
    CANCELLED = "cancelled"

class WorkflowState(BaseModel):
    chapter_title: str
    current_status: ChapterStatus = ChapterStatus.SCRAPED
    original_content: str
    ai_spun_content: Optional[str] = None
    human_edited_content: Optional[str] = None
    ai_critique: Optional[str] = None
    human_feedback: Optional[str] = None
    editor_feedback: Optional[str] = None
    version_history: List[str] = Field(default_factory=list)
    last_updated: datetime = Field(default_factory=datetime.utcnow)

class WorkflowRequest(BaseModel):
    url: str
    output_dir: str = "./output"
    take_screenshot: bool = True
    ai_iterations: int = 1
    human_review_iterations: int = 1
    editor_review_iterations: int = 1
    context_for_ai: str = ""

class WorkflowResponse(BaseModel):
    message: str
    chapter_title: Optional[str] = None
    final_content_path: Optional[str] = None
    workflow_states: List[WorkflowState] = Field(default_factory=list)

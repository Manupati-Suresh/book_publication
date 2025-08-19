
from typing import Optional
from pydantic import BaseModel, HttpUrl


class ChapterContent(BaseModel):
    title: str
    content: str
    url: HttpUrl
    screenshot_path: Optional[str] = None


class ScrapeRequest(BaseModel):
    url: HttpUrl
    output_dir: str
    take_screenshot: bool = False

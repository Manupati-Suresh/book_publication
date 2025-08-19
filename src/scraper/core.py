
import os
from playwright.sync_api import sync_playwright
from typing import Optional
from .schemas import ChapterContent, ScrapeRequest
from .utils import create_output_dir, save_screenshot


def scrape_chapter(request: ScrapeRequest) -> ChapterContent:
    """Scrapes content from a given URL and optionally takes a screenshot."""
    create_output_dir(request.output_dir)

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(str(request.url))

        title = page.locator("#firstHeading").inner_text()
        # The content of the chapter is typically within a div with id 'mw-content-text'
        # and then within p tags or other semantic elements.
        # We'll extract all text content from the main content area.
        content_elements = page.locator("#mw-content-text .mw-parser-output").all_inner_texts()
        content = "\n".join(content_elements)

        screenshot_path: Optional[str] = None
        if request.take_screenshot:
            filename = f"{title.replace(" ", "_").replace("/", "_")}.png"
            screenshot_path = save_screenshot(page, request.output_dir, filename)

        browser.close()

        return ChapterContent(
            title=title,
            content=content,
            url=request.url,
            screenshot_path=screenshot_path
        )

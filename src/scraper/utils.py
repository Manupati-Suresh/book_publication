
import os
from pathlib import Path
from playwright.sync_api import Page

def create_output_dir(output_dir: str):
    """Creates the output directory if it doesn't exist."""
    Path(output_dir).mkdir(parents=True, exist_ok=True)

def save_screenshot(page: Page, output_dir: str, filename: str = "screenshot.png") -> str:
    """Saves a screenshot of the page to the specified output directory."""
    screenshot_path = os.path.join(output_dir, filename)
    page.screenshot(path=screenshot_path, full_page=True)
    return screenshot_path

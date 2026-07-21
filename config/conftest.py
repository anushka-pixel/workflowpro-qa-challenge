import os
import pytest
from playwright.sync_api import sync_playwright

@pytest.fixture
def browser_context():
    """Provides isolated browser contexts per test to ensure clean state
    and reliable viewports across local and CI environments."""
    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context(viewport={"width": 1366, "height": 768})
        yield context
        # Teardown executes reliably even on test failure
        context.close()
        browser.close()

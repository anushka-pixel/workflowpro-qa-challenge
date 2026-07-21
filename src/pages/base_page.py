from playwright.sync_api import Page, expect

class BasePage:
    """Base Page Object providing reusable interactions, explicit waits, and logging."""
    def __init__(self, page: Page):
        self.page = page

    def navigate_to(self, url: str):
        self.page.goto(url)

    def click_element(self, selector: str, timeout: int = 10000):
        element = self.page.locator(selector)
        expect(element).to_be_visible(timeout=timeout)
        element.click()

    def fill_field(self, selector: str, value: str):
        element = self.page.locator(selector)
        expect(element).to_be_visible()
        element.fill(value)

    def verify_text(self, selector: str, expected_text: str):
        expect(self.page.locator(selector)).to_contain_text(expected_text)

import os
from playwright.sync_api import expect
from config.conftest import browser_context

BASE_URL = os.getenv("WORKFLOW_BASE_URL", "https://app.workflowpro.com")

def login(page, email, password):
    page.goto(f"{BASE_URL}/login")
    page.fill("#email", email)
    page.fill("#password", password)
    page.click("#login-btn")

    # Handle conditional 2FA without blocking standard accounts
    otp_field = page.locator("#otp-code")
    if otp_field.is_visible(timeout=3000):
        otp_field.fill(os.getenv("TEST_OTP_CODE", "000000"))
        page.click("#otp-submit-btn")

    # Explicit navigation wait instead of immediate URL checks
    page.wait_for_url(f"{BASE_URL}/dashboard", timeout=15000)

def test_user_login(browser_context):
    page = browser_context.new_page()
    login(page, "admin@company1.com", os.getenv("TEST_PASSWORD", "password123"))

    # Auto-retrying assertion replaces fixed checks
    expect(page.locator(".welcome-message")).to_be_visible(timeout=10000)

def test_multi_tenant_access(browser_context):
    page = browser_context.new_page()
    login(page, "user@company2.com", os.getenv("TEST_PASSWORD", "password123"))

    # Ensure elements exist before querying live locators
    page.wait_for_selector(".project-card", timeout=10000)
    project_cards = page.locator(".project-card")
    count = project_cards.count()
    assert count > 0, "Expected at least one project to load for Company2"

    for i in range(count):
        text = project_cards.nth(i).text_content()
        assert "Company2" in text, f"Tenant isolation breach: saw '{text}' under Company2 login"

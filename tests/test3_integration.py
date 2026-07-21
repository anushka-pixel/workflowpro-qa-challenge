""" Part 3 """
import os
import uuid
import pytest
import requests
from playwright.sync_api import Page, BrowserContext, expect

# --- ENVIRONMENT & TEST DATA SETUP ---
BASE_URL = os.getenv("BASE_URL", "https://staging.workflowpro.com")
API_BASE = f"{BASE_URL}/api/v1"

TENANT_A_ID = "company1"
TENANT_B_ID = "company2"

TENANT_A_URL = f"https://{TENANT_A_ID}.workflowpro.com"
TENANT_B_URL = f"https://{TENANT_B_ID}.workflowpro.com"

AUTH_TOKEN_TENANT_A = os.getenv("AUTH_TOKEN_COMPANY1", "mock_bearer_token_company1")
AUTH_TOKEN_TENANT_B = os.getenv("AUTH_TOKEN_COMPANY2", "mock_bearer_token_company2")


# --- TEST DATA FIXTURE (AUTOMATED CLEANUP) ---
@pytest.fixture
def project_factory():
    """
    Manages test data lifecycle: creates dynamic projects via API 
    and guarantees teardown/cleanup post-execution.
    """
    created_projects = []

    def _create_project(tenant_id: str, token: str, project_name: str = None):
        if not project_name:
            # Generate unique dynamic dynamic name to avoid test collisions in parallel execution
            project_name = f"AutoProject_{uuid.uuid4().hex[:8]}"

        headers = {
            "Authorization": f"Bearer {token}",
            "X-Tenant-ID": tenant_id,
            "Content-Type": "application/json"
        }
        payload = {
            "name": project_name,
            "description": "Integration Test Project Created via API",
            "team_members": ["admin@company1.com", "dev@company1.com"]
        }

        # Step 1: API - Create project
        response = requests.post(
            f"{API_BASE}/projects",
            headers=headers,
            json=payload,
            timeout=10
        )
        assert response.status_code in [200, 201], f"API Project Creation Failed: {response.text}"
        project_data = response.json()
        
        # Track for cleanup
        created_projects.append((tenant_id, token, project_data["id"]))
        return project_data

    yield _create_project

    # Teardown: Cleanup all created test data via API
    for tenant_id, token, project_id in created_projects:
        try:
            requests.delete(
                f"{API_BASE}/projects/{project_id}",
                headers={
                    "Authorization": f"Bearer {token}",
                    "X-Tenant-ID": tenant_id
                },
                timeout=5
            )
        except Exception as e:
            print(f"Warning: Cleanup failed for project {project_id}: {str(e)}")


# --- MAIN INTEGRATION TEST ---
def test_project_creation_flow(project_factory, page: Page, context: BrowserContext):
    """
    Validates end-to-end integration:
    1. API: Create dynamic project for Tenant A
    2. Web UI: Verify project visibility on Web
    3. Mobile: Verify responsiveness and access on Mobile viewport
    4. Security: Verify Tenant Isolation (Tenant B cannot access Tenant A's project)
    """

    # =========================================================================
    # 1. API: Create project
    # =========================================================================
    project = project_factory(
        tenant_id=TENANT_A_ID, 
        token=AUTH_TOKEN_TENANT_A
    )
    project_id = project["id"]
    project_name = project["name"]


    # =========================================================================
    # 2. Web UI: Verify project display
    # =========================================================================
    # Authenticate Tenant A user in web browser context
    context.add_cookies([{
        "name": "session_token",
        "value": AUTH_TOKEN_TENANT_A,
        "url": TENANT_A_URL
    }])

    # Navigate to Tenant A Dashboard
    page.goto(f"{TENANT_A_URL}/dashboard")
    
    # Handle dynamic loading with auto-retrying assertions
    project_card = page.locator(f"[data-testid='project-card-{project_id}']")
    expect(project_card).to_be_visible(timeout=10000)
    expect(project_card.locator(".project-title")).to_have_text(project_name)


    # =========================================================================
    # 3. Mobile: Check mobile accessibility
    # =========================================================================
    # Simulate real mobile device viewport (e.g., iPhone 15 / Android)
    mobile_page = context.new_page()
    mobile_page.set_viewport_size({"width": 390, "height": 844})  # Mobile Viewport
    
    mobile_page.goto(f"{TENANT_A_URL}/projects/{project_id}")

    # Verify mobile-specific responsiveness (hamburger menu, mobile container)
    mobile_project_title = mobile_page.locator(".mobile-project-header")
    expect(mobile_project_title).to_be_visible(timeout=10000)
    expect(mobile_project_title).to_contain_text(project_name)
    
    mobile_page.close()


    # =========================================================================
    # 4. Security: Verify tenant isolation
    # =========================================================================
    # Attempt 4a: Direct API Tenant B Cross-Access Check
    tenant_b_api_response = requests.get(
        f"{API_BASE}/projects/{project_id}",
        headers={
            "Authorization": f"Bearer {AUTH_TOKEN_TENANT_B}",
            "X-Tenant-ID": TENANT_B_ID
        },
        timeout=5
    )
    # Security boundary validation: Must return 403 Forbidden or 404 Not Found
    assert tenant_b_api_response.status_code in [403, 404], \
        f"SECURITY BREACH: Tenant B accessed Tenant A project via API! Code: {tenant_b_api_response.status_code}"

    # Attempt 4b: Web UI Tenant B Cross-Access Check
    tenant_b_page = context.new_page()
    
    # Inject Tenant B session credentials
    tenant_b_page.context.add_cookies([{
        "name": "session_token",
        "value": AUTH_TOKEN_TENANT_B,
        "url": TENANT_B_URL
    }])

    # Navigate Tenant B user directly to Tenant A's project URL
    tenant_b_page.goto(f"{TENANT_B_URL}/projects/{project_id}")

    # Verify security redirect or error page visibility
    unauthorized_message = tenant_b_page.locator("[data-testid='unauthorized-error']")
    expect(unauthorized_message).to_be_visible(timeout=10000)
    expect(tenant_b_page).not_to_have_url(f"{TENANT_B_URL}/projects/{project_id}")
    
    tenant_b_page.close()

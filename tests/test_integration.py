import os
import pytest
import requests
from playwright.sync_api import expect
from config.conftest import browser_context

API_BASE = os.getenv("WORKFLOW_API_BASE", "https://api.workflowpro.com")
UI_BASE = os.getenv("WORKFLOW_UI_BASE", "https://app.workflowpro.com")

class ProjectsAPIClient:
    """Handles REST API communication for project entities."""
    def __init__(self, token: str, tenant_id: str):
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {token}",
            "X-Tenant-ID": tenant_id,
        })

    def create_project(self, name: str, description: str, team_members: list):
        resp = self.session.post(
            f"{API_BASE}/api/v1/projects",
            json={"name": name, "description": description, "team_members": team_members},
            timeout=10,
        )
        resp.raise_for_status()
        return resp.json()

    def delete_project(self, project_id: int):
        try:
            self.session.delete(f"{API_BASE}/api/v1/projects/{project_id}", timeout=10)
        except requests.RequestException:
            # Prevent cleanup failures from overriding test assertions
            pass

@pytest.fixture
def company1_api_client():
    token = os.getenv("COMPANY1_TEST_TOKEN", "mock_token_1")
    return ProjectsAPIClient(token=token, tenant_id="company1")

@pytest.fixture
def company2_api_client():
    token = os.getenv("COMPANY2_TEST_TOKEN", "mock_token_2")
    return ProjectsAPIClient(token=token, tenant_id="company2")

@pytest.fixture
def created_project(company1_api_client):
    """Creates temporary project data and ensures cleanup after execution."""
    project = company1_api_client.create_project(
        name=f"Automation Test Project {os.getpid()}",
        description="Created during integration run - safe for removal",
        team_members=[],
    )
    yield project
    company1_api_client.delete_project(project["id"])

def test_project_creation_flow(created_project, company2_api_client, browser_context):
    project_id = created_project["id"]
    project_name = created_project["name"]

    # Step 1: Verify the project created via API renders in the Web UI
    page = browser_context.new_page()
    page.goto(f"{UI_BASE}/login")
    page.fill("#email", "admin@company1.com")
    page.fill("#password", os.getenv("TEST_PASSWORD", "password123"))
    page.click("#login-btn")
    page.wait_for_url(f"{UI_BASE}/dashboard", timeout=15000)

    project_card = page.locator(f".project-card:has-text('{project_name}')")
    expect(project_card).to_be_visible(timeout=15000)

    # Step 2: Confirm tenant isolation at the API boundary
    resp = company2_api_client.session.get(
        f"{API_BASE}/api/v1/projects/{project_id}", timeout=10
    )
    assert resp.status_code in (403, 404), (
        f"Tenant isolation breach: Company2 accessed project {project_id} "
        f"with status {resp.status_code}"
    )

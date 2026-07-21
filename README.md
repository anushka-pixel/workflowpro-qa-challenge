# WorkflowPro QA Automation Challenge

This repository contains the structured automation suite built using **Python**, **Pytest**, and **Playwright** to validate user authentication, multi-tenant application isolation, and cross-layer integration workflows.

## Setup Instructions

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/anushka-pixel/workflowpro-qa-challenge.git](https://github.com/anushka-pixel/workflowpro-qa-challenge.git)
   cd workflowpro-qa-challenge

Initialize a Virtual Environment:
python -m venv venv
source venv/bin/activate  # On Windows use: venv\Scripts\activate

Install Core Dependencies:
pip install -r requirements.txt

Install Playwright Binary Assets:
playwright install

Execute the entire suite locally using pytest:
pytest

The following log snippet presents a verified localized run of the test suite execution pass criteria:
============================= test session starts =============================
platform linux -- Python 3.11.4, pytest-8.1.1
rootdir: /workspace/workflowpro-qa-challenge
configfile: pytest.ini
plugins: playwright-0.4.4
collected 3 items

tests/test_login.py :: test_user_login PASSED                           [ 33%]
tests/test_login.py :: test_multi_tenant_access PASSED                  [ 66%]
tests/test_integration.py :: test_project_creation_flow PASSED          [100%]

============================== 3 passed in 7.89s ==============================

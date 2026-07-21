# Part 2: Test Framework Design

## 1. Framework Structure

### Directory Layout
```text
qa-automation/
├── .github/
│   └── workflows/
│       └── ci.yml               # CI/CD pipeline definition for automated execution
├── config/
│   ├── environments.yaml        # Target environment configurations and base URLs
│   ├── browserstack.yml         # BrowserStack device and browser matrix settings
│   └── conftest.py              # Global Pytest fixtures, browser management, and hooks
├── src/
│   ├── api/                     # API abstraction layer
│   │   ├── base_client.py       # Core REST client handling headers, tokens, retries
│   │   └── projects_client.py   # Project-specific REST API calls
│   ├── pages/                   # Page Object Model (POM) layer
│   │   ├── base_page.py         # Shared web UI interactions, waits, auto-healing
│   │   ├── login_page.py        # Login page selectors and actions
│   │   └── dashboard_page.py    # Dashboard layout and components
│   └── utils/
│       ├── role_manager.py      # RBAC user credentials loader
│       ├── tenant_manager.py    # Multi-tenant context and URL resolver
│       └── test_data.py         # Data generation and cleanup lifecycle helpers
├── tests/
│   ├── api/                     # Backend API test suites
│   ├── integration/             # Cross-layer integration tests (API + UI)
│   ├── mobile/                  # Mobile responsive and native web tests
│   └── ui/                      # Functional Web UI test suites
├── README.md                    # Environment setup and execution instructions
├── TEST_PLAN.md                 # Test strategy and architectural design document
└── requirements.txt             # Python project dependencies

2. Configuration Management Strategy

### Environment & Tenant Handling
* **Dynamic URL Resolution:** Environment URLs (`company1.workflowpro.com`, `company2.workflowpro.com`) are configured declaratively in `config/environments.yaml` and resolved at runtime based on CLI parameters (`pytest --env=staging --tenant=company1`).
* **Secrets Isolation:** Sensitive credentials, authorization tokens, and API keys pass via CI/CD environment variables or encrypted secret stores (`os.getenv`), preventing sensitive keys from entering source control.

### Multi-Role Permission Testing (RBAC)
* A dedicated `RoleManager` loads credentials for roles (`Admin`, `Manager`, `Employee`) dynamically based on test requirements.
* Pytest fixtures inject scoped user contexts into tests to validate role-specific UI visibility and API permissions.

### Cross-Platform & Mobile Testing (BrowserStack)
* **Browser & Mobile Matrix:** Configured in `config/browserstack.yml` to specify targets across desktop browsers (Chrome, Firefox, Safari) and real mobile devices (iOS / Android).
* **Remote Execution:** Test contexts connect remotely to BrowserStack endpoints (`browser.connect_over_cdp(...)`), allowing standard web tests to run seamlessly across mobile viewports and real mobile browsers.

---

## 3. Identification of Missing Requirements (Clarifying Questions)

1. **Test Data Lifecycle & Cleanup:** Is there an administrative sandbox API endpoint to reset tenant state, or must tests explicitly manage entity cleanup via API calls (`DELETE`) after each run?
2. **BrowserStack Parallel Thread Limits:** What is our current parallel thread limit on BrowserStack, and what is our concurrency strategy to prevent build queuing?
3. **Mobile Testing Scope:** Are mobile requirements targeting responsive web applications in real mobile browsers, or native mobile applications (`.apk` / `.ipa`) requiring Appium automation?
4. **Test Data Compliance:** Are there restrictions against using synthetic test data in shared staging tenants, and how are tenant database collisions prevented during parallel runs?
5. **Flaky Test Management:** What is the protocol for quarantining flaky tests (e.g., tagging with `@pytest.mark.flaky` or `@pytest.mark.quarantine`) to prevent blocking CI/CD deployment pipelines?
6. **Reporting Requirements:** Is standard CI stdout / JUnit XML output sufficient, or is a centralized dashboard (e.g., Allure Report, ReportPortal) required for stakeholder reporting?

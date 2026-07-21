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

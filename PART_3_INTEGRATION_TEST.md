# Part 3: API + UI Integration Test Strategy

## Testing Strategy & Technical Approach

### 1. Test Data Management & Teardown
* **Dynamic Generation:** Uses `uuid.uuid4()` to generate dynamic project names. This ensures parallel execution threads never collide or cause dynamic UI false-negatives.
* **Fixtures Lifecycle Teardown:** The `project_factory` uses Pytest's `yield` pattern. Post-test execution, all created backend records are deleted via `DELETE /api/v1/projects/{id}` API calls, leaving no orphaned data in testing tenants.

---

### 2. Handling Edge Cases & Flakiness
* **Dynamic Loading & Network Delays:** Uses Playwright's native `expect()` auto-retrying assertions instead of hardcoded sleeps.
* **Cookie-Based Auth Injection:** Directly injects authenticated session tokens via `context.add_cookies()`, bypassing redundant UI login steps to accelerate integration tests.
* **Mobile Responsiveness Constraints:** Simulates mobile execution environments via viewport emulation (`390x844`) and BrowserStack integration, verifying mobile UI element visibilities.

---

### 3. Tenant Isolation & Security Assurance
* **Multi-Layer Validation:** Tests security boundaries at both backend API and frontend UI layers.
* **Forbidden Access Verification:** Explicitly asserts that requesting Tenant A resources using Tenant B API tokens or Tenant B web sessions returns standard `403 Forbidden` / `404 Not Found` statuses or redirects to unauthorized error views.

---
ticket: "<ticket>"
doc: test-report
---

# Test report: <ticket>

Commit: <sha> | Site: <test site> | Frappe <version> | Date: <date>

| Stage | Command | Result |
|---|---|---|
| Lint | pre-commit run --files ... | |
| Semgrep | | |
| Build | bench build --app ... | |
| Migrate | bench --site ... migrate | |
| Unit tests | bench --site ... run-tests ... | |
| E2E | npx playwright test e2e/tests/<ticket>.spec.ts | |
| Error Log after the run | | |

PRODUCT.md: <updated | no change, because ...>
Spec: <updated ABC-01 | no change, because ... | none>

## Scenarios
| ID | Scenario | Covers | Result | Evidence |
|---|---|---|---|---|

## Not tested, and why
-

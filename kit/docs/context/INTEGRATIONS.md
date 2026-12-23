---
doc: integrations
---

# Integrations

One section per external system.

## <System>
- **Purpose:**
- **Direction and trigger:** <ERPNext to X on submit / X to ERPNext by webhook / scheduled>
- **Authentication:** <type only; the secret lives in a Password field or site config, never here>
- **Code:** <module paths>
- **Failure handling:** queue, retries, where errors are logged, who is told
- **Idempotency:** <how a repeated call is detected>
- **Test setup:** <sandbox account, mock>

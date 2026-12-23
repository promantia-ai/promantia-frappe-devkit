# Testing

## Sites
Test site: | Seed data command:

## Unit tests
Base class for this version (TST-04): | How fixtures load:

## E2E (Playwright)
Setup: `cd e2e && npm install && npx playwright install chromium`, then copy `.env.example` to `.env`.
A new site: finish the setup wizard once in the browser as Administrator, or no form opens. `bench start` must be running.

What it covers: desk forms, client scripts, custom buttons, list and report pages, and server rules through the API. Python logic itself is unit tested with `bench run-tests`. Not covered yet: Vue pages (the helpers rely on the desk form; there are no Vue unit tests).

| Variable | Role it stands for |
|---|---|
| E2E_ADMIN_USER / E2E_ADMIN_PASSWORD | setup and API-created data |
| E2E_USER / E2E_PASSWORD | the normal role under test |
| E2E_LIMITED_USER / E2E_LIMITED_PASSWORD | a role without the permission (negative tests) |

## What the tests cover
One row per main flow and per rule that must never break, from `PRODUCT.md`. `pm-audit-fix` fills it.

| Flow or rule | Unit test | Browser test | Edge cases covered | Not covered, and why |
|---|---|---|---|---|

Test users exist only on the test site. Never use a production login.

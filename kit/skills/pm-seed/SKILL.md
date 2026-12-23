---
name: pm-seed
description: Put the test site into a known state for unit and Playwright tests - design the seed data from the project's DocTypes and flows, write e2e/seed/seed.json, and load it. Safe to run again. User-invoked - run pm-seed to create or extend the seed, pm-seed run to load it.
disable-model-invocation: true
---

# pm-seed: known test data

Paths are relative to the app repository root. `pmkit` means `python3 .devkit/bin/pmkit`. AGENTS.md holds the stack, sites and commands; where this skill and AGENTS.md differ, AGENTS.md wins.

Tests that depend on whatever data a developer happens to have pass on one machine and fail on the next. The seed is the shared starting state. It runs only against the test site.

## pm-seed run
`cd e2e && npm run seed`. It logs in as the admin user from `e2e/.env`, creates each record in `seed/seed.json` that does not exist yet, and leaves existing ones alone. It refuses a host that is not local unless `E2E_ALLOW_REMOTE_SEED` names it. Report the three counts: created, already there, failed. A failure is usually an order problem (a record before the record it links to) or a missing mandatory field: fix the file, run again.

## pm-seed (design or extend)
1. Read `docs/PRODUCT.md` (flows and roles), `docs/context/DATA-MODEL.md` (mandatory fields and links) and `docs/TESTING.md`. Look at the test site with `pmkit sql --site <test-site> "..."` for what setup already exists (company, fiscal year, warehouses, price lists): reuse it, do not duplicate it.
2. Write `e2e/seed/seed.json` (start from `seed.example.json`). Include:
   - **Users, one per role under test**, plus one without the permission for negative tests. E-mail and password come from `e2e/.env` as `${E2E_USER}`, `${E2E_PASSWORD}`; never write a password into the file.
   - **Master data the flows need**: customers, suppliers, items, and the project's own masters. Prefix names with `E2E` so they are easy to find and never mistaken for client data.
   - **Variants the edge cases need**: a customer with a credit limit and one without, a batch item and a plain one, a second company or currency when the logic depends on it.
   - **The project's settings DocTypes** in the state tests expect (off switches on).
3. Order records so each comes after what it links to. `match` holds the fields that identify the record; `doc` the rest.
4. Do not seed transactions (invoices, stock entries). Each test creates its own with a unique name, so tests do not depend on each other.
5. Run it, then run it a second time: the second run must create nothing.
6. Update `docs/TESTING.md`: what the seed contains and which user stands for which role. Commit `seed.json`.

When a ticket's tests need master data the seed lacks, add it to the seed in that ticket's branch; do not create masters inside a test.

For data only bench can create (a fresh site, company setup, fiscal year), write the bench commands into `docs/TESTING.md` under "New test site"; the seed assumes that setup exists.

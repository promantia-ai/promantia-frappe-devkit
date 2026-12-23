---
name: pm-dev
description: Develop an approved ticket and prove it works - make the changes step by step, build, migrate, run unit tests, then drive the real UI with Playwright test cases that cover the edge cases, and write the test report. Starts only when pmkit auto-next names it for the current ticket, or when the developer types it - run pm-dev ai (agent implements), pm-dev manual (developer coded by hand, agent verifies), or pm-dev verify (run the checks again).
model: sonnet
---

# pm-dev: change, build, migrate, test in the UI

Paths are relative to the app repository root. `pmkit` means `python3 .devkit/bin/pmkit`. AGENTS.md holds the stack, sites and commands; where this skill and AGENTS.md differ, AGENTS.md wins.

First: `pmkit check code` (the plan is approved). If it fails, stop and name the missing command. Do not work around the gate.

Load the frappe-app-dev and promantia-frappe-standards skills. Never run anything on a production site. Ask before any reinstall, restore or --force (WK-01).

## Several apps
Only when 03-plan.md has a table under `## Apps`:
1. In every other app of the table: look at `git status`. Uncommitted work there is not yours: stop and ask. Otherwise create the ticket's branch from an up-to-date develop.
2. Here: `pmkit share`. It copies the approved plan and its approval into each app. After a changed and newly approved plan, run it again.
3. Take the apps in the order of the table. For each one, change to its folder and do this whole command there, with **its** AGENTS.md, its `pmkit`, its branch and its test report, and only the steps of that app. Then `pm-review` there. `pmkit auto-next` names the next app (`other_app`, with its `folder`).
4. Test the whole flow over all apps once, in the last app, and say so in its report.
Never edit the plan in a copy; change it where it was approved.

## Mode
- **ai** (default): you implement 03-plan.md.
- **manual**: the developer wrote the code. Read the diff against the plan, list anything the plan has and the diff lacks (and the reverse), then go to step 2.
- **verify**: go to step 2.

## 1. Implement, one plan step at a time
For each step in 03-plan.md, in order:
1. Read the code around the change. Match its patterns (standards 18.1).
2. Write the test for the step first and see it fail, when the step has a unit test. Base class: `from frappe.tests import IntegrationTestCase, UnitTestCase` on Frappe 16, `from frappe.tests.utils import FrappeTestCase` on 15 or for an app that supports both.
3. Make the smallest change that passes, but finish it: find every caller of what you change (`git grep`) and fix those it breaks. Before you write a helper, look for one in this app and in Frappe. No option, wrapper or "for later" code that the plan does not list. Follow the five main rules; controller methods first; business logic in Python; off switch; translated messages; no deprecated or v17-breaking API.
4. Run that test. Tick the step in 03-plan.md. Any other edit to 01, 02 or 03 cancels the approval: a small deviation goes into the test report instead.

If a step turns out wrong or a new step is needed, stop and say so. A plan change that touches the schema, permissions, stock or accounting goes back to pm-plan for approval. Do not add refactors or fixes the plan does not list (FMT-04).

Same step fails twice: stop, explain what you tried, and ask.

If the superpowers plugin is installed, follow its `test-driven-development` skill for a step with a unit test. This skill and the plan win where they differ.

## 2. Build and migrate
Use the commands in AGENTS.md:
1. `pre-commit run --files <changed files>` and semgrep, when installed. Fix findings on changed lines.
2. `bench build --app <app>` when JS, CSS or Vue changed.
3. `bench --site <test-site> migrate`. A failed patch is a bug in the patch; fix it and run migrate again to prove the patch is safe to run twice (SCH rules).
4. Unit tests on the **test** site only: the touched modules first, then the app.

If a tool is not installed, write "not run: <tool> not installed". Never report a check you did not run.

## 3. Test in the UI with Playwright
The test site holds the seed data: `cd e2e && npm run seed` (safe to run again). If the ticket needs master data the seed lacks, add it to `e2e/seed/seed.json`; see pm-seed.

The bench must be running. Check first; start `bench start` in the background only if it is not (WK-02).

Write `e2e/tests/<ticket>.spec.ts` using the helpers in `e2e/helpers/frappe.ts` (login per role, open a form, create a document through the API). One test per row of the test plan in 02-solution.md, named with its ID (`T-3: ...`). Tests create their own data with unique names and do not depend on each other.

Cover the acceptance criteria, then every edge case below that applies. For one that does not apply, write why in the report:

| Edge case | What to check |
|---|---|
| Setting off | With the off switch off, standard behaviour runs (CUS-03) |
| Wrong role | A user without the role cannot see the button, and the server refuses the call |
| Missing and invalid input | Mandatory empty, zero, negative, very long text, special characters |
| Boundaries | Exactly at the limit, one below, one above; rounding with the currency precision |
| Existing records | Open, save, submit, cancel and amend a document created **before** this change |
| Created without the form | Same rule holds for a document created through the REST API (no JS runs) |
| Twice | Double click on submit; the same action from two sessions |
| Lifecycle | Draft, submit, cancel, amend; update after submit where allowed |
| Volume | Child table with no rows, one row, and many rows (100+) |
| Variants | Another company, currency or warehouse where the logic depends on it |

Run: `cd e2e && npx playwright test tests/<ticket>.spec.ts`. If a Playwright MCP server is connected, use it to explore the screen and to look at a failure, then put the final check in the spec file so it runs again later. Keep screenshots of the main states in `docs/work/<ticket>/evidence/`.

After the run, read the Error Log on the test site for new entries.

## 4. Fix loop
A failure is either a code bug or a wrong test. Decide which by reading, then fix it and run step 2 and 3 again for what changed. At most three full rounds; then stop and report what still fails.

## 5. Report and close
Note in the report how long build, migrate and tests took: the next estimate uses it. Write `06-test-report.md`: the exact commands, results, each scenario with its evidence, and what was not tested and why.

Update the project context in the same branch:
- `pmkit context refresh` (regenerates DATA-MODEL.md and HOOKS-MAP.md).
- `docs/context/CUSTOMISATIONS.md`: add or update the row when the change adds or alters a customisation of standard behaviour. CI fails when `hooks.py` or an override changed and this file did not.
- `docs/context/INTEGRATIONS.md` and `docs/ARCHITECTURE.md` when the change alters what they describe.
- `docs/PRODUCT.md` (when this app only points to the main app: the file there, on a branch of this ticket there; a branch with only documents needs no plan of its own) when the change adds or alters a flow, a role, a business rule or a client term: edit the line that is now wrong, do not append a history. Then fill the `PRODUCT.md:` line in the test report, `updated` or `no change, because <reason>`. `pmkit pass verified` and CI refuse a report without it.
- `docs/spec/`, when the app has one: update the entry of every feature whose behaviour changed, set its Review to `changed in <ticket>, not reviewed`, give a new feature the next free ID, and correct moved code in `Code:` and `Covers:`. Then fill the `Spec:` line in the test report. `pmkit spec` finds broken entries.

Commit in logical groups with Conventional Commit messages (FMT-07). Do not push. Then:
`pmkit pass developed` and, when every stage in the report passed, `pmkit pass verified`.

Not passed: stop and report. Then go on: `pmkit auto-next` (AGENTS.md, How work moves).

## Before you stop
Rewrite `docs/work/<ticket>/HANDOFF.md` whenever this command ends, finished or not: where it stands, the exact next action, decisions made and why, open questions, what was tried and failed, uncommitted work. Another session or tool continues from that file alone (`pm-resume`).

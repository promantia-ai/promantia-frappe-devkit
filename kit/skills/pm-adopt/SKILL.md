---
name: pm-adopt
description: Turn an app that was developed by hand into one where AI-driven development is safe - measure its readiness, then close the gaps in stages - context, safety-net tests, guard rails, and only then auto mode. User-invoked - run pm-adopt to measure and plan, pm-adopt stage <1-4> to work on a stage.
disable-model-invocation: true
---

# pm-adopt: from manual development to AI-driven

Paths are relative to the app repository root. `pmkit` means `python3 .devkit/bin/pmkit`. AGENTS.md holds the stack, sites and commands; where this skill and AGENTS.md differ, AGENTS.md wins.

An agent is only as safe as what it can read and what can catch its mistakes. A hand-built app usually keeps its knowledge in people's heads and has few tests, so an agent guesses and nothing notices. Adoption fixes that in order: first what the agent can **know**, then what can **prove** a change, then what **stops** a bad one. Auto mode comes last.

## Measure
`pmkit readiness` prints four levels and what each missing check needs. It checks what a script can see. Customisations that live only in the database are not visible to it; stage 1 covers them.

Write `docs/adoption/PLAN.md`: the level today, the gaps, the order below adapted to this app, an owner and a rough size for each item, and which modules are riskiest (stock, accounting, tax, payments, integrations). Show it to the technical lead; they set the order.

Adoption work is ordinary work: each item is a ticket on a branch through the normal gates. Tests-only tickets fit the fast lane (test files are not counted in its file limit).

## Stage 1: context (level 1) - what the agent can know
1. `pm-setup`, then `pm-audit quick` (or `deep`). These fill AGENTS.md, the generated maps, ARCHITECTURE, the customisation register and the risk register.
2. Get what is in heads onto the page. Interview the developer or consultant, one topic at a time, and write the answers into `docs/PRODUCT.md` and `docs/context/LESSONS.md`:
   - the main business flows, and the rule in each that must never break;
   - "what do you always warn a new developer about in this app?";
   - past production incidents and their causes;
   - why the odd-looking code is the way it is (record as `docs/DECISIONS/ADR-*.md`).
3. Bring database-only logic into view. On a dev site restored from production, run `pmkit context site --copied <date>`. Add each one with logic or a rule in it to the customisation register with "lives in the database". Propose, as separate tickets, moving them into the app: Server Scripts into code (PY rules), custom fields into code (CF-01). Do not move them now.
4. Mark the no-go areas in AGENTS.md under "Project-specific rules": modules the agent must not change without the lead (for example the tax calculation), until stage 2 covers them.

## Stage 2: safety net (level 2) - what can prove a change
The aim is tests that pin down what the app does **today**, before anyone changes it. They describe current behaviour, right or wrong.
1. `pm-seed`: known data on the test site.
2. Pick the flows by risk and use, with the lead: usually 5 to 10 (for example quotation to invoice, purchase to stock, a payment, each integration's main call).
3. For each flow, write characterisation tests:
   - a unit or integration test per rule that must never break, asserting the values the code produces now (totals, ledger rows, stock quantities, status);
   - one Playwright path per flow through the real screens;
   - for each customisation in the register: a test with its setting on and, where one exists, off.
4. A test that shows behaviour that looks wrong is a finding, not something to fix here: keep the test asserting today's behaviour, mark it `# characterises current behaviour, see <ticket>`, and open a ticket.
5. Change no app code in this stage. If something cannot be tested without a change, note it for stage 3.
6. Lint without churn: add ruff and pre-commit configuration from the Frappe app template, and run them on **changed files only**. Do not reformat the repository (FMT-04); a mass reformat hides real changes and breaks every open branch.

## Stage 3: guard rails (level 3) - what stops a bad change
1. CI on every pull request: the test suite, semgrep with the Frappe rules, lint (AUTO-01), and the `pmkit gate` workflow as a required check.
2. Branch protection: develop, preprod, master; required reviews (GIT-09, GIT-10).
3. The commit gate in every developer's clone (`pmkit doctor`).
4. Off switches: for each register row with "none - CUS-01 gap", a ticket to add one. Riskiest first. This is what lets a person turn a bad change off in production without a deploy.
5. Files over 800 lines: do not split them now. Record them; split a file in the ticket that next has to change it, with the stage 2 tests as the net.

## Stage 4: AI-driven (level 4)
1. Three real tickets in **guided** mode, a developer reads and approves the brief, the plan and the push separately. After each: what did the agent get wrong, and which context file would have prevented it? Fix the file.
2. Then `pm-auto` in **auto** mode on a small feature. Read `AUTO-LOG.md` afterwards with the developer.
3. Then **unattended** for fast-lane tickets, and Redmine pickup (`redmine_ai_query`) if the team wants tickets prepared before they start.
4. Remove a no-go area from AGENTS.md only when stage 2 tests cover it.

Widen the agent's room as the evidence grows, module by module. An app can be level 4 for its reports and level 1 for its tax code; write that in AGENTS.md.

## After each stage
`pmkit readiness` again; update `docs/adoption/PLAN.md` with the new level and what moved.

## What this does not do
It does not make old code good. It makes it known, tested and guarded, so that later changes, by a person or an agent, are safe. Clean-up is separate work, done ticket by ticket.

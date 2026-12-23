---
name: pm-plan
description: Validate the proposed solution and write the solution design and the step-by-step implementation plan for a ticket, including the impact on existing records, versions and tests. Stops for a named human approval. Starts only when pmkit auto-next names it for the current ticket, or when the developer types it - run pm-plan after pm-req (features) or pm-rca (bugs).
model: opus
---

# pm-plan: solution and implementation plan

Paths are relative to the app repository root. `pmkit` means `python3 .devkit/bin/pmkit`. AGENTS.md holds the stack, sites and commands; where this skill and AGENTS.md differ, AGENTS.md wins.

You write no app code in this step. Outputs: `02-solution.md` and `03-plan.md` in `docs/work/<ticket>/`.

First: `pmkit check requirement` (for a bug, `pmkit check rca`). If it fails, stop and say which command is missing.

## 1. Read
01-requirement.md (and 05-rca.md), `docs/ARCHITECTURE.md`, `docs/DECISIONS/`, the files in `docs/context/` that bear on the change (`CUSTOMISATIONS.md`, the DocType's rows in `SITE-CUSTOMISATIONS.md` and `LESSONS.md` always; `INTEGRATIONS.md` when an external system is involved), and the code you will change. Load the promantia-frappe-standards skill and read the reference sections for the areas you touch. Confirm the Frappe version; use only APIs that exist in it. If unsure, read `apps/frappe` or `apps/erpnext`.

When `pmkit detect` lists several `project_apps`, also run `pmkit context project` and read `docs/context/PROJECT-HOOKS.md`: it shows where two apps change the same DocType event or method. A plan that touches such a place says what the other app does there.

## 2. Validate the proposed solution
If the ticket, CR document or the developer proposes a solution, judge it before you design your own:
- Does it meet every acceptance criterion?
- Does it work on this Frappe version and with the other apps' hooks on the same DocType (CUS-07)?
- Does it follow the five main rules and the 5.2 order: settings, doc_events, mixin (v16), override?
- What does it miss: existing records, permissions, API-created documents, cancel/amend, performance?

Verdict: accept, accept with changes, or replace. Give the reason with rule IDs. Disagree plainly when it is wrong; a consultant's proposal is input, not a decision.

## 3. Design (02-solution.md)
Fill every section. The parts developers skip, and you must not:
- **Options table** with at least two real options, one of them "no code" where possible.
- **Flow diagram**: only when the change has three or more steps that depend on each other (several DocTypes, a job, an external system, a workflow). One small Mermaid diagram in the design, as text, so GitHub shows it and a change to it is visible in the pull request. Otherwise none.
- **Off switch** in an existing settings DocType (search DocType JSON for `"issingle": 1` first).
- **Existing records**: answer each question in the table with a query result, not an opinion. A new mandatory field, a stricter validate, a changed option list or a renamed value breaks old drafts, amendments and reports.
- **Versions and backports**: v15 and v16 forms, v17-critical rules, and whether another branch (VER-02) needs the same change.
- **Test plan**: each acceptance criterion maps to at least one test. Add the edge cases listed in the template that apply, and say why the others do not.

**Big change or not.** Fill the line `Big change:` near the top. It is `yes, because <reason>` when the change touches the database structure (DocTypes, fields), existing records (a patch), stock, accounting or permissions, or when a wrong choice here would be expensive to undo. Otherwise `no`.

**Big change: stop after the solution.** Do not write 03-plan.md yet. Run `pmkit auto-next`. When it answers `ask_human` for the stage `solution`, show the developer: the verdict on the proposed solution, the options with the one you chose and why, what changes in the database and for existing records, the test cases in one line each, and what is still uncertain. Say what their yes starts: the step plan, the estimate and the plan review; no code. Then end your turn.
- Yes: `pmkit pass solution --by "<developer name>"`, then step 4.
- Changes asked: apply them and show again. Another option chosen later: ask again.
In auto mode, and for a task of an approved audit plan, `auto-next` does not ask here: the solution is shown together with the plan.

## 4. Plan (03-plan.md)
Ordered steps. Each step: the files, the change in one line, and the test or command that proves it. Schema and data changes are listed separately with their patch and patches.txt section. A step that cannot name its proof is too vague; split it.

**A ticket that changes several apps** has one plan, in this app, with this section before the approval:
```
## Apps
| Order | App | What changes here |
|---|---|---|
| 1 | client_sales | the new setting |
| 2 | client_shipping | reads the setting |
```
The order is the merge order: the app that others need comes first. Each app must still work when the ones after it are not merged yet. Write the app in front of each file in the steps (`client_shipping: client_shipping/api.py`), and one or more steps for every app. Each app gets its own branch, tests, review and pull request, so count them in the estimate. No such section for a ticket in one app.

Record a decision that future work must respect as `docs/DECISIONS/ADR-<nnnn>-<slug>.md`.

## 5. Estimate
The estimation sheet: hours for analysis, solution design and every development task, when the kit does the work. The approver decides with it, so give the most likely figure for this plan: no padding, no "to be safe", and no human days. Do not round a small job up or make a risky one look small; say the risk in the description instead.

Write `docs/work/<ticket>/estimate.json`:
```json
{"parts": [
  {"step": "analysis", "task": "Requirement check", "description": "Compare the request with how credit limits work today", "lines": 60, "output_tokens": 9000, "basis": "01-requirement.md, 6 files read"},
  {"step": "design", "task": "Credit limit rule", "description": "Options, design, test plan, step plan and plan review", "lines": 110, "output_tokens": 19000, "basis": "02, 03 and the review"},
  {"step": "1", "task": "Block orders over the limit", "description": "Check in Sales Order validate, with a setting to turn it off", "lines": 45, "output_tokens": 4500, "basis": "20 lines in orders.py, 25 lines of test; one caller to read"},
  {"step": "tests", "task": "Screen tests and report", "description": "Test cases T-1 to T-4 in the browser, test report", "lines": 120, "output_tokens": 12000, "basis": "4 cases, no seed change"},
  {"step": "review", "task": "Code review", "description": "Standards, permissions and old records", "lines": 60, "output_tokens": 16000, "basis": "3 files, permission change"}],
 "check_minutes": 4.5, "check_basis": "timed today: build 1.2, migrate 0.8, module tests 2.5",
 "people": ["plan approval by the developer", "PR review and merge"]}
```
- `analysis` (requirement, and the root cause for a bug) and `design` (solution, plan, plan review): already done by now, so size them from what they really took. Then one part for every step of 03-plan.md, plus `tests` (UI spec, fixes to seed data, test report, context files) and `review`.
- `lines`: count from the plan and the code you read, code and tests together. A similar earlier change in `git log --stat` is the best guide; name it in the basis.
- `output_tokens`: everything the AI produces, not only the lines: each file it opens, each command, each failed test and its reasoning. The lines are the small part, and counting only them gives half or less of the real time. Measured on one small ticket (3 steps, about 130 lines of code, tests and report): development used 98 tokens per line, the review 16,200 tokens. Start from 100 per line and 16,000 for a review; go up for logic with many cases, unfamiliar code or a large diff. `pmkit estimate` refuses less than 50 per line, or 10,000 for a review.
- `check_minutes`: one run of the build, migrate, unit tests and UI tests this ticket needs. Time them on this machine, or take the time from the last test report. Never guess; if a check cannot run here, say so in the basis.
- `task` and `description` are printed in the sheet: plain words that the approver and the client understand, never tokens, models or tools. `basis` stays in this file, for the plan reviewer.

`pmkit estimate` measures the speed of each model, corrects the result with the real times of finished tickets (from the third one), and writes `03c-estimate.md` and `03c-estimate.csv` (the same sheet for Excel). Hours are the kit's working time, not a developer's; say so when somebody wants to quote or bill from them. Give no other time figure, in the plan or in chat. A changed plan needs a new estimate.

## 6. AI review, then stop for approval
`pmkit plan-check` until it finds no gap. Then `pm-plan-review` in a fresh agent (`pm-reviewer`). Fix what blocks and have the new version reviewed; do not argue a finding away without an answer in the review file.

Then present: the review's verdict, notes and answers, the verdict on the proposed solution, the chosen option and why, the existing-data impact, the steps, and the estimate with its range. Then stop.

The approver is the developer who works on the ticket, whatever the size of the change. Do not send them to a lead. When the plan touches the schema, stock or accounting, or permissions, say so plainly before you ask. Apply requested changes and present again.

Only on an explicit approval: write the name and the date in the "Approved by" line of 03-plan.md, then `pmkit pass plan_approved --by "<developer name>"`. Never pass this stage on your own judgement. The AI review does not replace the person. Editing 01, 02, 03 or 05 afterwards cancels the approval; ticking steps does not.

When you ask for the yes, name every app the plan changes and the merge order, and say what the yes starts: development, tests and review, up to the text of the pull request. They can also say "approved, I will code it": then pass the stage, write it in HANDOFF.md and stop; `pm-dev manual` continues later. Offer `pm-grill` in one line when the developer did not write the plan, or when it touches stock, accounting, permissions or existing records. It is optional: do not insist. Then go on: `pmkit auto-next` (AGENTS.md, How work moves).

## Before you stop
Rewrite `docs/work/<ticket>/HANDOFF.md` whenever this command ends, finished or not: where it stands, the exact next action, decisions made and why, open questions, what was tried and failed, uncommitted work. Another session or tool continues from that file alone (`pm-resume`).

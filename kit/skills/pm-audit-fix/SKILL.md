---
name: pm-audit-fix
description: Put an existing app in order - complete PRODUCT.md, audit the whole app against the Frappe checks and the Promantia standards, turn the confirmed bugs and the missing tests into tasks with a plan and a time estimate for each, and after one named approval do them task by task - implementation plan, development, tests, review, pull request - then clean up the code and prove it with a test suite of the whole app that passes. User-invoked - run pm-audit-fix (audit, plan and estimate, then stop for approval), pm-audit-fix run (work through the approved tasks), or pm-audit-fix status.
disable-model-invocation: true
---

# pm-audit-fix: audit, plan, estimate, fix, clean up

Paths are relative to the app repository root. `pmkit` means `python3 .devkit/bin/pmkit`. AGENTS.md holds the stack, sites and commands; where this skill and AGENTS.md differ, AGENTS.md wins.

The run ends with four things: the confirmed bugs repaired, the code cleaned up, a test suite of the whole app that passes twice in a row, and a complete `docs/PRODUCT.md` with a list of every customisation on the site. `pmkit audit next` says `done` only then.

Phases 1 and 2 only read code, run the existing tests on the test site and write documents. Phase 3 onwards changes code, one task per branch and pull request. Everything lives in `docs/audit/<date>/`.

| Phase | Output | Who |
|---|---|---|
| 1 Audit | scan.json, SUITE.md (the state before), FINDINGS.md, docs/PRODUCT.md | AI |
| 2 Tasks, plan, estimate | tasks.json, PLAN.md, ESTIMATE.md | AI |
| Plan review | PLAN-REVIEW.md | a second AI |
| Approval | recorded in tasks.json | **developer, once** |
| 3 Per task: implementation plan, development, tests, review | docs/work/AUD-n/, a pull request | AI |
| Merge | | **a person, each PR** |
| 4 Cleanup tasks | the same, after every fix is merged | AI |
| 5 Close: whole test suite, scan, PRODUCT.md | SUITE.md, CLOSING.md | AI |

Models in Claude Code: phases 1 and 2 run in the `pm-analyst` agent (opus), every review in a new `pm-reviewer` (opus), development and cleanup in `pm-developer` (sonnet).

## 0. Is an audit already open?
`pmkit audit status` first. Tasks that are not merged: do not start a second audit, because the kit follows only the newest plan and the old tasks would be left behind. Say so, and extend the open one on a branch `feature/AUD-0-<desc>` from the up-to-date base branch: run `pmkit context site` and whatever else is new in the kit since that audit, add new findings to its FINDINGS.md and new tasks at the end of its `tasks.json` (never change or renumber a started or merged task), then `pmkit audit plan`, `pm-plan-review audit` and the stop for approval, as below. No audit yet, or every task merged and closed: go on with phase 1.

## 1. Audit
**The checklists.** Before you read any code, load the `promantia-frappe-standards` skill and read its `references/standards-v1.3.md`, sections 2 to 16, 19 and 20, and the table in section 21 (Review checklist by area). Load `frappe-code-review` too. When you give a part of the app to another agent, its request must say the same, with the paths of both files; an agent that was not told reads from memory.

1. `pmkit audit scan`. It runs the standards scanner, Frappe's semgrep rules (also where a `nosemgrep` comment silenced them), ruff and pip-audit on the whole app, and writes `scan.json`. Report every "NOT RUN" line; never present a check that did not run as clean.
2. Read the app in the order of `pm-audit` step 1, largest risk first. The scanner misses what only reading shows: a caller's value reaching a query, a file path or a template; a method that saves with `ignore_permissions` for any logged-in user; wrong totals; queries that grow with the number of items.
3. Read the code behind each candidate before you call it a finding. Open the callers. A hit that is fine is dropped with a reason; a comment that says "safe" is a claim to check, not evidence.
4. **`pmkit audit suite`** (long: run it in the background). It runs every unit and browser test of the app on the test site and writes the first line of `SUITE.md`, the state before the repairs. A test that fails now is a candidate finding: is the code wrong, or the test? It cannot run: say why, and go on.
5. **List what was customised on the site itself:** run `pmkit context site --copied <date>`. Ask the developer first when the dev site was last restored from production; leave `--copied` out when nobody knows. It reads the site and writes `docs/context/SITE-CUSTOMISATIONS.md`: Custom Fields (also on standard DocTypes), property changes, Server Scripts, Client Scripts, Workflows, Print Formats, reports, notifications, webhooks, web forms, custom DocTypes, role permissions, roles, letter heads, email templates, naming and assignment rules, email reports, workspaces, dashboards, cards and translations. Each is "only on the site", "in an app, but different on the site" (with the fields that differ), or the same in the files of an app. The scanners do not see these. Read the logic of every enabled Server Script and Client Script with `pmkit sql`, and look for the same mistakes as in the code. Put each one that holds a rule or logic in `docs/context/CUSTOMISATIONS.md`, with "lives in the database" under Code. Report every "NOT READ" line. Something that is only on the site and matters is a finding: a new site does not get it, and nobody reviewed it. So is something that differs and matters: the next migrate can overwrite the site. First find out which side is right (was the site migrated since the file changed?); the code cannot tell, so ask. Moving it into the app is a task with `needs_person`.
6. **Complete `docs/PRODUCT.md`** from the code, two pages at most: what the app is for, users and roles, every main business flow in one or two lines, the rules that must never break, client terms. Under "Customisations": the most important changes to standard ERPNext in plain words, at most 10 lines, with the links to the full lists; an older file lacks this section, so add it before the glossary. Keep what a person wrote; where the code does something else, do not choose: make it a question. A rule that you read in the code but nobody confirmed ends with "(from the code)". What the code cannot show goes to "Open questions for the client". The detail per feature belongs in `docs/spec/` (`pm-spec`), not here.
7. Write `FINDINGS.md`: `F-n`, severity (Critical, High, Medium, Low as in pm-audit), rule ID, file:line, what goes wrong and for whom, how you confirmed it. A finding that breaks no rule has the rule "none". Then a table "What was checked": one row for every area of section 21, with its name as written there, how it was checked (scanner, reading, both) and the finding numbers, "no finding", or "not checked, because ...". `pmkit audit approve` refuses when an area is missing. Then a list of unconfirmed suspicions, and the number of candidates dropped per rule.

Do not attack a running site to prove a finding. Reading the code is enough. If a Critical finding is a security hole in an app that is live or public, tell the technical lead before anything is committed or pushed: these documents describe how to exploit it.

## 2. Tasks, plan and estimate
Group findings into tasks: one cause or one area per task, small enough to review in one sitting, normally 1 to 5 files. The same mechanical fix across many files is one task per module. Order by severity, then by what other tasks need first. An area without tests gets a characterisation test inside its task, before the change.

**The test suite is work too.** Compare the flows and rules in PRODUCT.md with the tests that exist, and write the table "What the tests cover" in `docs/TESTING.md`: one row per flow and per rule that must never break. Every row without a good test goes into a task of kind `tests`, one per module:
- Its `files` is `[]`: it changes no app code. If something cannot be tested without a change, say so in the table.
- It covers the rules with unit tests (values, totals, ledger and stock rows, status, permissions) and each flow with one browser test on the real screens, plus the edge cases of pm-dev step 3 that apply. Missing test data goes in `e2e/seed/seed.json`.
- Order: Critical and High security repairs first, each with its own test; then the `tests` task of a module; then the other repairs in that module, with `depends_on` on it. So a repair cannot break something unseen. Cleanup comes after all of them.

Continue the numbering after the highest `AUD-` number in any earlier audit. Write `tasks.json`:

```json
{"tasks": [{
  "id": "AUD-1", "title": "Refuse file paths from the caller in generate_print_xml",
  "kind": "security", "severity": "Critical", "rules": ["SEC-01"], "findings": ["F-1"],
  "files": ["app/app/api/printing.py"],
  "problem": "What goes wrong today, and for whom.", "change": "What will be different.", "proof": "The test that fails before and passes after.",
  "depends_on": [], "needs_person": null, "check_minutes": 6,
  "parts": [
    {"step": "analysis", "task": "Trace the callers", "description": "Find who passes a path today", "lines": 30, "output_tokens": 5000, "basis": "3 callers"},
    {"step": "design", "task": "Template list", "description": "Implementation plan and its review", "lines": 60, "output_tokens": 16000, "basis": "one method"},
    {"step": "1", "task": "Accept only known templates", "description": "Replace the path argument by a template name", "lines": 40, "output_tokens": 4000, "basis": "15 lines, 25 of test"},
    {"step": "tests", "task": "Tests and report", "description": "Refusal for each role, print still works", "lines": 80, "output_tokens": 8000, "basis": "3 cases"},
    {"step": "review", "task": "Code review", "description": "Security and standards", "lines": 40, "output_tokens": 16000, "basis": "1 file"}]
}]}
```

- `kind`: security, correctness, performance, upgrade, standards, tests or cleanup.
- `files`: every non-test code file the task may change. The approval covers these files only; the gate refuses others.
- `needs_person`: null when the AI can do the task alone. Otherwise the reason. Always set it for: DocType JSON, patches, fixtures and `hooks.py` (the kit checks these); a change to stock, accounting, tax or payment **results**; a business rule the code does not settle; removing something another app or a client may call; anything that needs production data or a real device.
- `parts`: the estimation sheet of the task, with the fields and rules of pm-plan step 5: `analysis`, `design`, one numbered part per development task, `tests` and `review`. Guide: 100 tokens for each line of code, tests and report, 8,000 for the implementation plan and 8,000 for its review (both in `design`), 16,000 for the code review. If earlier tasks are finished, use their real figures from `pmkit audit status` instead.
- `check_minutes`: one run of this task's checks. Time them once on this machine (build, migrate, the module's tests); do not guess.

`pmkit audit plan` checks the file, measures the AI's speed with one short call, and writes PLAN.md, ESTIMATE.md and ESTIMATE.csv (the same sheet for Excel). Do not edit those two by hand, and do not state a time that is not in ESTIMATE.md.

Then `pm-plan-review audit` in a new `pm-reviewer` agent. Fix what blocks, run `pmkit audit plan` again and have the new version reviewed, at most 3 rounds.

## Stop: one approval
Show the developer who runs the audit: the review's verdict and notes; which areas of the checklist were not checked, and why; counts by severity; the Critical findings in full; PLAN.md; the total, low and high, and that waiting for people is not in it; which tasks need a person and why; which flows and rules have no test today; how many customisations are only on the site, the ones with logic by name, and how old the copy of production is; the rules in PRODUCT.md marked "(from the code)" and its open questions, a few at a time. Write their answers into PRODUCT.md with name and date; an answer can turn a finding into correct behaviour, or the other way round. Say plainly that a yes lets the AI take every "unattended" task to an open pull request with **no separate plan approval**, inside the listed files. They may drop, reorder or change tasks; then run `pmkit audit plan` again.

Only on an explicit yes, with a name: `pmkit audit approve --by "<name>"`. Changing a task afterwards cancels the approval. Never approve on your own judgement or on silence.

The audit folder goes to the base branch first, through its own pull request (`feature/AUD-0-audit-plan`), so that every task branch has it. If it describes an open security hole and the repository is public, keep it out of git until the fix is released, and ask the lead where to keep it.

## 3. Run
Repeat:
1. `git fetch`, then `pmkit audit next`. Follow `action`:
   - `start`: create `feature/<id>-<desc>` or `bugfix/<id>-<desc>` from the up-to-date base branch, then `pmkit audit start <id>`.
   - `continue`: check out that task's branch and go on from its HANDOFF.md.
   - `ask_human`: name what the person has to decide. Without them, stop.
   - `wait`: list the pull requests to merge, and stop. Do not stack a task on an unmerged branch.
   - `close`: go to step 5; `left` says what is missing.
   - `done`: the audit is finished. Report it.
2. **Implementation plan.** Write `01-requirement.md` (the finding, today's behaviour with file:line, acceptance criteria), `02-solution.md` and `03-plan.md` as in pm-plan, against the code as it is **now**: earlier tasks may have changed it. Finding already gone: say so, close the task, go on.
   Then `pm-plan-review` in a fresh agent: no person reads this plan before the code is written, so this review is the only check on it.
3. If the implementation plan stays inside the task's `files` and `change`, pass `requirement` and `plan_approved` with `--by "<approved_by from pmkit auto-next>"` and the note "audit plan". If it does not, stop and ask the approver; do not widen the task yourself.
4. **Development.** Follow pm-auto phase B through `pmkit auto-next`: pm-dev, pm-review in a fresh subagent, then pm-pr. The test in `proof` must fail before the change and pass after it. In a `tests` task no app code changes, so prove each test the other way: break the rule in the code for a moment, see the test fail, and put the code back before you commit. A test that shows wrong behaviour asserts what the app does today, with the comment `# today's behaviour, wrong: F-n`; the repair of F-n changes that line. A new bug is a new finding and a new task: it changes the plan, so it needs a new approval. At most 3 attempts per stage. Every stop condition of pm-auto applies.
5. `pmkit audit status`, then the next task.

If you cannot start a fresh subagent for the review, stop after development and ask a person to review.

## 4. Cleanup
`pmkit audit next` gives cleanup tasks only when every other task is merged. Cleanup changes no behaviour: dead code, unused imports and functions, duplicate helpers, functions over 100 lines, leftover debug code and commented-out blocks.
- Before deleting, search for the name in Python, JS, Vue, JSON, hooks, fixtures, Print Formats and, with `pmkit sql`, in Server Scripts, Client Scripts and Reports. A whitelisted method may be called from outside: `needs_person`.
- The tests that cover the code pass before and after, with no assertion changed. No such test: write it first.
- One kind of cleanup per pull request. No mass reformatting (FMT-04).

## 5. Close
Pull the base branch. Work on a branch `feature/AUD-0-closing`.
1. `pmkit audit suite`, twice in a row (in the background). Both must pass on the same code; the second run finds tests that leave data behind. It fails: find out if the code or the test is wrong. A code bug becomes a task. Never weaken, skip or delete a test to get a pass. No comment `today's behaviour, wrong` may be left without an open finding.
2. `pmkit context site` again, with the same `--copied` date. Then `docs/PRODUCT.md`, `docs/context/CUSTOMISATIONS.md` and the table in `docs/TESTING.md`: read them against the code as it is now, and correct them. Every flow and rule has a test, or a reason why not. Vue pages are not covered by the browser tests: list them as not tested. Questions that nobody answered stay under "Open questions for the client"; say how many.
3. The closing scan, below. Then `pmkit audit next`: it must say `done`. Open one pull request with these documents.

Run `pmkit audit scan --name <date>-closing`; it prints each count next to the one before. Write `CLOSING.md` there: findings fixed, with their pull requests; findings left and why; anything new; estimated against real time from `pmkit audit status`, the first and last line of SUITE.md, and what is still not tested. Update the "none - CUS-01 gap" rows in CUSTOMISATIONS.md and add traps worth remembering to LESSONS.md.

## Before you stop
Say in five lines: the phase reached; tasks merged, open and left; what is waiting and for whom; what surprised you; the exact next command.

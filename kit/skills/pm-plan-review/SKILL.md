---
name: pm-plan-review
description: Independent AI review of the requirement, solution design and implementation plan before a person approves them - compares the documents with each other and with the real code, and flags every discrepancy. Starts only when pmkit auto-next names it for the current ticket, or when the developer types it - run pm-plan-review after pm-plan (or pm-fast), or pm-plan-review audit for the task plan of pm-audit-fix.
model: opus
---

# pm-plan-review: is the plan right, before anyone approves it?

Paths are relative to the app repository root. `pmkit` means `python3 .devkit/bin/pmkit`. AGENTS.md holds the stack, sites and commands; where this skill and AGENTS.md differ, AGENTS.md wins.

The AI review comes first, the person's approval second. Neither replaces the other: the AI finds the gaps, the person decides whether this is the right thing to build. You change no plan and no code. Your one output is the review file.

**Fresh eyes.** The reviewer must not have written the plan. In Claude Code, run this in the `pm-reviewer` agent; in another tool, in a new session or subagent. Give it the ticket and this skill, not your reasoning. If neither is possible, write "the reviewer also wrote the plan" in the file, and tell the approver.

## 1. What a script can see
`pmkit plan-check`. It lists acceptance criteria without a test, tests in no step, steps without files or proof, and template text left over, or an estimate that is missing or older than the plan. If it lists anything, stop: that goes back to pm-plan first. Otherwise it prints the version to review.

## 2. What only reading shows
Load the promantia-frappe-standards and frappe-code-review skills. Read 01, 02, 03, 05 when present, `docs/PRODUCT.md`, `docs/DECISIONS/`, CUSTOMISATIONS.md and LESSONS.md, the ticket source in `source/`, and **the code the plan names**. Check each point, and open the code instead of trusting the document:

| # | Compare | Discrepancy to flag |
|---|---|---|
| 1 | Source with 01 | A requirement in the ticket or CR that 01 lost, changed or invented |
| 2 | 01 with 02 | A criterion the design does not meet; design nobody asked for |
| 3 | 02 with 03 | A design part with no step; a step the design does not explain; different names, types or files for the same thing |
| 4 | 02 and 03 with the code | A file, function, field, hook, DocType or API that does not exist, or behaves differently, in this Frappe version. Give file:line |
| 5 | Order of steps | A step that uses what a later step creates; a patch before its schema change |
| 6 | Proof | A test that would also pass without the change, or does not test what its criterion says |
| 7 | Existing records | Old drafts, submitted documents, NULLs, or renamed values the plan does not handle. Check counts with `pmkit sql` |
| 8 | Permissions and callers | Missing permission check; other callers, apps, Server Scripts or Print Formats that break |
| 9 | Rules | A conflict with PRODUCT.md, an ADR, another customisation, or a standards MUST (cite the ID) |
| 10 | Simpler way | A setting or existing helper that already does this |
| 11 | Estimate | Line or token counts that do not fit the step, a part that is padded or forgotten, check times that were not measured. A note, unless the approver would decide differently |
| 12 | Several apps | A file of another app in a step but not in the table under `## Apps`; a merge order in which an app needs something that is not merged yet; two apps that now change the same DocType event (`PROJECT-HOOKS.md` in the main app) |

`Big change:` in 02 must be true: `no` is a blocking discrepancy when the plan touches the database structure, existing records, stock, accounting or permissions.

If the superpowers plugin is installed, also apply the Self-Review list in its `writing-plans` skill. Its other steps do not apply here.

Report only what you can show. A doubt you could not settle is a note with what to check, never blocking.

## 3. Write the review
`docs/work/<ticket>/03b-plan-review.md` from its template. One row per discrepancy: blocking or note, where, what does not match, what goes wrong if it is built like this, and the fix. List what you checked and found right, point by point, so that an empty table means something.

**Blocking**: built as written it would miss a criterion, give wrong data, open a permission hole, break existing records, or cannot be built. Anything else is a note.

- `Reviewed version:` the value from `pmkit plan-check`.
- `Verdict: BLOCKED` when a blocking row is open, otherwise `Verdict: APPROVED`.

`pmkit pass plan_approved` refuses a missing review, a blocked one, or one for an older version of the documents.

## 4. After
- **Blocked**: the plan's author fixes 01 to 03 (pm-plan) and a fresh reviewer reviews the new version. An author who disagrees with a row writes why under "Answers"; the approver decides. After 3 rounds, stop and give the open rows to the approver.
- **Approved**: show the approver the verdict, every note and the answers with the plan. Their yes is still needed.

## The audit plan (`pm-plan-review audit`)
Same rules, on `docs/audit/<date>/`: FINDINGS.md, tasks.json, PLAN.md and ESTIMATE.md. Open the code behind **every** Critical and High finding and a sample of the rest. Flag: an area in "What was checked" that says "no finding" where you find one; a finding that is not real or has the wrong severity; a confirmed finding in no task; a task whose files are incomplete, whose change does not cure the finding, or whose proof proves nothing; a task marked "unattended" that needs a person; wrong order; a flow or rule of PRODUCT.md without a test and without a `tests` task; a statement in PRODUCT.md that the code does not support; an output token count that is clearly off for the size of the change. Write `PLAN-REVIEW.md` with the same two lines; the version is the one `pmkit audit plan` printed. `pmkit audit approve` needs it.

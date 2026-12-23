---
name: pm-review
description: Thorough code review of the ticket's diff against the Promantia standards - correctness, security, performance bottlenecks, syntax and lint, version and backport problems, and existing or older records that can fail because of the change. Writes 07-review.md with rule IDs. Starts only when pmkit auto-next names it for the current ticket, or when the developer types it - run pm-review after pm-dev, or pm-review <PR number or branch> to review someone else's change.
model: opus
---

# pm-review: code review

Paths are relative to the app repository root. `pmkit` means `python3 .devkit/bin/pmkit`. AGENTS.md holds the stack, sites and commands; where this skill and AGENTS.md differ, AGENTS.md wins.

Reviewing your own ticket: `pmkit check verified` first. Reviewing someone else's PR or branch: no gate; check it out without touching the developer's work.

**Fresh eyes.** If you can start a subagent, the review runs in a new subagent (`pm-reviewer` in Claude Code) that has not seen the implementation conversation; give it this skill, the diff range and the paths of 01 to 03 and 06. If you cannot, say in the report that the reviewer also wrote the code.

A ticket over several apps (`## Apps` in 03-plan.md) is reviewed per app, each in its own folder with its own 07-review.md. Read the diffs of the other apps too: do names, arguments and settings match, and does this app work while the later ones are not merged?

Load the promantia-frappe-standards and frappe-code-review skills. Project rules in AGENTS.md come first (standards 1.3).

## 1. Scope
`git diff <base>...HEAD` where base is develop (master for a hotfix). Review changed lines; report older problems in the same files separately as "existing, not from this change". Read the plan: a change the plan does not list is a finding (FMT-04).

## 2. Run the mechanical checks
- `python3 .agents/skills/promantia-frappe-standards/scripts/scan_standards.py <folders of changed files> --max 20`. Every hit is a candidate; read the code before you report it.
- semgrep with frappe/semgrep-rules and `.semgrep/`; `pre-commit run --files <changed files>`.
- `gh run list` for the CI result when a PR exists.

Write "not run: <tool> not installed" where that is the case.

## 3. Read the diff through each lens
Order: is it correct, is it secure, is it easy to maintain.

**Correctness.** Does it meet each acceptance criterion? Right hook for the job (PY-25 to PY-38)? What happens on cancel, amend, rename, delete, discard? Does a caught error leave a half-done submit? Stock, GL and tax code gets double care: the worst bug saves wrong numbers with no error.

**Needed.** Is every changed line needed for the ticket? Report code that repeats a helper or a standard setting, an unused option, a wrapper with one caller. A Note, unless it hides a bug. If the ponytail plugin is installed, use its `ponytail-review` skill for this lens and give its findings a rule ID where one fits.

**Security and permissions.** Each whitelisted method: permission check first, write check in controller methods (SEC-30), type hints, GET/POST, no mass assignment, `ignore_permissions` justified. Reports and lists respect User Permissions. No secrets. Escaped output.

**Performance.** Count database calls per request before and after. Look for: queries, `get_doc` or saves inside loops; one server call per row in JS; `get_all` without filters or limit on large tables; missing index on a new filter column; heavy work in `validate` or in a `"*"` doc_event; work that belongs in a background job; uncached settings reads (P1 to P15, PF rules). Where the table is large on the dev site, give the row count.

**Syntax, lint and dead code.** Lint findings, unused imports and functions, commented-out code, `print`, deprecated APIs (MR-5).

**Versions and backports.** Does every API used exist in the project's Frappe version? Differences in section 20.1 (default sort, typed Single values, `has_permission` returning None, `/desk` routes, test base classes). Every v17-critical rule in section 20.2 is a MUST. Does the same fix need to go to a maintenance branch (VER-02), and will it apply there: does that branch have the functions and fields this diff relies on?

**Existing and older records.** This is the lens people skip. For each of these, find out with a read-only query on the dev site (`pmkit sql "select ..."`) and give the count:
- New mandatory field, or `reqd`/`unique` added: rows where it is empty or duplicated.
- New or stricter `validate`: old drafts that now cannot save; submitted documents that cannot be cancelled or amended because validation runs again.
- Changed Select options, renamed values, changed naming series or field type: rows holding the old value; reports, filters and print formats that compare it.
- Changed calculation: old documents that show a different total when opened or amended.
- Patches: safe to run twice, right patches.txt section, batch size and commit strategy for large tables, behaviour on rows with NULL or bad data (SCH-05).
- Removed or renamed field or method: fixtures, Server Scripts, Client Scripts, Print Formats, reports and other apps that still use it.

**Tests.** A test for each acceptance criterion, a negative permission test for each whitelisted method (TST-10), setting on and off (CUS-03). Would each test fail without the change?

## 4. Write 07-review.md
One row per finding: severity (Blocking for MUST and v17, Should-fix, Note), the rule ID, file:line, **what breaks and for whom**, and the fix. No summary of the diff. Go through Appendix A line by line. A lens with nothing to report says "no findings" and what you checked.

Context files are part of the diff: is the CUSTOMISATIONS row true, do ARCHITECTURE and PRODUCT still describe the app, and is the reason in the report's `PRODUCT.md:` line right? Does each changed entry in `docs/spec/` say what the code now does? A finding worth remembering beyond this ticket (a trap in this codebase, not a one-off slip) gets a three-line entry in `docs/context/LESSONS.md`, or a raised "Seen" count.

Verdict: BLOCKED if any blocking finding is open; otherwise APPROVED WITH COMMENTS or APPROVED.

## 5. After the verdict
- Own ticket, blocked: fix the findings (or ask the developer about ones that are judgement calls), run `pm-dev verify`, then review the new commits again, until `pmkit attempt` stops you. The fixer does not grade its own fix when a subagent is available.
- Own ticket, approved: `pmkit pass reviewed`. Then go on: `pmkit auto-next` (AGENTS.md, How work moves). For `pr`: follow pm-pr up to its question; push nothing before the yes.
- Someone else's PR: show the findings. Post them as PR comments only when the user asks, each with its rule ID.

## Before you stop
Rewrite `docs/work/<ticket>/HANDOFF.md` whenever this command ends, finished or not: where it stands, the exact next action, decisions made and why, open questions, what was tried and failed, uncommitted work. Another session or tool continues from that file alone (`pm-resume`).

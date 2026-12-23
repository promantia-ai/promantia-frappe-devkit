---
name: pm-pr
description: Prepare the pull request description from the repository's PR template and create the pull request for review. Checks that the review passed on the current commit, updates the changelog, and asks before pushing. Starts only when pmkit auto-next names it for the current ticket, or when the developer types it - run pm-pr after pm-review.
---

# pm-pr: pull request

Paths are relative to the app repository root. `pmkit` means `python3 .devkit/bin/pmkit`. AGENTS.md holds the stack, sites and commands; where this skill and AGENTS.md differ, AGENTS.md wins.

First: `pmkit check reviewed`. It fails when code changed after the review; then run `pm-dev verify` and `pm-review` again. Also run `pmkit status` and keep any waiver lines for the description.

**Several apps** (`## Apps` in 03-plan.md): this command starts when every app is reviewed; `check reviewed` refuses before. Do sections 1 and 2 in each app's folder. Each app gets its own pull request, and its description starts with the merge order: `Merge order: 1. client_sales, 2. client_shipping (this one). Merge after: client_sales.` One client note and one Redmine note, in the app that holds the plan. In section 4 show all of them together, name every repository, and ask once for all pushes. Open them in merge order, then add the link of each one to the others. GitHub cannot see this order: say clearly to the reviewer that nobody merges a later one first. If a pull request was changed by an update from develop, that app is verified and reviewed again.

## 1. Prepare the branch
- Branch name follows GIT-05. Target: develop; master only for `hotfix/` (GIT-08).
- `git fetch`, then bring the branch up to date with the target. If that changes code, the review gate reopens; that is intended.
- `CHANGELOG.md`: one line under Unreleased, in Keep a Changelog form (GIT-12).
- `pmkit context refresh`, then `pmkit context check`. Commit what changed.
- Nothing staged that should not be: `site_config.json`, `.env`, keys (FMT-05).
- Commit `docs/work/<ticket>/` with the branch. The reviewer reads the plan and the test report there.

## 2. Write the description
`pmkit pr-template` prints the template path. Use the repository's own template when it has one; keep its headings and order, and fill every section. Use the kit's `.devkit/templates/pr-body.md` only when the repository has none.

Fill it from the work folder, not from memory:
- **Title**: one Conventional Commit line with the ticket, for example `feat(selling): block submit above credit limit (#4521)`.
- **Summary**: when the problem happens, what goes wrong for the user, how the change solves it. A reader new to the ticket must understand it from the title and this paragraph.
- **Testing**: commands and results from 06-test-report.md; screenshots for UI changes.
- **Existing data and deployment**: patches, migrate, off switch, old records checked with counts, backport needed or not.
- **Review**: the verdict and open comments from 07-review.md. Every waiver with the name and reason.
- **Checklist**: tick only what was checked. An unticked line gets a reason.

Load the technical-writing skill for the prose, when installed. No co-author trailer.

## 3. Client note
Write `docs/work/<ticket>/08-client-note.md` from its template, for the consultant and the client: what users will notice, UAT steps a client user can follow (one block per acceptance criterion, taken from the tests that passed), settings, what happens to existing documents, what is not included. Plain words: screens, buttons and documents; no hooks, fields or patches. Every statement in it must be true of the code in this PR; do not promise what was not tested. Link it in the PR description.

**Redmine note**, only when `source/redmine-<ticket>.md` exists. Write `docs/work/<ticket>/09-redmine-note.md`, at most 15 short lines of plain text: what changed for the user, how many tests ran and passed, what was not tested, how to check it (from the client note). Everybody who can open the ticket can read it, often the client too: no security finding, no code or file names, no names of sites or users, no data of customers. Commit both notes with the branch.

## 4. Confirm, then create
Show the developer the title, the target branch, the reviewers and the full description. When there is a Redmine note, show its full text too, and ask two separate questions: may I push and open the pull request, and may I post this note on ticket <ticket>, where the client may read it? A yes to the first is not a yes to the second. Wait for the answer. Then:

```
git push -u origin <branch>
gh pr create --base <target> --title "<title>" --body-file <file> [--reviewer <names>]
```

If `gh` is not installed or not logged in, give the developer the description file and the compare URL instead.

## 5. After
- Print the PR URL.
- Only after a clear yes to the note, and when the PR is open: `pmkit redmine-note --by "<developer name>" --pr <PR URL>`. It posts the file as it is, once. No yes, or nobody present: post nothing, and say where the text is. If it fails, report the message; do not post it another way.
- Merging needs 1 approval into develop and 2 into preprod or master (GIT-10). The human merges. Do not merge, and do not approve.
- The "pmkit gate" check on the PR runs `pmkit ci`: every stage passed or waived, the review tied to this commit, context files current. If it fails, fix the cause; do not edit `state.json`.
- If CI fails, read the failing job and fix the cause on the branch; the gates apply again.

## Before you stop
Rewrite `docs/work/<ticket>/HANDOFF.md` whenever this command ends, finished or not: where it stands, the exact next action, decisions made and why, open questions, what was tried and failed, uncommitted work. Another session or tool continues from that file alone (`pm-resume`).

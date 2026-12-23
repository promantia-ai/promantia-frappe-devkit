---
name: pm-release
description: Prepare a release - promote develop to preprod, or preprod to master - with the release document, changelog, checklist (backup, staging migration, maintenance mode, rollback plan, smoke test), promotion PR and tag text. Prepares and checks; a human deploys. User-invoked - run pm-release preprod or pm-release production <version>.
disable-model-invocation: true
---

# pm-release: promote and release

Paths are relative to the app repository root. `pmkit` means `python3 .devkit/bin/pmkit`. AGENTS.md holds the stack, sites and commands; where this skill and AGENTS.md differ, AGENTS.md wins.

You prepare the release and check the facts. You do not deploy, do not run anything on pre-production or production, do not merge and do not push tags. Those are the release owner's actions (WK-01, GIT-10).

Changes move develop -> preprod -> master, never skipping a stage (GIT-06). A fix found in preprod goes through a bugfix branch into develop and is promoted again.

## 1. Collect the facts
`pmkit release-info` prints: the last tag, the tickets in the range with their lane and waivers, new patches, changed DocType JSON, hooks, fixtures and dependencies, and the Unreleased part of CHANGELOG.md. For a production release run it for the range that preprod holds: `pmkit release-info --to origin/preprod`.

Stop and report if:
- a ticket in the range did not pass every stage and has no waiver;
- commits in the range belong to no ticket folder (direct work on a protected branch);
- CHANGELOG.md has nothing under Unreleased although tickets are in the range.

## 1b. Run the release checks
On a clean checkout of the branch being promoted: `pmkit checks`. It runs every pre-commit check on all files, Frappe's semgrep rules (findings new since the last tag), pip-audit, and the Promantia standards scan compared with the last tag. CI runs the same on every merge into develop and on the promotion PR (`pmkit-release-checks.yml`).

Tests: the app's own CI run on this commit must be green: `gh run list --commit <sha>`. No such run: run `bench --site <development site> run-tests --app <app>` yourself.

Paste the result table into the release document. A check that failed or did not run stops the release. For a rule the standards scan reports as worse, read the new hits: fix them, or say why they are fine.

## 2. Judge the risk
Read the patches and DocType changes in the range. For each patch: is it safe to run twice, how many rows does it touch (`pmkit sql` on the dev site for a count; the release owner checks production), how long can it take on the largest table, and does it need downtime? Patches that pass on test data can fail on real data (REL-02).

Read each ticket's `06-test-report.md` and `07-review.md` for open comments. Check tickets against each other: two tickets that touch the same DocType or hook in one release are tested together, not only alone.

## 3. Write the release document
`docs/releases/<version>.md` from `.devkit/templates/release.md`. Fill every part you can from facts; leave the checkboxes for the owner to tick. Write the rollback plan now, before the release (REL-04): which backup, which app commits, who decides, and what happens to data entered after the release. The steps for this hosting type are in `docs/context/ENVIRONMENTS.md`.

Version: MAJOR.MINOR.PATCH. A patch release fixes; a minor release adds; say which and why.

## 4. Changelog and client notes
- **preprod**: leave Unreleased as it is.
- **production**: move the Unreleased entries under `## [<version>] - <date>` (Keep a Changelog), on a `feature/<ticket>-release-<version>` branch through a normal PR to develop. The tag must match this heading (GIT-07, GIT-12).
- Combine the tickets' `08-client-note.md` files into "What is in this release" for the consultant, in the client's words. A ticket without a client note: write the two lines yourself and say so.

## 5. Promotion PR
Show the release owner the document, then on their yes open the PR: `gh pr create --base preprod --head develop` (or `--base master --head preprod`), with the release document as the body. Two approvals are needed (GIT-10). The pmkit CI gate skips promotion PRs by design; the ticket gates already ran.

## 6. Hand over
Give the owner, in order: the staging migration to run first, the checklist, and for production the tag command to run after the merge:
`git tag -a v<version> -m "Release <version>" <merge commit> && git push origin v<version>`

After the release they fill "After the release" in the document. If something went wrong, add a lesson to `docs/context/LESSONS.md`.

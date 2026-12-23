---
name: pm-hotfix
description: Urgent fix for production - branch from master, fix with the same gates in a shorter path, PR to master, then bring master back into preprod and develop so the fix is not lost. User-invoked - run pm-hotfix <new-version> "<what is broken>" or pm-hotfix <new-version> <redmine-id>.
disable-model-invocation: true
model: opus
---

# pm-hotfix: fix production

Paths are relative to the app repository root. `pmkit` means `python3 .devkit/bin/pmkit`. AGENTS.md holds the stack, sites and commands; where this skill and AGENTS.md differ, AGENTS.md wins.

A hotfix skips the queue, not the checks. The plan review (`pm-plan-review`) applies here too. Most bad hotfixes fix the symptom under pressure and break something else.

## 1. Is it a hotfix?
Yes when production is wrong now and it cannot wait for the next release: wrong stock, accounting or tax data, users blocked from a main flow, a security hole. Otherwise it is a normal `bugfix/` through develop. Ask the technical lead to confirm; record their name.

If data is being damaged right now, the first action is not code: tell the lead to switch the customisation off with its off switch (see `docs/context/CUSTOMISATIONS.md`). That is why every customisation has one.

## 2. Open it
The version is the next patch number after the last tag (`pmkit release-info` shows the last tag).
```
git fetch && git checkout -b hotfix/<version>-<short-desc> origin/master
pmkit start <version> --type bugfix --lane fast
```
Use the fast lane when the fix fits it (at most 3 code files; no DocType JSON, patch, fixture or hooks.py change). If it does not fit: `pmkit lane full`. A hotfix that needs a schema change or a data repair patch is exactly the kind that needs the full path.

## 3. Requirement and cause
Fetch the ticket (`pmkit redmine <id>`) or write down what the lead reported. Then find the cause before fixing: follow `pm-rca` steps 1 to 4 and write the result into `01-requirement.md` section 3 (fast lane) or `05-rca.md` (full lane). Always answer:
- Which records are already wrong, and how many? Give the developer a read-only query to run on production; you do not run it.
- Does the fix also need a data repair? A repair is a patch, and a patch means the full lane.

## 4. Plan, approve, fix, verify, review
As in `pm-fast` or the full flow: `03-plan.md`, approval by the developer. Their yes starts `pm-dev`, `pm-review` and the text of `pm-pr`, as in AGENTS.md, How work moves. Keep the diff to the cause. No refactor, no second fix.

Test on a site that runs the **master** code and, if possible, a copy of production data. A fix proven only on develop's code is not proven.

## 5. PR to master
`pm-pr` targets master for a `hotfix/` branch. Two approvals (GIT-10). Add the CHANGELOG entry directly under a new `## [<version>] - <date>` heading.

## 6. After the merge (the release owner runs these)
1. Tag: `git tag -a v<version> -m "Hotfix <version>" && git push origin v<version>` (GIT-07).
2. Deploy with the release checklist; a hotfix still needs the backup and the rollback plan (REL-01, REL-04). Offer `pm-release production <version>` for the document.
3. Bring the fix back, by pull request, straight away: master -> preprod and master -> develop (GIT-08). Open both PRs now and give the links. If either conflicts, ask the developer to type `/resolve-backport-conflicts <pull request>`: only a person can start that skill.

## 7. Lesson
Add an entry to `docs/context/LESSONS.md`: what broke, why it reached production, and the test or rule that would have caught it.

## Before you stop
Rewrite `docs/work/<ticket>/HANDOFF.md` whenever this command ends, finished or not: where it stands, the exact next action, decisions made and why, open questions, what was tried and failed, uncommitted work. Another session or tool continues from that file alone (`pm-resume`).

---
doc: release
version: "<version>"
---

# Release <version>

From: <last tag> | Stage: develop -> preprod / preprod -> master | Planned: <date and window> | Owner: <name>

## What is in it
| Ticket | Title | Type | Schema or data change | Client note |
|---|---|---|---|---|

## Needs care
- New patches (order matters): 
- DocType changes: 
- hooks.py / fixtures / dependencies changed: 
- Waivers in this release (stage, by whom, why): 
- Settings to switch on after deploy: 

## Release checks
Commit: <sha> | Compared with: <last tag>

<the table from pmkit checks>

Tests (CI run or command): ____

## Checklist (REL-01 to REL-05)
- [ ] REL-01 Backup with files taken, and opened to check. Backup name: ____
- [ ] REL-02 Migration run on a staging copy of production data. Result: ____ Duration: ____
- [ ] REL-03 Maintenance mode on -> migrate -> maintenance mode off
- [ ] REL-04 Rollback plan written below, before the release
- [ ] REL-05 Smoke test done; Error Log and scheduler checked
- [ ] GIT-10 Two approvals on the PR | GIT-11 CI green
- [ ] GIT-07 Tag `v<version>` on master matches the CHANGELOG heading (production only)

## Rollback plan
Restore backup: ____ | App commits to return to: ____ | Who decides, and by when: ____ | Data entered after the release: ____

## Smoke test
| Flow | Role | Result |
|---|---|---|

## After the release
Result: | Problems: | Follow-up tickets:

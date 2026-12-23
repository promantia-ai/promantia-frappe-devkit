---
doc: environments
---

# Environments

| Environment | Site | Hosting | Branch | Who can deploy |
|---|---|---|---|---|
| Development | | local bench | work branches | developer |
| Pre-production | | | preprod | |
| Production | | | master | |

## Release steps (REL-01 to REL-05)
1. Backup with files, and check it opens.
2. Migration tested on a staging copy of production data.
3. Maintenance mode on; migrate; maintenance mode off.
4. Rollback plan: which backup, which app commits.
5. Smoke test of the main flows; Error Log and scheduler checked.

## Project specifics
<Frappe Cloud bench group, Docker stack, SSH hosts by name only, scheduled downtime windows.>

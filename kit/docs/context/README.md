# Project context

Each file has one owner and one way it is kept current. AGENTS.md points here; a command reads only the files it needs.

| File | Holds | Kept current by | Checked by |
|---|---|---|---|
| DATA-MODEL.md | DocTypes, links, child tables, mandatory fields, roles | `pmkit context refresh` (generated) | `pmkit context check`, CI |
| HOOKS-MAP.md | Everything in hooks.py, whitelisted methods, patch count | `pmkit context refresh` (generated) | `pmkit context check`, CI |
| CUSTOMISATIONS.md | Each customisation: what, why, mechanism, off switch, ticket | pm-dev adds or updates a row | CI: fails when hooks.py or an override changed and this did not |
| SITE-CUSTOMISATIONS.md | Custom Fields, property changes, scripts, workflows, formats, permissions and more on the site: which are in no app, and which differ from the files of the app | `pmkit context site` (generated from the dev site) | `pm-audit-fix`, before the approval and at the end |
| INTEGRATIONS.md | External systems, direction, authentication, retry | pm-plan and pm-dev when an integration changes | Review |
| ENVIRONMENTS.md | Sites, hosting, deploy and rollback steps | pm-setup; the lead at each release | Review |
| LESSONS.md | Project gotchas from RCAs and reviews | pm-rca and pm-review append | Review |

Product rules are in `../PRODUCT.md` (pm-dev keeps it current; `pmkit pass verified` and CI check that each ticket's test report says "updated" or why not), the written architecture in `../ARCHITECTURE.md`, decisions in `../DECISIONS/`.

Never edit the generated files by hand. Never put passwords, keys or client personal data in any of these files.

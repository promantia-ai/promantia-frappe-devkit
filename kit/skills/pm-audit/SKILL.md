---
name: pm-audit
description: Onboard an app the team did not write, or re-baseline an old one - audit the code, record what was found in the project context files, and list the risks before the first change is made. User-invoked - run pm-audit quick (read-through, about an hour of agent time) or pm-audit deep (multi-agent audit with the deep-app-audit skill).
disable-model-invocation: true
model: opus
---

# pm-audit: know the app before changing it

Paths are relative to the app repository root. `pmkit` means `python3 .devkit/bin/pmkit`. AGENTS.md holds the stack, sites and commands; where this skill and AGENTS.md differ, AGENTS.md wins.

Read-only. This command changes no app code and runs nothing on production. Its outputs are documents.

## Mode
- **quick**: you read the app yourself, in the order below.
- **deep**: run the `deep-app-audit` skill on the app path and use its report as the input for steps 2 to 4. If the skill is not installed, tell the developer to run the kit installer with `--all-skills`. It starts many agents and needs a test site; say so before starting and wait for a yes.
- For a **live client system** (database-only customisations, logs, configuration), the `frappe-erpnext-audit` skill is the right tool; it needs access the developer must arrange. Offer it; do not start it yourself.

## 1. Inventory (quick mode)
`pmkit context refresh` first, then read `docs/context/DATA-MODEL.md` and `HOOKS-MAP.md`. Then read the code behind them, largest risk first:
1. Everything that changes standard documents: `doc_events`, `override_doctype_class`, `extend_doctype_class`, `override_whitelisted_methods`, monkey-patches (search for assignments to `frappe.` or `erpnext.` attributes), `doctype_js`.
2. Stock, accounting, tax and payment logic. Direct writes to GL Entry, Stock Ledger Entry or Payment Ledger Entry (LED rules).
3. Whitelisted methods: permission check, `allow_guest`, `ignore_permissions`, mass assignment.
4. Scheduler jobs and background jobs: commits, broad excepts, what happens on failure.
5. Integrations: where secrets live, webhooks without signature checks, calls made during a save.
6. Patches and fixtures: fixtures that overwrite client changes on every migrate (CF rules).
7. Tests: what exists, whether it runs.

Read with the checklists open: load `promantia-frappe-standards` (section 21 is the checklist by area, the rules are in `references/standards-v1.3.md`) and `frappe-code-review`.

Run the standards scanner over the whole app: `python3 .agents/skills/promantia-frappe-standards/scripts/scan_standards.py <app folder>`. Hits are candidates; read before you report.

For what the code cannot show, run `pmkit context site --copied <date>`. Ask the developer first when the dev site was last restored from production; leave `--copied` out when nobody knows. It reads the site and writes `docs/context/SITE-CUSTOMISATIONS.md`: Custom Fields (also on standard DocTypes), property changes, Server Scripts, Client Scripts, Workflows, Print Formats, reports, notifications, webhooks, web forms, custom DocTypes, role permissions, roles, letter heads, email templates, naming and assignment rules, email reports, workspaces, dashboards, cards and translations. Each is "only on the site", "in an app, but different on the site" (with the fields that differ), or the same in the files of an app. Read the logic of an enabled script with `pmkit sql`. Report every "NOT READ" line.

## 2. Fill the context files
- `docs/context/CUSTOMISATIONS.md`: one row per customisation found, in the code or on the site; for one that is only on the site, write "lives in the database" under Code. Plain extra fields need no row; the site list has them. Off switch column: the setting, or "none - CUS-01 gap".
- `docs/context/INTEGRATIONS.md`: one section per external system.
- `docs/ARCHITECTURE.md`: how the parts fit, in two pages.
- `docs/context/LESSONS.md`: traps a new developer would fall into ("Sales Invoice validate runs three handlers from two apps; order is ...").
- `docs/PRODUCT.md`: what the code implies about the business, each line marked "from code, unconfirmed", with questions for the consultant.

## 3. Risk register
Write `docs/audit/<date>-audit.md`:

| # | Severity | Area | Finding | Rule | Where | What can go wrong | Suggested action | Effort |
|---|---|---|---|---|---|---|---|---|

Severity: Critical (wrong money or stock data, or a security hole, possible today), High (breaks on upgrade or under normal use), Medium, Low. Verified findings only: for each, say how you confirmed it. Put unconfirmed suspicions in a separate list.

End with three short lists: what to fix before any new work, what to fix when the area is next touched, and what blocks the next Frappe upgrade (v16 changes and v17-critical rules, standards section 20).

## 4. Report
To have the findings planned, estimated and fixed by the AI, the next command is `pm-audit-fix`; this one changes nothing.

Show the developer: counts by severity, the critical findings in full, and the three lists. Offer to open Redmine-ready text for each critical finding; create nothing in Redmine yourself. Findings that involve a security hole in a live system go to the technical lead directly, not into a shared channel.

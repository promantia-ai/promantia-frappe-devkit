---
name: pm-setup
description: First-time setup of the Promantia Frappe dev kit in an app repository. Detects the bench, versions and sites, fills AGENTS.md and .devkit/config.json, drafts the project docs from the code, and reports what the repository still lacks. User-invoked - run pm-setup once per repository, and again after a Frappe upgrade.
disable-model-invocation: true
---

# pm-setup: prepare the repository

Paths are relative to the app repository root. `pmkit` means `python3 .devkit/bin/pmkit`. AGENTS.md holds the stack, sites and commands; where this skill and AGENTS.md differ, AGENTS.md wins.

Change nothing outside this repository. Run nothing on any site except read-only commands.

## 1. Detect
Run `pmkit detect`. It prints the app name, bench path, sites, Frappe/ERPNext versions and branches, Python and Node versions, the supported range in pyproject.toml, installed tools, and what the repository has.

**Several apps** (`project_apps` has more than one): when another app of the same client is set up already, take the sites and the Redmine address from its `.devkit/config.json`, show them, and ask only what differs. Finish step 4 with `pmkit context project`. Each app describes only itself in its `docs/PRODUCT.md`, unless `main_app` names another app: then that app is set up first, the description is there, and you offer to move facts that only this app's file has.

## 2. Ask what cannot be detected
Ask the developer once, in one message, right after step 1, then **stop and wait for the answers**. Do not read the app or write any file first, and do not guess the site. Say what you detected, so that they only correct it.
- Which site is the **development** site? The bench has only one: name it and ask for a yes. Say that everything runs there, tests too, that tests add and remove records, and that every other site is refused, so it must not be production. Do not ask for a test site or a production site. A developer who wants the tests on a site of their own says so: that is `test_site`.
- The Redmine base URL and the project identifier.
- The client and what the app is for, in two lines.

If they do not know an answer, write "unknown - ask <who>" and repeat it in the report.

## 3. Fill the configuration
- `.devkit/config.json`: app, bench, dev_site, redmine_url, base_branch. `test_site` and `prod_sites` stay empty, unless the developer named one.
- `AGENTS.md` and `.claude/settings.json`: replace every `{{...}}` value. Leave no placeholder. If a value is unknown, write "unknown - ask <who>".
- Tell the developer to store their Redmine API key outside the repository: `~/.config/pmkit/redmine_api_key` (chmod 600) or the `REDMINE_API_KEY` variable. Do not ask them to paste the key in chat.

## 4. Draft the project documents from the code
Read the app before you write. Keep each file under two pages.
- `docs/ARCHITECTURE.md`: modules; custom DocTypes and their links; everything in hooks.py (doc_events, overrides, extend_doctype_class, scheduler, fixtures); whitelisted methods; integrations and how they authenticate; settings DocTypes and their off switches.
- `docs/PRODUCT.md`: what you can tell from the code, and a list of questions for the consultant where you cannot.
- `docs/TESTING.md`: the site for tests, how tests run, seed data, e2e users and roles.

- `docs/context/`: run `pmkit context refresh` (generates DATA-MODEL.md and HOOKS-MAP.md from the code). Then fill by reading: `CUSTOMISATIONS.md` (one row for each existing override, doc_event on a standard DocType, mixin and client script, with its off switch or "none - CUS-01 gap"), `INTEGRATIONS.md`, `ENVIRONMENTS.md`. When the dev site exists, run `pmkit context site --copied <date>`. Ask the developer first when the dev site was last restored from production; leave `--copied` out when nobody knows. It reads the site and writes `docs/context/SITE-CUSTOMISATIONS.md`: Custom Fields (also on standard DocTypes), property changes, Server Scripts, Client Scripts, Workflows, Print Formats, reports, notifications, webhooks, web forms, custom DocTypes and role permissions, each with the app that brings it along or "only on the site". Leave `LESSONS.md` empty. `docs/context/README.md` says who keeps each file current.

Mark every statement you did not verify as "unverified".

## 5. Check the repository against the standards (section 17 and 18)
Report each as ok / missing, with the rule ID. Do not fix these without asking:
- develop, preprod, master exist; develop is the default (GIT-04).
- `.pre-commit-config.yaml`; CI runs semgrep, ruff, eslint (AUTO-01); `CHANGELOG.md` (GIT-12).
- Supported Frappe range in pyproject.toml (VER-01).
- A pull request template.
- The commit gate: if the repository uses the pre-commit framework, show the `repo: local` snippet the installer printed; otherwise confirm `.git/hooks/pre-commit` is the kit's hook.
- The CI gate: `.github/workflows/pmkit-gate.yml` exists, and "pmkit gate" is a required check on develop, preprod and master (GIT-11). Without it the gates are local only.
- e2e: `cd e2e && npm install && npx playwright install chromium` done? `e2e/.env` exists and is git-ignored?

## 6. Test data and tools
- Seed: if `e2e/seed/seed.json` does not exist, offer `pm-seed` to design it.
- Browser tool: the installer wrote the Playwright server config for Claude Code (`.mcp.json`), Codex (`.codex/config.toml`, loaded once the project is trusted) and Antigravity (`.agents/mcp_config.json`). Database reads need no server: `pmkit sql` runs SELECT statements on the development site through bench.
- An app the team did not write: offer `pm-audit quick` before the first ticket.

## 7. Machine check and Obsidian
Run `pmkit doctor` and show what is missing on this machine. Obsidian is optional: the documents are plain markdown in `docs/` and stay in git. A developer who uses Obsidian can open `docs/` as a vault, or run `pmkit vault link --vault <their vault>` to show this project's docs inside an existing vault. Do not install software yourself; show the command from `pmkit doctor`.

## 8. Report
One short table: configured values, documents drafted, gaps with rule IDs, and the next command (`pm-req <ticket>`).

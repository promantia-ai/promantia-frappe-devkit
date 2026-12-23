# Reference

All details of the kit, for maintainers and for people who set up CI. New here? Start with the [guide](../README.md).

Here, `pmkit` means `python3 .devkit/bin/pmkit`, run in the app repository. Developers do not need to type it: `pm-setup` runs `doctor`, `pm-adopt` runs `readiness`, `pm-resume` runs `status` and `next`, `pm-spec` runs `spec`, and `pm-audit-fix` runs `audit`.

One installer that gives a Frappe app repository the agreed structure: project instructions for every AI tool, the Promantia skills, twenty workflow commands, maintained context files, document templates, gates, and a Playwright scaffold. The same commands work in Claude Code, Codex (ChatGPT) and Antigravity.

## Install

```bash
git clone https://github.com/rajit-promantia/promantia-frappe-devkit.git ~/promantia-frappe-devkit
~/promantia-frappe-devkit/install.sh ~/frappe-bench/apps/<app-repo> [<more apps> ...]
```

Run it again any time to update the kit. It replaces only its own files: `.devkit/bin`, `.devkit/hooks`, `.devkit/templates`, the `pm-*` skills, the Promantia skills, `.claude/agents/pm-*.md` and `.agents/workflows/pm-*.md`. It also adds missing lines to `.gitignore` and regenerates `docs/context/DATA-MODEL.md` and `HOOKS-MAP.md`.

It keeps `AGENTS.md`, `CLAUDE.md`, `.claude/settings.json`, `.devkit/config.json`, the workflows, the tool configuration and `docs/`. With `--force` it replaces these with the kit's empty versions, so commit first. An existing `e2e/`, `CHANGELOG.md` and `.pre-commit-config.yaml` are kept even with `--force`.

| Option | Use |
|---|---|
| `--main <app>` | Optional, for several apps: this app holds one `docs/PRODUCT.md` for all of them. Without it, each app has its own |
| `--skills-dir <path>` | Use a local checkout of the skills repository (offline or private repository) |
| `--skills-repo <url>` | Another skills repository |
| `--skills-ref <ref>` | Pin a branch or tag of the skills repository |
| `--all-skills` | Install every skill, not only the core set |
| `--copy` | Copy instead of symlinks (Windows) |
| `--force` | Replace project files, see above |
| `--help` | Show the options |

Needs: git, python3 (3.9+). For the full flow: bench, gh, pre-commit, semgrep, Node 22+.

Supports Frappe / ERPNext 15 and 16. Frappe 16 itself needs Python 3.14 and Node 24; `pmkit doctor` compares your Node with what the bench's Frappe asks for.

## What lands in the repository

```
<app-repo>/
├── AGENTS.md                  one source of project rules for all AI tools (stack, commands, workflow, gates)
├── CLAUDE.md                  imports AGENTS.md, plus Claude-only notes
├── CHANGELOG.md               created if missing (GIT-12)
├── .devkit/
│   ├── config.json            app, bench, dev/test/prod sites, Redmine URL
│   ├── bin/pmkit              state, gates, Redmine fetch, CR document extraction (Python, no dependencies)
│   ├── hooks/                 Claude Code hooks + the git pre-commit gate
│   └── templates/             01-requirement ... 08-client-note, HANDOFF, spec, release, pr-body
├── .agents/
│   ├── skills/                pm-* commands + Promantia skills   (read by Codex and Antigravity)
│   └── workflows/pm-*.md      Antigravity slash commands
├── .claude/
│   ├── settings.json          bench allowlist, deny rules, hooks
│   ├── agents/pm-*.md         analyst, developer and reviewer, with their models
│   └── skills/ -> .agents/skills
├── docs/
│   ├── PRODUCT.md  ARCHITECTURE.md  TESTING.md  DECISIONS/
│   ├── context/               DATA-MODEL, HOOKS-MAP, SITE-CUSTOMISATIONS (generated), CUSTOMISATIONS, INTEGRATIONS, ENVIRONMENTS, LESSONS
│   ├── work/<ticket>/         one folder per ticket: 01-08 documents, HANDOFF.md, state.json
│   └── releases/  audit/  spec/  adoption/    written by pm-release, pm-audit and pm-audit-fix, pm-spec, pm-adopt
├── e2e/                       Playwright config, Frappe helpers (login per role, API client, form helpers), seed/
├── .pre-commit-config.yaml    created if missing and pre-commit is installed
├── .mcp.json  .codex/config.toml  .agents/mcp_config.json    Playwright browser tool for Claude Code, Codex, Antigravity
└── .github/
    ├── workflows/pmkit-gate.yml              the gates again, on the server
    ├── workflows/pmkit-release-checks.yml    all checks on the whole app, on merge into develop and on promotion
    └── pull_request_template.md              created only if the repository has none
```

## Commands

| # | Command | What it does | Writes | Gate |
|---|---|---|---|---|
| 0 | `pm-setup` | Detects bench, versions, sites; fills AGENTS.md; drafts docs from the code; lists gaps against standards 17-18 | config, docs/ | |
| 1 | `pm-req <redmine-id or link>` / `pm-req <ticket> <CR file>` / `pm-req <ticket>` with pasted text | Fetches the Redmine issue (notes, attachments), reads the CR document, or saves the pasted text; checks it against the code and data; acceptance criteria; open questions | 01-requirement.md | `requirement` - developer confirms |
| 2 | `pm-rca` | Bugs: facts only, reproduce, trace, root cause, when introduced, records already affected, fix options | 05-rca.md | `rca` |
| 3 | `pm-plan` | Judges the proposed solution; options; design; existing-data and version impact; test plan; step-by-step plan; time estimate | 02-solution.md, 03-plan.md, 03c-estimate.md | `plan_approved` - the ticket's developer approves |
| 3b | `pm-plan-review` | An independent reviewer compares requirement, design, plan and code, and flags discrepancies before a person approves | 03b-plan-review.md | needed for plan_approved |
| 4 | `pm-grill` | Optional. Asks the developer 8 ticket-specific questions, one at a time; 4 critical areas must be right, 6 of 8 overall | 04-understanding.md | none; the result is recorded |
| 5 | `pm-dev ai` / `manual` / `verify` | Implements step by step (or checks hand-written code); lint, build, migrate, unit tests; Playwright spec covering the edge-case matrix; Error Log check | 06-test-report.md, e2e/tests/<ticket>.spec.ts | `developed`, `verified` |
| 6 | `pm-review` / `pm-review <PR number or branch>` | Fresh-context review with rule IDs: correctness, security, performance, lint, versions/backports, existing records | 07-review.md | `reviewed` |
| 7 | `pm-pr` | Fills the repository's PR template from the work folder; changelog; asks, then pushes and creates the PR | Pull request, 08-client-note.md | |
| - | `pm-fast <ticket>` | Small change: short brief and plan, one approval, no quiz, then steps 5 to 7. Limits checked by the kit: at most 3 code files; no DocType JSON, patch, fixture or hooks.py | 01, 03 | `requirement`, `plan_approved` |
| - | `pm-resume` | Continues a ticket in a new session, another tool or with another developer, from the gate state and HANDOFF.md | | |
| - | `pm-hotfix <version>` | Production fix: branch from master, cause before fix, the lead confirms the urgency, the developer approves the plan, PR to master, then master back into preprod and develop (GIT-08) | work folder | same gates |
| - | `pm-release preprod` / `production <version>` | Collects what is in the range (tickets, waivers, new patches, schema changes), writes the release document with the REL-01 to REL-05 checklist and rollback plan, opens the promotion PR. A human deploys and tags | docs/releases/<version>.md | |
| - | `pm-seed` / `pm-seed run` | Designs and loads known test data (users per role, masters, settings) on the development site; safe to run again | e2e/seed/seed.json | |
| - | `pm-audit quick` / `deep` | For an app the team did not write: audit, fill the context files, write a risk register | docs/audit/ | |
| - | `pm-audit-fix` / `run` / `status` | Audit the whole app, then a task plan and an estimate per task; after one approval each task is planned, developed, tested and opened as a PR, then the code is cleaned up | docs/audit/<date>/ | one approval by the developer |
| - | `pm-auto <ticket>` / `--prepare` / `queue` | Automatic run. The agent chains requirement, cause, plan, development, tests, review and PR; `pmkit auto-next` decides each step; at most 3 attempts per stage; stops on anything outside the approved plan | AUTO-LOG.md | all, in order |
| - | `pm-spec` / `<module>` / `review <module>` | Write down what an existing app does: one spec per module, one entry per feature with its rules, messages, settings, code and test. The consultant then marks each feature Correct, Wrong or Not used | docs/spec/, PRODUCT.md (index) | |
| - | `pm-adopt` / `stage <1-4>` | For an app built by hand: `pmkit readiness` measures four levels (context, safety net, guard rails, AI-driven); the skill closes the gaps stage by stage | docs/adoption/PLAN.md | |
| - | `pm-update` | Gets the new version of the kit, shows what is new, and after a yes runs `install.sh` on a branch, does its action lines and opens a pull request | kit files | |

`pm-pr` also writes `08-client-note.md`: what users will notice, UAT steps per acceptance criterion, settings, and lines to tell users, in plain words for the consultant and the client.

Call them as `/pm-req 4521` (Claude Code, Antigravity) or `$pm-req 4521` (Codex). In any other tool: "Read `.agents/skills/pm-req/SKILL.md` and follow it for ticket 4521".

`pmkit sql "select ..."` runs a read-only query on the development site through bench (SELECT, SHOW, DESCRIBE, EXPLAIN; one statement; never a production site), so every AI tool reads data the same way with no database password in any config. `pmkit release-info` prints the facts for a release.

`pmkit status` shows where a ticket stands, `pmkit next` names the next command, `pmkit doctor` checks a developer's machine, `pmkit index` lists all tickets.

## The pmkit script

For CI, maintainers and the AI tools. Most take `--ticket <id>`; without it, the ticket comes from the branch name.

| Command | Does |
|---|---|
| `start <ticket>` | Creates the work folder (`--type`, `--lane`, `--mode`) |
| `status`, `next`, `index` | Stages of a ticket, the next command, all tickets |
| `check <stage>`, `pass <stage>`, `waive <stage>` | Read, pass or skip a gate (`--by`, `--note`, `--score`, `--reason`) |
| `plan-check`, `estimate` | Gaps in the plan; the estimation sheet (`--seconds-per-1k` when `claude` is not installed) |
| `lane fast\|full`, `mode guided\|auto\|unattended` | Change the lane or the run mode |
| `pass solution` | The developer's yes to the solution of a big change (`--by`) |
| `share` | Copies the approved plan of a ticket, with its approval, into the other apps of its `## Apps` table |
| `context project` | Where two apps in the bench that have the kit change the same DocType event or method: `docs/context/PROJECT-HOOKS.md` |
| `redmine-note` | Posts `09-redmine-note.md` on the ticket (`--by`, `--pr`). Claude Code always asks before it runs this. An app with its own `.claude/settings.json` must merge the `ask` rule from `.claude/settings.pmkit.json` |
| `auto-next`, `attempt`, `preapprove-pr`, `log`, `queue` | Used by `pm-auto` |
| `context refresh\|check` | Generated context files |
| `context site` | The list of customisations on the development site: only on the site, in an app but different on the site, or the same in both. It reads names and settings; the content of scripts and formats is compared by checksum. Tables, columns and triggers made with SQL are not found |
| `spec [word]` | What `docs/spec/` covers, and errors in it |
| `audit scan\|suite\|plan\|approve\|next\|start\|status` | Used by `pm-audit-fix` |
| `ci` | The gate on the server |
| `semgrep`, `checks` | Commit check on staged files; all checks for a release (`--since`, needed when there is no `v*` tag) |
| `sql`, `release-info`, `redmine`, `doc`, `detect`, `ticket`, `pr-template` | Facts for the commands |
| `doctor`, `readiness`, `vault link` | This computer; readiness of the app; Obsidian |

## Several apps in one project

All apps are equal. The kit knows the apps next to each other in `apps/` that have the kit; the name is the folder name. There is nothing to configure.

- **PRODUCT.md:** each app has its own. With `--main <app>`, the other apps get `main_app` in `.devkit/config.json`, and `pass verified`, `audit approve` and `audit next` read the file in that app. On GitHub that app is not there, so `pmkit ci` checks only the line in the test report.
- **A ticket over several apps:** the table under `## Apps` in `03-plan.md` (`Order`, `App`, `What changes here`). `plan-check` refuses an unknown app, an app without a step, and the fast lane. `share` needs the ticket's branch in each app and changes none when one is not ready. It writes the documents 01, 02, 03, 03b and 05 and the stages up to `plan_approved` into each app, with `from_app` in `state.json`. There, the brief and the plan cannot be approved or changed; the hash of the approved text must match, on GitHub too. In the bench, a plan that changed in its own app closes the copies.
- **Order:** `auto-next` answers `other_app` with the folder while an app is not reviewed, and `check reviewed` (the start of `pm-pr`) refuses. The merge order is text in the pull requests, not a check.
- **Check on edit** (Claude Code): a file in another app with the kit passes the gate of that app.

## Estimates

The estimation sheet (`03c-estimate.md`, and `.csv` for Excel) has ID, task, description and effort in hours, in three sections: analysis, solution design, and development with each of its tasks. An audit gets the same per task (`ESTIMATE.md`, `.csv`). The hours are the kit's working time, not developer hours: do not quote or bill from them as such. Sizes, models and token counts stay in `estimate.json` and `tasks.json`.

Every ticket gets an estimate before a person approves the plan. The AI counts lines and tokens for each part and gives the basis; `pmkit estimate` does the arithmetic with the measured speed of each model and the timed checks, so the figure is not a feeling. From the third finished ticket (auto or unattended mode) it is corrected by how long tickets really took in this repository. People's time is listed, not estimated. Until then, and on a first ticket of a new kind, treat it as rough.

## Models (Claude Code)

| Work | Model | Set in |
|---|---|---|
| Requirement, root cause, solution design, plan, audit | opus | `pm-analyst` agent, and the skill's own `model` line |
| Plan review, code review, review on commit | opus | `pm-reviewer` agent, the skills, `PMKIT_REVIEW_MODEL` |
| Development, tests, fixes, cleanup | sonnet | `pm-developer` agent, `pm-dev` |

The `model` line of a skill works for the turn in which the command is typed, and not in plan mode or auto mode; the agents always use theirs. To change a model, edit `kit/.claude/agents/` and the `model:` lines here and install again. Codex and Antigravity ignore these settings: choose the model there by hand.

## What starts by itself

In every mode, `pmkit auto-next` decides the next step, not the AI. For a normal ticket you type `pm-req` and say yes three times:

| You do | Then it runs by itself |
|---|---|
| Type `pm-req <ticket>` | the brief |
| Yes 1: the brief is right | `pm-rca` for a bug, `pm-plan`, `pm-plan-review` |
| Only for a big change: the solution is right | the steps, the estimate, `pm-plan-review` |
| Yes 2: the plan is right | `pm-dev`, `pm-review`, the text of `pm-pr`. A blocked review is corrected, tested and reviewed again, at most 3 times |
| Yes 3: push it | the pull request. A person merges |
| A separate yes: post the note | `09-redmine-note.md` goes on the Redmine ticket, once |

A change is big when `02-solution.md` says `Big change: yes`: database structure, old records, stock, accounting or permissions. `pmkit plan-check` refuses `no` when the plan names a DocType file or a patch. This extra stop is only in guided mode; auto mode shows the solution and the plan together.

`pm-fast` asks for yes 1 and 2 together. Say "only this step" to stop after a step, or "approved, I will code it" to write the code yourself and continue with `pm-dev manual`. Every command can still be typed. `pm-grill`, `pm-setup`, `pm-hotfix`, `pm-release`, `pm-audit`, `pm-audit-fix`, `pm-spec`, `pm-adopt` and `pm-auto` start only when a person types them. The AI tool follows this from `AGENTS.md`; no script forces it to go on.

## Run modes

| Mode | Set with | A person is needed for |
|---|---|---|
| guided (default) | | typing the first command; then a yes for the brief, for the plan, and for the push |
| auto | `pmkit mode auto` | brief and plan approval; confirming the PR |
| unattended | `pmkit mode unattended` (fast lane, or a task marked "unattended" in an approved audit plan) | one approval covering brief, plan and "open the PR when every gate passes" |

A person always merges. `pm-auto <id> --prepare` and `.devkit/bin/pm-auto-run.sh <id> | queue` draft the brief, cause and plan with nobody present, in a separate git worktree; they pass no gate and change no app code. `redmine_ai_query` in `.devkit/config.json` (for example `assigned_to_id=42&status_id=open`) defines which Redmine tickets the queue picks up. The headless runner calls Claude Code by default; set `PMKIT_AGENT_CMD` for another tool.

The review inside an auto run happens in a fresh subagent. A tool that cannot start one may not run unattended; the review then says the reviewer also wrote the code.

## Audit, estimate and fix

`pm-audit-fix` scans the whole app (Promantia standards, Frappe's semgrep rules, ruff, pip-audit), reads the code with the standards and `frappe-code-review` as the checklist (`pmkit audit approve` refuses when an area of the standards' section 21 is not in the findings), and writes the confirmed findings, a task plan and an estimate per task for the AI doing the work. The estimate is output tokens at the measured speed of your AI plus the time of the checks, from one clean round to the three rounds the kit allows; `pmkit audit status` corrects it with the real times. After one approval by the developer, `pm-audit-fix run` takes each "unattended" task through implementation plan, development, tests and review to an open pull request, and does cleanup tasks last. Missing tests are tasks too (kind `tests`, no app code). `pmkit audit suite` runs all unit and browser tests on the test site and adds a line to `SUITE.md`: once before the repairs, twice at the end. A suite in which no test ran is not a pass. `pmkit audit approve` refuses while a main section of `docs/PRODUCT.md` is empty or the list of site customisations is missing, and `pmkit audit next` says `done` only when the suite passed twice on the current code PRODUCT.md is complete and the site list is newer than the last repair. The gate refuses files the plan does not list, and schema, patches, fixtures and `hooks.py` always need a person. A person merges.

## Checks on commit and on release

| When | What runs |
|---|---|
| Every commit (after `pre-commit install`) | The app's lint hooks; the ticket gate; Frappe's semgrep rules on staged files, new findings only; a Claude review of the staged code |
| Every merge into develop, and PRs into preprod and master | `pmkit checks` in `pmkit-release-checks.yml`: all lint hooks on all files, semgrep and the standards scan compared with the last `v*` tag, pip-audit |
| `pm-release` | `pmkit checks` again, with the result in the release document |

An app without `.pre-commit-config.yaml` gets Frappe's own template plus the kit's hooks. For an app that has one, the installer prints the hooks to add.

The Claude review blocks only on defects that would lose or corrupt data, open a security hole or crash; the rest are notes. It sends the staged diff to Claude with the developer's own login and uses their quota. When Claude is missing, offline or slow it prints NOT REVIEWED and lets the commit through. The developer can skip it with `SKIP=claude-review git commit ...`; Claude Code may not. Model and time limit: `PMKIT_REVIEW_MODEL`, `PMKIT_REVIEW_TIMEOUT`.

## Making a hand-built app ready for automatic runs

`pmkit readiness` scores the repository on four levels and names the fix for each missing check:

1. **Context** - the agent can understand the app: AGENTS.md, generated maps, product and architecture notes, customisation register, audit.
2. **Safety net** - the agent can prove a change: tests on at least half the DocTypes, seed data, browser tests for main flows, lint, declared Frappe range.
3. **Guard rails** - mistakes are caught unwatched: CI with tests, semgrep and lint, the pmkit gate, PR template, no oversized files.
4. **AI-driven** - three tickets completed through the gates, then auto mode.

`pm-adopt` works through them in that order: interview what is in people's heads, list database-only customisations, write characterisation tests that pin today's behaviour before anything changes, then CI and off switches, then guided tickets before auto.

## Context files

Per-ticket context lives in `docs/work/<ticket>/`; project context in `docs/` and `docs/context/`. Each file has one owner and one check, listed in `docs/context/README.md`.

| File | Kept current by | Fails when stale |
|---|---|---|
| `context/DATA-MODEL.md`, `context/HOOKS-MAP.md` | `pmkit context refresh`, generated from DocType JSON, hooks.py and whitelisted methods | `pmkit context check`, pm-pr, CI |
| `context/SITE-CUSTOMISATIONS.md` | `pmkit context site`, read from the dev site by pm-setup, pm-audit and pm-audit-fix. `--copied <date>` says how old the copy of production is | pm-audit-fix, before the approval and at the end |
| `context/CUSTOMISATIONS.md` | pm-dev adds a row per customisation | CI, when hooks.py or an override changed and the register did not |
| `context/LESSONS.md` | pm-rca and pm-review append; three sightings become a proposed rule | review |
| `context/INTEGRATIONS.md`, `context/ENVIRONMENTS.md`, `ARCHITECTURE.md` | pm-setup drafts; pm-plan and pm-dev update when a change alters them | review |
| `PRODUCT.md` | pm-setup drafts; pm-dev edits it when a flow, role, rule or term changes, and records "updated" or the reason why not in the test report | `pmkit pass verified`, CI (they check that it was considered, not that it is right) |
| `work/<ticket>/HANDOFF.md` | every command rewrites it when it stops | pm-resume compares it with the code |

AGENTS.md stays short and points to these; a command reads only the files it needs.

## Specification of an existing app

`docs/PRODUCT.md` is the two-page overview. `pm-spec <module>` adds the detail in `docs/spec/<module>.md`, from the code. `pmkit spec` lists the DocTypes, reports, pages, hooks, form scripts and whitelisted methods that no feature covers yet, and refuses entries that name code which does not exist. `pm-spec review <module>` records what a person says about each feature. Once a spec exists, a ticket that changes code named in it cannot pass `verified` or CI until its test report says how the spec changed, or why it did not.

What it cannot do: the check proves that every part is mentioned, not that every sentence is right; that is what the second reading and the review are for. Custom fields, notifications, and scripts that live only in the database are not in the list, so `pm-spec` asks about them.

## Obsidian (optional)

The documents are plain markdown in the repository and stay there: the reviewer reads them in the PR, CI checks them, and they move with the branch. Obsidian is a viewer and editor on top of the same files.

- Open `<repo>/docs` as a vault, or show it inside an existing vault: `pmkit vault link --vault ~/Brain` creates `Projects/<repo>/repo-docs` as a link to the repository's `docs/`.
- Work documents carry properties (`ticket`, `doc`) for Obsidian search and Bases views. Links are standard relative markdown links, so they also render on GitHub.
- `docs/.obsidian/` is git-ignored. `pmkit doctor` shows the install command for Linux; the kit does not install Obsidian itself.

## Gates: what is enforced, and where

| Rule | Enforced by | Applies to |
|---|---|---|
| No app code before plan approval | git pre-commit hook; Claude Code PreToolUse hook (blocks the edit itself) | Commit: every tool. Edit: Claude Code |
| Every stage passed or waived, review tied to the PR's commit, branch name per GIT-05, context files current, fast-lane limits | `pmkit ci` in `.github/workflows/pmkit-gate.yml` | Every PR, on the server. Make it a required check |
| The plan has no gap a script can see, and a second AI reviewed this exact version with no blocking discrepancy; then a person approves. Editing the documents afterwards cancels the approval | `pmkit pass plan_approved`, `pmkit audit approve` | Every tool |
| Stages pass in order; `requirement` and `plan_approved` need a person's name | `pmkit pass` | Every tool |
| `verified` and `reviewed` are tied to a commit; a later code change reopens them | `pmkit check` (run by pm-review, pm-pr) | Every tool |
| No commits on develop / preprod / master / main | git pre-commit hook | Every tool |
| No `site_config.json` or `.env` in a commit | git pre-commit hook; Claude Code PreToolUse hook | Commit: every tool. Edit: Claude Code |
| No drop-site, reinstall, restore, --force, `--site all`, any site but the development site, `run-tests` without `--app`, push to protected branches, `--no-verify` | Claude Code PreToolUse hook | Claude Code. Other tools: AGENTS.md rule only |
| Never edit `apps/frappe`, `apps/erpnext` | Claude Code PreToolUse hook | Claude Code. Other tools: AGENTS.md rule only |

A technical lead can waive a stage: `pmkit waive reviewed --by "<name>" --reason "<why>"`. The waiver is recorded and printed in the PR description. The script records the name; it cannot check that this person is the lead. `PMKIT_GATE=off` disables the code gate for one command. The checks for protected branches, `site_config.json` and `.env` stay on.

**What counts as code.** Everything outside `docs/`, `.devkit/`, `.claude/`, `.agents/`, `.github/`, `.codex/`, `CHANGELOG.md`, `AGENTS.md`, `CLAUDE.md`, `README.md`, `.gitignore` and `.mcp.json`. Three kinds of files count as code but need no approved ticket on your computer: `.pre-commit-config.yaml`, the test data in `e2e/seed/`, and the files that the installer puts in `e2e/`. The tests of a ticket (`e2e/tests/<ticket>.spec.ts`) need one. `pmkit ci` skips a PR that changes only documents, kit files, `.pre-commit-config.yaml` or files in `e2e/`. A change to any of these after the review still makes the review out of date.

**Limits, stated plainly.** The gates are a process record, not security. Someone who wants to cheat can edit `state.json` or let an AI answer the questions. What the kit gives the lead is evidence: the work folder is committed with the branch, so the reviewer reads the plan, the developer's own answers, the test report and any waiver in the PR. Protect the real boundary on the server: branch protection and required reviews (GIT-09, GIT-10), CI (AUTO-01), and the `pmkit gate` workflow as a required check. That workflow stops a PR whose record is missing or out of date; it cannot tell whether a recorded approval was honest.

If the repository uses the pre-commit framework, the installer prints the hooks to add to `.pre-commit-config.yaml`; the gate then installs for everyone with `pre-commit install`. Otherwise the hook is written to `.git/hooks/pre-commit`, which is local: each developer runs `install.sh` once in their clone.

## Redmine

Set `redmine_url` in `.devkit/config.json` (pm-setup asks). Each developer keeps their own API key outside the repository: `REDMINE_API_KEY`, or `~/.config/pmkit/redmine_api_key` with `chmod 600`. The kit reads from Redmine only; it posts nothing. `pmkit redmine <id or link>` fetches one issue (a link must belong to `redmine_url`; the key is sent nowhere else) and `pmkit doc <file>` extracts the text of a CR document. `pm-req` and `pm-pr` offer the text of a note for the developer to post.

## Skills installed from frappe-promantia-skills

Core set: `promantia-frappe-standards` (Standards v1.3 text and scanner), `frappe-code-review`, `frappe-app-dev`, `fix-issue`, `ship-it`, `resolve-backport-conflicts`, `technical-writing`, `code-style`. `--all-skills` adds the audits, UI review and the rest. The commit that was installed is recorded in `.agents/skills/.promantia-skills-commit`.

`frappe-app-dev` describes Pilot; AGENTS.md states that this project uses bench and wins (WK-06). Change that line in AGENTS.md for a project that uses Pilot.

## Optional skills

The kit works without these. When one is installed, the step named here uses it. The kit's own steps, gates and rules always win. `pmkit doctor` shows which ones it found.

| Skill | Used in | For |
|---|---|---|
| [superpowers](https://github.com/obra/superpowers) | `pm-rca`, `pm-dev`, `pm-plan-review` | Finding a root cause, test first, checking a plan. Do not use its own planning flow for a ticket: `pm-req` and `pm-plan` do that |
| [ponytail](https://github.com/DietrichGebert/ponytail) | `pm-review` | Is every changed line needed |
| [diagram-design](https://github.com/cathrynlavery/diagram-design) | No step; ask for it | Diagrams in client documents. Ticket documents use Mermaid |

For website, portal or Vue pages, install one design skill (Hallmark or taste), never both. Desk screens follow Frappe's own look. Check the licence of a skill before the team uses it.

## Updating the kit

Change the files under `kit/` here, raise `kit/.devkit/VERSION`, and run `pm-update` (or `install.sh`) in each app repository. Run the kit's own tests first: `python3 -m unittest tests.test_kit`.

The pictures of the guide are drawn from `docs/images/src/pictures.html` by `docs/images/src/render.mjs`.

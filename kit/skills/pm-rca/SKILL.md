---
name: pm-rca
description: Analyse a bug and find its root cause - reproduce it, trace it through the code, find when it was introduced and which existing records are already affected. Writes 05-rca.md. Fixes nothing. Starts only when pmkit auto-next names it for the current ticket, or when the developer types it - run pm-rca on a bugfix branch after pm-req, or pm-rca <free text> for an analysis without a ticket.
model: opus
---

# pm-rca: analysis and root cause

Paths are relative to the app repository root. `pmkit` means `python3 .devkit/bin/pmkit`. AGENTS.md holds the stack, sites and commands; where this skill and AGENTS.md differ, AGENTS.md wins.

This step changes no code and no data. Output: `docs/work/<ticket>/05-rca.md`.

## 1. Facts only
Take the symptom, expected result, steps, evidence, environment and scope from 01-requirement.md and the source. Leave out every guess at the cause and every proposed fix in the report: read them and you look only where the reporter looked. A traceback is evidence. "The bug is in x.py" is a guess.

## 2. Reproduce
On the dev or test site, never production. Use the exact steps. Write what you ran and what you saw.
- Not reproduced and facts are missing: list what is needed and stop.
- Not reproduced and the facts are complete: search `git log` for a commit that already fixed it; check that the site runs the same commit as production.
- Reproduced but the behaviour is correct: say so, with the rule in PRODUCT.md or in standard ERPNext.

Each of these is a valid result.

## 3. Trace to the cause
Work backwards from the failure. Useful tools:
- Error Log and the full traceback; `bench --site <site> console` to call the function with the failing input.
- The order Frappe runs hooks (standards 3.2), and **every** app's hook on that DocType: `doc_events`, `override_doctype_class`, `extend_doctype_class`, Server Scripts and Client Scripts stored in the database.
- `git log -S` and `git blame` to find the commit that introduced it. Check whether a Frappe/ERPNext upgrade changed the behaviour (standards section 20).
- For data bugs: is the code wrong, or is old data wrong and the code right?

Read `docs/context/HOOKS-MAP.md` (every hook on the DocType), `CUSTOMISATIONS.md` and `LESSONS.md`: has this area failed before?

Use the frappe-app-dev and promantia-frappe-standards skills (section 19, behaviours that often cause bugs).

If the superpowers plugin is installed, use the investigation phases of its `systematic-debugging` skill. Not its fix phase: this step changes no code.

Keep asking why until you reach something a change can fix. "validate threw" is a symptom.

## 4. Impact
With read-only queries on the dev site through `pmkit sql "select ..."` (and a query the developer can run on production themselves):
- Since when, which users, companies and DocTypes.
- How many existing records are already wrong. Stock, GL or tax data affected? Say so first; it decides urgency and whether a data repair patch is needed.

## 5. Options
Two or three fix options with risk, whether each fixes the cause or hides the symptom, and whether data needs repair. Recommend one. Name the regression test that fails today.

## 6. Why it was not caught
The missing test, review check or rule. If a standards rule would have caught it, give its ID. If none exists, say so; that is a lesson for the standards.

Add a three-line entry to `docs/context/LESSONS.md` (what happened, why, the rule from now on). If the same lesson is already there, raise its "Seen" count; at 3, propose a semgrep rule or a standards change to the technical lead.

## 7. Hand over
Show the root cause in one paragraph, the impact and the recommended option. Then `pmkit pass rca`. If the bug could not be reproduced, stop here and ask for more facts. Then go on: `pmkit auto-next` (AGENTS.md, How work moves). The developer chooses the repair when they approve the plan.

## Before you stop
Rewrite `docs/work/<ticket>/HANDOFF.md` whenever this command ends, finished or not: where it stands, the exact next action, decisions made and why, open questions, what was tried and failed, uncommitted work. Another session or tool continues from that file alone (`pm-resume`).

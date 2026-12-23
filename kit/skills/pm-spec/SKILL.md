---
name: pm-spec
description: Document what an existing app does as a specification that people can check - one file per module in docs/spec/, one entry per feature with its rules, messages, settings, code and tests - then have the consultant review each feature. PRODUCT.md stays the short overview and index. User-invoked - run pm-spec to list the modules, pm-spec <module> to write one, pm-spec review <module> to review it with a person.
disable-model-invocation: true
model: opus
---

# pm-spec: write down what the app does today

Paths are relative to the app repository root. `pmkit` means `python3 .devkit/bin/pmkit`. AGENTS.md holds the stack, sites and commands; where this skill and AGENTS.md differ, AGENTS.md wins.

You change no app code and no data. The spec says what the app **does**, from the code. It does not say what somebody wanted, and it does not judge the code; `pm-audit` does that. Work on a branch of its own; the documents go to the team in a normal pull request. First run `git check-ignore docs/spec/x.md`: if it answers, a gitignore rule hides the spec from the team and from the gate. Say so now, and commit it later with `git add -f`.

## pm-spec: list the modules
`pmkit context refresh`, then `pmkit spec`. It lists every part of the app that a spec must cover: DocTypes, reports, print formats, pages, web forms, handlers in hooks.py, form scripts and whitelisted methods. Group them by business area, not by folder (a Zoho feature can sit in an override of Sales Order). Show the list with the number of parts in each and the order you suggest: money, stock and tax first. The developer picks; do one module at a time.

## pm-spec <module>: write it
1. **Find all of it.** Search the whole app for the module's names, not only its folder: form scripts, overrides, scheduler jobs, custom fields and property setters in `fixtures/`, notifications, patches that set defaults. Ask for what lives only in the site's database (Server Scripts, Client Scripts, Workflows); `pmkit sql` lists it when the dev site is a copy of production. No site or nobody to ask? Carry on, and say under Limits what was not checked.
2. **Read the code to the end of each path**, not only the entry function: the early returns, what is caught and hidden, what happens on failure, on cancel, and when it runs twice.
3. **Write `docs/spec/<module>.md`** from `.devkit/templates/spec.md`. One entry per feature a user or another system would name. An app part that only supports a feature belongs in that feature's Covers line, not in an entry of its own.
   - Keep the empty line before each bold field; without it they run together on GitHub.
   - Plain words for the consultant. Exact values where the code has them: statuses, limits, times, defaults, and messages word for word.
   - Every statement comes from code you read. Something you concluded but could not see in the code goes under "Questions", never into the rules.
   - Length: the consultant reads this. Aim for 150 to 250 words an entry, not counting Messages, Code and Covers. More than 15 rules is two features. Being complete comes before being short. Leave out how the code is built.
   - What holds for several features (amending, cancelling, the integration switched off) is an entry of its own, or a term; do not repeat it in each.
   - A part that several modules share (an override of Sales Order, a common button) is covered by the first module that describes it. The others name it in `Code:` only. `Covers:` may be `none`.
   - Behaviour that looks like a mistake stays in the rules as what the app does today, and becomes a question. Do not call it a bug in the file.
   - `Test:` names a test that really exercises the feature, or `none`.
   - Never write a password, key, person's address or other personal data; name the setting, not its value. A value written in the code itself (an account name, a limit) is a rule and belongs here.
   - IDs are three or four letters and a number (`ZOH-01`). Never reuse or renumber one; tickets refer to them.
4. **Check it:** `pmkit spec <word>` (for example `pmkit spec zoho`) lists the open parts with that word in their name or path. Go on until none belongs to this module and no problem is reported. It finds missing parts and broken references, not wrong sentences, and it does not know custom fields, notifications or helpers without a hook: those are for you and step 5.
5. **Second reading. Never skip it:** the first draft always holds wrong statements, and they read as well as the right ones. A fresh agent (`pm-reviewer`) gets the spec and the code, not your notes. It checks every rule, number, message and failure path against the code, with file:line, and lists what is wrong, missing, or not provable. Where writers go wrong: amended and duplicated documents, a second run, cancel and return, a retry after half of the work was done, what is rolled back, and which flow a rule belongs to. Check each finding yourself, correct the spec, run `pmkit spec` again, then set `second_reading:` in the file to the date. If you cannot start another agent, leave it on `not done` and say so.
6. **Index.** Add or update the module's row under "Features" in `docs/PRODUCT.md`. Older files lack it; add it before the business rules: `| Module | What it does | Features | Spec |`. One line, no detail.

Leave every Review line on `not reviewed`. Then show: the features by ID and name, the questions, and behaviour that surprised you.

## pm-spec review <module>: a person decides
Only after the second reading (`pmkit spec` says when it is missing).

Code cannot show whether a feature is what the client wanted. Go through the features with the consultant, a few at a time: say in two or three sentences what the app does now, then ask. Write their answer, with their name and the date, in the Review line:
- `Correct - <name>, <date>`
- `Wrong - <name>, <date>: <what it should do>`: offer the text for a ticket. Do not fix it here, and do not change the entry: it still describes the app.
- `Not used - <name>, <date>`: a candidate for removal in `pm-audit-fix`, never removed here.

Never fill a Review line without an answer from a person in this conversation. Not sure is `not reviewed`.

## Keeping it true
From now on every ticket does this: `pm-plan` names the features it changes, `pm-dev` updates their entries in the same branch and sets their Review to `changed in <ticket>, not reviewed`, and a new feature gets the next free number. `pmkit pass verified` and CI refuse a ticket that changed code named in a spec when its test report does not say what happened to the spec, and a spec that names code which no longer exists.

## Before you stop
Say what is done and what is left: `pmkit spec` prints the counts. Commit nothing the developer did not ask for.

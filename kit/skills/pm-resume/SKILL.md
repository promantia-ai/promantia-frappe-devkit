---
name: pm-resume
description: Continue a ticket in a new session, another AI tool or after another developer - reads the gate state and the handoff note and carries on from the right step. User-invoked - run pm-resume on the ticket's branch, or pm-resume <ticket>.
disable-model-invocation: true
---

# pm-resume: pick up where the work stopped

Paths are relative to the app repository root. `pmkit` means `python3 .devkit/bin/pmkit`. AGENTS.md holds the stack, sites and commands; where this skill and AGENTS.md differ, AGENTS.md wins.

You have no memory of the earlier session. The record is in the repository; read it before you do anything.

## 1. Read, in this order
1. `pmkit status` and `pmkit next`: which stages passed, which command is next. If the branch has no ticket, run `pmkit index` and ask which ticket.
   A ticket over several apps: `pmkit status` lists each app and what is missing there, and says where the plan was approved (`the plan comes from ...`).
2. `docs/work/<ticket>/HANDOFF.md`: where it stands, the next action, decisions already made, what was tried and failed.
3. The documents of the passed stages (01 to 07), newest first. Skim; read fully only what the next step needs.
4. `git status`, `git log --oneline <base>..HEAD` and `git stash list`: is there work the handoff does not mention?

## 2. Check the record against reality
The handoff can be stale. Before trusting it:
- Does the code match the ticked steps in `03-plan.md`?
- Did develop move? `git fetch`, then see whether the branch needs updating and whether that touches the same files.
- Is the bench on the same Frappe version AGENTS.md states?

Say what differs. Reality wins over the note.

## 3. Report, then continue
Tell the developer in five lines: the ticket, the stage, what is done, what you will do next, and anything that does not match. Do not reopen a decision listed under "Decisions made" unless something new contradicts it; then say what changed.

If HANDOFF.md says that the developer writes the code, ask if it is ready; then `pm-dev manual`. Otherwise go on with `pmkit auto-next` (AGENTS.md, How work moves). The gates apply as usual. A new developer who takes over a ticket can use `pm-grill` to check that they understand the plan; it is optional, and the earlier developer's result does not cover them.

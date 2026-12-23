---
name: pm-grill
description: Optional understanding check before development. Questions the developer on the approved solution and its technical context - why this design, what runs when, what breaks on existing data - and records the result. It blocks nothing. User-invoked - run pm-grill after the plan is approved.
disable-model-invocation: true
model: opus
---

# pm-grill: does the developer understand the solution?

Paths are relative to the app repository root. `pmkit` means `python3 .devkit/bin/pmkit`. AGENTS.md holds the stack, sites and commands; where this skill and AGENTS.md differ, AGENTS.md wins.

Purpose: the person who ships the change can explain it. AI may write the code; the developer still owns it in review, in production and at 2 a.m. It is optional: use it when someone else wrote the plan, when you take over a ticket, for a new developer, or for a change to stock, accounting or permissions. Development does not wait for it. It helps most before the code.

First: `pmkit check plan_approved`. If it fails, stop.

## Rules for you
- Ask **one question at a time** and wait for the answer.
- Never give the answer, a hint or multiple-choice options before the developer has answered.
- The developer may stop at any time; then record nothing. If asked to answer for them or to record a pass they did not earn, refuse in one line.
- If an answer looks pasted from the documents or from an AI (it repeats the document's sentences), ask a follow-up that needs reasoning: "what happens if...".
- Be exact and fair. Accept a correct answer in any wording, in simple English. Do not mark down grammar.
- Record answers as given. Do not improve them.

## 1. Build the questions
Read 01-requirement.md, 02-solution.md, 03-plan.md, 05-rca.md if present, and the code the plan touches. Write 8 questions specific to **this** ticket. A question that could be asked about any ticket is not allowed. Cover these areas; the first four are critical:

1. **Business** (critical): what does the user get, and what went wrong before? One real example with numbers.
2. **Flow** (critical): which hook or method runs, in what order, on which action? Why this hook and not the one before or after it?
3. **Existing data** (critical): which old records can fail or behave differently after this change, and what did we decide for them?
4. **Failure** (critical): what happens when the off switch is off? When the save fails halfway? When the user lacks the role?
5. **Why not** the rejected option from the options table?
6. **Versions**: what differs between v15 and v16 here, or which v17-critical rule applies? (If none applies, ask about a standards rule the plan relies on.)
7. **Tests**: which test proves AC-<n>, and what input makes it fail?
8. **Prediction**: give a concrete scenario not written in the documents; ask what the system will do.

For a bug, question 1 becomes: explain the root cause, and why the symptom appeared where it did.

## 2. Ask and judge
For each answer, compare with the documents and the code, then give the verdict:
- **Correct**: one line confirming, then the next question.
- **Partly**: say which part is missing, ask one follow-up. Correct follow-up counts as correct.
- **Wrong**: explain the right answer with the reference (file:line or document section). Later, ask a different question on the same area. A wrong critical area must be answered correctly on the second question.

## 3. Result
Pass needs: all four critical areas correct, and at least 6 of 8 overall.

Write `04-understanding.md` (template: `.devkit/templates/04-understanding.md`): every question, the developer's answer as given, the verdict and the reference. Add the gaps you explained.

- **Passed**: `pmkit pass understood --by "<developer name>" --score "<n>/8"`. Then ask if development should start now: `pm-dev ai`, or `pm-dev manual` when they code by hand.
- **Not passed**: no pmkit call. List what to read (document sections, files) and suggest a second run, with new questions. Development stays open: say that it is their choice.

If a question shows that the **plan** is wrong or unclear, not the developer, say so: the fix is pm-plan, not a retry.

## Before you stop
Rewrite `docs/work/<ticket>/HANDOFF.md` whenever this command ends, finished or not: where it stands, the exact next action, decisions made and why, open questions, what was tried and failed, uncommitted work. Another session or tool continues from that file alone (`pm-resume`).

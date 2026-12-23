---
ticket: "<ticket>"
doc: solution
---

# Solution: <ticket> <title>

Frappe <version> | ERPNext <version> | App: <app> | Requirement: 01-requirement.md

Big change: <no | yes, because ...>

## 1. Check of the proposed solution
<If the ticket or CR document proposes a solution: does it work on this version, does it follow the standards, what does it miss? Verdict: accept / accept with changes / replace.>

## 2. Options
| # | Option | Mechanism (5.2 order: settings, doc_events, mixin, override) | For | Against |
|---|---|---|---|---|

**Chosen:** <option> because <reason>.

## 3. Design
- **Data model:** new DocTypes, fields (created in code, CF-01), naming, permissions per role (PERM-01).
- **Server:** hooks and controller methods, in the order Frappe runs them. Which hook does what, and why that hook.
- **Client:** screen behaviour only (MR-2).
- **Off switch:** setting name and what happens when it is off (MR-3, CUS-01).
- **Messages:** user messages, translated (MR-4).
- **Spec:** features in `docs/spec/` that change, and new ones; "none" when the app has no spec.
- **Integrations / jobs:** queue, retry, after-commit.
- **Flow:** <a small ```mermaid flowchart, only for three or more dependent steps; otherwise delete this line>

## 4. Existing records and upgrades
| Question | Answer |
|---|---|
| Do old drafts still save? | |
| Do old submitted documents still cancel and amend? | |
| New mandatory field or stricter validate: what about rows that fail it? | |
| Patch needed? Safe to run twice? Which patches.txt section? | |
| Works on v15 and v16? Any v17-critical rule (section 20.2)? | |
| Needs a backport to another branch (VER-02)? | |

## 5. Security and performance
- Permission check on each whitelisted method (SEC-30). Negative test planned (TST-10).
- Queries per request, loops, large tables, indexes (P1-P15).

## 6. Test plan
| ID | Type (unit / e2e) | Scenario | Covers |
|---|---|---|---|
| T-1 | unit | | AC-1 |

Edge cases to cover in e2e: setting off, wrong role, mandatory missing, boundary values, existing old record, double submit, cancel and amend, created through the API (no JS), many child rows.

## 7. Rollback
<How to switch it off or revert. Which data stays.>

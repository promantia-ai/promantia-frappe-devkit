---
ticket: "<ticket>"
doc: review
---

# Code review: <ticket>

Range: <base>..<sha> | Reviewer: <independent, or: also wrote the code> | Standards v1.3 | Date: <date>

**Verdict:** BLOCKED / APPROVED WITH COMMENTS / APPROVED

| # | Severity | Rule | File:line | What breaks, for whom | Fix |
|---|---|---|---|---|---|

## Lenses
- **Correctness:**
- **Security and permissions:**
- **Performance (P1-P15):** queries per request before and after, loops, large tables.
- **Syntax, lint, dead code:**
- **Versions and backports:** v15 / v16 / v17-critical; other branches that need this change.
- **Existing records:** which old data can fail after this change; query used and count.
- **Tests:** what is covered, what is not.

## Checks run
| Check | Result |
|---|---|
| scan_standards.py | |
| semgrep | |
| pre-commit | |

## Appendix A checklist
<Each line: ok / finding # / N/A.>

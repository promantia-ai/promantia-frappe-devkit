---
ticket: "<ticket>"
doc: rca
---

# Root cause analysis: <ticket> <title>

## 1. Facts from the report
Symptom: | Expected: | Steps: | Evidence (verbatim): | Environment: | Scope:
<Guesses and proposed fixes from the report are left out on purpose.>

## 2. Reproduction
Site: | Steps: | Result: reproduced / not reproduced | Evidence:

## 3. Trace
<From the failure backwards through the code. file:line at each step.>

## 4. Root cause
<One paragraph. The defect, not the symptom.> Introduced by: <commit / PR / upgrade / data> on <date>.

Why chain: 1. why? 2. why? 3. why?

## 5. Impact
| Question | Answer |
|---|---|
| Since when | |
| Which users, companies, DocTypes | |
| Existing records already wrong (count, read-only query used) | |
| Stock or accounting data affected | |

## 6. Fix options
| # | Option | Fixes the cause? | Risk | Data repair needed |
|---|---|---|---|---|

Recommended: | Regression test:

## 7. Why it was not caught
<Missing test, missing review check, missing rule. What to add so it cannot return.>

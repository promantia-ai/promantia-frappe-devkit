## Summary
<When the problem happens, what goes wrong for the user, how this change solves it.>

Ticket: <Redmine link> | Type: feat / fix | Target: develop

## What changed
-

## How it was tested
<From 06-test-report.md: commands and results. Screenshots for UI changes.>

## Existing data and deployment
- Patches: <none / list> | Migrate needed: yes / no | Off switch: <setting>
- Old records checked: <what, how many>
- Backport needed: <branch or no>

## Review
<Verdict from 07-review.md, open comments, waivers with the name and reason.>

## Checklist (standards, Appendix A)
- [ ] Controller methods first, helpers below, whitelisted last
- [ ] No business logic in JS; works through the API
- [ ] Off switch for every override and notification; no monkey-patching or copied core code
- [ ] No hard-coded company, warehouse, account, series, role, user or e-mail
- [ ] Query Builder; no SQL built from strings; order_by where order matters
- [ ] Whitelisted methods: permission check, type hints, GET/POST, no mass assignment
- [ ] Permissions: permlevels, server-side protection, has_permission returns True/False
- [ ] No commit/rollback outside jobs and patches; no broad except
- [ ] No database calls in loops; no server call per row in JS
- [ ] No direct ledger writes; flt with precision
- [ ] No secrets in code, fixtures or logs
- [ ] Messages translated and escaped
- [ ] Patches safe to run twice, tested on real data; custom fields in code
- [ ] Tests added, including negative permission tests and setting on/off
- [ ] No dead code; no v17 findings
- [ ] migrate clean, tests pass, pre-commit and semgrep pass; CHANGELOG entry under Unreleased

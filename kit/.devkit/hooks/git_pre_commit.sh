#!/usr/bin/env bash
# Tool-neutral gate: runs for every commit, whichever AI tool or editor made the change.
root=$(git rev-parse --show-toplevel)
branch=$(git rev-parse --abbrev-ref HEAD)
case "$branch" in
  develop|preprod|master|main)
    echo "pmkit: no direct commits on '$branch'. Create feature/<ticket>-<desc> or bugfix/<ticket>-<desc> (GIT-05, GIT-09)." >&2; exit 1 ;;
esac
if git diff --cached --name-only | grep -E '(^|/)(site_config\.json|\.env[^/]*)$' | grep -Evq '\.(example|sample|template)$'; then
  echo "pmkit: site_config.json / .env must not be committed (FMT-05)." >&2; exit 1
fi
# Kit files and seed data need no ticket. Keep in step with claude_pretool.py.
code=$(git diff --cached --name-only | grep -Ev '^(docs/|\.devkit/|\.claude/|\.agents/|\.github/|CHANGELOG\.md$|AGENTS\.md$|CLAUDE\.md$|README\.md$|\.gitignore$|\.mcp\.json$|\.codex/|\.pre-commit-config\.yaml$|e2e/(seed/|helpers/frappe\.ts$|package(-lock)?\.json$|playwright\.config\.ts$|\.env\.example$|\.gitignore$|tests/_example\.spec\.ts$))' || true)
if [ -n "$code" ] && [ "$PMKIT_GATE" != "off" ]; then
  python3 "$root/.devkit/bin/pmkit" check code >/dev/null || {
    echo "pmkit: code commit blocked. Plan approval comes first. In your AI tool, type pm-resume to see the next step" >&2; exit 1; }
fi
exit 0

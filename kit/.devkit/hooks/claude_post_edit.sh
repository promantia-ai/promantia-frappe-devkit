#!/usr/bin/env bash
# Claude Code PostToolUse hook: lint the file that was just edited. Output goes back to the agent.
f=$(python3 -c 'import json,sys; print(json.load(sys.stdin).get("tool_input",{}).get("file_path",""))' 2>/dev/null)
[ -f "$f" ] || exit 0
case "$f" in
  *.py) command -v ruff >/dev/null && ruff check --quiet "$f" 2>&1 | head -30 ;;
  *.js|*.vue|*.ts) [ -x node_modules/.bin/eslint ] && node_modules/.bin/eslint --quiet "$f" 2>&1 | head -30 ;;
esac
exit 0

#!/usr/bin/env bash
# Headless prepare run: drafts the brief, cause and plan for a ticket (or the whole Redmine queue) with nobody present.
# It passes no gate and changes no app code. Usage: .devkit/bin/pm-auto-run.sh <redmine-id> | queue
# Agent: Claude Code by default (uses your logged-in plan). Other tools: set PMKIT_AGENT_CMD to a command that takes the prompt as its last argument.
set -euo pipefail
root="$(git rev-parse --show-toplevel)"; cd "$root"
arg="${1:?usage: pm-auto-run.sh <redmine-id> | queue}"
base="$(python3 -c 'import json;print(json.load(open(".devkit/config.json")).get("base_branch","develop"))')"

run_one() {
  local id="$1" wt="$root/.pmkit-worktrees/$1"
  local log="$root/.pmkit-worktrees/$id.log"
  if [ -d "docs/work/$id" ] || [ -e "$wt" ] || [ -n "$(git branch -a --list "*/$id-*" "pmkit-prepare/$id")" ]; then echo "ticket $id: already started, skipped"; return 0; fi
  mkdir -p "$root/.pmkit-worktrees"
  git fetch -q origin "$base" 2>/dev/null || true
  local start="origin/$base"; git rev-parse -q --verify "$start" >/dev/null || start="$base"
  # A neutral branch name: the agent renames it to feature/ or bugfix/ once it has read the ticket.
  git worktree add -q -b "pmkit-prepare/$id" "$wt" "$start"
  local prompt="Read .agents/skills/pm-auto/SKILL.md and follow it for ticket $id with --prepare: phase A only, nobody is present. First rename this branch to feature/$id-<short-desc> or bugfix/$id-<short-desc> as the ticket requires. Write documents only, pass no stage, change no app code, commit the work folder with PMKIT_GATE unset, do not push."
  ( cd "$wt"
    if [ -n "${PMKIT_AGENT_CMD:-}" ]; then $PMKIT_AGENT_CMD "$prompt"
    else env -u ANTHROPIC_API_KEY claude -p "$prompt" --permission-mode acceptEdits; fi
  ) > "$log" 2>&1 && echo "ticket $id: prepared in $wt ($(git -C "$wt" rev-parse --abbrev-ref HEAD))" \
    || echo "ticket $id: run failed, see $log"
}

if [ "$arg" = "queue" ]; then
  ids="$(python3 .devkit/bin/pmkit queue | python3 -c 'import json,sys;print(" ".join(str(i["id"]) for i in json.load(sys.stdin)))')"
  [ -n "$ids" ] || { echo "queue: nothing waiting"; exit 0; }
  for id in $ids; do run_one "$id"; done
else run_one "$arg"; fi
echo "Next, with the developer present: cd into the worktree (or check out its branch) and run pm-auto."

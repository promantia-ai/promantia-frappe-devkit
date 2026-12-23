#!/usr/bin/env bash
# Promantia Frappe dev kit installer. Safe to run again: it updates the kit's own files and never
# overwrites project files (AGENTS.md, CLAUDE.md, docs/, settings) unless --force is given.
set -euo pipefail

KIT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/kit"
SKILLS_REPO="https://github.com/promantia-ltd/frappe-promantia-skills.git"
SKILLS_REF=""; SKILLS_DIR=""; ALL_SKILLS=0; COPY=0; FORCE=0; MAIN=""; TARGETS=()
DEFAULT_SKILLS="promantia-frappe-standards frappe-code-review frappe-app-dev fix-issue ship-it resolve-backport-conflicts technical-writing code-style"

usage() { cat <<U
Usage: install.sh <path to the app repository> [<more apps> ...] [options]
  --main <app>          optional: this app holds one docs/PRODUCT.md for all of them. Without it, each app has its own
  --skills-dir <path>   use a local checkout of frappe-promantia-skills (offline)
  --skills-repo <url>   skills repository (default: $SKILLS_REPO)
  --skills-ref <ref>    branch, tag or commit of the skills repository to pin
  --all-skills          install every skill in the repository, not only the core set
  --copy                copy skills into .claude/skills instead of linking (use on Windows)
  --force               overwrite AGENTS.md, CLAUDE.md, settings and docs with the kit's versions
U
exit "${1:-0}"; }

while [ $# -gt 0 ]; do case "$1" in
  --skills-dir) SKILLS_DIR="$2"; shift 2;; --skills-repo) SKILLS_REPO="$2"; shift 2;;
  --skills-ref) SKILLS_REF="$2"; shift 2;; --all-skills) ALL_SKILLS=1; shift;;
  --main) MAIN="$(basename "$2")"; shift 2;;
  --copy) COPY=1; shift;; --force) FORCE=1; shift;; -h|--help) usage;;
  -*) echo "unknown option $1" >&2; usage 1;; *) TARGETS+=("$1"); shift;;
esac; done
[ "${#TARGETS[@]}" -gt 0 ] || usage 1
# Look at every folder before the first one is changed.
for i in "${!TARGETS[@]}"; do
  t="$(cd "${TARGETS[$i]}" && pwd)"; TARGETS[$i]="$t"
  git -C "$t" rev-parse --show-toplevel >/dev/null 2>&1 || { echo "error: $t is not a git repository. Give the folder of the app: ~/frappe-bench/apps/<app>" >&2; exit 1; }
  [ "$(git -C "$t" rev-parse --show-toplevel)" = "$t" ] || { echo "error: $t: pass the repository root" >&2; exit 1; }
  [ -z "$MAIN" ] || [ -d "$(dirname "$t")/$MAIN" ] || { echo "error: the main app $MAIN is not next to $t" >&2; exit 1; }
done
TARGET="${TARGETS[0]}"
if [ "${#TARGETS[@]}" -gt 1 ]; then
  OPTS=(--skills-repo "$SKILLS_REPO")
  [ -z "$MAIN" ] || OPTS+=(--main "$MAIN")
  [ -z "$SKILLS_DIR" ] || OPTS+=(--skills-dir "$(cd "$SKILLS_DIR" && pwd)")
  [ -z "$SKILLS_REF" ] || OPTS+=(--skills-ref "$SKILLS_REF")
  [ "$ALL_SKILLS" -eq 0 ] || OPTS+=(--all-skills)
  [ "$COPY" -eq 0 ] || OPTS+=(--copy)
  [ "$FORCE" -eq 0 ] || OPTS+=(--force)
  for t in "${TARGETS[@]}"; do printf '\n######## %s\n' "$(basename "$t")"; bash "${BASH_SOURCE[0]}" "$t" "${OPTS[@]}"; done
  if [ -n "$MAIN" ]; then printf '\n%s holds docs/PRODUCT.md for these apps. Run pm-setup there first, then in the other apps.\n' "$MAIN"
  else printf '\nRun pm-setup once in each app.\n'; fi
  exit 0
fi
ls "$TARGET"/*/hooks.py >/dev/null 2>&1 || echo "warning: no <app>/hooks.py found; is this a Frappe app repository?"
cd "$TARGET"
say() { printf '  %-8s %s\n' "$1" "$2"; }

echo "== Kit files"
# Kit-owned: always replaced.
mkdir -p .devkit
for d in bin hooks templates; do rm -rf ".devkit/$d"; cp -R "$KIT_DIR/.devkit/$d" ".devkit/$d"; done
cp "$KIT_DIR/.devkit/VERSION" .devkit/VERSION
chmod +x .devkit/bin/pmkit .devkit/hooks/*
say updated ".devkit/ (pmkit, hooks, templates) v$(cat .devkit/VERSION)"
git config pmkit.kit "$(dirname "$KIT_DIR")"  # only in this clone: pm-update finds the kit with it

# Project-owned: created once.
keep() { # keep <kit path> <target path>
  if [ -e "$2" ] && [ "$FORCE" -eq 0 ]; then say kept "$2"; return 1; fi
  mkdir -p "$(dirname "$2")"; cp -R "$KIT_DIR/$1" "$2"; say created "$2"
}
keep .devkit/config.json .devkit/config.json || true
if [ -n "$MAIN" ]; then
  python3 - "$MAIN" "$(basename "$TARGET")" <<'PY'
import json, pathlib, sys
f = pathlib.Path(".devkit/config.json"); c = json.loads(f.read_text())
c.pop("main_app", None)
if sys.argv[1] != sys.argv[2]:
	c["main_app"] = sys.argv[1]
f.write_text(json.dumps(c, indent=2) + "\n")
PY
  say "main app" "$MAIN"
  if [ "$MAIN" != "$(basename "$TARGET")" ]; then
    if [ ! -f docs/PRODUCT.md ]; then
      mkdir -p docs
      printf '# Product\n\nThe description of this project is in its main app: `../%s/docs/PRODUCT.md` (seen from the folder of this app). Read it there and change it there.\n' "$MAIN" > docs/PRODUCT.md
      say created "docs/PRODUCT.md (points to $MAIN)"
    elif ! grep -q "main app: \`../$MAIN/" docs/PRODUCT.md; then
      say action "docs/PRODUCT.md has its own text, but the checks now read the one in $MAIN: move the facts there (pm-setup helps), then leave one line here: 'main app: \`../$MAIN/docs/PRODUCT.md\`'"
    fi
  fi
fi
keep AGENTS.md AGENTS.md || true
if keep CLAUDE.md CLAUDE.md; then :; elif ! grep -q '@AGENTS.md' CLAUDE.md; then
  say action "CLAUDE.md exists: add the line '@AGENTS.md' to it and move shared rules into AGENTS.md"
fi
if ! keep .claude/settings.json .claude/settings.json; then
  cp "$KIT_DIR/.claude/settings.json" .claude/settings.pmkit.json  # compared below, when its values are filled in
fi
for f in docs/PRODUCT.md docs/ARCHITECTURE.md docs/TESTING.md docs/DECISIONS/README.md docs/work/README.md \
         docs/context/README.md docs/context/CUSTOMISATIONS.md docs/context/INTEGRATIONS.md docs/context/ENVIRONMENTS.md docs/context/LESSONS.md \
         .github/workflows/pmkit-gate.yml .github/workflows/pmkit-release-checks.yml; do keep "$f" "$f" || true; done
keep .mcp.json .mcp.json || say action "add the playwright server from $KIT_DIR/.mcp.json to your .mcp.json"
keep .codex/config.toml .codex/config.toml || say action "add [mcp_servers.playwright] from $KIT_DIR/.codex/config.toml to .codex/config.toml"
keep mcp/antigravity.mcp_config.json .agents/mcp_config.json || say action "add the playwright server from $KIT_DIR/mcp/antigravity.mcp_config.json to .agents/mcp_config.json"
if [ -d e2e ] && [ ! -f e2e/seed/seed.mjs ]; then mkdir -p e2e/seed; cp "$KIT_DIR"/e2e/seed/* e2e/seed/; say created "e2e/seed/ (add \"seed\": \"node seed/seed.mjs\" to e2e/package.json scripts)"; fi
touch .gitignore
[ -z "$(tail -c1 .gitignore)" ] || echo >> .gitignore  # no final newline: the first entry would join the last line
for line in "docs/.obsidian/" "docs/work/INDEX.md" ".claude/settings.local.json" ".pmkit-worktrees/"; do grep -qxF "$line" .gitignore || echo "$line" >> .gitignore; done
[ -d e2e ] && say kept "e2e/" || { cp -R "$KIT_DIR/e2e" e2e; say created "e2e/ (Playwright scaffold)"; }
if [ "$(python3 .devkit/bin/pmkit pr-template)" = ".devkit/templates/pr-body.md" ]; then keep .github/pull_request_template.md .github/pull_request_template.md || true
else say kept "PR template: $(python3 .devkit/bin/pmkit pr-template)"; fi
[ -f CHANGELOG.md ] || { printf '# Changelog\n\nThe format follows Keep a Changelog.\n\n## [Unreleased]\n' > CHANGELOG.md; say created "CHANGELOG.md (GIT-12)"; }

echo "== Skills"
mkdir -p .agents/skills .agents/workflows .claude/skills
for s in "$KIT_DIR"/skills/pm-*; do n=$(basename "$s"); rm -rf ".agents/skills/$n"; cp -R "$s" ".agents/skills/$n"; done
say updated "$(ls -d "$KIT_DIR"/skills/pm-* | wc -l | tr -d " ") workflow skills (pm-*) in .agents/skills/"

TMP=""
if [ -z "$SKILLS_DIR" ]; then
  TMP="$(mktemp -d)"
  if git clone -q --depth 1 ${SKILLS_REF:+--branch "$SKILLS_REF"} "$SKILLS_REPO" "$TMP/skills" 2>/dev/null; then SKILLS_DIR="$TMP/skills"
  else say WARNING "could not clone $SKILLS_REPO (private repo or no network). Run again with --skills-dir <local checkout>."; fi
fi
if [ -n "$SKILLS_DIR" ]; then
  [ -d "$SKILLS_DIR/skills" ] && SRC="$SKILLS_DIR/skills" || SRC="$SKILLS_DIR"
  [ "$ALL_SKILLS" -eq 1 ] && LIST="$(ls "$SRC")" || LIST="$DEFAULT_SKILLS"
  for n in $LIST; do
    if [ -f "$SRC/$n/SKILL.md" ]; then rm -rf ".agents/skills/$n"; cp -R "$SRC/$n" ".agents/skills/$n"; say installed "$n"
    else say missing "$n (not in the skills repository)"; fi
  done
  git -C "$SKILLS_DIR" rev-parse HEAD > .agents/skills/.promantia-skills-commit 2>/dev/null || true
fi
[ -n "$TMP" ] && rm -rf "$TMP"

# Claude Code reads .claude/skills; Codex and Antigravity read .agents/skills.
for s in .agents/skills/*/; do n=$(basename "$s"); rm -rf ".claude/skills/$n"
  if [ "$COPY" -eq 1 ]; then cp -R "$s" ".claude/skills/$n"; else ln -s "../../.agents/skills/$n" ".claude/skills/$n"; fi
done
say linked ".claude/skills -> .agents/skills ($([ "$COPY" -eq 1 ] && echo copies || echo symlinks))"

mkdir -p .claude/agents; cp "$KIT_DIR"/.claude/agents/pm-*.md .claude/agents/
say updated ".claude/agents/pm-*.md (opus: analysis and review, sonnet: development)"

# Antigravity slash commands.
for s in .agents/skills/pm-*/; do n=$(basename "$s")
  desc=$(sed -n 's/^description: //p' "$s/SKILL.md" | cut -c1-200)
  printf -- '---\ndescription: %s\n---\n\nRead `.agents/skills/%s/SKILL.md` and follow it exactly. The text after the command is its argument.\n' "$desc" "$n" > ".agents/workflows/$n.md"
done
say created ".agents/workflows/pm-*.md (Antigravity slash commands)"

echo "== Detected values"
python3 - <<'PY'
import json, re, subprocess, pathlib
info = json.loads(subprocess.run(["python3", ".devkit/bin/pmkit", "detect"], capture_output=True, text=True).stdout)
apps = info.get("apps", {})
ver = lambda a: (apps.get(a) or {}).get("version")
others = ", ".join(f"{k} {v['version']}" for k, v in apps.items() if k not in ("frappe", "erpnext")) or None
vals = {
	"APP_NAME": info.get("app"), "BENCH_PATH": info.get("bench"), "FRAPPE_VERSION": ver("frappe"), "ERPNEXT_VERSION": ver("erpnext"),
	"OTHER_APPS": others, "FRAPPE_RANGE": info.get("frappe_range"), "PY_VERSION": info.get("python"),
	"NODE_VERSION": (info.get("node") or "").lstrip("v") or None, "REPO_NAME": pathlib.Path(info["repo"]).name,
	"VERSION_BRANCHES": (apps.get("frappe") or {}).get("branch"),
}
for f in ("AGENTS.md", ".devkit/config.json", ".claude/settings.json", ".claude/settings.pmkit.json"):
	p = pathlib.Path(f)
	if not p.exists():
		continue
	s = p.read_text()
	for k, v in vals.items():
		if v:
			s = s.replace("{{%s}}" % k, str(v))
	p.write_text(s)
new, own = pathlib.Path(".claude/settings.pmkit.json"), pathlib.Path(".claude/settings.json")
if new.exists():
	site = json.loads(pathlib.Path(".devkit/config.json").read_text()).get("dev_site") or "{{SITE}}"
	def entries(p):
		d = json.loads(p.read_text().replace("{{SITE}}", site))
		return {(k, x) for k, v in d.get("permissions", {}).items() if isinstance(v, list) for x in v} | {(e, h.get("command")) for e, v in d.get("hooks", {}).items() for m in v for h in m.get("hooks", [])}
	try:
		complete = entries(new) <= entries(own)
	except (ValueError, AttributeError, TypeError):
		complete = False
	if complete:
		new.unlink()
		print("  ok       .claude/settings.json has all rules of the kit")
	else:
		print("  action   merge .claude/settings.pmkit.json (permissions + hooks) into .claude/settings.json, then delete it")
for k, v in vals.items():
	print(f"  {k:16} {v or '(not detected - pm-setup will ask)'}")
print(f"  {'sites':16} {', '.join(info.get('sites') or []) or '(none found)'}  <- pm-setup asks which one is your development site")
left = sorted(set(re.findall(r"\{\{([A-Z_]+)\}\}", pathlib.Path("AGENTS.md").read_text())))
if left:
	print("  still to fill in AGENTS.md:", ", ".join(left))
PY

echo "== Generated context"
python3 .devkit/bin/pmkit context refresh 2>&1 | sed 's/^/  /'
if [ -f AGENTS.md ] && ! grep -q 'docs/context/' AGENTS.md; then
  say action "AGENTS.md is from an older kit: copy the 'How work moves' and 'Project context' sections from $KIT_DIR/AGENTS.md"
elif [ -f AGENTS.md ] && ! grep -q 'docs/spec/' AGENTS.md; then
  say action "AGENTS.md does not know pm-spec yet: copy the lines with 'spec' (Commands, How work moves, Project context) and the 'Smallest complete change' rule from $KIT_DIR/AGENTS.md"
fi

if [ -f AGENTS.md ] && ! grep -q 'three yeses' AGENTS.md; then
  say action "AGENTS.md still has the old flow (each command typed, pm-grill required, approval by the lead), and it wins over the commands: replace its section 'How work moves' with the one in $KIT_DIR/AGENTS.md"
fi

echo "== Commit gate"
HOOKS="$KIT_DIR/.devkit/templates/pre-commit-hooks.yaml"
if [ ! -f .pre-commit-config.yaml ] && command -v pre-commit >/dev/null; then
  APP="$(python3 .devkit/bin/pmkit detect | python3 -c 'import json,sys; print(json.load(sys.stdin)["app"] or "")')"
  sed "s/{{APP_NAME}}/$APP/g" "$KIT_DIR/.pre-commit-config.yaml" > .pre-commit-config.yaml
  say created ".pre-commit-config.yaml (Frappe's own template + the kit's hooks)"
  pre-commit install >/dev/null && say installed "the hooks in this clone"
fi
if [ -f .pre-commit-config.yaml ]; then
  MISSING=""; for h in pmkit-gate frappe-semgrep claude-review; do grep -q "id: $h" .pre-commit-config.yaml || MISSING="$MISSING $h"; done
  if [ -z "$MISSING" ]; then say ok "the kit's hooks are in .pre-commit-config.yaml"
  else say action "missing in .pre-commit-config.yaml:$MISSING. Add them from this block under 'repos:' (last, in this order):"; cat "$HOOKS"; fi
  grep -q '^exclude:.*devkit' .pre-commit-config.yaml || say action "keep the app's linters off the kit's files: add |^\\.(devkit|agents|claude)/|^e2e/ to the top-level 'exclude:' pattern in .pre-commit-config.yaml"
  grep -qs pre-commit "$(git rev-parse --git-path hooks/pre-commit)" || say action "run 'pre-commit install': until then no commit check runs in this clone"
elif [ ! -e .git/hooks/pre-commit ] || grep -q "\.devkit" .git/hooks/pre-commit; then
  printf '#!/usr/bin/env bash\nexec "$(git rev-parse --show-toplevel)/.devkit/hooks/git_pre_commit.sh"\n' > .git/hooks/pre-commit; chmod +x .git/hooks/pre-commit
  say installed ".git/hooks/pre-commit (local to this clone: each developer runs install.sh once)"
else say action "a pre-commit hook exists; call .devkit/hooks/git_pre_commit.sh from it"; fi

HIDDEN="$(git check-ignore .agents/skills/pm-req/SKILL.md .claude/settings.json AGENTS.md docs/PRODUCT.md .devkit/bin/pmkit 2>/dev/null | tr '\n' ' ' || true)"
[ -z "$HIDDEN" ] || say action "a gitignore rule hides kit files ($HIDDEN...). Teammates and CI will not get them unless you change the rule or use: git add -f AGENTS.md CLAUDE.md .agents .claude/settings.json .claude/skills docs"

cat <<N

Done. Next:
  1. Open the repository in your AI tool and run:  pm-setup      (Claude: /pm-setup, Codex: \$pm-setup, Antigravity: /pm-setup)
  2. Redmine key, outside the repo:  mkdir -p ~/.config/pmkit && touch ~/.config/pmkit/redmine_api_key && chmod 600 ~/.config/pmkit/redmine_api_key && nano ~/.config/pmkit/redmine_api_key
  3. Playwright:  cd e2e && npm install && npx playwright install chromium && cp .env.example .env
  4. Commit the kit:  git checkout -b feature/<ticket>-add-dev-kit && git add -A && git commit -m "chore: add Promantia Frappe dev kit"
  5. Make "pmkit gate" a required status check on develop, preprod and master (GitHub branch protection).
  6. Check this machine:  pm-setup does it at the end, and you can run it again
  7. Test data:  pm-seed      An app you did not write:  pm-audit quick
  8. Audit the whole app, plan and estimate the fixes, then let the AI do them:  pm-audit-fix
  9. First ticket:  pm-req <redmine id or link>      (small change: pm-fast <redmine id>)
  10. An app built by hand so far:  pm-adopt
  Later, AI-driven:  pm-auto <redmine id>   (after a few guided tickets)
  Later, a new version of the kit:  pm-update
  Optional, Obsidian users:  ask pm-setup to link the docs into your vault
N

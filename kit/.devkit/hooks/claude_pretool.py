#!/usr/bin/env python3
"""Claude Code PreToolUse hook. Exit 2 blocks the call and shows the message to the agent.

Bash: blocks destructive bench commands, every site but the project's own dev site, and direct pushes (WK-01, GIT-09).
Edit/Write: blocks app code changes until the ticket's plan is approved.
"""
import json, os, re, subprocess, sys
from pathlib import Path

data = json.load(sys.stdin)
tool = data.get("tool_name", "")
inp = data.get("tool_input", {})
root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or ".").resolve()
cfg_file = root / ".devkit" / "config.json"
cfg = json.loads(cfg_file.read_text()) if cfg_file.exists() else {}


def block(msg):
	print(f"BLOCKED by the dev kit: {msg}", file=sys.stderr)
	sys.exit(2)


if tool == "Bash":
	cmd = inp.get("command", "")
	rules = [
		(r"\bbench\b.*\b(drop-site|reinstall|restore|destroy-all-sessions)\b", "this bench command destroys data. Ask the developer to run it (WK-01)."),
		(r"\b(bench|pilot)\b.*--force\b", "--force needs the developer's approval; ask them to run it (WK-01)."),
		(r"--site[ =]all\b", "never use --site all; pass one site name."),
		(r"\b(DROP|TRUNCATE)\s+(TABLE|DATABASE)\b", "DROP/TRUNCATE is not allowed from the agent."),
		(r"\bgit\s+push\b.*\b(develop|preprod|master|main)\b", "no direct pushes to protected branches; open a pull request (GIT-09)."),
		(r"\bgit\s+(commit|push)\b.*--no-verify\b", "--no-verify skips the gates; fix the cause instead."),
		(r"\bgit\s+push\b.*(--force\b|-f\b)", "no force pushes."),
		(r"\bSKIP=\S*.*\bgit\s+commit\b", "only the developer may skip a commit check. Fix the finding, or explain why it is wrong and let them decide."),
	]
	for pat, msg in rules:
		if re.search(pat, cmd, flags=re.I):
			block(msg)
	line = cmd.replace("\\\n", " ")
	# Without --app, run-tests also runs the test preparation of ERPNext, which deletes every Item Price of the site.
	if re.search(r"\bbench\b[^\n;|&]*--site[^\n;|&]*\brun-tests\b(?![^\n;|&]*--(app|skip-before-tests)\b)", line):
		block(f"add --app {cfg.get('app') or '<app>'} to run-tests. Without it, ERPNext's own test setup runs too and deletes all item prices on the site.")
	known = [s for s in (cfg.get("dev_site"), cfg.get("test_site")) if s and "{{" not in s]
	for site in re.findall(r"\b(?:bench|pilot)\b[^\n;|&]*?--site[ =]+[\"']?([\w.$][\w.${}-]*)", line):
		if known and site not in known:
			block(f"'{site}' is not the development site of this project ({', '.join(known)}). Nothing runs on another site from here (WK-01). Write the name of the site in full.")
	for site in cfg.get("prod_sites", []):
		if site and site in cmd:
			block(f"'{site}' is a production site. Nothing runs on production from here (WK-01).")
	sys.exit(0)

if tool in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
	if os.environ.get("PMKIT_GATE") == "off":
		sys.exit(0)
	path = Path(inp.get("file_path") or inp.get("notebook_path") or "")
	# A ticket can change several apps: a file in another app with the kit passes that app's own gate.
	root = next((p for p in path.resolve().parents if (p / ".devkit/bin/pmkit").is_file()), root)
	try:
		rel = path.resolve().relative_to(root).as_posix()
	except ValueError:
		if any(part in ("frappe", "erpnext") for part in path.parts) and "apps" in path.parts:
			block("never edit Frappe or ERPNext core; use a hook, mixin or override in the custom app (CUS-11).")
		sys.exit(0)
	if re.search(r"(^|/)(site_config\.json|\.env[^/]*)$", rel) and not rel.endswith((".example", ".sample", ".template")):
		block("site_config.json and .env files are never edited or committed (FMT-05).")
	# Kit files and seed data need no ticket. Keep in step with git_pre_commit.sh.
	non_code = ("docs/", ".devkit/", ".claude/", ".agents/", ".github/", "CHANGELOG.md", "AGENTS.md", "CLAUDE.md", "README.md", ".gitignore", ".mcp.json", ".codex/",
		".pre-commit-config.yaml", "e2e/seed/", "e2e/helpers/frappe.ts", "e2e/package.json", "e2e/package-lock.json", "e2e/playwright.config.ts", "e2e/.env.example", "e2e/.gitignore", "e2e/tests/_example.spec.ts")
	if rel.startswith(non_code) or rel in non_code:
		sys.exit(0)
	r = subprocess.run([sys.executable, str(root / ".devkit/bin/pmkit"), "check", "code"], capture_output=True, text=True, cwd=root)
	if r.returncode:
		block(
			f"{r.stderr.strip()}\nCode changes start only after the requirement is confirmed and the plan is approved. "
			"Next step: run `python3 .devkit/bin/pmkit status`, then the missing command "
			"(or run `python3 .devkit/bin/pmkit next`). Do not look for a way around this gate."
		)
sys.exit(0)

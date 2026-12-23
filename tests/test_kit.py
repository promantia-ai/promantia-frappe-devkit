#!/usr/bin/env python3
"""Offline self-check of the kit's own logic, in a temporary repository. Run: python3 tests/test_kit.py"""
import csv, http.server, threading
import json, os, re, stat, subprocess, sys, tempfile, unittest
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent / "kit"


def part(step, n):
	return {"step": step, "task": f"t-{step}", "description": "d | e", "lines": 50, "output_tokens": n, "basis": "b"}


class Kit(unittest.TestCase):
	def setUp(self):
		self.tmp = tempfile.TemporaryDirectory()
		self.r = Path(self.tmp.name) / "repo"
		self.bin = Path(self.tmp.name) / "bin"
		(self.r / "app/api").mkdir(parents=True)
		self.bin.mkdir()
		subprocess.run(["cp", "-R", str(KIT / ".devkit"), str(self.r)], check=True)
		(self.r / ".devkit/config.json").write_text('{"base_branch": "develop"}')
		(self.r / "app/hooks.py").write_text('app_name = "app"\n')
		for n in "abc":
			(self.r / f"app/api/{n}.py").write_text("x = 1\n")
		self.env = {**os.environ, "PATH": f"{self.bin}:{os.environ['PATH']}", "PYTHONDONTWRITEBYTECODE": "1",
			"GIT_CONFIG_GLOBAL": "/dev/null", "XDG_CONFIG_HOME": self.tmp.name, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}
		for k in ("PMKIT_BRANCH", "GITHUB_HEAD_REF", "PMKIT_GATE"):
			self.env.pop(k, None)
		(self.r / "docs").mkdir()
		(self.r / "docs/PRODUCT.md").write_text("".join(f"## {h}\nText.\n" for h in ("What the app is for", "Users and roles", "Main business flows", "Business rules that must never break", "Customisations")))
		(self.r / "docs/context").mkdir()
		(self.r / "docs/context/SITE-CUSTOMISATIONS.md").write_text("| Commit: 0\n")
		self.git("init", "-q", "-b", "develop")
		self.commit()

	def tearDown(self):
		self.tmp.cleanup()

	def run_(self, *cmd, rc=0):
		p = subprocess.run(cmd, cwd=self.r, env=self.env, capture_output=True, text=True)
		self.assertEqual(p.returncode, rc, f"{cmd}\n{p.stdout}{p.stderr}")
		return p.stdout + p.stderr

	def git(self, *a):
		return self.run_("git", *a)

	def commit(self):
		self.git("add", "-A")
		self.git("commit", "-qm", "c", "--allow-empty")

	def pmkit(self, *a, rc=0):
		return self.run_(sys.executable, ".devkit/bin/pmkit", *a, rc=rc)

	def claude(self, body):
		f = self.bin / "claude"
		f.write_text(f"#!/bin/sh\ncat >/dev/null\n{body}\n")
		f.chmod(f.stat().st_mode | stat.S_IEXEC)

	def review(self, rc=0):
		return self.run_(sys.executable, ".devkit/hooks/claude_review.py", rc=rc)

	def findings(self, *blocking):
		f = [{"blocking": b, "file": "app/api/a.py", "line": 1, "problem": "p", "fix": "f"} for b in blocking]
		self.claude("echo '" + json.dumps({"is_error": False, "result": "", "structured_output": {"findings": f}}) + "'")

	def test_optional_skills(self):
		home = Path(self.tmp.name) / "home"
		self.env["HOME"] = str(home)
		self.assertIn("superpowers (not installed), ponytail (not installed)", self.pmkit("doctor"))
		path, self.env["PATH"] = self.env["PATH"], f"{self.bin}:/usr/bin:/bin"
		self.assertRegex(self.pmkit("doctor"), r"\[[x ]\] pipx ")  # named only while one of its tools is missing
		for t in ("pipx", "pre-commit", "semgrep", "pip-audit", "ruff"):
			(self.bin / t).write_text("#!/bin/sh\n")
			(self.bin / t).chmod(0o755)
		self.assertNotIn("] pipx ", self.pmkit("doctor"))
		self.env["PATH"] = path
		(home / ".claude/plugins/cache/market/superpowers").mkdir(parents=True)
		(self.r / ".agents/skills/ponytail").mkdir(parents=True)
		self.assertIn("superpowers (found), ponytail (found), diagram-design (not installed)", self.pmkit("doctor"))

	def test_spec(self):
		(self.r / "app/api/a.py").write_text("import frappe\n@frappe.whitelist()\ndef pay(x):\n\tpass\n\ndef nightly():\n\tpass\n")
		(self.r / "app/hooks.py").write_text('app_name = "app"\nscheduler_events = {"daily": ["app.api.a.nightly"]}\n')
		d = self.r / "app/m/doctype/bill"
		d.mkdir(parents=True)
		(d / "bill.json").write_text('{"doctype": "DocType", "name": "Bill"}')
		self.assertIn("0 of 3 parts", self.pmkit("spec"))
		spec = self.r / "docs/spec/pay.md"
		spec.parent.mkdir(parents=True)
		entry = "# Pay\n\n| PAY-01 | Pay |\n\n## PAY-01 Pay a bill\n**Review:** {}\n**Who and when:** x\n**What happens:** x\n**Rules:**\n- one\n**Messages:** none\n**When it fails:** x\n**Settings:** none\n**Test:** none\n**Code:** `app/api/a.py::{}`\n**Covers:** `app.api.a.pay`, `DocType Bill`{}\n"
		spec.write_text(entry.format("Correct", "gone", ", `app.api.a.old`"))
		out = self.pmkit("spec", rc=2)
		for text in ("Review must be", "app/api/a.py has no gone", "the app has no 'app.api.a.old'"):
			self.assertIn(text, out)
		spec.write_text(entry.format("Correct - Asha, 2026-12-22", "pay", ""))
		self.assertIn("2 of 3 parts", self.pmkit("spec"))
		self.assertIn("no second reading yet", self.pmkit("spec"))
		self.assertIn("1 parts with 'night'", self.pmkit("spec", "night"))
		good = spec.read_text()
		spec.write_text(good.replace("**Test:** none", "**Test:** test_gone.py").replace("- one", "- <condition and result>").replace("| PAY-01", "| PAY-02"))
		out = self.pmkit("spec", rc=2)
		for text in ("test test_gone.py does not exist", "Rules is missing, empty or still", "differ: PAY-01, PAY-02"):
			self.assertIn(text, out)
		spec.write_text(good)

		# a ticket that changes code named in the spec has to say what happened to the spec
		self.pmkit("context", "refresh")
		self.commit()
		self.git("checkout", "-qb", "feature/7-x")
		self.pmkit("start", "7", "--lane", "fast")
		for stage in ("requirement", "plan_approved"):
			self.pmkit("waive", stage, "--by", "Lead", "--reason", "test")
		src = self.r / "app/api/a.py"
		old = src.read_text().replace("(x)", "(x, y=1)")
		src.write_text(old + "\n@frappe.whitelist()\ndef refund():\n\tpass\n")
		rep = self.r / "docs/work/7/06-test-report.md"
		def verify(text, rc):
			rep.write_text("PRODUCT.md: no change, because no rule changed\n" + text)
			self.commit()
			return self.pmkit("pass", "verified", rc=rc)
		self.pmkit("pass", "developed")
		self.assertIn("'app.api.a.refund' is new", verify("", 2))  # nightly is older and stays allowed
		src.write_text(old)
		self.commit()
		self.pmkit("pass", "developed")
		self.assertIn("described in PAY-01", verify("", 2))
		self.assertIn("does not change docs/spec/", verify("Spec: updated PAY-01\n", 2))
		spec.write_text(entry.format("changed in 7, not reviewed", "pay", ""))
		verify("Spec: updated PAY-01\n", 0)

	def edit(self, path, rc):
		inp = json.dumps({"tool_name": "Edit", "tool_input": {"file_path": str(self.r / path)}})
		p = subprocess.run([sys.executable, ".devkit/hooks/claude_pretool.py"], cwd=self.r, env={**self.env, "CLAUDE_PROJECT_DIR": str(self.r)}, input=inp, capture_output=True, text=True)
		self.assertEqual(p.returncode, rc, f"{path}\n{p.stderr}")

	def test_only_the_development_site(self):
		"""One site is enough: every other one is refused, and tests never start ERPNext's own test setup."""
		def bash(cmd, rc, say=""):
			p = subprocess.run([sys.executable, ".devkit/hooks/claude_pretool.py"], cwd=self.r, env={**self.env, "CLAUDE_PROJECT_DIR": str(self.r)},
				input=json.dumps({"tool_name": "Bash", "tool_input": {"command": cmd}}), capture_output=True, text=True)
			self.assertEqual(p.returncode, rc, f"{cmd}\n{p.stderr}")
			self.assertIn(say, p.stderr)
		cfg = self.r / ".devkit/config.json"
		bash("bench --site any.local migrate", 0)  # before pm-setup no site is known
		cfg.write_text('{"app": "app", "dev_site": "dev.local", "test_site": ""}')
		for ok in ("bench --site dev.local migrate", "bench --site=dev.local run-tests --app app --doctype X", "cd x && bench --site 'dev.local' clear-cache",
			"bench version", "echo 'bench --site <site> migrate'", "bench --site dev.local run-tests \\\n --app app", "pmkit sql --site other 'select 1'"):
			bash(ok, 0)
		for bad in ("bench --site erp.client.com migrate", 'bench --site "erp.client.com" console', "bench --site dev.local migrate && bench --site erp.client.com migrate",
			"bench --verbose --site=erp.client.com migrate", "bench --site $S migrate", "bench --site dev.local.client.com migrate"):
			bash(bad, 2, "is not the development site")
		for bad in ("bench --site dev.local run-tests --doctype X", "bench --site dev.local run-tests --module a.b; echo --app"):
			bash(bad, 2, "add --app app")
		cfg.write_text('{"app": "app", "dev_site": "dev.local", "test_site": "t.local", "prod_sites": ["erp.client.com"]}')
		bash("bench --site t.local run-tests --app app", 0)
		bash("ssh erp.client.com ls", 2, "is a production site")

	def test_kit_files_need_no_ticket(self):
		"""What install.sh and pm-seed write passes the edit, commit and server checks; code and a ticket's own tests do not."""
		def commit(path, rc):
			f = self.r / path
			f.parent.mkdir(parents=True, exist_ok=True)
			f.write_text("changed\n")
			self.git("add", "-f", path)
			self.run_("bash", ".devkit/hooks/git_pre_commit.sh", rc=rc)

		self.git("checkout", "-qb", "feature/7-add-dev-kit")
		scaffold = [f"e2e/{f.relative_to(KIT / 'e2e')}" for f in (KIT / "e2e").rglob("*") if f.is_file() and "node_modules" not in f.parts]
		self.assertIn("e2e/seed/seed.mjs", scaffold)
		for f in (*scaffold, "e2e/package-lock.json", "e2e/seed/seed.json", ".pre-commit-config.yaml"):
			self.edit(f, 0)
			commit(f, 0)
		self.commit()
		self.assertIn("ticket gates do not apply", self.pmkit("ci"))
		for f in ("app/api/a.py", "e2e/tests/7.spec.ts", "sub/.pre-commit-config.yaml"):
			self.edit(f, 2)
			commit(f, 1)
			self.git("rm", "-qf", "--cached", f)
		self.edit("e2e/.env", 2)
		self.edit("e2e/seed/.env", 2)
		self.git("add", "-A")
		self.git("commit", "-qm", "c")
		self.pmkit("ci", rc=1)

	def test_claude_review(self):
		self.findings(True)
		self.assertEqual(self.review(), "")  # nothing staged
		(self.r / "app/api/a.py").write_text("x = 2\n")
		self.git("add", "-A")
		self.assertIn("1 blocking, 0 notes", self.review(rc=1))
		self.findings(False)
		self.assertIn("0 blocking, 1 notes", self.review())
		for broken in ("exit 1", "echo nonsense", """echo '{"is_error": true, "result": "limit reached"}'"""):
			self.claude(broken)
			self.assertIn("NOT REVIEWED", self.review())
		self.env["PMKIT_REVIEW_TIMEOUT"] = "1"
		self.claude("exec sleep 5")
		self.assertIn("no answer in time", self.review())

	def task(self, n, **kw):
		return {"id": f"AUD-{n}", "title": f"t{n}", "kind": "security", "severity": "High", "findings": ["F-1"], "files": ["app/api/a.py"],
			"problem": "p", "change": "c", "proof": "test", "depends_on": [], "needs_person": None, "check_minutes": 4,
			"parts": [part("analysis", 6000), part("design", 12000), part("1", 12000), part("tests", 12000), part("review", 18000)], **kw}

	def tasks(self, *t):
		d = self.r / "docs/audit/2026-01-01"
		d.mkdir(parents=True, exist_ok=True)
		(d / "scan.json").write_text('{"commit": "abcdef1234567", "counts": {}}')
		f = d / "tasks.json"
		old = json.loads(f.read_text()) if f.exists() else {}
		f.write_text(json.dumps({**old, "tasks": list(t)}))
		return d

	def next(self):
		return json.loads(self.pmkit("audit", "next"))

	def docs(self, ticket, step="| 1 | change it | app/api/a.py | T-1 | |", ac="- AC-1: it works"):
		d = self.r / f"docs/work/{ticket}"
		(d / "01-requirement.md").write_text(f"# Requirement\n{ac}\n")
		(d / "02-solution.md").write_text("## 6. Test plan\n| T-1 | unit | works | AC-1 |\n")
		(d / "03-plan.md").write_text(f"{step}\n\n## Approval\nApproved by: <name> on <date>\n")
		return d

	def estimate(self, ticket, rc=0, **kw):
		e = {"parts": [part("analysis", 6000), part("design", 12000), part("1", 6000), part("tests", 6000), part("review", 12000)], "check_minutes": 6, "check_basis": "timed", **kw}
		(self.r / f"docs/work/{ticket}/estimate.json").write_text(json.dumps(e))
		return self.pmkit("estimate", "--seconds-per-1k", "10", rc=rc)

	def neutral(self, *files):
		"""Documents describe the work, not the tool that did it."""
		for f in files:
			self.assertNotRegex(f.read_text(), r"(?i)\b(AI|agent|claude|opus|sonnet|tokens?)\b", f.name)

	def test_estimate(self):
		self.git("checkout", "-qb", "feature/7-x")
		self.pmkit("start", "7", "--mode", "auto")
		self.docs("7")
		self.assertIn("no estimate", self.pmkit("plan-check", rc=2))
		self.assertIn("plan step 1 has no part", self.estimate("7", rc=2, parts=[]))
		self.assertIn("is too low for 500 lines", self.estimate("7", rc=2, parts=[{**part("1", 900), "lines": 500}]))
		self.assertIn("check_basis", self.estimate("7", rc=2, check_basis=""))
		# 10 s per 1,000 tokens: analysis 1 min, design 2, development 1 + 1 + 2, + 6 min of checks = 10; three rounds of development = 30
		out = self.estimate("7")
		self.assertIn("Total: 0.22 HR** when the first round passes", out)
		self.assertIn("Up to 0.55 HR", out)
		est = (self.r / "docs/work/7/03c-estimate.md").read_text()
		for row in ("| 7.1 | **Analysis**: t-analysis | d / e | 0.02 |", "| 7.2 | **Solution design**: t-design | d / e | 0.03 |", "| 7.3 | **Development** | 4 tasks, listed below | **0.17** |",
			"| 7.3.1 | t-1 | d / e | 0.02 |", "| 7.3.3 | Build, migrate and test run | timed | 0.10 |", "| 7.3.4 | t-review | d / e | 0.03 |"):
			self.assertIn(row, est)
		rows = list(csv.reader((self.r / "docs/work/7/03c-estimate.csv").read_text(encoding="utf-8-sig").splitlines()))
		self.assertEqual(rows[0], ["ID", "Section", "Task", "Description", "Effort (HR)"])
		self.assertAlmostEqual(sum(float(x[4]) for x in rows[1:]), 0.22)
		self.neutral(self.r / "docs/work/7/03c-estimate.md", *(self.r / ".devkit/templates").glob("*.md"))
		self.pmkit("plan-check")
		self.docs("7", step="| 1 | change more | app/api/a.py | T-1 | |")
		self.assertIn("no estimate for this version", self.pmkit("plan-check", rc=2))
		# finished tickets correct it: 20, 25 and 60 real minutes against 10; a guided one has waiting in it and is left out
		for i, (minutes, mode) in enumerate(((20, "auto"), (25, "unattended"), (60, "auto"), (900, "guided"))):
			d = self.r / f"docs/work/9{i}"
			d.mkdir(parents=True)
			at = lambda m: {"at": f"2026-01-0{1 + m // 1440}T{m % 1440 // 60:02}:{m % 60:02}:00+00:00"}
			(d / "state.json").write_text(json.dumps({"ticket": f"9{i}", "mode": mode, "created": "2025-01-01T00:00:00+00:00", "estimate": {"low": 10, "from": "approval"},
				"stages": {"plan_approved": at(0), "understood": at(30), "reviewed": at(30 + minutes)}}))
		self.assertIn("with development corrected by 2.5", self.estimate("7"))

	def approve_review(self, ticket, verdict="APPROVED"):
		v = self.pmkit("plan-check").split()[-1]
		(self.r / f"docs/work/{ticket}/03b-plan-review.md").write_text(f"Reviewed version: {v}\nVerdict: {verdict}\n")

	def audit_review(self, d):
		v = self.pmkit("audit", "plan", "--seconds-per-1k", "10").split()[-1]
		(d / "PLAN-REVIEW.md").write_text(f"Reviewed version: {v}\nVerdict: APPROVED\n")

	def test_plan_review(self):
		self.git("checkout", "-qb", "feature/7-x")
		self.pmkit("start", "7", "--mode", "auto")
		self.assertIn("template text", self.pmkit("plan-check", rc=2))  # untouched templates
		self.docs("7", step="| 1 | change it | | T-2 | |", ac="- AC-1: it works\n- AC-2: and this")
		out = self.pmkit("plan-check", rc=2)
		for gap in ("AC-2 has no test", "T-1 is in no step", "names T-2", "step 1 of 03-plan.md has no files"):
			self.assertIn(gap, out)
		d = self.docs("7")
		self.estimate("7")
		self.pmkit("pass", "requirement", "--by", "Dev")
		self.assertIn("not for this version", self.pmkit("pass", "plan_approved", "--by", "Lead", rc=2))
		self.assertEqual(json.loads(self.pmkit("auto-next"))["skill"], "pm-plan-review")
		self.approve_review("7", "BLOCKED")
		self.assertIn("does not say", self.pmkit("pass", "plan_approved", "--by", "Lead", rc=2))
		self.approve_review("7")
		self.assertEqual(json.loads(self.pmkit("auto-next"))["action"], "ask_human")  # the person still decides
		self.pmkit("pass", "plan_approved", rc=1)
		self.pmkit("pass", "plan_approved", "--by", "Lead")
		plan = d / "03-plan.md"
		plan.write_text(plan.read_text().replace("| |", "| ☑ |").replace("<name> on <date>", "Lead on Monday"))
		self.pmkit("check", "plan_approved")
		plan.write_text(plan.read_text() + "| 2 | one more thing | app/api/b.py | T-1 | |\n")
		self.assertIn("changed after the approval", self.pmkit("check", "plan_approved", rc=2))

	def test_understanding_check_is_optional(self):
		self.git("checkout", "-qb", "feature/7-x")
		self.pmkit("start", "7", "--mode", "auto")
		d = self.docs("7")
		self.assertFalse((d / "04-understanding.md").exists())
		self.estimate("7")
		self.approve_review("7")
		self.pmkit("pass", "requirement", "--by", "Dev")
		self.assertIn("plan_approved", self.pmkit("pass", "understood", "--by", "Dev", rc=2))
		self.pmkit("check", "code", rc=2)
		self.pmkit("pass", "plan_approved", "--by", "Lead")
		self.pmkit("check", "code")  # open without the check
		n = json.loads(self.pmkit("auto-next"))
		self.assertEqual((n["skill"], n["action"]), ("pm-dev", "run"))
		self.assertIn("not done", self.pmkit("status"))
		self.commit()
		self.pmkit("pass", "developed")
		self.pmkit("pass", "understood", rc=2)  # needs the developer's name
		self.pmkit("pass", "understood", "--by", "Dev", "--score", "7/8")
		self.assertIn("done by Dev 7/8", self.pmkit("status"))
		self.assertIn("next is 'verified'", self.pmkit("next"))  # recording it reopens nothing
		self.pmkit("pass", "plan_approved", "--by", "Lead")
		self.assertIn("not done", self.pmkit("status"))  # it was about the earlier plan

	def test_one_command_three_yeses(self):
		"""A normal ticket goes on by itself between the brief, the plan and the push."""
		self.git("checkout", "-qb", "bugfix/7-x")
		self.pmkit("start", "7")
		step = lambda: (lambda n: (n["stage"], n["skill"], n["action"]))(json.loads(self.pmkit("auto-next")))
		self.assertEqual(step(), ("requirement", "pm-req", "ask_human"))
		self.pmkit("pass", "requirement", "--by", "Dev")
		self.assertEqual(step(), ("rca", "pm-rca", "run"))
		self.pmkit("waive", "rca", "--by", "Dev", "--reason", "test")
		self.assertEqual(step(), ("plan_approved", "pm-plan", "run"))
		self.pmkit("waive", "plan_approved", "--by", "Dev", "--reason", "test")
		self.assertEqual(step(), ("developed", "pm-dev", "run"))
		for _ in range(3):
			self.pmkit("attempt", "developed")
		self.assertEqual(step()[2], "stop")
		for s in ("developed", "verified", "reviewed"):
			self.pmkit("waive", s, "--by", "Dev", "--reason", "test")
		self.assertEqual(step(), ("pr", "pm-pr", "ask_human"))

	def test_next_step_can_start_itself(self):
		"""Claude refuses to start a skill with this line, so the steps that follow a yes must not have it, and all the others must."""
		for f in (KIT / "skills").glob("pm-*/SKILL.md"):
			chain = f.parent.name in ("pm-rca", "pm-plan", "pm-plan-review", "pm-dev", "pm-review", "pm-pr")
			self.assertEqual("disable-model-invocation: true" not in f.read_text(), chain, f.parent.name)

	def test_redmine_link(self):
		cfg = self.r / ".devkit/config.json"
		cfg.write_text(json.dumps({**json.loads(cfg.read_text()), "redmine_url": "http://127.0.0.1:9/red"}))
		self.env["REDMINE_API_KEY"] = "x"
		self.assertIn("not a ticket in", self.pmkit("redmine", "https://evil.example/issues/5", rc=1))
		self.assertIn("not a ticket in", self.pmkit("redmine", "https://127.0.0.1:9/redx/issues/5", rc=1))
		self.assertIn("not a Redmine number", self.pmkit("redmine", "abc", rc=1))
		for good in ("#5", "https://127.0.0.1:9/red/issues/5?tab=notes#note-2"):
			self.assertIn("refused", self.pmkit("redmine", good, rc=1))  # it gets as far as the (closed) server

	def test_redmine_note(self):
		"""Posted once, only for a ticket that came from Redmine, and only with a name."""
		notes, puts = [], []
		class H(http.server.BaseHTTPRequestHandler):
			def do_GET(self):
				self.send_response(200); self.end_headers()
				self.wfile.write(json.dumps({"issue": {"journals": [{"notes": n.replace("\n", "\r\n")} for n in notes]}}).encode())
			def do_PUT(self):
				puts.append(self.path)
				notes.append(json.loads(self.rfile.read(int(self.headers["Content-Length"])))["issue"]["notes"])
				self.send_response(204); self.end_headers()
			def log_message(self, *a):
				pass
		srv = http.server.HTTPServer(("127.0.0.1", 0), H)
		threading.Thread(target=srv.serve_forever, daemon=True).start()
		self.addCleanup(srv.server_close)
		self.addCleanup(srv.shutdown)
		cfg = self.r / ".devkit/config.json"
		cfg.write_text(json.dumps({**json.loads(cfg.read_text()), "redmine_url": f"http://127.0.0.1:{srv.server_port}"}))
		self.env["REDMINE_API_KEY"] = "x"
		self.git("checkout", "-qb", "feature/7-x")
		self.pmkit("start", "7")
		d = self.r / "docs/work/7"
		note = ("redmine-note", "--by", "Dev", "--pr", "https://example.com/pr/1")
		self.assertIn("not read from Redmine", self.pmkit(*note, rc=1))
		(d / "source/redmine-7.md").write_text("x")
		self.assertIn("missing or empty", self.pmkit(*note, rc=1))
		(d / "09-redmine-note.md").write_text("Done.\n\n4 tests passed.\n")
		self.pmkit("redmine-note", rc=2)
		self.assertIn("--by", self.pmkit("redmine-note", "--by", " ", rc=1))
		self.assertEqual(puts, [])
		self.assertIn("approved by Dev", self.pmkit(*note))
		self.assertIn("not posted again", self.pmkit(*note))
		self.assertEqual((puts, notes), (["/issues/7.json"], ["Done.\n\n4 tests passed.\n\nPull request: https://example.com/pr/1"]))
		ask = json.loads((KIT / ".claude/settings.json").read_text())["permissions"]["ask"]
		self.assertIn("Bash(python3 .devkit/bin/pmkit redmine-note:*)", ask)  # pmkit:* is allowed, this one is not

	def test_big_change_asks_for_the_solution_first(self):
		self.git("checkout", "-qb", "feature/7-x")
		self.pmkit("start", "7")
		self.pmkit("pass", "requirement", "--by", "Dev")
		step = lambda: (lambda n: (n["stage"], n["skill"], n["action"]))(json.loads(self.pmkit("auto-next")))
		d = self.r / "docs/work/7"
		sol = d / "02-solution.md"
		sol.write_text(sol.read_text().replace("<no | yes, because ...>", "yes, because a new field"))
		self.assertEqual(step(), ("plan_approved", "pm-plan", "run"))  # not finished yet
		self.assertIn("not finished", self.pmkit("pass", "solution", "--by", "Dev", rc=2))
		sol.write_text("Big change: yes, because a new field\n\n| T-1 | unit | works | AC-1 |\n")
		self.assertEqual(step(), ("solution", "pm-plan", "ask_human"))  # 03-plan.md is still the empty template
		self.assertIn("waiting for the developer's yes", self.pmkit("next"))
		self.pmkit("mode", "auto")
		self.assertEqual(step(), ("plan_approved", "pm-plan", "run"))  # auto mode shows both together
		self.pmkit("mode", "guided")
		self.docs("7", step="| 1 | add a field | app/x/doctype/y/y.json | T-1 | |")
		self.assertIn("must say 'Big change: yes", self.pmkit("plan-check", rc=2))  # docs() wrote a solution without the line
		sol.write_text("Big change: yes, because a new field\n\n| T-1 | unit | works | AC-1 |\n")
		self.estimate("7")
		self.approve_review("7")
		self.assertIn("yes to the solution first", self.pmkit("pass", "plan_approved", "--by", "Dev", rc=2))
		self.pmkit("pass", "solution", rc=2)  # needs a name
		self.pmkit("pass", "solution", "--by", "Dev")
		self.assertIn("solution approved by Dev", self.pmkit("status"))
		self.assertEqual(step(), ("plan_approved", "pm-plan", "ask_human"))
		self.pmkit("pass", "plan_approved", "--by", "Dev")
		self.pmkit("check", "code")
		self.pmkit("pass", "requirement", "--by", "Dev")  # a new brief needs a new yes to the solution
		self.assertEqual(step()[0], "solution")

	def finish(self, n, by="Lead"):
		"""Take the current AI-only task to 'reviewed'."""
		self.docs(f"AUD-{n}")
		self.approve_review(f"AUD-{n}")
		for s in ("requirement", "plan_approved"):
			self.assertEqual(json.loads(self.pmkit("auto-next"))["action"], "run")
			self.pmkit("pass", s, "--by", by)
		self.pmkit("check", "code")
		(self.r / "app/api/a.py").write_text(f"x = {n + 10}\n")
		self.commit()
		self.pmkit("pass", "developed")
		self.pmkit("pass", "verified", rc=2)  # the report says nothing about PRODUCT.md yet
		rep = self.r / f"docs/work/AUD-{n}/06-test-report.md"
		rep.write_text(rep.read_text().replace("PRODUCT.md: <updated | no change, because ...>", "PRODUCT.md: no change, because no rule changed"))
		self.commit()
		self.pmkit("pass", "verified")
		self.pmkit("pass", "reviewed")
		self.commit()

	def test_audit_flow(self):
		cleanup = self.task(3, kind="cleanup", files=["app/api/c.py"])
		self.tasks(self.task(1, files=["app/hooks.py"]))
		self.assertIn("needs_person must say why", self.pmkit("audit", "plan", "--seconds-per-1k", "10", rc=2))
		self.tasks(self.task(1, depends_on=["AUD-9"]))
		self.assertIn("not listed before it", self.pmkit("audit", "plan", "--seconds-per-1k", "10", rc=2))

		d = self.tasks(self.task(1), self.task(2), cleanup)
		self.pmkit("audit", "plan", "--seconds-per-1k", "10")
		# 10 s per 1,000 tokens: analysis and design 3 min, development 7 + 4 min of checks = 14; three rounds of development = 36
		est = (d / "ESTIMATE.md").read_text()
		self.assertIn("| **AUD-2** | **t2** | c | **0.23** |", est)
		self.assertIn("| AUD-2.3.1 | t-1 | d / e | 0.03 |", est)
		self.assertIn("Total: 0.69 HR** for 3 tasks when every first round passes, up to 1.80 HR", est)

		self.neutral(d / "ESTIMATE.md", d / "PLAN.md")
		self.assertEqual(self.next()["action"], "ask_human")
		self.pmkit("audit", "approve", rc=1)
		self.assertIn("not reviewed", self.pmkit("audit", "approve", "--by", "Lead", rc=2))
		self.audit_review(d)
		self.pmkit("audit", "approve", "--by", "Lead")
		self.commit()
		self.assertEqual((self.next()["action"], self.next()["task"]["id"]), ("start", "AUD-1"))
		self.pmkit("audit", "start", "AUD-1", rc=2)  # still on develop
		self.git("checkout", "-qb", "feature/AUD-1-x")
		self.pmkit("audit", "start", "AUD-1")
		self.assertEqual(self.next()["action"], "continue")
		self.pmkit("check", "code", rc=2)  # no implementation plan yet
		self.finish(1)
		self.assertEqual(json.loads(self.pmkit("auto-next"))["action"], "run")  # open the PR

		(self.r / "app/api/b.py").write_text("x = 9\n")  # not in the approved task
		self.assertIn("not in the approved audit task", self.pmkit("check", "code", rc=2))
		self.git("checkout", "-q", "app/api/b.py")

		self.git("checkout", "-q", "develop")
		self.assertEqual((self.next()["action"], self.next()["waiting_for"]), ("wait", ["AUD-1"]))  # AUD-2 shares its file
		self.git("merge", "-q", "--squash", "feature/AUD-1-x")
		self.commit()
		self.assertEqual(self.next()["task"]["id"], "AUD-2")
		self.git("checkout", "-qb", "bugfix/AUD-2-x")
		self.pmkit("audit", "start", "AUD-2")
		self.finish(2)
		self.git("checkout", "-q", "develop")
		self.assertEqual(self.next()["action"], "wait")  # cleanup waits for every fix
		self.git("merge", "-q", "bugfix/AUD-2-x")
		self.assertEqual(self.next()["task"]["id"], "AUD-3")
		self.assertIn("times the low estimate (2 tasks)", self.pmkit("audit", "status"))

		self.tasks(self.task(1), self.task(2), {**cleanup, "files": ["app/api/b.py"]})
		self.assertEqual(self.next()["action"], "ask_human")  # a changed task needs a new approval

	def test_site_customisations(self):
		f = self.bin / "bench"
		f.write_text(f"""#!{sys.executable}
import sys
q = sys.argv[-1]
open({str(self.tmp.name + "/calls")!r}, "a").write(q + "\\n")
if "tabWebhook" in q:
	sys.exit("ERROR 1146: no table")
rows = {{
	"tabCustom Field": ["Sales Order-a\\tSales Order\\ta\\tFrom fixture\\tData\\tNULL\\t0\\t0", "Sales Order-b\\tSales Order\\tb\\tBy hand|x\\tLink\\tItem\\t1\\t0", "Item-c\\tItem\\tc\\tFrom code\\tData\\tNULL\\t0\\t1", "Item-d\\tItem\\td\\tOther app\\tData\\tNULL\\t0\\t1", "Item-e\\tItem\\te\\tShop app\\tData\\tNULL\\t0\\t0"],
	"tabServer Script": ["Check date\\tDocType Event\\tSales Order\\tBefore Save\\tNULL\\tNULL\\t1", "Same\\tAPI\\tNULL\\tNULL\\tx\\tNULL\\t0", "Edited\\tAPI\\tNULL\\tNULL\\ty\\tNULL\\t0"],
	"tabWorkflow": ["Flow\\tSales Order\\t1"],
	"tabLetter Head": ["Our Head\\t1\\t0"],
}}
import hashlib
md5 = lambda v: hashlib.md5(v.encode()).hexdigest()
if "information_schema" in q:
	print("t\\tc"); print("\\n".join(["tabServer Script\\tscript", "tabServer Script\\tdisabled", "tabServer Script\\tmodified", "tabWorkflow Transition\\tallowed"])); sys.exit()
if "tabDocField" in q:
	print("parent\\tfieldname\\toptions\\nWorkflow\\ttransitions\\tWorkflow Transition"); sys.exit()
if "MD5" in q and "`tabServer Script`" in q:
	print("name\\tdisabled\\tscript"); print("\\n".join(f"{{n}}\\t{{md5('0')}}\\t{{md5(s)}}" for n, s in (("Same", "a = 1"), ("Edited", "a = 2")))); sys.exit()
if "`tabWorkflow Transition`" in q:
	print("parent\\tallowed\\nFlow\\t" + md5("Guest")); sys.exit()
for t, x in rows.items():
	if f"`{{t}}`" in q:
		print(q[7:q.index(" FROM")].replace(", ", "\\t")); print("\\n".join(x))
""")
		f.chmod(0o755)
		(self.r / "app/fixtures").mkdir()
		(self.r / "app/fixtures/custom_field.json").write_text(json.dumps([{"doctype": "Custom Field", "name": "Sales Order-a"}]))
		(self.r / "app/fixtures/server_script.json").write_text(json.dumps([{"doctype": "Server Script", "name": n, "script": "a = 1", "disabled": None, "modified": "x"} for n in ("Same", "Edited", "Gone")]))
		(self.r / "app/fixtures/workflow.json").write_text(json.dumps([{"doctype": "Workflow", "name": "Flow", "transitions": [{"allowed": "Sales User", "parent": "Flow"}]}]))
		(self.r / "app/api/a.py").write_text('F = [{"fieldname": "c", "fieldtype": "Data"}]\ncreate_custom_fields({"Item": F, "Customer": [{"fieldname": "b"}]})\n')
		shop = Path(self.tmp.name, "apps/shop/shop/x/custom")
		shop.mkdir(parents=True)
		(shop / "item.json").write_text(json.dumps({"custom_fields": [{"name": "Item-e"}], "property_setters": []}))
		cfg = self.r / ".devkit/config.json"
		cfg.write_text(json.dumps({**json.loads(cfg.read_text()), "bench": self.tmp.name, "dev_site": "d.local"}))
		self.assertIn("is not the development site", self.pmkit("context", "site", "--site", "prod.example", rc=2))
		out = self.pmkit("context", "site", "--copied", "2026-01-01")
		self.assertIn("3 only on the site, 2 different on the site, 4 in the files of an app", out)
		self.assertIn("NOT READ  Webhook: ERROR 1146", out)
		text = (self.r / "docs/context/SITE-CUSTOMISATIONS.md").read_text()
		for row in ("| Sales Order | Custom Field | b | By hand\\|x: Link (Item), mandatory (the app's code names a field like this, but not clearly for this DocType: check) | only on the site |", "| - | Server Script | Edited | API y | app. Different: script |", "| - | Server Script | Same | API x | app |", "| Sales Order | Workflow | Flow | active | app. Different: transitions |", "| - | Letter Head | Our Head | default | only on the site |", "| Sales Order | Server Script | Check date | DocType Event Before Save, switched off | only on the site |",
			"| Sales Order | Custom Field | a | From fixture: Data | app |", "| Item | Custom Field | c | From code: Data | app |", "| Item | Custom Field | e | Shop app: Data | shop |", "Copy of production from: 2026-01-01", "Not listed: 1 fields", "**NOT READ** Webhook"):
			self.assertIn(row, text)
		calls = Path(self.tmp.name, "calls").read_text().splitlines()
		self.assertTrue(all(c.startswith("SELECT ") and "LIMIT 50000" in c for c in calls), calls)
		self.assertNotRegex(re.sub(r"MD5\(COALESCE\(`\w+`, ''\)\) AS `\w+`", "", " ".join(calls)), r"\b(script|html|request_url|webhook_secret)\b")  # content leaves the site only as a checksum

	def test_audit_suite_and_product(self):
		"""An audit ends only with a suite that passed twice on this code, and with a complete PRODUCT.md."""
		def tool(name, text, rc=0):
			f = self.bin / name
			f.write_text(f"#!/bin/sh\necho \"$@\" >> {self.tmp.name}/calls\ncat <<'X'\n{text}\nX\nexit {rc}\n")
			f.chmod(0o755)
		product = self.r / "docs/PRODUCT.md"
		full = product.read_text()
		product.write_text(full.replace("## Main business flows\nText.", "## Main business flows\n<fill this>"))
		d = self.tasks(self.task(1, kind="tests", files=[]))
		self.audit_review(d)
		self.assertIn("test files only", (d / "PLAN.md").read_text())
		self.assertIn("'Main business flows' is empty", self.pmkit("audit", "approve", "--by", "Dev", rc=2))
		product.write_text(full)
		std = self.r / ".agents/skills/promantia-frappe-standards/references/standards-v1.3.md"
		std.parent.mkdir(parents=True)
		std.write_text("## 21. Review checklist by area\n\n| Area | Rules |\n|---|---|\n| Queries | SQL-01 |\n| hooks.py | HK-01 |\n\n## 22. Next\n| Other | x |\n")
		(d / "FINDINGS.md").write_text("| Area | How | Findings |\n|---|---|---|\n| Queries | both | F-1 |\n")
		self.assertIn("has no row for: hooks.py\n", self.pmkit("audit", "approve", "--by", "Dev", rc=2))
		with (d / "FINDINGS.md").open("a") as fh:
			fh.write("| **hooks.py** | reading | no finding |\n")
		self.pmkit("audit", "approve", "--by", "Dev")
		cfg = self.r / ".devkit/config.json"
		conf = {**json.loads(cfg.read_text()), "bench": self.tmp.name, "test_site": "t.local", "prod_sites": ["t.local"]}
		cfg.write_text(json.dumps(conf))
		self.assertIn("production site", self.pmkit("audit", "suite", rc=2))
		cfg.write_text(json.dumps({**conf, "prod_sites": []}))
		(self.r / "e2e").mkdir()
		(self.r / "e2e/package.json").write_text("{}")
		self.commit()
		self.git("checkout", "-qb", "feature/AUD-1-x")
		self.pmkit("audit", "start", "AUD-1")
		(self.r / "app/api/b.py").write_text("x = 9\n")  # a tests task may not touch app code
		self.assertIn("not in the approved audit task", self.pmkit("check", "requirement", rc=2) + self.pmkit("auto-next"))
		self.git("checkout", "-q", "app/api/b.py")
		state = self.r / "docs/work/AUD-1/state.json"
		state.write_text(json.dumps({**json.loads(state.read_text()), "stages": {"reviewed": {"at": "2026-01-01T00:00:00+00:00"}}}))
		self.commit()
		self.git("checkout", "-q", "develop")
		self.git("merge", "-q", "feature/AUD-1-x")
		self.assertEqual(self.next()["action"], "close")
		good = "Ran 3 tests in 1s\n\nOK\nRan 2 tests in 1s\n\nOK (skipped=1)"
		tool("npx", "  4 passed (3s)")
		tool("bench", "Testing is disabled for the site!")  # Frappe ends with 0 here
		self.assertIn("NOT RUN: no test ran", self.pmkit("audit", "suite", rc=2))
		tool("bench", "Ran 5 tests in 1s\n\nFAILED (failures=1, errors=1)", 1)
		self.assertIn("5 ran, 2 failed", self.pmkit("audit", "suite", rc=2))
		tool("bench", good)
		tool("npx", "  1 failed\n    [x] a.spec.ts\n  3 passed (3s)", 1)
		self.assertIn("4 ran, 1 failed", self.pmkit("audit", "suite", rc=2))
		tool("npx", "  1 flaky\n  3 passed (3s)")
		self.pmkit("audit", "suite", rc=2)
		tool("npx", "  4 passed (3s)")
		self.assertIn("5 ran, 0 failed, 1 skipped", self.pmkit("audit", "suite"))
		self.assertEqual(self.next()["action"], "close")  # once is not enough
		self.pmkit("audit", "suite")
		self.assertIn("older than the last repair", self.next()["left"][0])
		(self.r / "docs/context/SITE-CUSTOMISATIONS.md").write_text(f"| Commit: {self.git('rev-parse', 'HEAD')[:12]}\n")
		self.assertEqual(self.next()["action"], "done")
		self.assertIn("--site t.local run-tests --app app", Path(self.tmp.name, "calls").read_text())
		c = self.r / "docs/audit/2026-01-02-closing"
		c.mkdir()
		(c / "scan.json").write_text('{"commit": "x", "counts": {}}')
		self.assertEqual(self.next()["action"], "done")  # the closing scan does not hide the plan
		(self.r / "app/api/a.py").write_text("x = 5\n")
		self.commit()
		self.assertIn("passed twice", self.next()["left"][0])  # the code changed since

	def test_task_that_needs_a_person(self):
		self.audit_review(self.tasks(self.task(1, files=["app/hooks.py"], needs_person="hooks.py")))
		self.pmkit("audit", "approve", "--by", "Lead")
		self.assertEqual(self.next()["action"], "ask_human")
		self.git("checkout", "-qb", "feature/AUD-1-x")
		self.pmkit("audit", "start", "AUD-1")
		self.assertEqual(json.loads(self.pmkit("auto-next"))["action"], "ask_human")
		self.pmkit("mode", "unattended", rc=2)

	def second_app(self, main="repo"):
		"""Another app of the same project, next to the first one."""
		b = self.r.parent / "two"
		subprocess.run(["cp", "-R", str(self.r), str(b)], check=True)
		(b / "app").rename(b / "two")
		(b / "two/hooks.py").write_text('app_name = "two"\n')
		(b / ".devkit/config.json").write_text(json.dumps({"base_branch": "develop", **({"main_app": main} if main else {})}))
		(b / "docs/PRODUCT.md").write_text("main app: `../repo/docs/PRODUCT.md`\n")
		return b

	def in_(self, d, *cmd, rc=0, **env):
		p = subprocess.run(cmd, cwd=d, env={**self.env, **env}, capture_output=True, text=True)
		self.assertEqual(p.returncode, rc, f"{d.name} {cmd}\n{p.stdout}{p.stderr}")
		return p.stdout + p.stderr

	def test_ticket_in_two_apps(self):
		self.two_apps(None)

	def test_ticket_in_two_apps_with_one_product_file(self):
		self.two_apps("repo")

	def two_apps(self, main):
		b = self.second_app(main)
		two = lambda *a, rc=0, **env: self.in_(b, sys.executable, ".devkit/bin/pmkit", *a, rc=rc, **env)
		def save_two():
			self.in_(b, "git", "add", "-A")
			self.in_(b, "git", "commit", "-qm", "c", "--allow-empty")
		save_two()
		self.git("checkout", "-qb", "feature/8-x")
		self.pmkit("start", "8")
		self.pmkit("pass", "requirement", "--by", "Dev")
		apps = "## Apps\n| Order | App | What changes here |\n|---|---|---|\n| 1 | repo | a |\n| 2 | %s | b |\n\n## Steps\n"
		one, other = "| 1 | change it | repo: app/api/a.py | T-1 | |", "\n| 2 | read it | two: two/api/a.py | T-1 | |"
		self.docs("8", apps % "three" + one)
		self.assertIn("'three' is not an app with the kit", self.pmkit("plan-check", rc=2))
		self.docs("8", apps % "two" + one)
		self.assertIn("no step names 'two'", self.pmkit("plan-check", rc=2))
		d = self.docs("8", apps % "two" + one + other)
		self.assertIn("nothing to share yet", self.pmkit("share", rc=2))
		parts = [part("analysis", 6000), part("design", 12000), part("1", 6000), part("2", 6000), part("tests", 6000), part("review", 12000)]
		self.estimate("8", parts=parts)
		self.approve_review("8")
		self.pmkit("pass", "plan_approved", "--by", "Dev")
		self.assertIn("pmkit share", json.loads(self.pmkit("auto-next"))["why"])
		# The other app has no branch for the ticket: nothing is written there.
		self.assertIn("two is on 'develop'", self.pmkit("share", rc=2))
		self.assertFalse((b / "docs/work/8").exists())
		self.in_(b, "git", "checkout", "-qb", "feature/8-y")
		edit = lambda rc: self.edit("../two/two/api/a.py", rc)
		edit(2)  # opened from the first app, the other app's gate still counts
		self.pmkit("share")
		edit(0)
		two("check", "code")
		self.assertIn("approved in repo, not here", two("pass", "plan_approved", "--by", "Dev", rc=2))
		# A changed plan closes the copy until it is approved and shared again.
		plan = (d / "03-plan.md").read_text()
		(d / "03-plan.md").write_text(plan.replace("read it", "read it twice"))
		self.assertIn("the plan changed in repo", two("check", "code", rc=2))
		(d / "03-plan.md").write_text(plan)
		(b / "docs/work/8/03-plan.md").write_text(plan + "more")
		two("check", "code", rc=2)
		self.pmkit("share")
		two("check", "code")
		# This app is done; the pull request waits for the other one.
		report = lambda text: "PRODUCT.md: " + text + "\n"
		(d / "06-test-report.md").write_text(report("no change, because nothing is new"))
		(d / "07-review.md").write_text("ok\n")
		(self.r / "app/api/a.py").write_text("x = 2\n")
		self.pmkit("context", "refresh")
		self.commit()
		for s in ("developed", "verified", "reviewed"):
			self.pmkit("pass", s)
		n = json.loads(self.pmkit("auto-next"))
		self.assertEqual((n["stage"], n["app"], n["folder"], n["action"]), ("other_app", "two", str(b), "run"))
		self.assertIn("also changes other apps", self.pmkit("check", "reviewed", rc=2))
		(b / "two/api/a.py").write_text("x = 2\n")
		(b / "docs/work/8/06-test-report.md").write_text(report("updated"))
		(b / "docs/work/8/07-review.md").write_text("ok\n")
		two("context", "refresh")
		save_two()
		two("pass", "developed")
		self.assertIn("main app repo did not change" if main else "this branch does not change docs/PRODUCT.md", two("pass", "verified", rc=2))
		with ((self.r if main else b) / "docs/PRODUCT.md").open("a") as f:
			f.write("New rule.\n")
		self.commit()
		save_two()
		two("pass", "verified")
		self.pmkit("share")  # the same plan again keeps what the other app has passed
		two("pass", "reviewed")
		self.assertEqual(json.loads(self.pmkit("auto-next"))["stage"], "pr")
		self.pmkit("check", "reviewed")
		self.assertIn("app 2, two: reviewed", self.pmkit("status"))
		save_two()
		# On GitHub each repository is alone.
		alone = Path(self.tmp.name) / "ci/two"
		self.in_(b, "git", "clone", "-q", str(b), str(alone))
		ci = lambda rc: self.in_(alone, sys.executable, ".devkit/bin/pmkit", "ci", rc=rc, PMKIT_BRANCH="feature/8-y")
		self.assertIn("passed every gate", ci(0))
		with (alone / "docs/work/8/03-plan.md").open("a") as f:
			f.write("more\n")
		self.assertIn("changed after the approval", ci(2))

	def test_where_two_apps_meet(self):
		b = self.second_app()
		(self.r / "app/hooks.py").write_text('doc_events = {"Sales Order": {"on_submit": "app.a"}, "Item": {"validate": "app.b"}}\noverride_doctype_class = {"Item": "app.Item"}\n')
		(b / "two/hooks.py").write_text('doc_events = {("Sales Order", "Quotation"): {"on_submit": ["two.a"]}, "*": {"validate": "two.all"}}\noverride_doctype_class = dict(Item="two.Item")\n')
		self.assertIn("2 apps, 2 places where two apps meet, 1 not read", self.pmkit("context", "project"))
		t = (self.r / "docs/context/PROJECT-HOOKS.md").read_text()
		both = t.split("## Every entry")[0]
		self.assertIn("| doc_events | Sales Order | on_submit | repo: `app.a`<br>two: `two.a` |", both)
		self.assertIn("| doc_events | Item | validate |", both)
		self.assertNotIn("Quotation", both)
		self.assertIn("two: `override_doctype_class` is built by code", t)
		self.in_(b, sys.executable, ".devkit/bin/pmkit", "context", "project")
		self.assertEqual((b / "docs/context/PROJECT-HOOKS.md").read_text(), t)  # the same from every app

	def test_install_several_apps(self):
		apps, skills = Path(self.tmp.name) / "apps", Path(self.tmp.name) / "skills"
		skills.mkdir()
		for n in ("core", "ship", "late", "free"):
			(apps / n / n).mkdir(parents=True)
			(apps / n / n / "hooks.py").write_text(f'app_name = "{n}"\n')
			self.in_(apps / n, "git", "init", "-q")
		(apps / "ship/docs").mkdir()
		(apps / "ship/docs/PRODUCT.md").write_text("Own facts\n")
		(apps / "plain").mkdir()
		go = lambda *a, rc=0: self.in_(apps, "bash", str(KIT.parent / "install.sh"), *a, "--skills-dir", str(skills), rc=rc)
		main = lambda n: json.loads((apps / n / ".devkit/config.json").read_text()).get("main_app")
		self.assertIn("plain is not a git repository", go("core", "plain", rc=1))
		self.assertFalse((apps / "core/.devkit").exists())  # nothing half done
		self.assertIn("main app nope is not next to", go("core", "--main", "nope", rc=1))
		out = go("core", "ship")  # all apps are equal
		self.assertNotIn("main app", out)
		self.assertEqual(self.in_(apps / "ship", "git", "config", "pmkit.kit").strip(), str(KIT.parent))  # pm-update finds the kit
		self.assertEqual((main("core"), main("ship")), (None, None))
		self.assertEqual((apps / "ship/docs/PRODUCT.md").read_text(), "Own facts\n")
		self.assertIn("## Main business flows", (apps / "core/docs/PRODUCT.md").read_text())
		out = go("core", "ship", "late", "--main", "core")
		self.assertIn("docs/PRODUCT.md has its own text", out)
		self.assertEqual([main(n) for n in ("core", "ship", "late")], [None, "core", "core"])
		self.assertEqual((apps / "ship/docs/PRODUCT.md").read_text(), "Own facts\n")
		self.assertIn("../core/docs/PRODUCT.md", (apps / "late/docs/PRODUCT.md").read_text())
		own = apps / "ship/.claude/settings.json"
		self.assertFalse(own.with_name("settings.pmkit.json").exists())  # nothing is missing, so nothing is left to merge
		rules = json.loads(own.read_text())
		rules["permissions"]["deny"].pop()
		own.write_text(json.dumps(rules))
		self.assertIn("merge .claude/settings.pmkit.json", go("ship"))
		self.assertTrue(own.with_name("settings.pmkit.json").exists())
		go("ship", "free")  # an update keeps the choice, and gives it to nobody else
		self.assertEqual((main("ship"), main("free")), ("core", None))


if __name__ == "__main__":
	unittest.main()

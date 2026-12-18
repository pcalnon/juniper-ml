#!/usr/bin/env python3
"""Dispatch bounds the orchestrator suite does not pin.

The context pack is what a local model sees, and a cache hit is returned without measuring it again, so a pack
built for one budget must not be served for another. Refusal and arc lookup decide which task runs at all.
P3 decides whether a deletion or a conflict marker is certified. A boolean raise score must not become an
integer and land in the database.

Stdlib plus PyYAML. No model, GPU, diff-cover or bubblewrap.
"""

from __future__ import annotations

import contextlib
import io
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "util"))
sys.path.insert(0, str(REPO / "tests"))
from orchestrator import cli, config, context_pack, db, gates, local_attempt  # noqa: E402
from orchestrator import triage as tri  # noqa: E402
from redacted_env import RedactedEnv  # noqa: E402

CFG = config.load()
GIT_ENV = RedactedEnv(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
HOOK = "HOOK_SENTINEL"
PARENT_AGENTS = "# P\n\n## Cross-Project Conventions\n\nNever write under the system temp dir.\n\n### Sub\n\nstill part\n\n## Data Contract\n\nnot a hazard\n"
ML_AGENTS = (
    "# M\n\n"
    "## Hazards (resident — do not relocate)\n\n"
    "- The reaper kills live runs.\n\n"
    "## Conventions\n\n"
    "- Line length 512.\n\n"
    "## After\n\n"
    "not conventions\n\n"
    "### Script placement (mandatory)\n\n"
    "util/ad-hoc.\n\n"
    "### Temporary files: `tmp/`, never `/tmp` (mandatory)\n\n"  # tmp-path-literal: allow -- the heading context_pack.HAZARDS searches for
    "Use tmp/.\n"
)
MARKER = "WIDE_BUDGET_MARKER_"
NARROW = "NARROW_MEMORY_BODY"


def git(cwd, *args):
    return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, check=True, env=GIT_ENV).stdout


def write_agents(juniper: Path) -> None:
    (juniper / "juniper-ml").mkdir(parents=True, exist_ok=True)
    (juniper / "AGENTS.md").write_text(PARENT_AGENTS)
    (juniper / "juniper-ml" / "AGENTS.md").write_text(ML_AGENTS)


def make_repo(root: Path) -> tuple[Path, str]:
    repo = root / "proj"
    repo.mkdir(parents=True)
    git(repo, "init", "-q", "-b", "main")
    for key, value in (("user.email", "test@example.invalid"), ("user.name", "t"), ("commit.gpgsign", "false")):
        git(repo, "config", key, value)
    (repo / "mod.py").write_text("def half(n):\n    return n // 2\n")
    (repo / "notes.md").write_text("# Notes\n\n- old entry\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "base")
    return repo, git(repo, "rev-parse", "HEAD").strip()


def recording_runner(calls):
    def runner(checkout, argv, timeout):
        calls.append(list(argv))
        return subprocess.CompletedProcess(argv, 0, "", "")

    return runner


class ExcerptBoundaryTests(unittest.TestCase):
    def test_exactly_6000_bytes_is_copied_whole_and_one_more_byte_is_numbered(self):
        whole = "a" * context_pack.WHOLE_FILE_BYTES
        self.assertEqual(context_pack.excerpt(whole, set(), 100000), whole)
        bigger = whole + "a"
        shown = context_pack.excerpt(bigger, set(), 100000)
        self.assertNotEqual(shown, bigger)
        self.assertTrue(shown.startswith("1: "), shown[:20])


class PackBoundTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.juniper = Path(tmp.name)
        write_agents(self.juniper)
        self.checkout = self.juniper / "co"
        self.checkout.mkdir()
        (self.checkout / "notes.md").write_text("hello\n")
        self.memory = self.juniper / "memory"
        self.memory.mkdir()
        (self.memory / "MEMORY.md").write_text("index\n")
        wide = "frobnicate_widget alpha_signal document update note"
        self._entry("wide.md", wide, wide, MARKER + "\n" + ("m" * 100000))
        self._entry("narrow.md", "alpha_signal", "alpha_signal", NARROW)
        self.task = {"title": "Document frobnicate_widget alpha_signal", "description": "Update the alpha_signal note.", "files": ["notes.md", "missing.md"], "check": "true"}

    def _entry(self, name, title, description, body):
        (self.memory / name).write_text(f"---\nname: {title}\ndescription: {description}\n---\n{body}\n")

    def build(self, budget=4000, **kw):
        return context_pack.build(self.task, "juniper-ml", self.juniper, self.checkout, budget, "T0", "m", self.memory, **kw)

    def test_a_memory_that_does_not_fit_is_skipped_and_a_smaller_match_is_kept(self):
        pack = self.build()
        self.assertEqual(pack["memory"], ["narrow.md"])
        self.assertIn(NARROW, pack["text"])
        self.assertNotIn(MARKER, pack["text"])
        self.assertIn("(new file: does not exist yet)", pack["text"])
        self.assertIn("```\nhello\n```", pack["text"])

    def test_the_cache_hits_only_for_the_same_budget(self):
        cache = self.juniper / "cache"
        wide = self.build(budget=100000, cache_dir=cache)
        self.assertIn(MARKER, wide["text"])
        self.assertFalse(wide["cached"])
        again = self.build(budget=100000, cache_dir=cache)
        self.assertEqual((again["cached"], again["text"]), (True, wide["text"]))
        tight = self.build(budget=4000, cache_dir=cache)
        self.assertFalse(tight["cached"])
        self.assertLessEqual(tight["tokens"], 4000)
        self.assertNotIn(MARKER, tight["text"])
        self.assertIn(NARROW, tight["text"])

    def test_conventions_are_included_and_optional(self):
        pack = self.build()
        self.assertIn("- Line length 512.", pack["text"])
        self.assertNotIn("not conventions", pack["text"])
        path = self.juniper / "juniper-ml" / "AGENTS.md"
        path.write_text(path.read_text().replace("## Conventions", "## Other", 1))
        pack = self.build()
        self.assertNotIn("- Line length 512.", pack["text"])
        self.assertIn("The reaper kills live runs.", pack["text"])

    def test_an_unreadable_hazard_source_fails_closed(self):
        agents = self.juniper / "AGENTS.md"
        agents.unlink()
        agents.mkdir()
        with self.assertRaisesRegex(context_pack.PackError, "hazard source"):
            self.build()


class GateBoundTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo, self.base = make_repo(Path(tmp.name))
        self.tools = {"pre_commit": [HOOK], "python": sys.executable, "diff_cover": ["false"]}

    def judge(self, calls, task=None):
        return gates.run_gates(self.repo, self.base, task or {"check": "true"}, CFG, recording_runner(calls), self.tools)

    def test_p3_does_not_hand_a_deleted_path_to_the_hook(self):
        (self.repo / "notes.md").unlink()
        calls = []
        result = self.judge(calls)
        self.assertEqual(result["gates"]["P3"], {"status": "skip", "reason": "no changed file left to check", "log": ""})
        self.assertEqual([argv for argv in calls if argv[0] == HOOK], [])
        git(self.repo, "reset", "-q", "--hard", self.base)
        (self.repo / "notes.md").unlink()
        (self.repo / "mod.py").write_text("def half(n):\n    return n / 2\n")
        calls = []
        result = self.judge(calls)
        self.assertEqual(result["gates"]["P3"]["status"], "pass", result["gates"]["P3"])
        hooks = [argv for argv in calls if argv[0] == HOOK]
        self.assertEqual(len(hooks), 1)
        self.assertIn("mod.py", hooks[0])
        self.assertNotIn("notes.md", hooks[0])

    def test_a_closing_conflict_marker_fails_and_a_rule_line_does_not(self):
        for line in (">>>>>>>", ">>>>>>> HEAD"):
            with self.subTest(line=line):
                git(self.repo, "reset", "-q", "--hard", self.base)
                (self.repo / "notes.md").write_text("# Notes\n\n" + line + "\n")
                result = self.judge([])
                self.assertEqual(result["gates"]["P3"]["status"], "fail")
                self.assertIn("conflict marker", result["gates"]["P3"]["reason"])
        git(self.repo, "reset", "-q", "--hard", self.base)
        (self.repo / "notes.md").write_text("# Notes\n\n=======\n")
        result = self.judge([])
        self.assertEqual(result["gates"]["P3"]["status"], "pass", result["gates"]["P3"])


class AttemptBoundTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.juniper = self.root / "Juniper"
        self.juniper.mkdir()
        (self.juniper / "AGENTS.md").write_text(PARENT_AGENTS)
        self.repo, self.base = make_repo(self.juniper)
        named = self.juniper / "juniper-ml"
        self.repo.rename(named)
        self.repo = named
        (self.repo / "AGENTS.md").write_text(ML_AGENTS)
        self.conn = db.connect(self.root / "s.db")
        self.addCleanup(self.conn.close)
        self.arc = db.add_arc(self.conn, "a", "A", "text")
        self.boxes = self.root / "worktrees"
        self.kw = {"repo": self.repo, "juniper": self.juniper, "base": self.base, "sandbox_root": self.boxes, "results": self.root / "results", "runner": gates.plain_runner, "tools": self.tools()}

    def tools(self):
        return {"pre_commit": ["true"], "python": sys.executable, "diff_cover": ["false"]}

    def add_task(self, title):
        return db.add_task(self.conn, self.arc, title, files=["notes.md"], category="docs", check_cmd="true")

    def record(self, task_id, exclusions):
        row = self.conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        result = tri.triage(db.task_input(row), CFG)
        result["hard_exclusions"] = list(exclusions)
        db.record_triage(self.conn, task_id, result)

    def row(self, task_id):
        return self.conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()

    def attempts(self):
        return self.conn.execute("SELECT COUNT(*) FROM attempts").fetchone()[0]

    def test_an_invalid_gate_spec_raises_before_any_attempt_or_sandbox(self):
        task_id = self.add_task("Document the new entry")
        self.record(task_id, [])
        db.set_task_gates(self.conn, task_id, {"timeout_seconds": True})
        with self.assertRaises(ValueError):
            local_attempt.run(self.conn, CFG, self.row(task_id), "m", **self.kw)
        self.assertEqual(self.attempts(), 0)
        self.assertEqual(list(self.boxes.glob("sandbox--*")), [])

    def test_refusal_reads_the_latest_triage(self):
        secret = ["hard exclusion: secrets (description)"]
        first = self.add_task("Document the new entry")
        self.record(first, [])
        self.record(first, secret)
        with self.assertRaisesRegex(local_attempt.AttemptError, "secrets"):
            local_attempt.run(self.conn, CFG, self.row(first), "m", **self.kw)
        self.assertEqual(self.attempts(), 0)
        self.assertEqual(list(self.boxes.glob("sandbox--*")), [])

        second = self.add_task("Document the other entry")
        self.record(second, secret)
        self.record(second, [])
        calls = []

        def fake(model, system, user, num_ctx, timeout):
            calls.append(model)
            return {"message": {"content": "no edit blocks"}, "eval_count": 1}

        result = local_attempt.run(self.conn, CFG, self.row(second), "m", chat=fake, **self.kw)
        self.assertEqual(calls, ["m"])
        self.assertEqual(result["state"], "malformed")


class ArcAndRaiseTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.db = str(self.dir / "s.db")

    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = cli.main(["--db", self.db, *argv])
        return code, out.getvalue(), err.getvalue()

    def test_a_numeric_looking_slug_is_that_arc(self):
        conn = db.connect(self.db)
        self.addCleanup(conn.close)
        db.add_arc(conn, "alpha", "Alpha title", "text")
        db.add_arc(conn, "1", "Numeric slug", "text")
        db.add_arc(conn, "01", "Padded slug", "text")
        self.assertEqual(db.get_arc(conn, "1")["title"], "Numeric slug")
        self.assertEqual(db.get_arc(conn, "01")["title"], "Padded slug")
        self.assertEqual(db.get_arc(conn, "2")["slug"], "1")
        code, out, err = self.run_cli("status", "--arc", "01")
        self.assertEqual(code, 0, err)
        self.assertIn("Padded slug", out)
        self.assertNotIn("Alpha title", out)

    def test_a_boolean_raise_score_or_a_blank_reason_adds_no_task(self):
        handoff = self.dir / "HANDOFF_bounds.md"
        handoff.write_text("# Bounds\n\nbody\n")
        self.assertEqual(self.run_cli("arc", "add", str(handoff), "--slug", "bounds")[0], 0)
        cases = {
            "true": {"title": "Fix the parser", "raises": {"difficulty": {"score": True, "reason": "cause unknown"}}},
            "false": {"title": "Fix the parser", "raises": {"difficulty": {"score": False, "reason": "cause unknown"}}},
            "blank": {"title": "Fix the parser", "raises": {"difficulty": {"score": 2, "reason": "   "}}},
        }
        for name, item in cases.items():
            with self.subTest(name=name):
                path = self.dir / f"{name}.yaml"
                path.write_text(yaml.safe_dump({"tasks": [item]}))
                code, _out, err = self.run_cli("arc", "decompose", "bounds", "--file", str(path))
                self.assertEqual(code, 2, err)
                self.assertIn("raises", err)
                self.assertEqual(sqlite3.connect(self.db).execute("SELECT COUNT(*) FROM tasks").fetchone()[0], 0)


if __name__ == "__main__":
    unittest.main()

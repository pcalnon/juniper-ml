#!/usr/bin/env python3
"""Probe accounting and the sandbox runner boundary for util/orchestrator/.

Project:     juniper-ml
Sub-Project: orchestrator
Author:      Paul Calnon (authored via Cursor)
Created:     2026-12-18
Related:     util/orchestrator/probe.py, util/orchestrator/sandbox.py, util/orchestrator/local_attempt.py;
             tests/test_orchestrator.py

A model that errors still ran: dropping it would store no difficulty, and counting it as a pass would store 0.
A reply that is not a mapping is not one of the caught errors, and the attempt row and sandbox must still be
finished. sandbox.run's timeout and environment are the production runner; the bubblewrap test skips in CI.
Stdlib plus PyYAML; no model, GPU, network, or bubblewrap.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "util"))
sys.path.insert(0, str(REPO / "tests"))

from orchestrator import db, local_attempt, probe, sandbox  # noqa: E402
from orchestrator import triage as tri  # noqa: E402
from test_orchestrator import CFG, make_repo, stand_in_tools, write_agents  # noqa: E402

GOOD = "FILE: notes.md\n<<<<<<< SEARCH\n- old entry\n=======\n- new entry\n>>>>>>> REPLACE\n"
NOTES = "# Notes\n\n- old entry\n"


def _setenv(cmd: list[str], key: str) -> list[str]:
    values = []
    i = 0
    while i < len(cmd) - 2:
        if cmd[i] == "--setenv" and cmd[i + 1] == key:
            values.append(cmd[i + 2])
            i += 3
        else:
            i += 1
    return values


class ProbeErrorAccountingTests(unittest.TestCase):
    """An OSError from the model is a run, not a skip and not a pass."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.juniper = self.root / "Juniper"
        write_agents(self.juniper)
        self.repo, self.base = make_repo(self.juniper / "checkouts", "juniper-ml")
        self.conn = db.connect(self.root / "s.db")
        self.addCleanup(self.conn.close)
        arc = db.add_arc(self.conn, "a", "A", "text")
        task_id = db.add_task(self.conn, arc, "Document the new entry", files=["notes.md"], category="docs", check_cmd="grep -q 'new entry' notes.md")
        db.record_triage(self.conn, task_id, tri.triage(db.task_input(db.tasks(self.conn, arc)[-1]), CFG))
        self.task = db.tasks(self.conn, arc)[0]
        self.kw = {"repo": self.repo, "juniper": self.juniper, "base": self.base, "sandbox_root": self.root / "worktrees", "results": self.root / "results", "runner": local_attempt.gates.plain_runner, "tools": stand_in_tools(self.root)}

    def stored_difficulty(self, probe_id: int):
        return self.conn.execute("SELECT difficulty FROM probes WHERE id = ?", (probe_id,)).fetchone()[0]

    def test_an_errored_model_still_counts_as_having_run(self):
        def mixed(model, system, user, num_ctx, timeout):
            if model == "down":
                raise OSError("connection refused")
            return {"message": {"content": GOOD}, "eval_count": 50}

        summary = probe.run(self.conn, CFG, self.task, ["m", "down"], chat=mixed, **self.kw)
        self.assertEqual(summary["skipped"], [])
        self.assertEqual([a["state"] for a in summary["attempts"]], ["passed", "error"])
        self.assertEqual([a["passed"] for a in summary["attempts"]], [True, False])
        self.assertEqual((summary["difficulty"], summary["reason"]), (1, "1 of 2 models passed"))
        self.assertEqual(self.stored_difficulty(summary["probe_id"]), 1)

        def both_down(model, system, user, num_ctx, timeout):
            raise OSError("connection refused")

        failed = probe.run(self.conn, CFG, self.task, ["a", "b"], chat=both_down, **self.kw)
        self.assertEqual(failed["skipped"], [])
        self.assertEqual([a["state"] for a in failed["attempts"]], ["error", "error"])
        self.assertEqual((failed["difficulty"], failed["reason"]), (3, "no model got partway"))
        self.assertEqual(self.stored_difficulty(failed["probe_id"]), 3)
        self.assertEqual((self.repo / "notes.md").read_text(), NOTES)

    def test_a_reply_that_is_not_a_mapping_still_removes_the_sandbox(self):
        def fake(model, system, user, num_ctx, timeout):
            return ["not", "a", "mapping"]

        with self.assertRaises(AttributeError):
            local_attempt.run(self.conn, CFG, self.task, "m", chat=fake, **self.kw)
        rows = db.attempts(self.conn, self.task["id"])
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["state"], "failed")
        self.assertEqual(rows[0]["passed"], 0)
        self.assertIsNotNone(rows[0]["finished_at"])
        self.assertFalse(Path(rows[0]["sandbox"]).exists())
        self.assertEqual((self.repo / "notes.md").read_text(), NOTES)


class SandboxRunnerBoundaryTests(unittest.TestCase):
    """The bwrap command and the timeout result, without running bubblewrap."""

    def test_a_timeout_is_exit_124_and_credentials_stay_out(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        box = root / "sandbox--proj--t"
        box.mkdir()
        secret = "canary-orch-secret-7f3a"
        outside = "/orchestrator-outside-tmp-canary"
        os.environ["ORCH_TEST_LEAK_CANARY"] = secret
        os.environ["TMPDIR"] = outside
        self.addCleanup(os.environ.pop, "ORCH_TEST_LEAK_CANARY", None)
        self.addCleanup(os.environ.pop, "TMPDIR", None)
        bind = str(root / "extra-bind")
        captured = {}

        def fake_run(cmd, **kwargs):
            captured["cmd"] = cmd
            captured["kwargs"] = kwargs
            raise subprocess.TimeoutExpired(cmd, kwargs.get("timeout", 0), output="partial", stderr="hung")

        with mock.patch("orchestrator.sandbox.subprocess.run", side_effect=fake_run):
            result = sandbox.run(box, ["sh", "-c", "true"], 12.5, env={"TMPDIR": outside, "COVERAGE_FILE": "cov"}, binds=(bind,))

        self.assertEqual(result.returncode, 124)
        self.assertEqual(result.stdout, "partial")
        self.assertIn("timed out after 12.5s", result.stderr)
        self.assertEqual(captured["kwargs"]["timeout"], 12.5)
        cmd = captured["cmd"]
        self.assertEqual(cmd[0], "bwrap")
        self.assertIn("--unshare-all", cmd)
        self.assertIn("--die-with-parent", cmd)
        self.assertLess(cmd.index("--clearenv"), cmd.index("--setenv"))
        self.assertEqual(cmd[cmd.index("--ro-bind"):cmd.index("--ro-bind") + 3], ["--ro-bind", "/", "/"])
        resolved = str(box.resolve())
        self.assertEqual(cmd[cmd.index("--chdir") + 1], resolved)
        self.assertEqual(_setenv(cmd, "TMPDIR"), [str(box.resolve() / "tmp" / "run")])
        self.assertEqual(_setenv(cmd, "COVERAGE_FILE"), ["cov"])
        self.assertNotIn(secret, cmd)
        self.assertNotIn("ORCH_TEST_LEAK_CANARY", cmd)
        self.assertNotIn(outside, cmd)
        self.assertIn(bind, cmd)
        self.assertEqual(cmd[cmd.index("--") + 1:], ["sh", "-c", "true"])
        self.assertTrue((box / "tmp" / "run").is_dir())


if __name__ == "__main__":
    unittest.main()

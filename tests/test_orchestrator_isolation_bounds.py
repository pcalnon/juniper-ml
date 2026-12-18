#!/usr/bin/env python3
"""Isolation bounds the orchestrator suite leaves open.

A repeated ``./`` must not launder a hard-exclusion path into a lower criticality. A task title must not place a
sandbox outside its root, and a same-second slug collision must not replace one. The pack counts bytes and ranks
an identifier above an earlier prose hit. A reply that fills the output cap is marked truncated, the first note
is the one recorded, and a file created in the reply is edited by a later block or not written. A gate log past
4000 characters keeps its tail.

Stdlib plus PyYAML. No model, GPU, diff-cover or bubblewrap.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "util"))
sys.path.insert(0, str(REPO / "tests"))
from orchestrator import config, context_pack, db, gates, local_attempt, sandbox  # noqa: E402
from orchestrator import triage as tri  # noqa: E402
from redacted_env import RedactedEnv  # noqa: E402

CFG = config.load()
GIT_ENV = RedactedEnv(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
PARENT_AGENTS = "# P\n\n## Cross-Project Conventions\n\nNever write under the system temp dir.\n\n### Sub\n\nstill part\n\n## Data Contract\n\nnot a hazard\n"
ML_AGENTS = "# M\n\n## Hazards (resident — do not relocate)\n\n- The reaper kills live runs.\n\n## Conventions\n\n- Line length 512.\n\n### Script placement (mandatory)\n\nutil/ad-hoc.\n\n### Temporary files: `tmp/`, never `/tmp` (mandatory)\n\nUse tmp/.\n\n---\n"  # tmp-path-literal: allow -- the heading context_pack.HAZARDS searches for
GOOD = "FILE: notes.md\n<<<<<<< SEARCH\n- old entry\n=======\n- old entry\n- new entry\n>>>>>>> REPLACE\n"


def git(cwd, *args):
    return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, check=True, env=GIT_ENV).stdout


def write_agents(juniper: Path) -> None:
    (juniper / "juniper-ml").mkdir(parents=True, exist_ok=True)
    (juniper / "AGENTS.md").write_text(PARENT_AGENTS)
    (juniper / "juniper-ml" / "AGENTS.md").write_text(ML_AGENTS)


def make_repo(root: Path, name: str = "proj") -> tuple[Path, str]:
    repo = root / name
    repo.mkdir(parents=True)
    git(repo, "init", "-q", "-b", "main")
    for key, value in (("user.email", "test@example.invalid"), ("user.name", "t"), ("commit.gpgsign", "false")):
        git(repo, "config", key, value)
    (repo / "mod.py").write_text("def half(n):\n    return n // 2\n")
    (repo / "notes.md").write_text("# Notes\n\n- old entry\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "base")
    git(repo, "remote", "add", "origin", "https://example.invalid/proj.git")
    return repo, git(repo, "rev-parse", "HEAD").strip()


def stand_in_tools(root: Path) -> dict:
    script = root / "fake_pre_commit.py"
    script.write_text("import sys\nsys.exit(0)\n")
    return {"pre_commit": [sys.executable, str(script)], "python": sys.executable, "diff_cover": ["false"]}


def rendered_log(stdout: str, stderr: str = "") -> str:
    result = subprocess.CompletedProcess(["sh", "-c", "true"], 0, stdout, stderr)
    return gates._log(result)


def full_log(stdout: str, stderr: str = "") -> str:
    return f"$ sh -c true\nexit 0\n{stdout}{stderr}"


class _FrozenClock(datetime):
    @classmethod
    def now(cls, tz=None):
        return cls(2026, 12, 18, 19, 0, 0)


class PathLaunderingTests(unittest.TestCase):
    def test_a_repeated_dot_slash_does_not_hide_a_hard_exclusion(self):
        samples = (
            "././.github/workflows/ci.yml",
            "./././.env.secrets",
            "././util/experiment_stack.bash",
        )
        for path in samples:
            with self.subTest(path=path):
                scores, _, excluded, _ = tri.score({"title": "Tidy the file", "files": [path]}, CFG)
                bare = path
                while bare.startswith("./"):
                    bare = bare[2:]
                self.assertEqual(scores["criticality"], 3, excluded)
                self.assertTrue(any(item.endswith(f"({bare})") for item in excluded), excluded)
        scores, _, excluded, _ = tri.score({"title": "Tidy the notes", "files": ["././notes/plan.md"]}, CFG)
        self.assertEqual((scores["criticality"], excluded), (0, []))


class SandboxSlugTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.repo, self.base = make_repo(self.root)
        self.boxes = self.root / "worktrees"

    def test_a_task_title_cannot_leave_the_sandbox_root(self):
        box = sandbox.create(self.repo, "../../outside-escape", self.base, self.boxes)
        self.assertEqual(box.resolve().parent, self.boxes.resolve())
        self.assertNotIn("..", box.name)
        self.assertTrue(box.name.startswith("sandbox--proj--outside-escape--"))
        self.assertEqual(git(box, "rev-parse", "HEAD").strip(), self.base)
        self.assertEqual({p.name for p in self.root.iterdir()}, {"proj", "worktrees"})
        punct = sandbox.create(self.repo, "!!!", self.base, self.boxes)
        self.assertEqual(punct.resolve().parent, self.boxes.resolve())
        self.assertIn("--task--", punct.name)

    def test_a_shared_40_character_slug_does_not_replace_the_first_sandbox(self):
        stem = "a" * 40
        with patch("orchestrator.sandbox.datetime", _FrozenClock):
            first = sandbox.create(self.repo, stem + "X", self.base, self.boxes)
            marker = first / "keep.txt"
            marker.write_text("kept")
            self.assertIn(f"--{stem}--", first.name)
            with self.assertRaisesRegex(sandbox.SandboxError, "exists"):
                sandbox.create(self.repo, stem + "Y", self.base, self.boxes)
        self.assertEqual(marker.read_text(), "kept")
        self.assertEqual([p.name for p in self.boxes.iterdir()], [first.name])


class ExcerptBoundTests(unittest.TestCase):
    def test_the_whole_file_cutoff_counts_bytes(self):
        euro = "\u20ac"
        exact = euro * (context_pack.WHOLE_FILE_BYTES // len(euro.encode()))
        self.assertEqual(len(exact.encode()), context_pack.WHOLE_FILE_BYTES)
        self.assertLess(len(exact), context_pack.WHOLE_FILE_BYTES)
        self.assertEqual(context_pack.excerpt(exact, set(), 100000), exact)
        bigger = exact + "x"
        shown = context_pack.excerpt(bigger, set(), 100000)
        self.assertNotEqual(shown, bigger)
        self.assertTrue(shown.startswith("1: "), shown[:24])

    def _padded(self, early: str, late: str) -> tuple[str, int, int]:
        lines = [f"zzzz filler {i}" for i in range(context_pack.EXCERPT_HEAD)]
        lines.extend(f"xxxx filler {i}" for i in range(20))
        early_at = len(lines)
        lines.append(early)
        lines.extend(f"xxxx filler {i}" for i in range(20))
        late_at = len(lines)
        lines.append(late)
        while len("\n".join(lines).encode()) <= context_pack.WHOLE_FILE_BYTES:
            lines.append("xxxx filler pad")
        return "\n".join(lines) + "\n", early_at, late_at

    def test_an_identifier_outranks_an_earlier_specific_line(self):
        text, early_at, late_at = self._padded("wording parser_v2 notes appears early", "def apply_edits(parser_v2):")
        lines = text.splitlines()
        keys = {"apply_edits", "parser_v2", "wording", "notes"}
        head = set(range(context_pack.EXCERPT_HEAD))
        early_only = context_pack.tokens(context_pack._render(lines, head | {early_at}))
        late_only = context_pack.tokens(context_pack._render(lines, head | {late_at}))
        budget = max(early_only, late_only)
        both = context_pack.tokens(context_pack._render(lines, head | {early_at, late_at}))
        self.assertGreater(both, budget)
        shown = context_pack.excerpt(text, keys, budget)
        self.assertIn("def apply_edits(parser_v2):", shown)
        self.assertNotIn("notes appears early", shown)

    def test_a_prose_only_line_is_not_a_hit_while_an_identifier_is_in_play(self):
        text, early_at, late_at = self._padded("parser wording appears early", "def apply_edits():")
        lines = text.splitlines()
        keys = {"apply_edits", "parser", "wording"}
        head = set(range(context_pack.EXCERPT_HEAD))
        budget = context_pack.tokens(context_pack._render(lines, head | {early_at, late_at}))
        shown = context_pack.excerpt(text, keys, budget)
        self.assertIn("def apply_edits():", shown)
        self.assertNotIn("parser wording appears early", shown)


class ReplyBoundTests(unittest.TestCase):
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
        self.kw = {"repo": self.repo, "juniper": self.juniper, "base": self.base, "sandbox_root": self.root / "worktrees", "results": self.root / "results", "runner": gates.plain_runner, "tools": stand_in_tools(self.root)}

    def attempt(self, model: str, reply: str, eval_count, keep: bool = False):
        def fake(model_name, system, user, num_ctx, timeout):
            body = {"message": {"content": reply}}
            if eval_count is not None:
                body["eval_count"] = eval_count
            return body

        return local_attempt.run(self.conn, CFG, self.task, model, chat=fake, keep=keep, **self.kw)

    def test_the_output_cap_marks_a_reply_truncated_and_keeps_the_first_note(self):
        cap = local_attempt.OUTPUT_TOKENS
        self.assertEqual(cap, 4096)
        at_cap = self.attempt("cap", GOOD + "NOTE: keep the bound\nNOTE: later\n", cap, keep=True)
        self.assertEqual(at_cap["state"], "passed", at_cap)
        self.assertTrue(at_cap["truncated"])
        self.assertEqual(at_cap["note"], "keep the bound")
        self.assertTrue(Path(at_cap["sandbox"]).is_dir())
        below = self.attempt("below", GOOD + " NOTE: spaced\n", cap - 1)
        self.assertEqual((below["truncated"], below["note"], below["state"]), (False, None, "passed"))
        self.assertFalse(Path(below["sandbox"]).exists())
        missing = self.attempt("missing", GOOD, None)
        self.assertEqual((missing["truncated"], missing["state"]), (False, "passed"))
        self.assertEqual((self.repo / "notes.md").read_text(), "# Notes\n\n- old entry\n")


class EditBoundTests(unittest.TestCase):
    def test_a_later_block_edits_a_file_this_reply_just_created(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            created = [
                {"file": "docs/new.md", "search": "", "replace": "alpha\n"},
                {"file": "docs/new.md", "search": "alpha\n", "replace": "alpha\nbeta\n"},
            ]
            self.assertEqual(local_attempt.apply_edits(root, created, ["docs/new.md"]), ["docs/new.md"])
            self.assertEqual((root / "docs" / "new.md").read_text(), "alpha\nbeta\n")
            (root / "docs" / "new.md").unlink()
            missed = [
                {"file": "docs/new.md", "search": "", "replace": "alpha\n"},
                {"file": "docs/new.md", "search": "nope\n", "replace": "x\n"},
            ]
            with self.assertRaisesRegex(local_attempt.AttemptError, "found 0 times"):
                local_attempt.apply_edits(root, missed, ["docs/new.md"])
            self.assertFalse((root / "docs" / "new.md").exists())


class LogBoundTests(unittest.TestCase):
    def test_a_log_of_exactly_4000_characters_is_kept_and_the_tail_remains(self):
        self.assertEqual(gates.LOG_TAIL, 4000)
        stdout = "x" * (gates.LOG_TAIL - len(full_log("")))
        self.assertEqual(len(full_log(stdout)), gates.LOG_TAIL)
        self.assertEqual(rendered_log(stdout), full_log(stdout))
        longer = "HEADMARKER" + ("y" * 5000) + "TAILMARKER"
        logged = rendered_log(longer)
        self.assertEqual(logged, "...\n" + full_log(longer)[-gates.LOG_TAIL:])
        self.assertTrue(logged.endswith("TAILMARKER"))
        self.assertNotIn("HEADMARKER", logged)


if __name__ == "__main__":
    unittest.main()

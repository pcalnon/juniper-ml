#!/usr/bin/env python3
"""Bounds of util/orchestrator/ that tests/test_orchestrator.py leaves open.

Project:     juniper-ml
Sub-Project: orchestrator
Author:      Paul Calnon (pins drafted via Cursor in juniper-ml#2992, #2993 and #3002; reduced via Amp)
Created:     2026-12-19
Related:     util/orchestrator/context_pack.py, gates.py, local_attempt.py, probe.py, sandbox.py, triage.py, db.py,
             cli.py; tests/test_orchestrator.py

Each test here fails under a one-line change to util/orchestrator/ that tests/test_orchestrator.py passes; its
docstring names that change. The pack is what a local model sees and a cache hit is served unmeasured, so its byte cutoff,
budget and ranking are pinned. The refusal, the arc lookup and the raise check decide which task runs at all.
P3's paths and markers decide what is certified. sandbox.run's bubblewrap command is captured, not run, so its
containment is checked where bubblewrap is not installed (CI). Stdlib plus PyYAML; no model, GPU, network,
diff-cover or bubblewrap.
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
import unittest.mock
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "util"))
sys.path.insert(0, str(REPO / "tests"))
from orchestrator import cli, context_pack, db, gates, local_attempt, probe, sandbox  # noqa: E402
from orchestrator import triage as tri  # noqa: E402
from test_orchestrator import CFG, ML_AGENTS, git, make_repo, stand_in_tools, write_agents  # noqa: E402

GOOD = "FILE: notes.md\n<<<<<<< SEARCH\n- old entry\n=======\n- old entry\n- new entry\n>>>>>>> REPLACE\n"
NOTES = "# Notes\n\n- old entry\n"
WIDE = "WIDE_BUDGET_MARKER_"
NARROW = "NARROW_MEMORY_BODY"


def recording_runner(calls: list):
    def runner(checkout, argv, timeout):
        calls.append(list(argv))
        return subprocess.CompletedProcess(argv, 0, "", "")

    return runner


def model_called(*_args):
    raise AssertionError("the model was called")


def setenv_values(cmd: list[str], key: str) -> list[str]:
    return [cmd[i + 2] for i in range(len(cmd) - 2) if cmd[i] == "--setenv" and cmd[i + 1] == key]


class ExcerptTests(unittest.TestCase):
    def test_the_whole_file_cutoff_counts_bytes_and_includes_6000(self):
        """A file of exactly 6000 bytes is copied whole, counted in bytes; one byte more is numbered.

        Kills: `<=` to `<` in excerpt(); len(text) for len(text.encode()).
        """
        euro = "€"  # three bytes in UTF-8
        exact = euro * (context_pack.WHOLE_FILE_BYTES // 3)
        self.assertEqual(len(exact.encode()), context_pack.WHOLE_FILE_BYTES)
        self.assertEqual(context_pack.excerpt(exact, set(), 100000), exact)
        shown = context_pack.excerpt(exact + "x", set(), 100000)
        self.assertTrue(shown.startswith("1: "), shown[:24])

    def padded(self, early: str, late: str) -> tuple[str, int, int]:
        lines = [f"zzzz filler {i}" for i in range(context_pack.EXCERPT_HEAD)]
        lines += [f"xxxx filler {i}" for i in range(20)]
        early_at = len(lines)
        lines.append(early)
        lines += [f"xxxx filler {i}" for i in range(20)]
        late_at = len(lines)
        lines.append(late)
        while len("\n".join(lines).encode()) <= context_pack.WHOLE_FILE_BYTES:
            lines.append("xxxx filler pad")
        return "\n".join(lines) + "\n", early_at, late_at

    def test_a_line_naming_more_identifiers_wins_a_budget_for_one_window(self):
        """With room for one window, the line naming more identifiers wins over an earlier prose match.

        Kills: hits sorted by shared words alone, ignoring the identifier rank.
        """
        text, early_at, late_at = self.padded("wording parser_v2 notes appears early", "def apply_edits(parser_v2):")
        lines = text.splitlines()
        head = set(range(context_pack.EXCERPT_HEAD))
        budget = max(context_pack.tokens(context_pack._render(lines, head | {at})) for at in (early_at, late_at))
        self.assertGreater(context_pack.tokens(context_pack._render(lines, head | {early_at, late_at})), budget)
        shown = context_pack.excerpt(text, {"apply_edits", "parser_v2", "wording", "notes"}, budget)
        self.assertIn("def apply_edits(parser_v2):", shown)
        self.assertNotIn("appears early", shown)

    def test_a_prose_only_line_is_no_hit_while_an_identifier_is_in_play(self):
        """A line that shares only prose words is no hit while the task names an identifier.

        Kills: such a line counted as a hit.
        """
        text, early_at, late_at = self.padded("parser wording appears early", "def apply_edits():")
        lines = text.splitlines()
        budget = context_pack.tokens(context_pack._render(lines, set(range(context_pack.EXCERPT_HEAD)) | {early_at, late_at}))
        shown = context_pack.excerpt(text, {"apply_edits", "parser", "wording"}, budget)
        self.assertIn("def apply_edits():", shown)
        self.assertNotIn("appears early", shown)


class PackTests(unittest.TestCase):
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
        (self.memory / "wide.md").write_text(f"---\nname: {wide}\ndescription: {wide}\n---\n{WIDE}\n{'m' * 100000}\n")
        (self.memory / "narrow.md").write_text(f"---\nname: alpha_signal\ndescription: alpha_signal\n---\n{NARROW}\n")
        self.task = {"title": "Document frobnicate_widget alpha_signal", "description": "Update the alpha_signal note.", "files": ["notes.md", "missing.md"], "check": "true"}

    def build(self, budget=4000, **kw):
        return context_pack.build(self.task, "juniper-ml", self.juniper, self.checkout, budget, "T0", "m", self.memory, **kw)

    def test_a_memory_that_does_not_fit_is_skipped_and_a_smaller_match_is_kept(self):
        """A memory entry too big for the budget is skipped and a smaller match still goes in; a missing file is new.

        Kills: the memory loop stopping at the first entry that does not fit; the new-file marker dropped.
        """
        pack = self.build()
        self.assertEqual(pack["memory"], ["narrow.md"])
        self.assertIn(NARROW, pack["text"])
        self.assertNotIn(WIDE, pack["text"])
        self.assertIn("## missing.md\n\n```\n(new file: does not exist yet)\n```", pack["text"])
        self.assertIn("## notes.md\n\n```\nhello\n```", pack["text"])

    def test_the_cache_hits_only_for_the_same_budget(self):
        """A pack cached for one budget is not served for another.

        Kills: the budget left out of the cache key.
        """
        cache = self.juniper / "cache"
        wide = self.build(budget=100000, cache_dir=cache)
        self.assertIn(WIDE, wide["text"])
        self.assertTrue(self.build(budget=100000, cache_dir=cache)["cached"])
        tight = self.build(budget=4000, cache_dir=cache)
        self.assertFalse(tight["cached"])
        self.assertLessEqual(tight["tokens"], 4000)
        self.assertNotIn(WIDE, tight["text"])

    def test_a_call_the_task_names_is_excerpted_beside_an_identifier(self):
        """A task that says "add a curate() call" gets the file's curate( lines, though it also names a path.

        Kills: a call name left a prose word, so no line naming only it is a hit while a path is in play (§9.6:
        the census's curate() lines never reached attempts 45 to 49).
        """
        lines = [f"zzzz filler {i}" for i in range(context_pack.EXCERPT_HEAD)]
        lines += [f"xxxx filler {i}" for i in range(40)] + ['curate("util/old_tool.bash", "LIVE", "OTHER", "a verdict string")']
        lines += [f"xxxx filler {i}" for i in range(400)]
        (self.checkout / "census.py").write_text("\n".join(lines) + "\n")
        self.task = {"title": "Classify a pattern", "description": "Add a curate() call for util/new_drive.py after the existing ones.", "files": ["census.py"], "check": "true"}
        self.assertIn('curate("util/old_tool.bash"', self.build(budget=6000)["text"])

    def test_a_quoted_phrase_the_task_names_is_excerpted(self):
        """A task that quotes the sentence to change gets that sentence's line, over lines sharing more prose words.

        Kills: a quoted phrase left as prose words, so the window goes to the line sharing most words (attempt 39).
        """
        lines = [f"zzzz filler {i}" for i in range(context_pack.EXCERPT_HEAD)]
        for i in range(80):  # more windows sharing prose words than the budget holds
            lines += [f"xxxx filler {i}.{j}" for j in range(14)] + [f"Every merge recorded in the Authored list, every repository fact probed ({i})."]
        lines += [f"xxxx filler {i}" for i in range(14)] + ["through the API. Later moves are not reflected. The Pi probe and"]
        (self.checkout / "handoff.md").write_text("\n".join(lines) + "\n")
        self.task = {"title": "Qualify a sentence", "description": 'The sentence "Later moves are not reflected." must say every merge recorded in the Authored list is the exception for every repository fact probed.', "files": ["handoff.md"], "check": "true"}
        pack = self.build(budget=4000)
        self.assertIn("Later moves are not reflected. The Pi probe", pack["text"])

    def test_a_quoted_list_line_is_excerpted_over_lines_naming_the_files_directories(self):
        """Row 17 task 1's shape: two quoted list lines, and a path whose directory words fill the file.

        Kills: quotes paired across phrases ('" is stale: ... read "'), so the line to change is no key; the words of
        the file's directories kept as keys, so the many lines naming them tie with it and come first (attempt 37).
        """
        lines = [f"zzzz filler {i}" for i in range(context_pack.EXCERPT_HEAD)]
        for _ in range(400):  # more one-line windows than the budget holds, each sharing the task's prose words
            lines += ["xxxx filler", "xxxx filler"] + ["handoff_automated handoff_2026 juniper cascor open stale"]
        # Longer than a decoy, so the budget a decoy no longer fits in cannot hold it either.
        lines += [f"xxxx filler {i}" for i in range(14)] + ["  - juniper-cascor#673: open. (docs; auto-merge is armed, so an update-branch merges it)"]
        rel = "prompts/thread-handoff_automated/HANDOFF_2026-09/HANDOFF_2026-09-11_banner.md"
        (self.checkout / rel).parent.mkdir(parents=True)
        (self.checkout / rel).write_text("\n".join(lines) + "\n")
        self.task = {"title": "Record a merge", "description": f'In {rel}, the line "  - juniper-cascor#673: open." is stale. Make it read "  - juniper-cascor#673: merged, `e7c24896`." Change nothing else.', "files": [rel], "check": "true"}
        self.assertIn(f"{len(lines)}:   - juniper-cascor#673: open. (docs", self.build(budget=4000)["text"])  # the excerpt's line, not the task's quote

    def test_a_phrase_no_line_holds_falls_back_to_prose_matches(self):
        """A quoted phrase a line wrap splits matches no line; the lines sharing prose words are shown instead.

        Kills: the phrase making the excerpt identifier-only, so only the file's head is shown.
        """
        lines = [f"zzzz filler {i}" for i in range(context_pack.EXCERPT_HEAD)]
        lines += [f"xxxx filler {i}" for i in range(40)] + ["The probes are re-run at", "a later revision, said the banner."]
        lines += [f"xxxx filler {i}" for i in range(400)]
        (self.checkout / "handoff.md").write_text("\n".join(lines) + "\n")
        self.task = {"title": "Reword the banner", "description": 'Change "re-run at a later revision" in the banner.', "files": ["handoff.md"], "check": "true"}
        self.assertIn("a later revision, said the banner.", self.build(budget=4000)["text"])

    def test_conventions_are_included_when_present_and_optional(self):
        """The Conventions section goes into the pack when present, and the pack builds without it.

        Kills: conventions left out of the pack; a missing Conventions section made fatal.
        """
        self.assertIn("- Line length 512.", self.build()["text"])
        (self.juniper / "juniper-ml" / "AGENTS.md").write_text(ML_AGENTS.replace("## Conventions", "## Other", 1))
        pack = self.build()
        self.assertNotIn("- Line length 512.", pack["text"])
        self.assertIn("The reaper kills live runs.", pack["text"])


class GateTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo, self.base = make_repo(Path(tmp.name))
        self.tools = {"pre_commit": ["HOOK"], "python": sys.executable, "diff_cover": ["false"]}

    def judge(self, calls: list):
        return gates.run_gates(self.repo, self.base, {"check": "true"}, CFG, recording_runner(calls), self.tools)

    def test_p3_leaves_a_deleted_path_out_of_the_hook(self):
        """pre-commit gets only changed paths that still exist, and P3 skips when none is left.

        Kills: every changed path, deleted ones included, handed to pre-commit.
        """
        (self.repo / "notes.md").unlink()
        calls = []
        self.assertEqual(self.judge(calls)["gates"]["P3"], {"status": "skip", "reason": "no changed file left to check", "log": ""})
        self.assertEqual([argv for argv in calls if argv[0] == "HOOK"], [])
        (self.repo / "mod.py").write_text("def half(n):\n    return n / 2\n")
        calls = []
        self.assertEqual(self.judge(calls)["gates"]["P3"]["status"], "pass")
        self.assertEqual([argv[argv.index("--files") + 1 :] for argv in calls if argv[0] == "HOOK"], [["mod.py"]])

    def test_a_closing_conflict_marker_fails_p3_and_a_rule_line_does_not(self):
        """An added closing conflict marker fails P3; a Markdown rule line of `=======` does not.

        Kills: the marker check without `>>>>>>>`; the marker check with `=======`.
        """
        for line, status in ((">>>>>>>", "fail"), (">>>>>>> REPLACE", "fail"), ("=======", "pass")):
            with self.subTest(line=line):
                git(self.repo, "reset", "-q", "--hard", self.base)
                (self.repo / "notes.md").write_text("# Notes\n\n" + line + "\n")
                self.assertEqual(self.judge([])["gates"]["P3"]["status"], status)

    def test_a_gate_log_keeps_its_last_4000_characters(self):
        """A gate log keeps its last 4000 characters, and one of exactly 4000 is kept whole.

        Kills: a long log keeping its head; `<=` to `<` on the length.
        """

        def log(stdout: str) -> str:
            return gates._log(subprocess.CompletedProcess(["sh", "-c", "true"], 0, stdout, ""))

        prefix = "$ sh -c true\nexit 0\n"
        exact = "x" * (gates.LOG_TAIL - len(prefix))
        self.assertEqual(log(exact), prefix + exact)
        longer = "HEAD" + "y" * 5000 + "TAIL"
        self.assertEqual(log(longer), "...\n" + (prefix + longer)[-gates.LOG_TAIL :])


class AttemptTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.juniper = self.root / "Juniper"
        write_agents(self.juniper)
        self.repo, self.base = make_repo(self.juniper / "checkouts", "juniper-ml")
        self.conn = db.connect(self.root / "s.db")
        self.addCleanup(self.conn.close)
        self.arc = db.add_arc(self.conn, "a", "A", "text")
        self.boxes = self.root / "worktrees"
        self.kw = {"repo": self.repo, "juniper": self.juniper, "base": self.base, "sandbox_root": self.boxes, "results": self.root / "results", "runner": gates.plain_runner, "tools": stand_in_tools(self.root)}

    def task(self, title: str, exclusions=None):
        task_id = db.add_task(self.conn, self.arc, title, files=["notes.md"], category="docs", check_cmd="grep -q 'new entry' notes.md")
        self.triage(task_id, exclusions or [])
        return task_id

    def triage(self, task_id: int, exclusions: list[str]) -> None:
        result = tri.triage(db.task_input(self.row(task_id)), CFG)
        result["hard_exclusions"] = list(exclusions)
        db.record_triage(self.conn, task_id, result)

    def row(self, task_id: int):
        return self.conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()

    def nothing_started(self) -> None:
        self.assertEqual(self.conn.execute("SELECT COUNT(*) FROM attempts").fetchone()[0], 0)
        self.assertEqual(list(self.boxes.glob("sandbox--*")), [])

    def test_an_invalid_gate_spec_raises_before_any_attempt_row_or_sandbox(self):
        """An invalid gate spec raises before any attempt row or sandbox exists.

        Kills: local_attempt.run without its own check_spec, so run_gates finds the spec inside a sandbox.
        """
        task_id = self.task("Document the new entry")
        db.set_task_gates(self.conn, task_id, {"timeout_seconds": True})
        with self.assertRaisesRegex(ValueError, "timeout_seconds"):
            local_attempt.run(self.conn, CFG, self.row(task_id), "m", chat=lambda *a: {"message": {"content": GOOD}}, **self.kw)
        self.nothing_started()

    def test_refusal_reads_the_newest_triage(self):
        """attempt and probe refuse by the newest triage, and a re-triage without the exclusion runs.

        Kills: latest_triage reading the oldest row.
        """
        secret = ["hard exclusion: secrets (description)"]
        first = self.task("Document the new entry")
        self.triage(first, secret)
        with self.assertRaisesRegex(local_attempt.AttemptError, "secrets"):
            local_attempt.run(self.conn, CFG, self.row(first), "m", chat=model_called, **self.kw)
        with self.assertRaisesRegex(probe.ProbeError, "secrets"):
            probe.run(self.conn, CFG, self.row(first), ["m", "n"], chat=model_called, **self.kw)
        self.nothing_started()
        self.assertEqual(self.conn.execute("SELECT COUNT(*) FROM probes").fetchone()[0], 0)
        second = self.task("Document the other entry", secret)
        self.triage(second, [])
        result = local_attempt.run(self.conn, CFG, self.row(second), "m", chat=lambda *a: {"message": {"content": GOOD}}, **self.kw)
        self.assertEqual(result["state"], "passed", result)

    def test_an_errored_model_counts_in_the_probe_estimate(self):
        """A model whose attempt errored still counts in the probe's difficulty.

        Kills: the probe dropping `error` attempts from the estimate (one pass would then store NULL).
        """
        task_id = self.task("Document the new entry")

        def chat(model, messages, num_ctx, timeout):
            if model.startswith("down"):
                raise OSError("connection refused")
            return {"message": {"content": GOOD}, "eval_count": 50}

        for models, level, why in ((["m", "down"], 1, "1 of 2 models passed"), (["down-a", "down-b"], 3, "no model got partway")):
            with self.subTest(models=models):
                summary = probe.run(self.conn, CFG, self.row(task_id), models, chat=chat, **self.kw)
                self.assertEqual(summary["skipped"], [])
                self.assertEqual((summary["difficulty"], summary["reason"]), (level, why))
                stored = self.conn.execute("SELECT difficulty FROM probes WHERE id = ?", (summary["probe_id"],)).fetchone()[0]
                self.assertEqual(stored, level)
        self.assertEqual((self.repo / "notes.md").read_text(), NOTES)

    def test_a_reply_at_the_output_cap_is_marked_truncated(self):
        """A reply whose eval_count reaches the 4096-token cap is marked truncated; one below or without a count is not.

        Kills: `>=` to `>` on eval_count.
        """
        task_id = self.task("Document the new entry")
        self.assertEqual(local_attempt.OUTPUT_TOKENS, 4096)
        for count, truncated in ((4096, True), (4095, False), (None, False)):
            with self.subTest(eval_count=count):
                reply = {"message": {"content": GOOD}, **({"eval_count": count} if count is not None else {})}
                result = local_attempt.run(self.conn, CFG, self.row(task_id), "m", chat=lambda *a, r=reply: r, **self.kw)
                self.assertEqual((result["state"], result["truncated"]), ("passed", truncated))


class SandboxTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.repo, self.base = make_repo(self.root)
        self.boxes = self.root / "worktrees"

    def test_a_task_title_cannot_place_a_sandbox_outside_its_root(self):
        """A label with `..` and `/` cannot place a sandbox outside its root.

        Kills: a slug that keeps `.` and `/`.
        """
        box = sandbox.create(self.repo, "../../outside-escape", self.base, self.boxes)
        self.assertEqual(box.resolve().parent, self.boxes.resolve())
        self.assertTrue(box.name.startswith("sandbox--proj--outside-escape--"), box.name)
        self.assertEqual({p.name for p in self.root.iterdir()}, {"proj", "worktrees"})
        self.assertIn("--task--", sandbox.create(self.repo, "!!!", self.base, self.boxes).name)

    def test_run_contains_the_command_and_a_timeout_is_exit_124(self):
        """sandbox.run's bubblewrap command isolates the child, forwards only its allowed variables, and maps a timeout to 124.

        Kills: the whole environment passed; a caller's TMPDIR winning; --clearenv, --unshare-all or the timeout
        dropped; a timeout as exit 1. tests/test_orchestrator.py's bubblewrap test catches only the whole environment
        and a dropped --clearenv, and only where bubblewrap is installed, which it is not in CI's job.
        """
        box = self.root / "sandbox--proj--t"
        box.mkdir()
        canary = "canary-7f3a-bounds"
        outside = str(self.root / "elsewhere")
        captured = {}

        def fake_run(cmd, **kwargs):
            captured.update(cmd=cmd, kwargs=kwargs)
            raise subprocess.TimeoutExpired(cmd, kwargs.get("timeout"), output="partial", stderr="hung")

        with unittest.mock.patch.dict(os.environ, {"ORCH_BOUNDS_CANARY": canary, "TMPDIR": outside}), unittest.mock.patch.object(sandbox.subprocess, "run", side_effect=fake_run):
            result = sandbox.run(box, ["sh", "-c", "true"], 12.5, env={"TMPDIR": outside, "COVERAGE_FILE": "cov"}, binds=("/extra",))
        self.assertEqual((result.returncode, result.stdout), (124, "partial"))
        self.assertEqual(result.stderr, "hung\ntimed out after 12.5s")
        self.assertEqual(captured["kwargs"]["timeout"], 12.5)
        cmd = captured["cmd"]
        self.assertEqual(cmd[:4], ["bwrap", "--ro-bind", "/", "/"])
        for flag in ("--unshare-all", "--die-with-parent"):
            self.assertIn(flag, cmd)
        self.assertLess(cmd.index("--clearenv"), cmd.index("--setenv"))
        self.assertEqual(setenv_values(cmd, "TMPDIR"), [str(box.resolve() / "tmp" / "run")])
        self.assertEqual(setenv_values(cmd, "COVERAGE_FILE"), ["cov"])
        self.assertNotIn(canary, cmd)
        self.assertNotIn("ORCH_BOUNDS_CANARY", cmd)
        self.assertEqual(cmd[cmd.index("--chdir") + 1], str(box.resolve()))
        self.assertEqual(cmd[cmd.index("--") + 1 :], ["sh", "-c", "true"])
        self.assertIn("/extra", cmd)


class TriageAndCliTests(unittest.TestCase):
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

    def test_a_repeated_dot_slash_does_not_hide_a_hard_exclusion(self):
        """A path behind a repeated `./` is still matched against the hard exclusions.

        Kills: _norm stripping one leading `./` only.
        """
        for path, bare in (("././.github/workflows/ci.yml", ".github/workflows/ci.yml"), ("./././.env.secrets", ".env.secrets"), ("././util/experiment_stack.bash", "util/experiment_stack.bash")):
            with self.subTest(path=path):
                scores, _, excluded, _ = tri.score({"title": "Tidy the file", "files": [path]}, CFG)
                self.assertEqual(scores["criticality"], 3, excluded)
                self.assertTrue(any(item.endswith(f"({bare})") for item in excluded), excluded)
        scores, _, excluded, _ = tri.score({"title": "Tidy the notes", "files": ["././notes/plan.md"]}, CFG)
        self.assertEqual((scores["criticality"], excluded), (0, []))

    def test_a_numeric_looking_slug_is_that_arc(self):
        """A slug made of digits names its own arc; a digits-only ref is an id only when no slug matches.

        Kills: a digits-only ref looked up as an id even when an arc has that slug.
        """
        conn = db.connect(self.db)
        self.addCleanup(conn.close)
        for slug, title in (("alpha", "Alpha title"), ("1", "Numeric slug"), ("01", "Padded slug")):
            db.add_arc(conn, slug, title, "text")
        self.assertEqual([db.get_arc(conn, ref)["title"] for ref in ("1", "01")], ["Numeric slug", "Padded slug"])
        self.assertEqual(db.get_arc(conn, "3")["slug"], "01")
        code, out, err = self.run_cli("status", "--arc", "1")
        self.assertEqual(code, 0, err)
        self.assertIn("Numeric slug", out)
        self.assertNotIn("Alpha title", out)

    def test_a_boolean_raise_score_or_a_blank_reason_adds_no_task(self):
        """A boolean raise score or a whitespace-only reason fails the decomposition with no task added.

        Kills: check_raises accepting a bool as an integer score; accepting a whitespace-only reason.
        """
        handoff = self.dir / "HANDOFF_bounds.md"
        handoff.write_text("# Bounds\n\nbody\n")
        self.assertEqual(self.run_cli("arc", "add", str(handoff), "--slug", "bounds")[0], 0)
        for name, raise_ in (("true", {"score": True, "reason": "cause unknown"}), ("false", {"score": False, "reason": "cause unknown"}), ("blank", {"score": 2, "reason": "   "})):
            with self.subTest(name=name):
                path = self.dir / f"{name}.yaml"
                path.write_text(yaml.safe_dump({"tasks": [{"title": "Fix the parser", "raises": {"difficulty": raise_}}]}))
                code, _out, err = self.run_cli("arc", "decompose", "bounds", "--file", str(path))
                self.assertEqual(code, 2, err)
                self.assertIn("raises.difficulty", err)
                with contextlib.closing(sqlite3.connect(self.db)) as conn:
                    self.assertEqual(conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0], 0)


if __name__ == "__main__":
    unittest.main()

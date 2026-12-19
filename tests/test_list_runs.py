"""Tests for ``util/experiments/list_runs.py`` (CLI experimentation plan §13.3, Wave 7.2).

``util/`` is not pre-commit-lint-gated, so this unittest is the gate. Synthetic
``RUN_ROOT`` fixtures only — no live launcher state is read or touched. The
destructive-path arms pin the ``generated_prompt_index``-style safety contract:
``--prune`` without ``--yes`` (or under ``--dry-run``) removes nothing; a run
whose recorded pid is alive with its recorded cmdline is never pruned.
"""

from __future__ import annotations

import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from contextlib import redirect_stdout
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
MODULE_PATH = REPO_ROOT / "util" / "experiments" / "list_runs.py"

spec = importlib.util.spec_from_file_location("list_runs", MODULE_PATH)
list_runs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(list_runs)


def _mk_run(root: Path, run_id: str, *, torn_down: bool = False, experiment: str = "exp", ports: "dict | None" = None, cells: int = 0) -> Path:
    run = root / run_id
    (run / "logs").mkdir(parents=True)
    payload = {"run_id": run_id, "experiment": experiment, "data": 8110, "cascor": None, "recurrence": 8260, "grafana_bridge": False}
    payload.update(ports or {})
    (run / "ports.json").write_text(json.dumps(payload))
    if torn_down:
        (run / "teardown.json").write_text(json.dumps({"run_id": run_id, "services_stopped": [], "ports_released": []}))
    for i in range(cells):
        cell = run / f"cell-{i}"
        cell.mkdir()
        (cell / "manifest.json").write_text("{}")
    return run


class ScanTest(unittest.TestCase):
    def test_scan_parses_convention_dirs_and_ignores_others(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _mk_run(root, "20260801T000000Z-aaaa", torn_down=True)
            (root / "not-a-run").mkdir()
            (root / "20260801T000000Z-zzzz").mkdir()  # non-hex suffix — not a run
            rows = list_runs.scan(root)
            self.assertEqual([r["run_id"] for r in rows], ["20260801T000000Z-aaaa"])
            self.assertEqual(rows[0]["state"], "down")
            self.assertEqual(rows[0]["created_utc"], "2026-08-01T00:00:00+00:00")
            self.assertEqual(rows[0]["experiment"], "exp")
            self.assertEqual(rows[0]["ports"], {"data": 8110, "recurrence": 8260})

    def test_states_down_stale_and_live(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _mk_run(root, "20260801T000001Z-aaaa", torn_down=True)
            _mk_run(root, "20260801T000002Z-bbbb")  # no teardown, no pidfiles -> stale
            live = _mk_run(root, "20260801T000003Z-cccc")
            proc = subprocess.Popen(["sleep", "60"])
            try:
                time.sleep(0.1)
                (live / "juniper-recurrence.pid").write_text(f"{proc.pid}\n")
                (live / "juniper-recurrence.cmdline").write_text(Path(f"/proc/{proc.pid}/cmdline").read_bytes().decode().replace("\0", " "))
                states = {r["run_id"][-4:]: r["state"] for r in list_runs.scan(root)}
                self.assertEqual(states, {"aaaa": "down", "bbbb": "stale", "cccc": "up?"})
            finally:
                proc.kill()
                proc.wait()

    def test_dead_pid_with_recorded_cmdline_is_stale(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run = _mk_run(root, "20260801T000004Z-dddd")
            proc = subprocess.Popen(["sleep", "60"])
            cmdline = Path(f"/proc/{proc.pid}/cmdline").read_bytes().decode().replace("\0", " ")
            proc.kill()
            proc.wait()
            (run / "svc.pid").write_text(f"{proc.pid}\n")
            (run / "svc.cmdline").write_text(cmdline)
            self.assertEqual(list_runs.scan(root)[0]["state"], "stale")

    def test_cells_enumerated(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _mk_run(root, "20260801T000005Z-eeee", torn_down=True, cells=3)
            self.assertEqual(len(list_runs.scan(root)[0]["cells"]), 3)


class CliTest(unittest.TestCase):
    def _run(self, *argv: str) -> str:
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = list_runs.main(list(argv))
        self.assertEqual(rc, 0)
        return buf.getvalue()

    def test_json_shape_and_older_than_filter(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _mk_run(root, "20200101T000000Z-aaaa", torn_down=True)
            _mk_run(root, "20990101T000000Z-bbbb", torn_down=True)
            out = json.loads(self._run("--run-root", str(root), "--json", "--older-than", "30"))
            self.assertEqual([r["run_id"] for r in out["runs"]], ["20200101T000000Z-aaaa"])
            self.assertEqual(out["pruned"], [])

    def test_prune_without_yes_removes_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run = _mk_run(root, "20200101T000000Z-aaaa", torn_down=True)
            out = self._run("--run-root", str(root), "--prune", "--older-than", "1")
            self.assertIn("WOULD PRUNE (missing --yes)", out)
            self.assertTrue(run.exists())

    def test_prune_dry_run_removes_nothing_even_with_yes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run = _mk_run(root, "20200101T000000Z-aaaa", torn_down=True)
            out = self._run("--run-root", str(root), "--prune", "--older-than", "1", "--yes", "--dry-run")
            self.assertIn("WOULD PRUNE (--dry-run)", out)
            self.assertTrue(run.exists())

    def test_prune_yes_removes_only_down_and_stale(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            down = _mk_run(root, "20200101T000000Z-aaaa", torn_down=True)
            stale = _mk_run(root, "20200101T000001Z-bbbb")
            live = _mk_run(root, "20200101T000002Z-cccc")
            proc = subprocess.Popen(["sleep", "60"])
            try:
                time.sleep(0.1)
                (live / "svc.pid").write_text(f"{proc.pid}\n")
                (live / "svc.cmdline").write_text(Path(f"/proc/{proc.pid}/cmdline").read_bytes().decode().replace("\0", " "))
                out = self._run("--run-root", str(root), "--prune", "--older-than", "1", "--yes")
                self.assertFalse(down.exists(), "torn-down old run must be pruned")
                self.assertFalse(stale.exists(), "stale old run must be pruned")
                self.assertTrue(live.exists(), "a run with a live recorded pid must NEVER be pruned")
                self.assertIn("SKIP (live recorded pid)", out)
            finally:
                proc.kill()
                proc.wait()

    def test_empty_root_lists_cleanly(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = self._run("--run-root", str(Path(tmp) / "missing"))
            self.assertIn("No experiment runs", out)


class SymlinkCandidateTest(unittest.TestCase):
    """A symlinked run id that is a prune candidate is skipped, and prune goes on (ruling S23-Q3, juniper-ml#2878).

    ``scan`` lists the link (``Path.is_dir`` follows it) and ``classify`` reads the run the link names, so a link to a
    ``down`` or ``stale`` run is a candidate. ``shutil.rmtree`` refuses a symlink: before the skip, the prune ended at the
    link with an uncaught ``OSError`` (exit 1), kept every candidate after it and printed neither its ``SKIP`` lines nor
    ``--json``. Prune now prints ``SKIP (symbolic link, not followed): <run_id>``, leaves the link, never follows it, and
    prunes the other candidates; ``--dry-run`` and a prune without ``--yes`` print the same line in place of
    ``WOULD PRUNE``. A link never protects the run it names (ruling S24-Q4): a run inside the root that a link names is
    pruned under its own name when it is a candidate, and the link is left pointing at nothing.
    """

    LINK_ID = "20200101T000001Z-bbbb"
    SKIP_LINE = "SKIP (symbolic link, not followed): 20200101T000001Z-bbbb"

    def _plant(self, base: Path, *, link_target_torn_down: bool) -> "tuple[Path, Path, Path, list[Path]]":
        """A run root holding a real down run, the link (sorting second), a real down run and a stale run."""
        root = base / "runs"
        root.mkdir()
        outside = _mk_run(base, "outside-run", torn_down=link_target_torn_down)
        evidence = outside / "evidence.txt"
        evidence.write_text("keep")
        link = root / self.LINK_ID
        link.symlink_to(outside, target_is_directory=True)
        real = [
            _mk_run(root, "20200101T000000Z-aaaa", torn_down=True),
            _mk_run(root, "20200101T000002Z-cccc", torn_down=True),
            _mk_run(root, "20200101T000003Z-dddd"),
        ]
        return root, link, evidence, real

    def _run(self, *argv: str) -> str:
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = list_runs.main(list(argv))
        self.assertEqual(rc, 0)
        return buf.getvalue()

    def _assert_link_untouched(self, link: Path, evidence: Path) -> None:
        self.assertTrue(link.is_symlink(), "the link itself must be left")
        self.assertEqual(evidence.read_text(), "keep", "the directory the link names must be left")
        self.assertFalse(evidence.parent.is_symlink())

    def test_prune_yes_skips_a_symlinked_down_run_and_prunes_every_other_candidate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root, link, evidence, real = self._plant(Path(tmp), link_target_torn_down=True)
            self.assertEqual({r["run_id"]: r["state"] for r in list_runs.scan(root)}[self.LINK_ID], "down")
            out = self._run("--run-root", str(root), "--prune", "--older-than", "1", "--yes")
            self.assertIn(self.SKIP_LINE, out)
            self.assertNotIn(f"PRUNED: {self.LINK_ID}", out)
            for run in real:
                self.assertFalse(run.exists(), f"{run.name} sorts around the link and must still be pruned")
                self.assertIn(f"PRUNED: {run.name}", out)
            self._assert_link_untouched(link, evidence)

    def test_prune_json_still_prints_and_does_not_count_the_link_as_pruned(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root, link, evidence, real = self._plant(Path(tmp), link_target_torn_down=False)
            out = self._run("--run-root", str(root), "--prune", "--older-than", "1", "--yes", "--json")
            start = out.index("{\n")  # the SKIP and PRUNED lines come first, then the JSON document
            payload = json.loads(out[start:])
            self.assertEqual(payload["pruned"], [run.name for run in real])
            states = {r["run_id"]: r["state"] for r in payload["runs"]}
            self.assertEqual(states[self.LINK_ID], "stale", "a link to a stale run is a candidate too")
            self.assertIn(self.SKIP_LINE, out)
            self._assert_link_untouched(link, evidence)

    def test_a_preview_names_the_link_as_skipped_not_as_would_prune(self) -> None:
        for extra, note in ((("--yes", "--dry-run"), "--dry-run"), ((), "missing --yes")):
            with self.subTest(note=note), tempfile.TemporaryDirectory() as tmp:
                root, link, evidence, real = self._plant(Path(tmp), link_target_torn_down=True)
                out = self._run("--run-root", str(root), "--prune", "--older-than", "1", *extra)
                self.assertIn(self.SKIP_LINE, out)
                self.assertNotIn(f"WOULD PRUNE ({note}): {self.LINK_ID}", out)
                for run in real:
                    self.assertIn(f"WOULD PRUNE ({note}): {run.name}", out)
                    self.assertTrue(run.exists())
                self._assert_link_untouched(link, evidence)

    def test_a_second_link_naming_a_run_in_the_root_is_skipped_too(self) -> None:
        """Every symlinked candidate is set aside, wherever it points, so a second link cannot end the prune.

        The second link names ``aaaa``, a run inside the root that is a candidate under its own name; what prune does
        with that run is pinned by ``test_a_link_never_protects_the_run_it_names``.
        """
        with tempfile.TemporaryDirectory() as tmp:
            root, link, evidence, real = self._plant(Path(tmp), link_target_torn_down=True)
            inner_id = "20200101T000004Z-eeee"
            inner = root / inner_id
            inner.symlink_to(real[0].name, target_is_directory=True)
            out = self._run("--run-root", str(root), "--prune", "--older-than", "1", "--yes")
            self.assertIn(self.SKIP_LINE, out)
            self.assertIn(f"SKIP (symbolic link, not followed): {inner_id}", out)
            self.assertNotIn(f"PRUNED: {inner_id}", out)
            self.assertTrue(inner.is_symlink(), "the second link itself must be left")
            for run in real[1:]:
                self.assertFalse(run.exists(), f"{run.name} must still be pruned")
            self._assert_link_untouched(link, evidence)

    def test_a_link_never_protects_the_run_it_names(self) -> None:
        """A candidate inside the root that a link names is pruned under its own name; the link is left (ruling S24-Q4).

        The run's own state decides. A second link names ``aaaa`` (``down``) or ``dddd`` (``stale``), sorting after it
        (``eeee``, written relative) or before it (``0000``, written absolute). ``--yes``, with or without ``--json``,
        prunes that run as itself, skips the link with its ``SKIP`` line and leaves it, now pointing at nothing, and
        exits 0. A preview (``--dry-run``, or no ``--yes``) names the run as ``WOULD PRUNE`` and the link as skipped, and
        removes nothing.
        """
        modes = ((("--yes",), None), (("--yes", "--json"), None), (("--yes", "--dry-run"), "--dry-run"), ((), "missing --yes"))
        for index, state in ((0, "down"), (2, "stale")):
            for inner_id, absolute in (("20200101T000004Z-eeee", False), ("20191231T235959Z-0000", True)):
                for extra, note in modes:
                    with self.subTest(state=state, link=inner_id, mode=" ".join(extra) or "no --yes"), tempfile.TemporaryDirectory() as tmp:
                        root, link, evidence, real = self._plant(Path(tmp), link_target_torn_down=True)
                        target = real[index]
                        inner = root / inner_id
                        inner.symlink_to(target if absolute else target.name, target_is_directory=True)
                        self.assertEqual({r["run_id"]: r["state"] for r in list_runs.scan(root)}[inner_id], state)
                        out = self._run("--run-root", str(root), "--prune", "--older-than", "1", *extra)
                        self.assertIn(f"SKIP (symbolic link, not followed): {inner_id}", out)
                        self.assertTrue(inner.is_symlink(), "the link itself must be left")
                        if note is None:
                            self.assertIn(f"PRUNED: {target.name} [{state}]", out)
                            self.assertNotIn(f"PRUNED: {inner_id}", out)
                            self.assertFalse(target.exists(), "a link must not protect the run it names")
                            self.assertFalse(inner.exists(), "the link is left pointing at nothing")
                        else:
                            self.assertIn(f"WOULD PRUNE ({note}): {target.name} [{state}]", out)
                            self.assertNotIn(f"WOULD PRUNE ({note}): {inner_id}", out)
                            self.assertTrue(target.exists(), "a preview removes nothing")
                            self.assertTrue(inner.exists())
                        self._assert_link_untouched(link, evidence)

    def test_a_link_never_condemns_a_run_its_own_row_leaves(self) -> None:
        """A link that is a candidate never prunes the run inside the root that it names when that run's own row is left.

        The link's name is old enough for ``--older-than 1``; the run it names (``ffff``, dated 2099) is not, so that
        run's own row leaves it on disk. Pruning what a skipped link resolves to, even only inside the run root, deletes it.
        """
        with tempfile.TemporaryDirectory() as tmp:
            root, link, evidence = self._plant(Path(tmp), link_target_torn_down=True)[:3]
            young = _mk_run(root, "20990101T000000Z-ffff", torn_down=True)
            inner = root / "20200101T000004Z-eeee"
            inner.symlink_to(young.name, target_is_directory=True)
            out = self._run("--run-root", str(root), "--prune", "--older-than", "1", "--yes")
            self.assertIn(f"SKIP (symbolic link, not followed): {inner.name}", out)
            self.assertNotIn(young.name, out)
            self.assertTrue((young / "ports.json").is_file(), "a link must not condemn the run it names")
            self.assertTrue(inner.is_symlink())
            self.assertTrue(inner.exists())
            self._assert_link_untouched(link, evidence)


if __name__ == "__main__":
    unittest.main()

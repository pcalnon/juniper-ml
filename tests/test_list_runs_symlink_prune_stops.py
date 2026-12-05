#!/usr/bin/env python3
"""``--prune --yes`` stops when a symlinked run id refuses ``rmtree``.

``scan`` lists a symlink to a directory because ``Path.is_dir`` follows it, and
stores the link as ``path``. ``--prune --yes`` passes that path to
``shutil.rmtree``. Python 3.12 raises ``OSError: Cannot call rmtree on a
symbolic link`` and ``main`` does not catch it, so a later ``down`` directory
stays, the ``SKIP`` lines after the removal loop are not printed, and
``--json`` is not printed. ``ignore_errors=True`` swallows that refusal and
the loop continues, which deletes the later directory.
``tests/test_list_runs.py`` plants only real directories, so that swallow stays
green there.

A symlink whose teardown names a process that outlived teardown is not a
candidate. Prune returns 0, prints its ``SKIP`` line, and still removes a later
``down`` directory. A dangling symlink, and a symlink to a file, fail
``Path.is_dir`` and are not rows, so they do not stop that removal either.
"""

from __future__ import annotations

import importlib.util
import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
MODULE_PATH = REPO_ROOT / "util" / "experiments" / "list_runs.py"

spec = importlib.util.spec_from_file_location("list_runs_symlink_prune_stops", MODULE_PATH)
list_runs = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(list_runs)


def _down(root: Path, run_id: str) -> Path:
    run = root / run_id
    run.mkdir()
    (run / "teardown.json").write_text(json.dumps({"not_stopped": []}))
    return run


class SymlinkPruneStopsTest(unittest.TestCase):
    def test_prune_raises_and_does_not_reach_later_candidates(self) -> None:
        early_id = "20200101T000000Z-aaaa"
        link_id = "20200101T000001Z-bbbb"
        later_id = "20200101T000002Z-cccc"
        kept_id = "20200101T000003Z-dddd"
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = base / "runs"
            root.mkdir()
            outside = base / "outside"
            outside.mkdir()
            evidence = outside / "evidence.txt"
            evidence.write_text("keep")
            (outside / "teardown.json").write_text(json.dumps({"not_stopped": []}))

            early = _down(root, early_id)
            link = root / link_id
            link.symlink_to(os.path.relpath(outside, root), target_is_directory=True)
            later = _down(root, later_id)
            kept = root / kept_id
            kept.mkdir()
            (kept / "teardown.json").write_text(json.dumps({"not_stopped": ["relay"]}))

            buf = io.StringIO()
            with self.assertRaises(OSError) as caught:
                with redirect_stdout(buf):
                    list_runs.main(["--run-root", str(root), "--json", "--prune", "--older-than", "1", "--yes"])
            self.assertIn("Cannot call rmtree on a symbolic link", str(caught.exception))
            out = buf.getvalue()
            self.assertIn(f"PRUNED: {early_id} [down]", out)
            self.assertNotIn(later_id, out)
            self.assertNotIn(kept_id, out)
            self.assertNotIn("SKIP", out)
            self.assertNotIn("run_root", out)
            self.assertFalse(early.exists())
            self.assertTrue((later / "teardown.json").is_file())
            self.assertTrue((kept / "teardown.json").is_file())
            self.assertTrue(link.is_symlink())
            self.assertEqual(evidence.read_text(), "keep")
            self.assertTrue(outside.is_dir())
            self.assertFalse(outside.is_symlink())

    def test_not_stopped_symlink_does_not_stop_a_later_prune(self) -> None:
        link_id = "20200101T000000Z-aaaa"
        later_id = "20200101T000001Z-bbbb"
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = base / "runs"
            root.mkdir()
            outside = base / "outside"
            outside.mkdir()
            evidence = outside / "evidence.txt"
            evidence.write_text("keep")
            (outside / "teardown.json").write_text(json.dumps({"not_stopped": ["relay"]}))
            link = root / link_id
            link.symlink_to(outside, target_is_directory=True)
            later = _down(root, later_id)

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = list_runs.main(["--run-root", str(root), "--prune", "--older-than", "1", "--yes"])
            self.assertEqual(rc, 0)
            out = buf.getvalue()
            self.assertIn(f"SKIP (its teardown left a process running): {link_id}", out)
            self.assertIn(f"PRUNED: {later_id} [down]", out)
            self.assertNotIn("symbolic link", out)
            self.assertFalse(later.exists())
            self.assertTrue(link.is_symlink())
            self.assertEqual(evidence.read_text(), "keep")
            self.assertTrue(outside.is_dir())
            self.assertFalse(outside.is_symlink())

    def test_dangling_and_file_symlinks_are_not_runs(self) -> None:
        dangling_id = "20200101T000000Z-aaaa"
        file_id = "20200101T000001Z-bbbb"
        real_id = "20200101T000002Z-cccc"
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = base / "runs"
            root.mkdir()
            dangling = root / dangling_id
            dangling.symlink_to(base / "missing")
            payload = base / "note.txt"
            payload.write_text("keep")
            file_link = root / file_id
            file_link.symlink_to(payload)
            real = _down(root, real_id)

            self.assertEqual([row["run_id"] for row in list_runs.scan(root)], [real_id])
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = list_runs.main(["--run-root", str(root), "--prune", "--older-than", "1", "--yes"])
            self.assertEqual(rc, 0)
            self.assertIn(f"PRUNED: {real_id} [down]", buf.getvalue())
            self.assertFalse(real.exists())
            self.assertTrue(dangling.is_symlink())
            self.assertFalse(dangling.exists())
            self.assertTrue(file_link.is_symlink())
            self.assertEqual(payload.read_text(), "keep")


if __name__ == "__main__":
    unittest.main()

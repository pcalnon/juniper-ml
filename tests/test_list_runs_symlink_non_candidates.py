#!/usr/bin/env python3
"""A symlinked run id that prune never hands to ``rmtree`` does not stop ``--prune --yes``.

``scan`` lists a symlink to a directory because ``Path.is_dir`` follows it, and
``classify`` reads the ``teardown.json`` the link leads to. A link whose teardown
names a process that outlived teardown is ``not_stopped``, so it is not a
candidate: prune returns 0, prints its ``SKIP`` line, and still removes a later
``down`` directory, and the link and the directory outside the run root that it
names are left.
Classifying every symlink as ``stale`` makes that link a candidate, so its
``not_stopped`` ``SKIP`` line is gone. A dangling symlink, and a symlink to a
file, fail ``Path.is_dir`` and are not rows, so they do not stop that removal
either; a ``scan`` that took any symlink would list them, and
``tests/test_list_runs.py`` plants neither, so that change stays green there.

What prune does with a symlinked run that IS a candidate (``down`` or ``stale``)
is pinned by ``SymlinkCandidateTest`` in ``tests/test_list_runs.py``, not here;
``tests/test_list_runs_symlink_target.py`` pins that a directory outside the run
root that such a link names survives.
"""

from __future__ import annotations

import importlib.util
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
MODULE_PATH = REPO_ROOT / "util" / "experiments" / "list_runs.py"

spec = importlib.util.spec_from_file_location("list_runs_symlink_non_candidates", MODULE_PATH)
list_runs = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(list_runs)


def _down(root: Path, run_id: str) -> Path:
    run = root / run_id
    run.mkdir()
    (run / "teardown.json").write_text(json.dumps({"not_stopped": []}))
    return run


class SymlinkNonCandidateTest(unittest.TestCase):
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

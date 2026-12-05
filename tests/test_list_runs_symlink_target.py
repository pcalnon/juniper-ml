#!/usr/bin/env python3
"""``--prune`` must not delete the directory a symlinked run id names.

``scan`` accepts a symlink whose name matches a run id, because ``Path.is_dir``
follows it, and stores the link as the row's path. ``--prune --yes`` then passes
that path to ``shutil.rmtree``. Python 3.12 refuses ``rmtree`` on a symlink, so
the directory the link names survives. Resolving the path first deletes that
directory, including one that sits outside the run root.

``tests/test_list_runs_classify_guards.py`` plants only real directories, so
that resolve stays green there. The launcher already refuses a symlinked run id
(juniper-ml#2764); this is the pruner's side of the same rule. A real ``down``
run that sorts first is still removed. The call may raise once it reaches the
symlink; that refusal is what keeps the target.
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

spec = importlib.util.spec_from_file_location("list_runs_symlink_target", MODULE_PATH)
list_runs = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(list_runs)


class SymlinkTargetTest(unittest.TestCase):
    def test_prune_removes_a_real_down_run_and_leaves_the_symlinked_directory(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = base / "runs"
            root.mkdir()
            outside = base / "outside"
            outside.mkdir()
            evidence = outside / "evidence.txt"
            evidence.write_text("keep")
            (outside / "teardown.json").write_text(json.dumps({"not_stopped": []}))

            real = root / "20200101T000000Z-aaaa"
            real.mkdir()
            (real / "teardown.json").write_text(json.dumps({"not_stopped": []}))

            link = root / "20200101T000001Z-bbbb"
            link.symlink_to(os.path.relpath(outside, root), target_is_directory=True)
            self.assertTrue(link.is_symlink())
            self.assertEqual(link.resolve(), outside.resolve())

            try:
                with redirect_stdout(io.StringIO()):
                    list_runs.main(["--run-root", str(root), "--prune", "--older-than", "1", "--yes"])
            except OSError as exc:
                self.assertIn("symbolic link", str(exc).lower())

            self.assertFalse(real.exists(), "a real down run that sorts first must still be pruned")
            self.assertTrue(evidence.is_file())
            self.assertEqual(evidence.read_text(), "keep")
            self.assertTrue(outside.is_dir())
            self.assertFalse(outside.is_symlink())


if __name__ == "__main__":
    unittest.main()

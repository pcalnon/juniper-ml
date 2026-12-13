#!/usr/bin/env python3
"""``--prune`` must not delete a directory outside the run root that a symlinked run id names.

``scan`` accepts a symlink whose name matches a run id, because ``Path.is_dir``
follows it, and stores the link as the row's path. Whatever ``--prune --yes``
does with that row, a directory outside the run root that the link names must
survive: resolving the link and deleting what it names would delete it.

``tests/test_list_runs_classify_guards.py`` plants only real directories, so
that deletion stays green there. The launcher already refuses a symlinked run id
(juniper-ml#2764); this is the pruner's side of the same rule. A real ``down``
run that sorts first is still removed. The test accepts any outcome that keeps
the target: prune skips the link, removes only the link, or hands it to
``shutil.rmtree``, which refuses a symlink and raises. The refusal's text is
``exc.args[0]``: ``rmtree`` sets the error's filename, so ``str(exc)`` on current
CPython is ``[Errno None] None: '<path>'``.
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
                self.assertIn("symbolic link", str(exc.args[0]).lower())

            self.assertFalse(real.exists(), "a real down run that sorts first must still be pruned")
            self.assertTrue(evidence.is_file())
            self.assertEqual(evidence.read_text(), "keep")
            self.assertTrue(outside.is_dir())
            self.assertFalse(outside.is_symlink())


if __name__ == "__main__":
    unittest.main()

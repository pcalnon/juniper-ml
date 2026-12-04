"""A run directory that has no ``logs/`` yet still keeps the launcher transcript there.

``StackLogTest`` in ``tests/test_run_suite.py`` always has ``logs/`` already: the stub
launcher runs ``mkdir -p``, and the direct calls mkdir it before ``_keep_stack_log``.
Deleting the ``mkdir`` that creates a missing ``logs/`` leaves that suite green and
this call returns ``None``, so the transcript the run dir was supposed to keep is
dropped. That is the evidence loss juniper-ml#2752 closed for a run dir the launcher
did make.
"""

from __future__ import annotations

import importlib.util
import io
import tempfile
import unittest
import unittest.mock
from contextlib import redirect_stderr
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
MODULE_PATH = REPO_ROOT / "util" / "experiments" / "run_suite.py"

spec = importlib.util.spec_from_file_location("run_suite_missing_logs", MODULE_PATH)
run_suite = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(run_suite)


class MissingLogsDirTest(unittest.TestCase):
    RUN_ID = "20261204T000000Z-cd34"

    def test_a_run_dir_without_logs_keeps_the_transcript_there(self) -> None:
        """``logs/`` is created under the run dir. Absence is not a reason to use the cell dir."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        run_root = root / "runroot"
        run_dir = run_root / self.RUN_ID
        run_dir.mkdir(parents=True)
        cell_dir = root / "cell"
        cell_dir.mkdir()
        self.assertFalse((run_dir / "logs").exists())

        err = io.StringIO()
        with unittest.mock.patch.object(run_suite, "DEFAULT_RUN_ROOT", run_root), redirect_stderr(err):
            kept = run_suite._keep_stack_log("up", "the transcript\n", self.RUN_ID, cell_dir)

        log = run_dir / "logs" / "stack_up.log"
        self.assertEqual(kept, str(log))
        self.assertEqual(log.read_text(encoding="utf-8"), "the transcript\n")
        self.assertTrue((run_dir / "logs").is_dir())
        self.assertFalse((run_dir / "logs").is_symlink())
        self.assertEqual(sorted(p.name for p in run_dir.iterdir()), ["logs"])
        self.assertEqual(sorted(p.name for p in (run_dir / "logs").iterdir()), ["stack_up.log"])
        self.assertEqual(list(cell_dir.iterdir()), [])
        self.assertEqual(err.getvalue(), "")


if __name__ == "__main__":
    unittest.main()

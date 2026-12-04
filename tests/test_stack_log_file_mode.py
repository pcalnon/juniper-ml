"""The launcher transcript ``_keep_stack_log`` creates is private to its owner.

juniper-ml#2764's CodeQL pass (``py/overly-permissive-file``) moved that write from
mode ``0644`` to ``0600``, through ``open``'s opener so the file object owns the fd
and ``O_NOFOLLOW`` still applies. ``tests/test_run_suite.py`` pins where the file
lands, that a symlink is not followed, and that a lone surrogate is escaped. It
never reads the mode, so ``0644``, ``0666``, or a bare ``os.open`` (``0777`` before
the process umask) all stay green.

The mask is forced to ``0`` for the create. A wider mode must not pass because the
ambient umask happened to clear the extra bits.
"""

from __future__ import annotations

import importlib.util
import io
import os
import stat
import tempfile
import unittest
import unittest.mock
from contextlib import contextmanager, redirect_stderr
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent
_MODULE_PATH = _REPO_ROOT / "util" / "experiments" / "run_suite.py"
_spec = importlib.util.spec_from_file_location("run_suite_stack_log_mode", _MODULE_PATH)
run_suite = importlib.util.module_from_spec(_spec)
assert _spec.loader is not None
_spec.loader.exec_module(run_suite)

_RUN_ID = "20261204T231600Z-a600"
_TRANSCRIPT = "allocated juniper-data port 8110\n"


@contextmanager
def _umask_zero():
    previous = os.umask(0)
    try:
        yield
    finally:
        os.umask(previous)


class StackLogFileModeTest(unittest.TestCase):
    def _keep(self, run_root: Path, cell_dir: Path, run_id: str | None) -> tuple[str | None, str]:
        err = io.StringIO()
        with unittest.mock.patch.object(run_suite, "DEFAULT_RUN_ROOT", run_root), redirect_stderr(err), _umask_zero():
            kept = run_suite._keep_stack_log("up", _TRANSCRIPT, run_id, cell_dir)
        return kept, err.getvalue()

    def _assert_private(self, kept: str | None, err: str, parent: Path) -> None:
        self.assertEqual(err, "")
        self.assertIsNotNone(kept)
        path = Path(kept)
        self.assertEqual(path.parent, parent)
        self.assertTrue(path.is_file())
        self.assertFalse(path.is_symlink())
        self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)
        self.assertEqual(path.read_text(encoding="utf-8"), _TRANSCRIPT)

    def test_a_run_dir_transcript_is_owner_only_under_umask_zero(self) -> None:
        """The file beside the run's other evidence is ``0600``, not the ``0644`` CodeQL rejected."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run_root = root / "runroot"
            (run_root / _RUN_ID).mkdir(parents=True)
            cell_dir = root / "cell"
            cell_dir.mkdir()
            kept, err = self._keep(run_root, cell_dir, _RUN_ID)
            self._assert_private(kept, err, run_root / _RUN_ID / "logs")
            self.assertEqual(Path(kept).name, "stack_up.log")

    def test_a_cell_dir_transcript_is_owner_only_under_umask_zero(self) -> None:
        """An ``--up`` that never made a run dir still writes a private file, through the same opener."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run_root = root / "runroot"
            run_root.mkdir()
            cell_dir = root / "cell"
            cell_dir.mkdir()
            kept, err = self._keep(run_root, cell_dir, _RUN_ID)
            self._assert_private(kept, err, cell_dir)
            self.assertEqual(Path(kept).name, f"stack_up-{_RUN_ID}.log")


if __name__ == "__main__":
    unittest.main()

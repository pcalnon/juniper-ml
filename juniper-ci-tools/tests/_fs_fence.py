"""Hide the filesystem outside a test's fixture from the repo-root walkers.

The ``find_*repo_root`` helpers walk from a start path up to ``/``. A test that says "no
ancestor is a repo" builds its fixture under ``TMPDIR`` and expects the walk to come up
empty. Juniper puts ``TMPDIR`` in a checkout's gitignored ``tmp/`` (the 2026-10-26 repo
``tmp/`` rule), so the walk climbs out of the fixture and finds that checkout, and the
test fails on the host for a reason that has nothing to do with the code under test.

Inside :func:`fenced`, ``Path.is_dir`` and ``Path.is_file`` answer ``False`` for every path
outside ``root``, so the walk sees the fixture and nothing above it, wherever ``TMPDIR`` is.
"""

from __future__ import annotations

import os
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator
from unittest import mock


@contextmanager
def fenced(root: Path | str) -> Iterator[None]:
    fence = Path(os.path.realpath(root))
    real_is_dir, real_is_file = Path.is_dir, Path.is_file

    def inside(path: Path) -> bool:
        resolved = Path(os.path.realpath(path))
        return resolved == fence or fence in resolved.parents

    def is_dir(self: Path, *args, **kwargs) -> bool:
        return inside(self) and real_is_dir(self, *args, **kwargs)

    def is_file(self: Path, *args, **kwargs) -> bool:
        return inside(self) and real_is_file(self, *args, **kwargs)

    with mock.patch.object(Path, "is_dir", is_dir), mock.patch.object(Path, "is_file", is_file):
        yield

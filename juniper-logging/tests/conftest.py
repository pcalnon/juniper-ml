"""Shared pytest configuration for juniper_logging tests: the LR-73 wheel guard.

ci-logging.yml builds the wheel, installs it, and sets
``JUNIPER_LOGGING_REQUIRE_WHEEL=1`` for the steps after the install. Under that
flag the session must test the INSTALLED package: if ``juniper_logging`` imports
from this checkout's source tree instead (``python -m pytest`` from the package
directory puts it first on ``sys.path``), a file the wheel fails to ship would
still pass every test. :func:`pytest_sessionstart` stops the session before any
test runs when that happens.

Without the flag (a local run, which tests the source tree) the guard does
nothing.
"""

from __future__ import annotations

import os
from collections.abc import Callable
from pathlib import Path

import pytest

REQUIRE_WHEEL_ENV = "JUNIPER_LOGGING_REQUIRE_WHEEL"
SOURCE_PACKAGE_DIR = Path(__file__).resolve().parent.parent / "juniper_logging"


def wheel_import_problem(module_file: str | None, required: bool, source_dir: Path = SOURCE_PACKAGE_DIR) -> str | None:
    """Why the imported ``juniper_logging`` breaks the wheel requirement, or None when it does not.

    ``module_file`` is ``juniper_logging.__file__``; ``required`` is whether the
    flag is set. A module inside ``source_dir`` (symlinks resolved) is the source
    tree, not the wheel.
    """
    if not required:
        return None
    if not module_file:
        return f"{REQUIRE_WHEEL_ENV} is set, but juniper_logging has no __file__, so where it was imported from is unknown"
    if Path(module_file).resolve().is_relative_to(source_dir.resolve()):
        return f"{REQUIRE_WHEEL_ENV} is set, but juniper_logging was imported from the source tree ({module_file}), not the installed wheel. Install the built wheel and run the `pytest` console script with --import-mode=importlib, not `python -m pytest` from {source_dir.parent}"
    return None


def pytest_sessionstart(session: pytest.Session) -> None:
    import juniper_logging

    problem = wheel_import_problem(getattr(juniper_logging, "__file__", None), bool(os.environ.get(REQUIRE_WHEEL_ENV)))
    if problem:
        pytest.exit(problem, returncode=pytest.ExitCode.USAGE_ERROR)


@pytest.fixture()
def wheel_guard() -> Callable[..., str | None]:
    """The guard's check, for testing it directly (tests cannot import this conftest by name)."""
    return wheel_import_problem

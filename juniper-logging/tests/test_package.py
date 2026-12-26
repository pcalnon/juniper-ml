"""Regression tests for the juniper-logging scaffold (PR 1.1).

Pins:

- ``juniper_logging.__version__`` equals the installed distribution's metadata
  version, so the ``_version.py`` dunder cannot drift from ``pyproject.toml``
  in a shipped wheel.
- ``python -m juniper_logging --version`` prints that version, both in a fresh
  interpreter started outside the source tree and in-process.
- The LR-73 wheel guard in ``conftest.py`` refuses a source-tree import when
  ``JUNIPER_LOGGING_REQUIRE_WHEEL`` is set, and allows it when the flag is not.
"""

from __future__ import annotations

import importlib.metadata
import runpy
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

import juniper_logging

SOURCE_PACKAGE_DIR = Path(__file__).resolve().parent.parent / "juniper_logging"


def test_version_matches_distribution_metadata() -> None:
    assert juniper_logging.__version__ == importlib.metadata.version("juniper-logging")


def test_module_cli_prints_version_from_outside_the_source_tree(tmp_path: Path) -> None:
    proc = subprocess.run([sys.executable, "-m", "juniper_logging", "--version"], cwd=tmp_path, capture_output=True, text=True, timeout=60, check=False)
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout.strip() == f"python -m juniper_logging {importlib.metadata.version('juniper-logging')}"


def test_module_cli_in_process(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setattr(sys, "argv", ["juniper_logging", "--version"])
    with pytest.raises(SystemExit) as exit_info:
        runpy.run_module("juniper_logging", run_name="__main__", alter_sys=True)
    assert exit_info.value.code == 0
    assert capsys.readouterr().out.strip() == f"python -m juniper_logging {juniper_logging.__version__}"


def test_module_cli_without_arguments_returns_zero() -> None:
    from juniper_logging.__main__ import main

    assert main([]) == 0


def test_wheel_guard_refuses_a_source_tree_import(wheel_guard: Callable[..., str | None]) -> None:
    problem = wheel_guard(str(SOURCE_PACKAGE_DIR / "__init__.py"), True)
    assert problem is not None
    assert "JUNIPER_LOGGING_REQUIRE_WHEEL" in problem
    assert "source tree" in problem


def test_wheel_guard_allows_an_installed_import(wheel_guard: Callable[..., str | None], tmp_path: Path) -> None:
    installed = tmp_path / "site-packages" / "juniper_logging" / "__init__.py"
    assert wheel_guard(str(installed), True) is None


def test_wheel_guard_is_off_without_the_flag(wheel_guard: Callable[..., str | None]) -> None:
    assert wheel_guard(str(SOURCE_PACKAGE_DIR / "__init__.py"), False) is None


def test_wheel_guard_refuses_an_unknown_location(wheel_guard: Callable[..., str | None]) -> None:
    assert wheel_guard(None, True) is not None

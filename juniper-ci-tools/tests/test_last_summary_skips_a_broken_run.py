"""``last_summary`` is what ``--failed`` and the duration schedule read.

A newer run directory whose ``summary.json`` does not parse, is not UTF-8, or
cannot be read must not hide an older run that does parse. The newest run that
parses wins, including a ``-N`` collision suffix from ``make_run_dir``. A
directory whose name only starts with a stamp is not a run. An unreadable log
root, or a log root that is not a directory, is no recorded run: ``--failed``
reports that, rather than crashing.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from juniper_ci_tools import run_tests as rt

OLDER = "20260101T000000Z"
NEWER = "20260102T000000Z"
SUFFIX = "20260102T000000Z-2"


def _run(root: Path, name: str, summary: object | None = None, raw: bytes | None = None) -> Path:
    path = root / name
    path.mkdir()
    target = path / "summary.json"
    if raw is not None:
        target.write_bytes(raw)
    elif summary is not None:
        target.write_text(json.dumps(summary), encoding="utf-8")
    return path


def test_the_newest_parsed_summary_wins_including_a_collision_suffix(tmp_path: Path) -> None:
    """Dropping ``reversed`` returns the oldest run. Rejecting ``-N`` hides a same-second run."""
    _run(tmp_path, OLDER, {"which": "old"})
    _run(tmp_path, NEWER, {"which": "base"})
    suffixed = _run(tmp_path, SUFFIX, {"which": "suffix"})
    found = rt.last_summary(tmp_path)
    assert found is not None
    assert found[0] == suffixed
    assert found[1] == {"which": "suffix"}


def test_a_newer_unparseable_summary_does_not_hide_an_older_run(tmp_path: Path) -> None:
    """Returning on the first ``ValueError`` would make ``--failed`` see no recorded run."""
    older = _run(tmp_path, OLDER, {"which": "older", "jobs": [{"status": "FAIL"}]})
    _run(tmp_path, NEWER, raw=b"{not json")
    _run(tmp_path, "20260103T000000Z", raw=b"")
    found = rt.last_summary(tmp_path)
    assert found == (older, {"which": "older", "jobs": [{"status": "FAIL"}]})


def test_a_newer_summary_that_is_not_utf8_does_not_hide_an_older_run(tmp_path: Path) -> None:
    """``UnicodeDecodeError`` is a ``ValueError``. Catching only ``JSONDecodeError`` lets it escape."""
    older = _run(tmp_path, OLDER, {"which": "older"})
    _run(tmp_path, NEWER, raw=b"\xff")
    found = rt.last_summary(tmp_path)
    assert found == (older, {"which": "older"})


def test_a_name_that_only_starts_with_a_stamp_is_not_a_run(tmp_path: Path) -> None:
    """``fullmatch``, not ``match``: ``-notes`` and ``-2backup`` are not collision suffixes."""
    real = _run(tmp_path, OLDER, {"which": "real"})
    _run(tmp_path, "20260103T000000Z-notes", {"which": "notes"})
    _run(tmp_path, "20260103T000000Z-2backup", {"which": "backup"})
    assert rt.run_dirs(tmp_path) == [real]
    assert rt.last_summary(tmp_path) == (real, {"which": "real"})


def test_a_directory_without_a_summary_file_is_not_a_run(tmp_path: Path) -> None:
    real = _run(tmp_path, OLDER, {"which": "real"})
    (tmp_path / NEWER).mkdir()
    (tmp_path / "20260103T000000Z").write_text("not a directory\n", encoding="utf-8")
    assert rt.run_dirs(tmp_path) == [real]
    assert rt.last_summary(tmp_path) == (real, {"which": "real"})


def test_a_log_root_that_is_not_a_directory_is_no_recorded_run(tmp_path: Path) -> None:
    """``FileNotFoundError`` is not the only ``OSError`` ``iterdir`` raises."""
    missing = tmp_path / "missing"
    blocker = tmp_path / "not-a-directory"
    blocker.write_text("x\n", encoding="utf-8")
    assert rt.run_dirs(missing) == [] and rt.last_summary(missing) is None
    assert rt.run_dirs(blocker) == [] and rt.last_summary(blocker) is None


@pytest.mark.skipif(os.geteuid() == 0, reason="root reads a mode 000 file and lists a mode 000 directory")
def test_an_unreadable_summary_or_log_root_is_skipped(tmp_path: Path) -> None:
    older = _run(tmp_path, OLDER, {"which": "older"})
    hidden = _run(tmp_path, NEWER, {"which": "hidden"})
    (hidden / "summary.json").chmod(0)
    try:
        assert rt.last_summary(tmp_path) == (older, {"which": "older"})
    finally:
        (hidden / "summary.json").chmod(0o600)
    sealed = tmp_path / "sealed"
    sealed.mkdir()
    sealed.chmod(0)
    try:
        assert rt.run_dirs(sealed) == []
        assert rt.last_summary(sealed) is None
    finally:
        sealed.chmod(0o700)

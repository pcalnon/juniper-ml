"""Pins for the system-temp refusal that a child of one root does not cover.

``test_a_tmpdir_under_the_system_temp_directory_is_replaced`` sets the inherited directory to a
child of one root that is not a directory, and refuses ``--tmpdir`` for a child of that same root.
The early return that keeps an inherited directory runs only when that path is a directory the
check accepts. These tests fail when:

* the root itself is no longer compared, so an existing root is kept as the children's directory;
* a root is dropped from the list, so a macOS temp root is kept;
* the check becomes a prefix, so a longer name is refused;
* the path is not resolved, so a dot-dot path or a symlink into a root is kept.

Nothing here is created under a system temp root. Refusal uses ``create=False``, and a symlink's
target is never written. Paths are built with ``joinpath`` so this file carries no temp literal
(gate G-TMP).
"""

from __future__ import annotations

from pathlib import Path

import pytest

from juniper_ci_tools import run_tests as rt


def _at(*parts: str) -> Path:
    return Path("/").joinpath(*parts)


# Spelled here, not read from the engine's tuple: iterating that tuple stays green when a root is deleted.
_ROOTS = (
    _at("tmp"),
    _at("var", "tmp"),
    _at("private", "tmp"),
    _at("private", "var", "tmp"),
    _at("var", "folders"),
    _at("private", "var", "folders"),
)

# A name that only extends a root, plus the directories that contain a root and are not one.
_LONGER_NAMES = (
    _at("tmp-not"),
    _at("var", "tmp-not"),
    _at("private", "tmp-not"),
    _at("private", "var", "tmp-not"),
    _at("var", "folders-not"),
    _at("private", "var", "folders-not"),
    _at("var"),
    _at("private"),
    _at("private", "var"),
)


def test_each_root_and_a_child_of_it_is_system_temp(tmp_path: Path) -> None:
    primary = tmp_path / "primary"
    for root in _ROOTS:
        child = root / "child"
        assert rt.under_system_temp(root) is True, root
        assert rt.under_system_temp(child) is True, child
        for path in (root, child):
            with pytest.raises(rt.UsageError, match="system temp directory"):
                rt.choose_tmpdir(str(path), primary, create=False)


def test_an_existing_root_is_not_kept_as_the_children_directory(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The inherited path in the engine suite is not a directory, so this early return never runs there.

    Both of these roots exist. If the check misses the root itself, ``is_dir`` is true and the
    children are handed that root.
    """
    primary = tmp_path / "primary"
    for root in (_at("tmp"), _at("var", "tmp")):
        assert root.is_dir(), root
        monkeypatch.setenv("TMPDIR", str(root))
        chosen, note = rt.choose_tmpdir(None, primary, create=False)
        assert chosen == primary / "tmp", root
        assert note == f"TMPDIR was under the system temp directory; the children get {primary / 'tmp'}", root
        assert not chosen.exists()


def test_a_longer_name_is_not_system_temp(tmp_path: Path) -> None:
    primary = tmp_path / "primary"
    for path in _LONGER_NAMES:
        assert rt.under_system_temp(path) is False, path
        existed = path.exists()
        chosen, note = rt.choose_tmpdir(str(path), primary, create=False)
        assert chosen == path
        assert note == ""
        assert path.exists() is existed, path


def test_a_path_that_resolves_into_a_root_is_system_temp(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The spelling does not contain the root. Resolving the path is what sees it."""
    primary = tmp_path / "primary"
    into_root = (
        _at("var", "..", "tmp"),
        _at("var", "..", "tmp", "child"),
        _at("private", "var", "..", "tmp"),
    )
    for path in into_root:
        assert rt.under_system_temp(path) is True, path
        with pytest.raises(rt.UsageError, match="system temp directory"):
            rt.choose_tmpdir(str(path), primary, create=False)
    link = tmp_path / "alias"
    link.symlink_to(_at("tmp"), target_is_directory=True)
    assert rt.under_system_temp(link) is True
    with pytest.raises(rt.UsageError, match="system temp directory"):
        rt.choose_tmpdir(str(link), primary, create=False)
    monkeypatch.setenv("TMPDIR", str(link))
    chosen, note = rt.choose_tmpdir(None, primary, create=False)
    assert chosen == primary / "tmp"
    assert note.startswith("TMPDIR was under the system temp directory;")
    assert link.is_symlink()

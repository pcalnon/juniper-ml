"""Regression pins: an ATX heading marker is one to six hashes, then a space or a tab.

``_scan_markdown`` matches ``_ATX_HEADING`` (`` {0,3}(#{1,6})(?:[ \\t]+(.*))?``) on each line
outside code. A same-file anchor and, since juniper-ml#2735, a link into another markdown file both
use that set. The cross-file suite's headings are ``#``, ``##`` and ``###`` with a space after the
marker, so each of these stays green there:

- ``#{1,6}`` becoming ``#{1,}`` accepts ``####### Not a heading`` as ``#not-a-heading``
- ``#{1,6}`` becoming ``#{1,5}`` drops ``###### Real heading``, so ``#real-heading`` is broken
- ``[ \\t]+`` becoming ``[ \\t]*`` accepts ``##No space`` as ``#no-space``
- ``[ \\t]`` becoming a literal space drops a heading whose marker is followed by a tab

CommonMark and GitHub treat one to six hashes followed by a space or a tab as a heading. A seventh
hash is ordinary text, and a marker glued to the words is not a heading, so a fragment of
that text is a broken link.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import juniper_doc_tools.check_doc_links as cdl


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def test_a_level_six_heading_is_an_anchor(make_repo: Callable[..., Path]) -> None:
    """Six hashes is still a heading. Five as the upper bound would report ``#real-heading`` broken."""
    repo = make_repo()
    _write(repo / "docs" / "target.md", "###### Real heading\n")
    md = _write(repo / "docs" / "source.md", "[ok](target.md#real-heading) [bad](target.md#absent)\n")

    errors, _ = cdl.validate_file(md, repo)

    assert len(errors) == 1
    assert "heading #absent not found in target.md" in errors[0]
    assert "real-heading" not in errors[0]


def test_a_seventh_hash_is_not_a_heading(make_repo: Callable[..., Path]) -> None:
    """``####### Not a heading`` is not ``#not-a-heading``. Any number of hashes would accept it."""
    repo = make_repo()
    _write(repo / "docs" / "target.md", "## Present\n\n####### Not a heading\n")
    md = _write(repo / "docs" / "source.md", "[ok](target.md#present) [bad](target.md#not-a-heading)\n")

    errors, _ = cdl.validate_file(md, repo)

    assert len(errors) == 1
    assert "heading #not-a-heading not found in target.md" in errors[0]
    assert "#present" not in errors[0]


def test_a_heading_marker_glued_to_the_text_is_not_a_heading(make_repo: Callable[..., Path]) -> None:
    """``##No space`` is not ``#no-space``. A marker that may have zero spaces would accept it."""
    repo = make_repo()
    _write(repo / "docs" / "target.md", "##No space\n\n## Spaced\n")
    md = _write(repo / "docs" / "source.md", "[ok](target.md#spaced) [bad](target.md#no-space)\n")

    errors, _ = cdl.validate_file(md, repo)

    assert len(errors) == 1
    assert "heading #no-space not found in target.md" in errors[0]
    assert "#spaced" not in errors[0]


def test_a_tab_after_the_heading_marker_is_whitespace(make_repo: Callable[..., Path]) -> None:
    """A tab is whitespace. A marker that requires a literal space would drop ``#tabbed-heading``."""
    repo = make_repo()
    _write(repo / "docs" / "target.md", "##\tTabbed heading\n")
    md = _write(repo / "docs" / "source.md", "[ok](target.md#tabbed-heading) [bad](target.md#absent)\n")

    errors, _ = cdl.validate_file(md, repo)

    assert len(errors) == 1
    assert "heading #absent not found in target.md" in errors[0]
    assert "tabbed-heading" not in errors[0]

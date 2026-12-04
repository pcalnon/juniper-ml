r"""Whitespace in a heading is broader than a space or a tab.

``_extract_headings`` matches ``^(#{1,6})\s+(.+)$`` on the raw line, before
``_heading_to_anchor`` runs. That function applies NFKD, keeps ``\s`` in
``[^\w\s-]``, and turns each remaining ``\s`` into one hyphen.

NFKD decomposes U+00A0 into a normal space, so a non-breaking space inside the
heading text is already covered by the ordinary-space slug tests. It is not
decomposed before the marker match. U+1680 is a space ``\s`` matches and NFKD
leaves as it is, so it is the one that still has to be a hyphen after NFKD.

The cross-file suite writes a single space. A tab after the marker is a
different line from a tab between two words. Narrowing any of these three
``\s`` classes to a space, or to a space and a tab, stays green there.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import juniper_doc_tools.check_doc_links as cdl

_NBSP = "\u00a0"
_OGHAM_SPACE = "\u1680"


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def test_a_non_breaking_space_after_the_marker_is_a_heading(make_repo: Callable[..., Path]) -> None:
    r"""The marker's ``\s`` is not only a space or a tab.

    ``[ \t]`` still accepts the tab a marker-bounds test sends, and misses
    this heading, so ``#present-heading`` is reported broken.
    """
    repo = make_repo()
    _write(repo / "target.md", f"#{_NBSP}Present heading\n")
    md = _write(repo / "source.md", "[ok](target.md#present-heading) [bad](target.md#absent)\n")

    errors, _ = cdl.validate_file(md, repo)

    assert len(errors) == 1
    assert "heading #absent not found in target.md" in errors[0]
    assert "heading #present-heading not found" not in errors[0]


def test_a_tab_inside_a_heading_is_one_hyphen(make_repo: Callable[..., Path]) -> None:
    r"""The slug's ``\s`` turns a tab between words into a hyphen.

    A literal space there leaves the tab in the id. The marker on this line is
    a normal space, so the marker-bounds tab test stays green.
    """
    repo = make_repo()
    _write(repo / "target.md", "## Left\tright\n")
    md = _write(repo / "source.md", "[ok](target.md#left-right) [bad](target.md#left\tright)\n")

    errors, _ = cdl.validate_file(md, repo)

    assert len(errors) == 1
    assert "heading #left\tright not found in target.md" in errors[0]
    assert "heading #left-right not found" not in errors[0]


def test_an_ogham_space_inside_a_heading_is_one_hyphen(make_repo: Callable[..., Path]) -> None:
    """U+1680 still has to become a hyphen after NFKD.

    A space or a tab in the slug substitution leaves it in the id. Dropping it
    from the kept class deletes it, so the id is ``leftright``. Ordinary spaces
    take neither path.
    """
    repo = make_repo()
    _write(repo / "target.md", f"## Left{_OGHAM_SPACE}right\n")
    md = _write(repo / "source.md", "[ok](target.md#left-right) [bad](target.md#leftright)\n")

    errors, _ = cdl.validate_file(md, repo)

    assert len(errors) == 1
    assert "heading #leftright not found in target.md" in errors[0]
    assert "heading #left-right not found" not in errors[0]

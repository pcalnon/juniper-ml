"""Regression pins: ``str.strip`` on a link destination is Unicode whitespace, and only at the ends.

``validate_file`` sets ``target = match.group(2).strip()`` before it splits off a fragment and
before it decides that a destination is an external URL. ``test_link_destination_whitespace.py``
wraps a destination in a space and a tab, so each of these stays green there:

- ``strip(" \\t")``, and ``strip(" \\t\\u00a0")``, leave U+1680 OGHAM SPACE MARK in the path, so
  the link is a missing file and the absent heading is never reported
- ``re.sub(r"\\s", "", target)`` turns ``target .md`` into ``target.md``, which exists
- checking the external prefixes on the unstripped destination reports a space-padded
  ``https://`` URL as a missing file

A quoted title after the destination is not part of it: GitHub renders ``[x](target.md#present "title")``
as a link to ``target.md#present`` with the title ``title`` (the Overtoad's ruling S22-Q6, "Follow GitHub").
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pytest

import juniper_doc_tools.check_doc_links as cdl


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


@pytest.mark.parametrize("pad", ["\u00a0", "\u1680"])
def test_unicode_space_around_a_cross_file_anchor_is_not_part_of_the_path(make_repo: Callable[..., Path], pad: str) -> None:
    """A non-breaking space, and Ogham space, still name the file and the heading.

    ``strip(" \\t")`` leaves both. ``strip(" \\t\\u00a0")`` still leaves U+1680, so the absent
    heading is reported as a missing file instead of ``#absent``.
    """
    repo = make_repo()
    _write(repo / "docs" / "target.md", "# Target\n\n## Present heading\n")
    md = _write(
        repo / "docs" / "source.md",
        f"[ok]({pad}target.md#present-heading{pad}) [bad]({pad}target.md#absent{pad})\n",
    )

    errors, _ = cdl.validate_file(md, repo)

    assert len(errors) == 1
    assert "heading #absent not found in target.md" in errors[0]
    assert "file not found" not in errors[0]
    assert "present-heading" not in errors[0]


def test_a_space_in_the_middle_of_the_path_stays_in_the_path(make_repo: Callable[..., Path]) -> None:
    """Deleting every whitespace character makes ``target .md`` resolve to ``target.md``."""
    repo = make_repo()
    _write(repo / "docs" / "target.md", "# Target\n\n## Present heading\n")
    md = _write(
        repo / "docs" / "source.md",
        "[ok](target.md#present-heading) [bad](target .md#present-heading)\n",
    )

    errors, _ = cdl.validate_file(md, repo)

    assert len(errors) == 1
    assert "broken link [bad](target .md#present-heading) -> file not found" in errors[0]
    assert "broken anchor" not in errors[0]


def test_a_link_title_is_not_part_of_the_fragment(make_repo: Callable[..., Path]) -> None:
    """``"title"`` and ``'title'`` after a space are the link's title, so the fragment is the heading's id alone."""
    repo = make_repo()
    _write(repo / "docs" / "target.md", "# Target\n\n## Present heading\n")
    md = _write(
        repo / "docs" / "source.md",
        "[ok](target.md#present-heading \"title\") [bad](target.md#absent 'title')\n",
    )

    errors, _ = cdl.validate_file(md, repo)

    assert errors == ["  docs/source.md:1: broken anchor [bad](target.md#absent) -> heading #absent not found in target.md"]


def test_a_space_around_an_external_url_is_still_external(make_repo: Callable[..., Path]) -> None:
    """The prefix check reads the stripped destination. Before the strip, the leading space hides ``https://``."""
    repo = make_repo()
    md = _write(repo / "README.md", "[ok]( https://example.com/x )\n")

    errors, skipped = cdl.validate_file(md, repo, cross_repo_mode="skip")

    assert errors == []
    assert skipped == 0

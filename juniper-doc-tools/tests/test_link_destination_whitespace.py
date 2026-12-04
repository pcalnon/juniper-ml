"""Regression pins: whitespace around a link destination is not part of the path.

``validate_file`` strips the destination before it splits off a fragment and before
it classifies a cross-repo link. CommonMark allows whitespace between the
parentheses and the destination. The cross-file suite and ``test_check_doc_links.py``
write every destination flush against the parentheses, so both of these stay green
there:

- deleting ``str.strip`` makes `` target.md#absent `` a missing file, and the absent
  heading is never reported
- stripping only the space character leaves a leading tab, so a sibling path is no
  longer a cross-repo link and is reported broken
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import juniper_doc_tools.check_doc_links as cdl


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def test_spaces_around_a_cross_file_anchor_are_not_part_of_the_path(make_repo: Callable[..., Path]) -> None:
    """A space inside each parenthesis still names the file and the heading.

    Without the strip, both links are ``file not found`` and ``#absent`` is never reported.
    """
    repo = make_repo()
    _write(repo / "docs" / "target.md", "# Target\n\n## Present heading\n")
    md = _write(
        repo / "docs" / "source.md",
        "[ok]( target.md#present-heading ) [bad]( target.md#absent )\n",
    )

    errors, _ = cdl.validate_file(md, repo)

    assert len(errors) == 1
    assert "heading #absent not found in target.md" in errors[0]
    assert "file not found" not in errors[0]
    assert "present-heading" not in errors[0]


def test_a_tab_before_a_sibling_path_is_still_a_cross_repo_link(make_repo: Callable[..., Path]) -> None:
    """Skip mode counts the link. A strip of only the space character leaves the tab.

    The path then misses ``CROSS_REPO_PATTERN`` and is reported as a broken file link.
    """
    repo = make_repo("juniper-ml")
    md = _write(repo / "README.md", "[x](\t../juniper-data/docs/api.md#endpoints)\n")

    errors, skipped = cdl.validate_file(md, repo, cross_repo_mode="skip", ecosystem_root=None)

    assert errors == []
    assert skipped == 1

"""Regression pins: a heading anchor folds accents and drops hyphens at either end.

``_heading_to_anchor`` (juniper-ml#2735) lowercases, applies NFKD, drops characters other than words,
spaces and hyphens, turns each space into one hyphen, then strips hyphens from either end. The
cross-file suite's headings are ASCII with a single space and no hyphen at either end, so two edits
stay green there: deleting the NFKD step makes ``## Café`` the anchor ``#café``, and deleting the
final ``strip("-")`` makes ``## - Warning -`` the anchor ``#--warning--``. A link written the way
GitHub publishes the heading (``#cafe``, ``#warning``) would then be reported broken, and the
un-folded fragment would pass.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import juniper_doc_tools.check_doc_links as cdl


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def test_an_accented_heading_matches_its_ascii_slug_only(make_repo: Callable[..., Path]) -> None:
    """NFKD then drops the combining mark, so the link GitHub emits is ``#cafe`` and not ``#café``."""
    repo = make_repo()
    _write(repo / "docs" / "target.md", "# Target\n\n## Café\n")
    md = _write(repo / "docs" / "source.md", "[ok](target.md#cafe) [raw](target.md#café)\n")

    errors, _ = cdl.validate_file(md, repo)

    assert len(errors) == 1
    assert "heading #café not found in target.md" in errors[0]
    assert "target.md#cafe" not in errors[0]


def test_hyphens_at_either_end_of_a_heading_are_not_part_of_the_anchor(make_repo: Callable[..., Path]) -> None:
    """A hyphen that the slug leaves at either end is removed, and one in the middle is kept."""
    repo = make_repo()
    _write(repo / "docs" / "target.md", "# Target\n\n## - Warning -\n\n## Left -- right\n")
    md = _write(
        repo / "docs" / "source.md",
        "\n".join(
            [
                "[ok](target.md#warning)",
                "[lead](target.md#-warning)",
                "[trail](target.md#warning-)",
                "[both](target.md#--warning--)",
                "[kept](target.md#left----right)",
                "[collapsed](target.md#left-right)",
            ]
        )
        + "\n",
    )

    errors, _ = cdl.validate_file(md, repo)

    assert len(errors) == 4
    broken = "\n".join(errors)
    assert "heading #-warning not found in target.md" in broken
    assert "heading #warning- not found in target.md" in broken
    assert "heading #--warning-- not found in target.md" in broken
    assert "heading #left-right not found in target.md" in broken
    assert "target.md#warning)" not in broken
    assert "target.md#left----right" not in broken

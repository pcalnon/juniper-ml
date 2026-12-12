"""Regression pins: a heading's id keeps an accented letter and a hyphen at either end, as GitHub's does.

GitHub does not fold a heading's letters: it renders ``## L'Hôpital's Rule`` with the id ``lhôpitals-rule`` and
``## En-tête Valide Dans Français`` with ``en-tête-valide-dans-français`` (its rendering of markdownlint's
link-fragment fixture). It deletes what github-slugger does not keep and trims nothing, so a heading that starts
with an emoji has an id that starts with a hyphen. juniper-ml#2801 pinned the opposite of both: ``#cafe`` passing
and ``#café`` reported, from the NFKD fold the checker used, and ``#warning`` passing for ``## - Warning -``, from
its ``strip("-")``. The Overtoad's ruling S22-Q6 ("Follow GitHub", 2026-12-11) inverts them. Putting either step
back in ``_slug`` fails these tests.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import juniper_doc_tools.check_doc_links as cdl


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def test_an_accented_letter_stays_in_the_id(make_repo: Callable[..., Path]) -> None:
    """``## Café`` is ``#café`` on GitHub. ``#cafe`` names no heading."""
    repo = make_repo()
    _write(repo / "docs" / "target.md", "# Target\n\n## Café\n")
    md = _write(repo / "docs" / "source.md", "[ok](target.md#café) [folded](target.md#cafe)\n")

    errors, _ = cdl.validate_file(md, repo)

    assert len(errors) == 1
    assert "heading #cafe not found in target.md" in errors[0]
    assert "target.md#café" not in errors[0]


def test_a_hyphen_at_either_end_of_the_id_stays(make_repo: Callable[..., Path]) -> None:
    """``## - Warning -`` is ``#--warning--``; a run of hyphens in the middle stays too."""
    repo = make_repo()
    _write(repo / "docs" / "target.md", "# Target\n\n## - Warning -\n\n## Left -- right\n")
    md = _write(
        repo / "docs" / "source.md",
        "\n".join(
            [
                "[both](target.md#--warning--)",
                "[kept](target.md#left----right)",
                "[stripped](target.md#warning)",
                "[lead](target.md#-warning)",
                "[trail](target.md#warning-)",
                "[collapsed](target.md#left-right)",
            ]
        )
        + "\n",
    )

    errors, _ = cdl.validate_file(md, repo)

    assert len(errors) == 4
    broken = "\n".join(errors)
    assert "heading #warning not found in target.md" in broken
    assert "heading #-warning not found in target.md" in broken
    assert "heading #warning- not found in target.md" in broken
    assert "heading #left-right not found in target.md" in broken
    assert "#--warning--" not in broken
    assert "#left----right" not in broken

"""Regression pins: a link fragment is compared as written, not folded to the heading's case.

``_heading_to_anchor`` (juniper-ml#2735) lowercases the heading. The three lookups then ask
whether the fragment is in that set: a same-file ``[x](#heading)``, a link to another file in
this repository, and a link to a sibling repository under ``--cross-repo check``. Every fixture
in the cross-file suite already writes the fragment in lowercase, so ``anchor.lower()`` at any
one of those lookups stays green there, and a fragment copied from the heading text
(``#Present-heading``) passes. GitHub's id is the lowercase slug, and the fragment is
case-sensitive, so that link is broken.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import juniper_doc_tools.check_doc_links as cdl


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def test_a_mixed_case_same_file_fragment_is_not_the_heading(make_repo: Callable[..., Path]) -> None:
    """``#Source`` is not ``#source``. Folding the fragment would accept the heading's own capitalization."""
    repo = make_repo()
    md = _write(repo / "source.md", "# Source\n\n[ok](#source) [cased](#Source)\n")

    errors, _ = cdl.validate_file(md, repo)

    assert len(errors) == 1
    assert "broken anchor #Source (heading not found)" in errors[0]
    assert "#source)" not in errors[0]


def test_a_mixed_case_fragment_in_another_file_is_not_the_heading(make_repo: Callable[..., Path]) -> None:
    """``target.md#Present-heading`` is not the slug ``present-heading``."""
    repo = make_repo()
    _write(repo / "docs" / "target.md", "# Target\n\n## Present heading\n")
    md = _write(repo / "docs" / "source.md", "[ok](target.md#present-heading) [cased](target.md#Present-heading)\n")

    errors, _ = cdl.validate_file(md, repo)

    assert len(errors) == 1
    assert "heading #Present-heading not found in target.md" in errors[0]
    assert "target.md#present-heading" not in errors[0]


def test_a_mixed_case_fragment_in_a_sibling_repository_is_not_the_heading(tmp_path: Path) -> None:
    """The cross-repo lookup is a separate comparison, and it does not fold the fragment either."""
    eco = tmp_path / "ecosystem"
    repo = eco / "juniper-ml"
    _write(eco / "juniper-data" / "docs" / "api.md", "# API\n\n## Endpoints\n")
    repo.mkdir(parents=True)
    md = _write(repo / "README.md", "[ok](../juniper-data/docs/api.md#endpoints) [cased](../juniper-data/docs/api.md#Endpoints)\n")

    errors, skipped = cdl.validate_file(md, repo, cross_repo_mode="check", ecosystem_root=eco)

    assert skipped == 0
    assert len(errors) == 1
    assert "heading #Endpoints not found in ../juniper-data/docs/api.md" in errors[0]
    assert "#endpoints)" not in errors[0]

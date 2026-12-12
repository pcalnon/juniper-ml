"""Regression pins: a heading's anchor keeps a doubled hyphen and an underscore.

``_heading_to_anchor`` is what a cross-file link is compared to (flood-4 ruling 51). Its ``_slug``
deletes punctuation, then turns each remaining space into one hyphen, and ``_`` is a connector that
github-slugger keeps. ``test_cross_file_anchors.py``'s present headings are ``Present heading`` and
``Step 2: run `it```: one space between words, and no underscore. Turning each run of spaces into one
hyphen collapses the two spaces an ``&`` leaves behind, and deleting the connector category ``Pc``
joins ``predict_merge`` to ``predictmerge``. Either change leaves that suite green, and a link written
to the anchor GitHub generates (``design--the-model``, ``predict_mergepy-operator-contract``)
starts failing while the collapsed or stripped fragment starts passing.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import juniper_doc_tools.check_doc_links as cdl


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def test_an_ampersand_leaves_both_spaces_as_hyphens(make_repo: Callable[..., Path]) -> None:
    """``&`` is deleted and the spaces beside it are not, so the anchor contains ``--``.

    The same substitution turns two spaces into ``--``. A collapsed replacement would accept
    ``#design-the-model`` and ``#a-b``, which are not the anchors the heading produces.
    """
    repo = make_repo()
    _write(repo / "target.md", "# T\n\n## Design & the model\n\n## A  B\n")
    md = _write(
        repo / "source.md",
        "[ok](target.md#design--the-model) [spaces](target.md#a--b) [bad](target.md#design-the-model) [collapsed](target.md#a-b)\n",
    )

    errors, _skipped = cdl.validate_file(md, repo)

    assert len(errors) == 2
    assert "heading #design-the-model not found in target.md" in errors[0]
    assert "heading #a-b not found in target.md" in errors[1]
    assert "#design--the-model not found" not in errors[0]
    assert "#a--b not found" not in errors[1]


def test_an_underscore_in_a_heading_stays_in_the_anchor(make_repo: Callable[..., Path]) -> None:
    """``predict_merge.py`` keeps its underscore when the dot and the backticks are removed.

    The heading is the one in ``docs/REFERENCE.md``. Dropping ``_`` would accept
    ``#predictmergepy-operator-contract`` and reject the anchor the heading has.
    """
    repo = make_repo()
    _write(repo / "target.md", "# T\n\n## `predict_merge.py` operator contract\n")
    md = _write(
        repo / "source.md",
        "[ok](target.md#predict_mergepy-operator-contract) [bad](target.md#predictmergepy-operator-contract)\n",
    )

    errors, _skipped = cdl.validate_file(md, repo)

    assert len(errors) == 1
    assert "heading #predictmergepy-operator-contract not found in target.md" in errors[0]
    assert "#predict_mergepy-operator-contract not found" not in errors[0]

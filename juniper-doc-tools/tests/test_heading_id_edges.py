"""The heading id keeps letters NFKD does not split, deletes a period and a backtick, and is not disambiguated.

``_heading_to_anchor`` lowercases, applies NFKD, then keeps Unicode word characters, whitespace, and
hyphens. ``## Café`` is ``cafe`` after the accent decomposes, so ``re.ASCII`` on that class leaves the
fold suite green while ``## Straße`` becomes ``strae`` and ``## øl`` becomes ``l``. A period and a
backtick are deleted, so ``## `predict_merge.py` operator contract`` is ``predict_mergepy-operator-contract``.
Keeping ``.`` in the class leaves the slug suite's ampersand heading as ``design--the-model`` and turns
this heading into ``predict_merge.py-operator-contract``. Replacing the period with a hyphen yields
``predict_merge-py-operator-contract``.

``_extract_headings`` records each id once. A second ``## Dup`` does not add ``dup-1``. The match
requires the hashes in column 0, so one leading space adds no id. It does not look at fences, so a
heading inside a fence is still an id. The other suites' headings are ASCII, start at column 0, and
occur once, and the fence test links to a file rather than to a heading written inside the fence.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import juniper_doc_tools.check_doc_links as cdl


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _errors(md: Path, repo: Path) -> str:
    errors, _ = cdl.validate_file(md, repo)
    return "\n".join(errors)


def test_a_letter_nfkd_does_not_split_stays_in_the_id(make_repo: Callable[..., Path]) -> None:
    repo = make_repo()
    md = _write(
        repo / "guide.md",
        "# Guide\n\n## Straße\n\n## øl\n\n[street](#straße) [beer](#øl) [folded](#strasse) [ascii](#ol) [dropped](#strae) [only](#l)\n",
    )

    errors, _ = cdl.validate_file(md, repo)

    assert len(errors) == 4
    text = "\n".join(errors)
    assert "broken anchor #strasse (heading not found)" in text
    assert "broken anchor #ol (heading not found)" in text
    assert "broken anchor #strae (heading not found)" in text
    assert "broken anchor #l (heading not found)" in text
    assert "#straße" not in text
    assert "#øl" not in text


def test_a_period_and_a_backtick_are_deleted(make_repo: Callable[..., Path]) -> None:
    repo = make_repo()
    md = _write(
        repo / "guide.md",
        "# Guide\n\n## `predict_merge.py` operator contract\n\n[ok](#predict_mergepy-operator-contract) [dotted](#predict_merge.py-operator-contract) [hyphenated](#predict_merge-py-operator-contract)\n",
    )

    errors, _ = cdl.validate_file(md, repo)

    assert len(errors) == 2
    text = "\n".join(errors)
    assert "broken anchor #predict_merge.py-operator-contract (heading not found)" in text
    assert "broken anchor #predict_merge-py-operator-contract (heading not found)" in text
    assert "predict_mergepy-operator-contract" not in text


def test_a_repeated_heading_has_no_numeric_suffix(make_repo: Callable[..., Path]) -> None:
    repo = make_repo()
    md = _write(repo / "guide.md", "# Guide\n\n## Dup\n\n## Dup\n\n[ok](#dup) [suffix](#dup-1)\n")

    text = _errors(md, repo)

    assert text.count("broken anchor") == 1
    assert "broken anchor #dup-1 (heading not found)" in text
    assert "broken anchor #dup " not in text


def test_an_indented_heading_adds_no_id(make_repo: Callable[..., Path]) -> None:
    repo = make_repo()
    md = _write(repo / "guide.md", "# Guide\n\n ## Cafe\n\n[ok](#guide) [indented](#cafe)\n")

    text = _errors(md, repo)

    assert text.count("broken anchor") == 1
    assert "broken anchor #cafe (heading not found)" in text
    assert "broken anchor #guide " not in text


def test_a_heading_inside_a_fence_is_still_an_id(make_repo: Callable[..., Path]) -> None:
    repo = make_repo()
    md = _write(
        repo / "guide.md",
        "# Guide\n\n```markdown\n## Sample heading\n```\n\n[ok](#sample-heading) [missing](#nowhere)\n",
    )

    text = _errors(md, repo)

    assert text.count("broken anchor") == 1
    assert "broken anchor #nowhere (heading not found)" in text
    assert "sample-heading" not in text

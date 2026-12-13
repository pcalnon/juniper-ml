"""Regression pins: what ``validate_file`` treats as a destination, besides the strip.

``test_link_destination_whitespace.py`` and ``test_link_destination_isspace.py`` wrap a destination in
spaces, tabs, or Unicode spaces on one line, with ``](`` flush and one ``#``. Deleting those constraints
stays green there:

- ``](`` becoming ``]\\s*(`` makes ``[text] (missing.md)`` a link. The flush destinations never have a
  space or a tab there, and GitHub renders that line as text.
- ``split("#", 1)`` becoming ``rsplit("#", 1)`` looks for a file named ``target.md#present-heading``.
  Keeping only the first segment, or only the last, makes the link pass: both ``present-heading`` and
  ``extra`` are real headings. GitHub keeps ``present-heading#extra`` as the fragment, which names no id.
- ``cross_repo_mode="check"`` with no ecosystem root falls through to ordinary resolution. The
  directory entry point and the CLI switch that case to ``skip`` before they call this function, and no
  other ``validate_file`` test sends a sibling link in check mode without an ecosystem root. Skipping
  here would hide a sibling path that leaves the repository.

Carried from juniper-ml#2815, without its angle-bracket pin (``[x](<target.md>)`` links ``target.md``:
``test_github_heading_ids.py`` pins that) and without its line-break pin as written: GitHub renders a vertical
tab, a form feed, or U+2028 inside the parentheses as part of a link's destination, so those lines are links.
The link scan still ends a line wherever ``str.splitlines`` does, a difference ``docs/REFERENCE.md`` lists, and
the last test pins it so that changing it is a decision rather than an accident.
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


def test_a_space_or_a_tab_between_the_brackets_is_not_a_link(make_repo: Callable[..., Path]) -> None:
    repo = make_repo()
    md = _write(
        repo / "docs" / "gap.md",
        "[text] (missing.md)\n[text]\t(missing.md)\n[bad](missing.md)\n",
    )

    errors, _ = cdl.validate_file(md, repo)

    assert len(errors) == 1
    assert "broken link [bad](missing.md)" in errors[0]
    assert "file not found" in errors[0]


def test_the_first_hash_starts_the_fragment_and_the_rest_stays(make_repo: Callable[..., Path]) -> None:
    repo = make_repo()
    _write(repo / "docs" / "target.md", "# Target\n\n## Present heading\n\n## Extra\n")
    md = _write(repo / "docs" / "source.md", "[bad](target.md#present-heading#extra)\n[ok](target.md#extra)\n")

    errors, _ = cdl.validate_file(md, repo)

    assert len(errors) == 1
    assert "heading #present-heading#extra not found in target.md" in errors[0]


def test_check_mode_without_an_ecosystem_root_resolves_the_sibling_path(make_repo: Callable[..., Path]) -> None:
    """The library does not switch to skip. The CLI and ``validate_directory`` do that before the call."""
    repo = make_repo("juniper-ml")
    root_md = _write(repo / "README.md", "[x](../juniper-data/docs/api.md)\n")
    nested_md = _write(repo / "docs" / "page.md", "[x](../juniper-data/docs/api.md)\n")

    root_errors, root_skipped = cdl.validate_file(root_md, repo, cross_repo_mode="check", ecosystem_root=None)
    nested_errors, nested_skipped = cdl.validate_file(nested_md, repo, cross_repo_mode="check", ecosystem_root=None)

    assert root_skipped == 0
    assert nested_skipped == 0
    assert len(root_errors) == 1
    assert "link resolves outside repository boundary" in root_errors[0]
    assert "README.md:1" in root_errors[0]
    assert len(nested_errors) == 1
    assert "broken link [x](../juniper-data/docs/api.md) -> file not found" in nested_errors[0]
    assert "docs/page.md:1" in nested_errors[0]


@pytest.mark.parametrize("char", ["\v", "\f", "\x1c", "\x85", "\u2028", "\u2029"], ids=["vt", "ff", "fs", "nel", "line-separator", "paragraph-separator"])
def test_the_link_scan_ends_a_line_wherever_str_splitlines_does(make_repo: Callable[..., Path], char: str) -> None:
    """``validate_file`` reads a file with ``str.splitlines``, which ends a line at these as well as at a line feed.

    A link split by one is not checked, and a later line's number counts the split. GitHub keeps a vertical tab, a
    form feed or U+2028 inside a destination instead (``docs/REFERENCE.md``, Where the checker still differs).
    """
    repo = make_repo()
    md = _write(repo / "docs" / "source.md", f"[split](missing-one.md{char}#x)\n[whole](missing-two.md)\n")

    errors, _ = cdl.validate_file(md, repo)

    assert errors == ["  docs/source.md:3: broken link [whole](missing-two.md) -> file not found"]

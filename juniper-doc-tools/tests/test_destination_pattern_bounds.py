"""Regression pins: what ``validate_file`` treats as a destination, besides the strip.

``test_link_destination_whitespace.py`` and ``test_link_destination_isspace.py`` wrap a destination in
spaces, tabs, or Unicode spaces on one line, with ``](`` flush, no angle brackets, and one ``#``.
Deleting those constraints stays green there:

- ``str.splitlines`` becoming a split on the newline character only still hides a carriage return,
  because ``read_text`` has already turned it into a newline. A vertical tab, a form feed, or U+2028
  inside the parentheses is a line break for ``splitlines`` and stays inside the destination for a
  newline-only split, so a missing file is then reported.
- ``](`` becoming ``]\\s*(`` makes ``[text] (missing.md)`` a link. The flush destinations never have a
  space or a tab there.
- Unwrapping a ``<...>`` destination turns ``<target.md>`` into ``target.md``, which exists.
- ``split("#", 1)`` becoming ``rsplit("#", 1)`` looks for a file named ``target.md#present-heading``.
  Keeping only the first segment, or only the last, makes the link pass: both ``present-heading`` and
  ``extra`` are real headings.
- ``cross_repo_mode="check"`` with no ecosystem root falls through to ordinary resolution. The
  directory entry point and the CLI switch that case to ``skip`` before they call this function, and
  every ``validate_file`` check-mode test passes an ecosystem root. Skipping here would hide a sibling
  path that leaves the repository.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import juniper_doc_tools.check_doc_links as cdl


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def test_a_line_break_inside_the_parentheses_is_not_a_link(make_repo: Callable[..., Path]) -> None:
    """``splitlines`` breaks on every Unicode line boundary, so the two parentheses are not one match."""
    repo = make_repo()
    md = _write(
        repo / "docs" / "breaks.md",
        "\n".join(
            [
                "# Breaks",
                "[cr](does-not-exist.md\r#nope)",
                "[vt](does-not-exist.md\v#nope)",
                "[ff](does-not-exist.md\f#nope)",
                "[sep](does-not-exist.md\u2028#nope)",
                "[real](still-missing.md)",
            ]
        )
        + "\n",
    )

    errors, skipped = cdl.validate_file(md, repo)

    assert skipped == 0
    assert len(errors) == 1
    assert "still-missing.md" in errors[0]
    assert "does-not-exist.md" not in errors[0]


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


def test_angle_brackets_stay_in_the_path(make_repo: Callable[..., Path]) -> None:
    repo = make_repo()
    _write(repo / "docs" / "target.md", "# Target\n\n## Present heading\n")
    md = _write(
        repo / "docs" / "angle.md",
        "[plain](<target.md>)\n[hashed](<target.md#present-heading>)\n",
    )

    errors, _ = cdl.validate_file(md, repo)

    assert len(errors) == 2
    assert all("file not found" in error for error in errors)
    assert any("<target.md>" in error for error in errors)
    assert any("<target.md#present-heading>" in error for error in errors)
    assert not any("heading #" in error for error in errors)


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

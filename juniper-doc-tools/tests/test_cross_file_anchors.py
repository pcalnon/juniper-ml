"""Regression pins: a link to a heading in another markdown file is checked against that file's headings.

juniper-doc-tools checked an anchor only when the link had no file part (``[x](#heading)``). For ``[x](other.md#heading)``
it checked that ``other.md`` exists and never read the anchor, so a link to a renamed or missing heading passed every
documentation-link lane. A census of the nine Juniper repositories on 2026-11-29 found 1,061 such links (it printed
1,146: it read each AGENTS.md twice, once through its CLAUDE.md symlink), 4 of them broken, all fixed first
(juniper-ml#2709, juniper-canopy#849, juniper-data-client#276), as the Overtoad's ruling 51 of 2026-11-30 in
juniper-ml's Cursor flood-4 arc ordered ("Links, then the checker").

Now the anchor is checked whenever the target is a markdown file: in the repository, and in a sibling repository under
``--cross-repo check``. An anchor into any other file (``script.py#L10``, a GitHub line anchor) or into a directory is
not a heading and is left alone, and so is an anchor into an ecosystem-root file. Tests marked "Control" pass before the
change too.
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


def test_a_missing_heading_in_another_file_is_reported(make_repo: Callable[..., Path]) -> None:
    repo = make_repo()
    _write(repo / "docs" / "target.md", "# Target\n\n## Present heading\n")
    md = _write(repo / "docs" / "source.md", "# Source\n\n[gone](target.md#renamed-heading)\n")

    errors, _ = cdl.validate_file(md, repo)

    assert len(errors) == 1
    assert "source.md:3: broken anchor [gone](target.md#renamed-heading)" in errors[0]
    assert "heading #renamed-heading not found in target.md" in errors[0]


def test_a_present_heading_in_another_file_passes(make_repo: Callable[..., Path]) -> None:
    repo = make_repo()
    _write(repo / "docs" / "target.md", "# Target\n\n## Present heading\n\n### Step 2: run `it`\n")
    md = _write(repo / "docs" / "source.md", "[a](target.md#present-heading) [b](./target.md#step-2-run-it) [c](target.md#target)\n")

    errors, _ = cdl.validate_file(md, repo)

    assert errors == []


def test_a_root_relative_target_is_checked_too(make_repo: Callable[..., Path]) -> None:
    """The checker accepts a path relative to the repository root when the file-relative one is absent."""
    repo = make_repo()
    _write(repo / "notes" / "plan.md", "# Plan\n\n## Section one\n")
    md = _write(repo / "docs" / "guide.md", "[ok](notes/plan.md#section-one) [bad](notes/plan.md#section-two)\n")

    errors, _ = cdl.validate_file(md, repo)

    assert len(errors) == 1
    assert "heading #section-two not found in notes/plan.md" in errors[0]


def test_the_file_relative_target_wins_over_the_root_relative_one(make_repo: Callable[..., Path]) -> None:
    """GitHub resolves a link from the linking file's directory, so that file's headings decide when it exists."""
    repo = make_repo()
    _write(repo / "notes" / "plan.md", "# Plan\n\n## Root copy\n")
    _write(repo / "docs" / "notes" / "plan.md", "# Plan\n\n## Docs copy\n")
    md = _write(repo / "docs" / "guide.md", "[ok](notes/plan.md#docs-copy) [bad](notes/plan.md#root-copy)\n")

    errors, _ = cdl.validate_file(md, repo)

    assert len(errors) == 1
    assert "heading #root-copy not found in notes/plan.md" in errors[0]


def test_a_link_to_the_same_file_by_name_is_checked(make_repo: Callable[..., Path]) -> None:
    repo = make_repo()
    md = _write(repo / "README.md", "# Readme\n\n## Install\n\n[ok](README.md#install) [bad](README.md#uninstall)\n")

    errors, _ = cdl.validate_file(md, repo)

    assert len(errors) == 1
    assert "heading #uninstall not found in README.md" in errors[0]


@pytest.mark.parametrize("target", ["tool.py#L10", "data/table.csv#row-3", "docs#anything", "book.md#anything"])
def test_an_anchor_into_a_file_that_is_not_markdown_or_a_directory_is_not_checked(make_repo: Callable[..., Path], target: str) -> None:
    repo = make_repo()
    _write(repo / "tool.py", "print('x')\n")
    _write(repo / "data" / "table.csv", "a,b\n")
    _write(repo / "docs" / "index.md", "# Index\n")
    _write(repo / "book.md" / "index.md", "# A directory named like a markdown file\n")
    md = _write(repo / "source.md", f"[x]({target})\n")

    errors, _ = cdl.validate_file(md, repo)

    assert errors == []


@pytest.mark.parametrize("name", ["long.markdown", "UPPER.MD"])
def test_a_markdown_target_with_another_suffix_is_checked(make_repo: Callable[..., Path], name: str) -> None:
    repo = make_repo()
    _write(repo / name, "# T\n")
    md = _write(repo / "source.md", f"[ok]({name}#t) [bad]({name}#absent)\n")

    errors, _ = cdl.validate_file(md, repo)

    assert len(errors) == 1
    assert f"heading #absent not found in {name}" in errors[0]


def test_control_a_missing_target_file_is_still_file_not_found(make_repo: Callable[..., Path]) -> None:
    """Control: an absent file is reported as before, not as a broken anchor."""
    repo = make_repo()
    md = _write(repo / "source.md", "[x](absent.md#heading)\n")

    errors, _ = cdl.validate_file(md, repo)

    assert len(errors) == 1
    assert "file not found" in errors[0]
    assert "broken anchor" not in errors[0]


def test_control_a_same_file_anchor_is_checked_as_before(make_repo: Callable[..., Path]) -> None:
    repo = make_repo()
    md = _write(repo / "source.md", "# Source\n\n[ok](#source) [bad](#nowhere)\n")

    errors, _ = cdl.validate_file(md, repo)

    assert len(errors) == 1
    assert "broken anchor #nowhere (heading not found)" in errors[0]


def test_control_the_verbose_ok_line_is_unchanged_for_a_valid_anchor(make_repo: Callable[..., Path], capsys: pytest.CaptureFixture[str]) -> None:
    repo = make_repo()
    _write(repo / "target.md", "# Target\n")
    md = _write(repo / "source.md", "[ok](target.md#target)\n")

    cdl.validate_file(md, repo, verbose=True)

    assert "OK (file):" in capsys.readouterr().out


def test_the_verbose_ok_line_is_not_printed_for_a_broken_anchor(make_repo: Callable[..., Path], capsys: pytest.CaptureFixture[str]) -> None:
    repo = make_repo()
    _write(repo / "target.md", "# Target\n")
    md = _write(repo / "source.md", "[bad](target.md#nowhere)\n")

    errors, _ = cdl.validate_file(md, repo, verbose=True)

    assert len(errors) == 1
    assert "OK (file):" not in capsys.readouterr().out


def _ecosystem(tmp_path: Path) -> tuple[Path, Path]:
    eco = tmp_path / "ecosystem"
    repo = eco / "juniper-ml"
    _write(eco / "juniper-data" / "docs" / "api.md", "# API\n\n## Endpoints\n")
    repo.mkdir(parents=True)
    return eco, repo


def test_a_missing_heading_in_a_sibling_repository_is_reported_in_check_mode(tmp_path: Path) -> None:
    eco, repo = _ecosystem(tmp_path)
    md = _write(repo / "README.md", "[ok](../juniper-data/docs/api.md#endpoints) [bad](../juniper-data/docs/api.md#routes)\n")

    errors, skipped = cdl.validate_file(md, repo, cross_repo_mode="check", ecosystem_root=eco)

    assert skipped == 0
    assert len(errors) == 1
    assert "heading #routes not found in ../juniper-data/docs/api.md" in errors[0]


@pytest.mark.parametrize("mode", ["skip", "warn"])
def test_control_skip_and_warn_modes_do_not_read_a_sibling(tmp_path: Path, mode: str, monkeypatch: pytest.MonkeyPatch) -> None:
    eco, repo = _ecosystem(tmp_path)
    md = _write(repo / "README.md", "[bad](../juniper-data/docs/api.md#routes)\n")
    reads: list[str] = []
    real = cdl._extract_headings

    def counting(content: str) -> set[str]:
        reads.append(content)
        return real(content)

    monkeypatch.setattr(cdl, "_extract_headings", counting)
    errors, skipped = cdl.validate_file(md, repo, cross_repo_mode=mode, ecosystem_root=eco)

    assert errors == []
    assert skipped == 1
    # Only the linking file's own headings are read: the sibling's file is never opened for its headings.
    assert reads == [md.read_text(encoding="utf-8")]


def test_control_an_anchor_into_an_ecosystem_root_file_is_not_checked(tmp_path: Path) -> None:
    eco, repo = _ecosystem(tmp_path)
    _write(eco / "CLAUDE.md", "# Ecosystem\n")
    md = _write(repo / "README.md", "[x](../CLAUDE.md#no-such-heading)\n")

    errors, skipped = cdl.validate_file(md, repo, cross_repo_mode="check", ecosystem_root=eco)

    assert errors == []
    assert skipped == 0


def test_validate_directory_reads_each_target_once(make_repo: Callable[..., Path], monkeypatch: pytest.MonkeyPatch) -> None:
    """One run reads a target's headings once, however many files link to it."""
    repo = make_repo()
    _write(repo / "target.md", "# Target\n\n## A\n")
    for n in range(5):
        _write(repo / f"source{n}.md", "[a](target.md#a)\n")
    calls: list[int] = []
    real = cdl._extract_headings

    def counting(content: str) -> set[str]:
        calls.append(1)
        return real(content)

    monkeypatch.setattr(cdl, "_extract_headings", counting)
    result = cdl.validate_directory(repo, cross_repo_mode="skip")

    assert result.files_with_errors == 0
    # Each of the 6 files is read once for its own headings, and target.md once more as a link target.
    assert len(calls) == 7


def test_validate_directory_keeps_each_targets_own_headings(make_repo: Callable[..., Path]) -> None:
    """The run's cache is keyed by the resolved target: two files with the same name keep their own headings."""
    repo = make_repo()
    _write(repo / "a" / "README.md", "# A\n\n## Alpha\n")
    _write(repo / "b" / "README.md", "# B\n\n## Beta\n")
    _write(repo / "source.md", "[1](a/README.md#alpha) [2](b/README.md#beta) [3](b/README.md#alpha)\n")

    result = cdl.validate_directory(repo, cross_repo_mode="skip")

    assert len(result.errors) == 1
    assert "[3](b/README.md#alpha) -> heading #alpha not found in b/README.md" in result.errors[0]

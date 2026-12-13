"""A same-file anchor in a scanned ``.rst`` or ``.txt`` file is a heading check.

``validate_directory`` scans ``.rst`` and ``.txt``. ``validate_file`` extracts ATX headings from the file
it is reading, for every scanned suffix, and checks a same-file anchor against those headings. A
reStructuredText section title is not one of those headings. ``_target_headings`` is not on this path:
it returns ``None`` for an ``.rst`` or ``.txt`` target, which is what an incoming anchor pin covers, so
counting a section title, or skipping the same-file check for a non-markdown suffix, stays green there.
The same-file control in ``test_cross_file_anchors.py`` is a ``.md`` file, so a gate on the source
suffix stays green there too.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import juniper_doc_tools.check_doc_links as cdl


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


_GUIDE_RST = """\
Install
=======

[section](#install)
[present](#present)

# Present
"""

_NOTES_TXT = """\
[ok](#install)
[bad](#absent)

# install
"""


def test_a_same_file_anchor_in_a_scanned_rst_or_txt_file_is_a_heading_check(make_repo: Callable[..., Path]) -> None:
    """The section title does not satisfy ``#install``. The ATX headings do. ``#absent`` does not."""
    repo = make_repo()
    _write(repo / "guide.rst", _GUIDE_RST)
    _write(repo / "notes.txt", _NOTES_TXT)
    section_line = _GUIDE_RST.splitlines().index("[section](#install)") + 1
    absent_line = _NOTES_TXT.splitlines().index("[bad](#absent)") + 1

    result = cdl.validate_directory(repo)

    assert result.scanned_files == 2
    assert result.files_with_errors == 2
    assert result.ok is False
    assert len(result.errors) == 2
    assert result.errors[0].endswith(f"guide.rst:{section_line}: broken anchor #install (heading not found)")
    assert result.errors[1].endswith(f"notes.txt:{absent_line}: broken anchor #absent (heading not found)")


def test_a_scanned_rst_file_still_checks_an_anchor_into_markdown(make_repo: Callable[..., Path]) -> None:
    """The source suffix does not turn off a heading check whose target is markdown."""
    repo = make_repo()
    _write(repo / "real.md", "# Real\n\n## Present\n")
    source = "[ok](real.md#present)\n[bad](real.md#absent)\n"
    _write(repo / "guide.rst", source)
    bad_line = source.splitlines().index("[bad](real.md#absent)") + 1

    result = cdl.validate_directory(repo)

    assert result.scanned_files == 2
    assert result.files_with_errors == 1
    assert result.errors == [
        f"  guide.rst:{bad_line}: broken anchor [bad](real.md#absent) -> heading #absent not found in real.md",
    ]

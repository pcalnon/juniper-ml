"""A scanned ``.rst`` file's markdown image is a file link; an ``.rst`` or ``.txt`` anchor is not a heading.

``validate_directory`` scans ``.rst`` and ``.txt`` (``_DOC_EXTENSIONS``) as well as markdown. The image
matcher is still ``[text](target)``, so a markdown image in that ``.rst`` file is checked, and a
reStructuredText directive, an HTML ``<img>``, and a reference-style image are not. The file-not-found
line keeps the destination it checked, fragment included. A present image is not a heading check.

``_target_headings`` consults ``_MARKDOWN_SUFFIXES`` (``.md``, ``.markdown``) only. An anchor into an
existing ``.rst`` or ``.txt`` file is left alone, even when the file's own title is the word in the
fragment. A missing ``.rst`` is still ``file not found``. The cross-file suite's non-markdown targets
are ``.py``, ``.csv``, and a directory, and its missing-file control is ``absent.md``, so widening the
heading suffixes to ``_DOC_EXTENSIONS`` stays green there, and so does dropping ``.rst`` or ``.txt``
from the scan.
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
.. image:: images/missing-directive.png
.. figure:: images/missing-figure.png

<img src="images/missing-html.png">

![alt][refimg]

[refimg]: images/missing-ref.png

![plot](images/missing-md.png#L1)
![](images/present.png)
![shot](images/present.png#L1)
"""

_NOTES_TXT = "[gone](missing-from-txt.md)\n"


def test_a_markdown_image_in_a_scanned_rst_file_is_a_file_link_and_the_other_forms_are_not(make_repo: Callable[..., Path]) -> None:
    """The directory scan reads the ``.rst`` and the ``.txt``. Only the two markdown links are broken."""
    repo = make_repo()
    _write(repo / "images" / "present.png", "png")
    _write(repo / "guide.rst", _GUIDE_RST)
    _write(repo / "notes.txt", _NOTES_TXT)
    plot_line = _GUIDE_RST.splitlines().index("![plot](images/missing-md.png#L1)") + 1

    result = cdl.validate_directory(repo)

    assert result.scanned_files == 2
    assert result.files_with_errors == 2
    assert result.ok is False
    assert result.errors == [
        f"  guide.rst:{plot_line}: broken link [plot](images/missing-md.png#L1) -> file not found",
        "  notes.txt:1: broken link [gone](missing-from-txt.md) -> file not found",
    ]


_ANCHOR_SOURCE = """\
[rst](../guide.rst#install)
[txt](../notes.txt#install)
[md](real.md#install)
[gone](../gone.rst#install)
"""


def test_an_anchor_into_an_rst_or_txt_file_is_not_a_heading(make_repo: Callable[..., Path]) -> None:
    """The section title is not a markdown heading, so the fragment is not checked. A missing file still is."""
    repo = make_repo()
    _write(repo / "guide.rst", "Install\n=======\n\nA figure, not a markdown heading.\n")
    _write(repo / "notes.txt", "install is a word here, not a markdown heading\n")
    _write(repo / "docs" / "real.md", "install\n")
    source = _write(repo / "docs" / "source.md", _ANCHOR_SOURCE)
    md_line = _ANCHOR_SOURCE.splitlines().index("[md](real.md#install)") + 1
    gone_line = _ANCHOR_SOURCE.splitlines().index("[gone](../gone.rst#install)") + 1

    errors, skipped = cdl.validate_file(source, repo)

    assert skipped == 0
    assert errors == [
        f"  docs/source.md:{md_line}: broken anchor [md](real.md#install) -> heading #install not found in real.md",
        f"  docs/source.md:{gone_line}: broken link [gone](../gone.rst#install) -> file not found",
    ]

"""A relative image is a documentation link, including when its alt text is empty.

The link pattern matches ``![alt](target)`` because the ``!`` sits outside the brackets, and its
text group keeps an empty alt. The suites on main pass a non-empty
``[text](target)``. The only image they use is ``![img](data:image/png;base64,...)``, which returns
before any file check, so both of these stay green there:

- a ``(?<!!)`` lookbehind, which drops every image and leaves the ``data:`` image unreported
- ``*`` becoming ``+`` on the text group, which drops ``![](images/missing.png)`` and still reports
  ``![plot](images/also-missing.png)``

A missing image of either shape is ``file not found``. An image whose file is there is not.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import juniper_doc_tools.check_doc_links as cdl


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def test_a_missing_relative_image_is_a_broken_link_and_a_present_one_is_not(make_repo: Callable[..., Path]) -> None:
    repo = make_repo()
    _write(repo / "images" / "present.png", "png")
    md = _write(
        repo / "README.md",
        "\n".join(
            [
                "# Page",
                "![](images/present.png)",
                "![](images/missing.png)",
                "![plot](images/also-missing.png)",
            ]
        ),
    )

    errors, skipped = cdl.validate_file(md, repo)

    assert skipped == 0
    assert errors == [
        "  README.md:3: broken link [](images/missing.png) -> file not found",
        "  README.md:4: broken link [plot](images/also-missing.png) -> file not found",
    ]

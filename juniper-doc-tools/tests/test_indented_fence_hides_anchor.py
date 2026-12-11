"""An indented fence still hides a link. The column-0 fence test does not say so.

``juniper-doc-tools/tests/test_check_doc_links.py`` opens its fence at column 0. ``validate_file``
strips each line before it matches a fence, so a fence indented three spaces — the way a list item
indents one, as ``docs/REFERENCE.md`` does hundreds of times — is still a fence. Matching the raw
line instead leaves that fence unrecognized: a cross-file anchor inside it, which ruling 51 checks
in the same walk, is reported, and the documentation-link lanes go red on example text.

The closer-length bounds (an equal-length closer, a shorter one, a longer one, a different fence
character) are a separate pin. This file does not cover them.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import juniper_doc_tools.check_doc_links as cdl


def test_an_indented_fence_hides_a_cross_file_anchor(make_repo: Callable[..., Path]) -> None:
    """Three spaces, an info string, and an indented closer, as a list item writes them."""
    repo = make_repo()
    (repo / "target.md").write_text("# Target\n\n## Present heading\n", encoding="utf-8")
    source = repo / "source.md"
    source.write_text(
        "\n".join(
            [
                "# Source",
                "",
                "- A command, shown indented the way a list item indents it.",
                "",
                "   ```bash",
                "   [gone](target.md#still-inside)",
                "   ```",
                "",
                "[gone](target.md#outside)",
                "",
            ]
        ),
        encoding="utf-8",
    )

    errors, _skipped = cdl.validate_file(source, repo)

    assert len(errors) == 1
    assert "heading #outside not found in target.md" in errors[0]
    assert "still-inside" not in errors[0]

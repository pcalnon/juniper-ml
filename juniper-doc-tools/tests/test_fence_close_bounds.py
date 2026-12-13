"""A code fence closes only on a same-character closer at least as long as the opener.

``validate_file`` skips links while a fence is open, and the cross-file anchor check (a heading in
another markdown file) runs in that same loop. The closer matches when it is the same character and
``len(close) >= len(open)``. ``test_ignores_links_in_code_blocks_and_inline_code`` puts a *valid* link
after an equal-length closer, so that comparison becoming ``>`` stays green: the fence never closes
and every later link in the file, a broken anchor into another file included, is skipped. A shorter
closer, a longer closer (``>=`` becoming ``==``), the other fence character, and a closer with trailing
text are untested there too.

Nothing is installed and no production code changes. The strings are the ones ``validate_file`` returns.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pytest

import juniper_doc_tools.check_doc_links as cdl


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _errors(repo: Path, lines: list[str]) -> list[str]:
    source = repo / "source.md"
    _write(source, "\n".join(lines) + "\n")
    errors, skipped = cdl.validate_file(source, repo)
    assert skipped == 0
    return errors


def _only_after(errors: list[str], reported: str, *hidden: str) -> None:
    assert len(errors) == 1
    assert reported in errors[0]
    blob = "\n".join(errors)
    for name in hidden:
        assert name not in blob


@pytest.mark.parametrize("mark", ["`", "~"])
def test_a_fence_closes_at_exactly_its_own_length(make_repo: Callable[..., Path], mark: str) -> None:
    """An equal-length closer ends the fence. ``>=`` becoming ``>`` leaves it open and hides the link after it."""
    fence = mark * 3
    errors = _errors(
        make_repo(),
        [
            "# Title",
            f"{fence}markdown",
            "[inside](missing-inside.md)",
            fence,
            "[after](missing-after.md)",
        ],
    )
    _only_after(errors, "missing-after.md", "missing-inside.md")


def test_a_longer_closer_ends_the_fence(make_repo: Callable[..., Path]) -> None:
    """CommonMark closes on a longer run of the same character. ``>=`` becoming ``==`` leaves this fence open."""
    errors = _errors(
        make_repo(),
        [
            "```markdown",
            "[inside](missing-inside.md)",
            "````",
            "[after](missing-after.md)",
        ],
    )
    _only_after(errors, "missing-after.md", "missing-inside.md")


def test_a_shorter_closer_leaves_the_fence_open(make_repo: Callable[..., Path]) -> None:
    """Three backticks do not close a four-backtick fence. Dropping the length check reports the link between them."""
    errors = _errors(
        make_repo(),
        [
            "````markdown",
            "[inside](missing-inside.md)",
            "```",
            "[still](missing-still.md)",
            "````",
            "[after](missing-after.md)",
        ],
    )
    _only_after(errors, "missing-after.md", "missing-inside.md", "missing-still.md")


def test_a_backtick_line_does_not_end_a_tilde_fence(make_repo: Callable[..., Path]) -> None:
    """The closer has to be the opener's character. Dropping that check ends the tilde fence at the backticks."""
    errors = _errors(
        make_repo(),
        [
            "~~~markdown",
            "[inside](missing-inside.md)",
            "```",
            "[still](missing-still.md)",
            "~~~",
            "[after](missing-after.md)",
        ],
    )
    _only_after(errors, "missing-after.md", "missing-inside.md", "missing-still.md")


def test_a_closer_with_trailing_text_does_not_end_the_fence(make_repo: Callable[..., Path]) -> None:
    """A closer is the fence run alone. Reusing the opener regex would treat `` ``` end`` as a close."""
    errors = _errors(
        make_repo(),
        [
            "```markdown",
            "[inside](missing-inside.md)",
            "``` end",
            "[still](missing-still.md)",
            "```",
            "[after](missing-after.md)",
        ],
    )
    _only_after(errors, "missing-after.md", "missing-inside.md", "missing-still.md")


def test_a_cross_file_anchor_is_checked_only_after_the_fence_closes(make_repo: Callable[..., Path]) -> None:
    """The anchor check into another file runs only outside the fence, and an equal-length closer ends it.

    ``>=`` becoming ``>`` reports nothing: the broken anchor after the closer stays inside the fence.
    Checking anchors before the fence skip reports the one inside it too.
    """
    repo = make_repo()
    _write(repo / "target.md", "# Target\n\n## Present\n")
    errors = _errors(
        repo,
        [
            "```",
            "[inside](target.md#not-a-heading)",
            "```",
            "[ok](target.md#present)",
            "[after](target.md#also-missing)",
        ],
    )
    _only_after(errors, "heading #also-missing not found in target.md", "not-a-heading")

"""Regression pins: the heading scan's work grows linearly with a line, so one long line cannot hold a lane.

The code review of this change, as first written, timed its scan on lines that made it quadratic (D11-CODE-07):
``# a``, 40,000 spaces, ``b`` took 17.6 s; 299 backtick runs of rising length 16.4 s; ``[a](b`` 4,000 times 5.3 s;
``<!-- x `` 5,000 times 2.0 s. Main's checker took milliseconds. Each test below reads one such line.

Where the extra work was Python code, a test counts the lines of ``check_doc_links.py`` the interpreter executes
(``sys.settrace``) on a line and on one four times as long. Linear work grows four times, quadratic work sixteen, and
the trace stops the longer scan as soon as it passes five times the shorter one, so a quadratic scan fails in seconds
instead of hanging. Where the work was inside ``re`` or a ``str`` method, which a trace does not see, the line is long
enough that a quadratic scan runs for minutes, and the test checks the ids the scan returns.
"""

from __future__ import annotations

import sys
from collections.abc import Callable
from types import FrameType
from typing import Any

import pytest

import juniper_doc_tools.check_doc_links as cdl


class _BoundExceededError(Exception):
    """Raised inside the traced scan once it has executed more lines than its bound."""


def _traced(document: str, bound: int) -> tuple[set[str], int]:
    """``_extract_headings(document)`` and the number of lines of ``check_doc_links.py`` it executed, stopped past ``bound``."""
    executed = 0

    def lines(frame: FrameType, event: str, arg: Any) -> Callable[..., Any] | None:
        nonlocal executed
        if event == "line":
            executed += 1
            if executed > bound:
                raise _BoundExceededError(f"the scan executed more than {bound} lines")
        return lines

    def calls(frame: FrameType, event: str, arg: Any) -> Callable[..., Any] | None:
        return lines if frame.f_code.co_filename == cdl.__file__ else None

    previous = sys.gettrace()
    sys.settrace(calls)
    try:
        ids = cdl._extract_headings(document)
    finally:
        sys.settrace(previous)
    return ids, executed


def test_unclosed_link_destinations_take_work_linear_in_the_line() -> None:
    """``[a](b`` repeated: each ``]`` reads its destination only to the 33rd ``(``, where cmark-gfm gives up, so no link forms."""
    _, short = _traced("## " + "[a](b" * 500 + "\n", bound=50_000_000)

    ids, long = _traced("## " + "[a](b" * 2000 + "\n", bound=5 * short)

    assert ids == {"ab" * 2000}
    assert long <= 5 * short


def test_backtick_runs_without_a_closer_take_work_linear_in_the_line() -> None:
    """Runs of 1, 2, 3 ... backticks: none has a closer, and each finds that out from one index of the line's runs."""
    _, short = _traced("## " + " ".join("`" * length for length in range(1, 100)) + "\n", bound=50_000_000)

    ids, long = _traced("## " + " ".join("`" * length for length in range(1, 200)) + "\n", bound=5 * short)

    assert ids == {"-" * 198}
    assert long <= 5 * short


def test_code_spans_take_work_linear_in_the_line() -> None:
    """```a` `` repeated: each opener finds its closer in the index of the line's runs, not by a pass over the other runs."""
    _, short = _traced("## " + "`a` " * 1000 + "\n", bound=50_000_000)

    ids, long = _traced("## " + "`a` " * 4000 + "\n", bound=5 * short)

    assert ids == {("a-" * 4000)[:-1]}
    assert long <= 5 * short


@pytest.mark.parametrize(
    ("unit", "github_id"),
    [
        (lambda n: "*a " * n + "b" + " c*" * n, lambda n: "a-" * n + "b" + "-c" * n),
        (lambda n: " _a" * n + " " + "b_ " * n, lambda n: "-".join(["a"] * n + ["b"] * n)),
        (lambda n: "[a](b) [" * n, lambda n: "a-" * n),
        (lambda n: "[a](b (" * n, lambda n: "ab-" * n),
    ],
    ids=["nested-star-emphasis", "nested-underscore-emphasis", "links-after-open-brackets", "unclosed-parenthesized-titles"],
)
def test_nested_inline_markup_takes_work_linear_in_the_line(unit: Callable[[int], str], github_id: Callable[[int], str]) -> None:
    """Each emphasis closer finds its opener without passing the runs already matched; each link stops marking earlier
    brackets inactive at the first one already marked; a parenthesized title stops at the next ``(``, which it may not hold."""
    _, short = _traced("## " + unit(500) + "\n", bound=50_000_000)

    ids, long = _traced("## " + unit(2000) + "\n", bound=5 * short)

    assert ids == {github_id(2000)}
    assert long <= 5 * short


def test_nested_brackets_try_no_label_longer_than_1000_characters(monkeypatch: pytest.MonkeyPatch) -> None:
    """``[`` 5,000 times, ``a``, ``]`` 5,000 times: each ``]`` may try its bracket text as a label, and only up to 1000 bytes."""
    tried: list[int] = []
    label_fits = cdl._label_fits

    def counted(label: str) -> bool:
        tried.append(len(label))
        return label_fits(label)

    monkeypatch.setattr(cdl, "_label_fits", counted)

    ids = cdl._extract_headings("[x]: y.md\n\n## " + "[" * 5000 + "a" + "]" * 5000 + "\n")

    assert ids == {"a"}
    assert tried
    assert max(tried) <= 1000


def test_a_long_run_of_spaces_inside_a_heading_is_read_once() -> None:
    """``# a``, 200,000 spaces, ``b``. A lazy group before ``[ \\t]*`` under ``fullmatch`` retried the rest of the line from each space."""
    assert cdl._extract_headings("# a" + " " * 200_000 + "b\n") == {"a" + "-" * 200_000 + "b"}


@pytest.mark.parametrize(
    ("unit", "id_unit"),
    [("<!-- x ", "---x-"), ("<? x ", "-x-"), ("<!X x ", "x-x-"), ("<![CDATA[ x ", "cdata-x-")],
    ids=["comment", "processing-instruction", "declaration", "cdata"],
)
def test_an_unclosed_raw_html_opener_repeated_along_a_heading_is_text(unit: str, id_unit: str) -> None:
    """50,000 openers with no closer on the line: each is text, found without a search to the end of the line per opener."""
    assert cdl._extract_headings("## " + unit * 50_000 + "\n") == {(id_unit * 50_000)[:-1]}


@pytest.mark.parametrize(
    ("head", "unit", "tail", "github_ids"),
    [
        ("Text ", "<!-- x --> ", '<a id="y"></a>', {"y"}),
        ("Text ", "<!-- x --!> ", '<a id="y"></a> -->', {"y"}),
        ("## ", "<!-- x --> ", "", {"-" * 399_999}),
    ],
    ids=["closed-comments", "comments-a-bang-closes-before-one-closer", "closed-comments-in-a-heading"],
)
def test_comments_closed_along_a_line_are_read_once(head: str, unit: str, tail: str, github_ids: set[str]) -> None:
    """400,000 comments: a search for ``--!>`` stops at the comment's ``-->``, and the ``-->`` found last serves the comments before it."""
    assert cdl._extract_headings(head + unit * 400_000 + tail + "\n") == github_ids


def test_unclosed_comment_openers_before_an_anchor_are_read_once() -> None:
    """``<!-- <a id=x> `` 50,000 times in a paragraph: no comment closes, so every tag is an anchor."""
    assert cdl._extract_headings("Text " + "<!-- <a id=x> " * 50_000 + "\n") == {"x"}

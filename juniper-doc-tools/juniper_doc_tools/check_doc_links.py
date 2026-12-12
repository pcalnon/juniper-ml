"""Documentation link validator -- core library.

Scans markdown files for relative links and anchor references, verifying
that target files exist and that an anchor names an id GitHub gives the
rendered file -- a heading's, or an HTML ``id`` / ``name`` -- in the same
file, or in another markdown file of the repository or (``check`` mode) of a
sibling repository. An anchor into a file that is not markdown (a GitHub
line anchor such as ``script.py#L10``) or into an ecosystem-root file is not
checked. Cross-repo links to
Juniper ecosystem siblings (``../juniper-X/...``) and ecosystem-root links
(``../CLAUDE.md``, ``../../notes/...``, etc.) are classified and handled
via the configurable ``cross_repo_mode`` policy (``skip``, ``warn``, or
``check``).

This module is the library form; the CLI lives in :mod:`juniper_doc_tools.cli`.
The public API exposed at package level is :class:`ValidationResult`,
:func:`validate_directory`, and :func:`validate_file`.
"""

from __future__ import annotations

import bisect
import functools
import html
import re
import subprocess
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import unquote

from juniper_doc_tools._ecosystem import (
    CROSS_REPO_MODES,
    CROSS_REPO_PATTERN,
    ECOSYSTEM_REPOS,
    ECOSYSTEM_ROOT_PATTERN,
    MAX_TRAVERSAL_DEPTH,
)

# Regex to find markdown links: [text](target)
_LINK_PATTERN = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")

# A link title, ``"..."`` or ``'...'``, after the destination.
_LINK_TITLE = re.compile(r"\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*'")

# Prefixes that indicate external URLs (skip these)
_EXTERNAL_PREFIXES = ("http://", "https://", "mailto:", "ftp://")

# File extensions to treat as documentation
_DOC_EXTENSIONS = {".md", ".markdown", ".rst", ".txt"}

# Directories to skip during scanning
_SKIP_DIRS = {
    ".git",
    ".claude",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    "node_modules",
    ".egg-info",
    "htmlcov",
    ".trunk",
    ".vscode",
    ".idea",
}


@dataclass
class ValidationResult:
    """Outcome of a documentation-link validation run.

    Attributes:
        ok: True if no broken links were found.
        errors: One human-readable line per broken link.
        cross_repo_skipped: Number of cross-repo and ecosystem-root links
            that were classified and either skipped (``skip`` mode) or
            warned (``warn`` mode). Always 0 in ``check`` mode (those
            links are either resolved as OK or appended to ``errors``).
        scanned_files: Number of markdown files actually validated.
        files_with_errors: Number of distinct markdown files that
            contributed at least one error. Counted at iteration time
            in :func:`validate_directory` -- do not try to derive it by
            parsing the error strings, because some error messages
            prefix with the absolute path (a broken same-file anchor uses
            the full ``Path`` object) while others, a broken anchor into
            another file among them, prefix with the path relative
            to ``repo_root``, so a string-deduplication heuristic
            double-counts.
    """

    ok: bool
    errors: list[str] = field(default_factory=list)
    cross_repo_skipped: int = 0
    scanned_files: int = 0
    files_with_errors: int = 0


def _is_ecosystem_root(candidate: Path) -> bool:
    """Check if a directory looks like the Juniper ecosystem parent.

    A directory is treated as the ecosystem root if it contains at least 3
    known sibling repos from :data:`ECOSYSTEM_REPOS`.
    """
    found = sum(1 for repo in ECOSYSTEM_REPOS if (candidate / repo).is_dir())
    return found >= 3


def discover_ecosystem_root(repo_root: Path) -> Path | None:
    """Find the Juniper ecosystem parent directory, if present.

    Uses two methods:

    1. Git's ``rev-parse --git-common-dir`` -- returns the main repo's
       ``.git`` directory even from worktrees (including ``.claude/worktrees/``
       and centralized worktrees). The ecosystem root is its grandparent.
    2. Walking up from ``repo_root`` (limited to 2 levels) as a fallback
       when git is not available.

    Args:
        repo_root: The repository root directory.

    Returns:
        Path to the ecosystem root directory, or None if not found.
    """
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--git-common-dir"],
            capture_output=True,
            text=True,
            cwd=repo_root,
            check=False,
        )
        if result.returncode == 0:
            git_common_dir = Path(result.stdout.strip())
            if not git_common_dir.is_absolute():
                git_common_dir = (repo_root / git_common_dir).resolve()
            main_repo_root = git_common_dir.parent
            candidate = main_repo_root.parent
            if _is_ecosystem_root(candidate):
                return candidate
    except FileNotFoundError:
        # Git is not installed/available; fall back to parent-directory probing below.
        # This keeps link validation usable in non-git environments.
        pass

    for parent in [repo_root.parent, repo_root.parent.parent]:
        if _is_ecosystem_root(parent):
            return parent

    return None


# ---------------------------------------------------------------------------
# The ids GitHub gives a rendered markdown file
# ---------------------------------------------------------------------------
#
# A fragment is checked against the ids GitHub gives the rendered file (the Overtoad's rulings
# S22-Q3 and S22-Q6, "Follow GitHub"). GitHub takes the text a heading renders -- markup removed, so
# ``_italics_`` is ``italics``, a link keeps its text and a code span its content, while an image,
# an HTML tag and an HTML comment add nothing -- lowercases it, deletes every character outside
# github-slugger's kept class, and turns each space into a hyphen. A repeated id gets ``-1``,
# ``-2``, and so on. A heading inside fenced code, an HTML comment or an HTML block is not a heading.
# An ``id`` or ``name`` attribute in the file's HTML is a target too: GitHub renders it as
# ``user-content-<value>``, which ``#<value>`` reaches.

# github-slugger, the reference implementation of GitHub's heading ids, deletes these Unicode general
# categories: other numbers, punctuation other than a connector such as ``_``, symbols, controls,
# format and private-use characters, unassigned code points, and separators. It keeps ``-``, the ASCII
# space, and the code points in those categories that have the Unicode Alphabetic property: the
# circled and squared Latin letters below (Unicode 13, which github-slugger is generated from). GitHub
# keeps two characters github-slugger deletes: the zero-width non-joiner and joiner (U+200C, U+200D,
# Unicode's Join_Control): the id of a heading that opens with a man-and-laptop emoji, which a joiner
# binds, starts with that joiner.
_SLUG_DELETED_CATEGORIES = frozenset({"No", "Pd", "Ps", "Pe", "Pi", "Pf", "Po", "Sm", "Sc", "Sk", "So", "Cc", "Cf", "Co", "Cn", "Zs", "Zl", "Zp"})
_SLUG_ALPHABETIC_SYMBOLS = ((0x24B6, 0x24E9), (0x1F130, 0x1F149), (0x1F150, 0x1F169), (0x1F170, 0x1F189))
_SLUG_KEPT = frozenset(" -\u200c\u200d")


@functools.lru_cache(maxsize=4096)
def _slug_keeps(char: str) -> bool:
    """Whether GitHub keeps ``char`` in an id."""
    if char in _SLUG_KEPT or unicodedata.category(char) not in _SLUG_DELETED_CATEGORIES:
        return True
    return any(low <= ord(char) <= high for low, high in _SLUG_ALPHABETIC_SYMBOLS)


def _slug(text: str) -> str:
    """GitHub's id for a heading that renders as ``text``, before a repeat is numbered.

    The text is lowercased, every character outside the kept class is deleted (a tab, a non-breaking
    space and every other whitespace character but the ASCII space among them), and each remaining
    space becomes one hyphen. A letter keeps its accent, and a hyphen at either end stays.
    """
    return "".join(char for char in text.lower() if _slug_keeps(char)).replace(" ", "-")


_ASCII_PUNCTUATION = frozenset("!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~")
_ENTITY = re.compile(r"&(?:#[0-9]{1,7}|#[xX][0-9a-fA-F]{1,6}|[A-Za-z][A-Za-z0-9]{1,31});")
_AUTOLINK = re.compile(r"<([A-Za-z][A-Za-z0-9+.-]{1,31}:[^\s<>]*|[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)*)>")
_ATTRIBUTE = r"\s+[A-Za-z_:][A-Za-z0-9_.:-]*(?:\s*=\s*(?:[^\s\"'=<>`]+|'[^']*'|\"[^\"]*\"))?"
_OPEN_TAG = r"<[A-Za-z][A-Za-z0-9-]*(?:" + _ATTRIBUTE + r")*\s*/?>"
_CLOSING_TAG = r"</[A-Za-z][A-Za-z0-9-]*\s*>"
_TAG = re.compile(_OPEN_TAG + "|" + _CLOSING_TAG)
_LINK_LABEL = re.compile(r"\[((?:[^\[\]\\]|\\.){0,1000})\]")
_BACKTICK_RUN = re.compile(r"`+")
# cmark-gfm, GitHub's parser, takes a link label of at most 1000 bytes in UTF-8 (CommonMark says 999
# characters), and gives up on a link destination whose parentheses nest more than 32 deep. Both bound
# the work one `]` can cause.
_MAX_LABEL_BYTES = 1000
_MAX_DESTINATION_PARENTHESES = 32
_INLINE_SPECIAL = frozenset("\\`<&[]!*_")


@dataclass
class _Inline:
    """One piece of a heading's inline markdown while it is rendered to text.

    ``kind`` is ``text``; ``delimiter``, a run of ``*`` or ``_`` (``text`` is the character,
    ``count`` what is left of the run, ``length`` its original length); ``bracket``, a ``[`` or
    ``![`` that may open a link (``end`` is the source index after it); or ``image``.
    """

    kind: str
    text: str = ""
    count: int = 0
    length: int = 0
    can_open: bool = False
    can_close: bool = False
    image: bool = False
    active: bool = True
    end: int = 0

    def rendered(self) -> str:
        if self.kind == "delimiter":
            return self.text * self.count
        if self.kind == "bracket":
            return "![" if self.image else "["
        return "" if self.kind == "image" else self.text


def _is_unicode_whitespace(char: str) -> bool:
    return char in "\t\n\f\r " or unicodedata.category(char) == "Zs"


def _is_unicode_punctuation(char: str) -> bool:
    return char in _ASCII_PUNCTUATION or unicodedata.category(char).startswith("P")


def _delimiter_run(source: str, start: int, end: int) -> _Inline:
    """A run of ``*`` or ``_``, with whether it can open and close emphasis (CommonMark's flanking rules)."""
    before = source[start - 1] if start > 0 else " "
    after = source[end] if end < len(source) else " "
    left = not _is_unicode_whitespace(after) and (not _is_unicode_punctuation(after) or _is_unicode_whitespace(before) or _is_unicode_punctuation(before))
    right = not _is_unicode_whitespace(before) and (not _is_unicode_punctuation(before) or _is_unicode_whitespace(after) or _is_unicode_punctuation(after))
    if source[start] == "*":
        can_open, can_close = left, right
    else:
        can_open = left and (not right or _is_unicode_punctuation(before))
        can_close = right and (not left or _is_unicode_punctuation(after))
    return _Inline("delimiter", source[start], end - start, end - start, can_open, can_close)


def _resolve_emphasis(nodes: list[_Inline]) -> None:
    """CommonMark's process-emphasis step: the ``*`` and ``_`` a match consumes are markup, the rest stay text.

    The delimiter runs form a stack, linked both ways. A match takes the runs between its opener and its
    closer off the stack, a run that is used up leaves it, and a closer that finds no opener sets a floor
    for later closers of its kind, so each run is visited a bounded number of times (cmark's algorithm).
    """
    runs = [node for node in nodes if node.kind == "delimiter"]
    before = list(range(-1, len(runs) - 1))
    after = list(range(1, len(runs) + 1))

    def unlink(position: int) -> None:
        if before[position] >= 0:
            after[before[position]] = after[position]
        if after[position] < len(runs):
            before[after[position]] = before[position]

    bottoms: dict[tuple[str, bool, int], int] = {}
    position = 0
    while position < len(runs):
        closer = runs[position]
        if not closer.can_close:
            position = after[position]
            continue
        key = (closer.text, closer.can_open, closer.length % 3)
        found = -1
        probe = before[position]
        while probe > bottoms.get(key, -1):
            opener = runs[probe]
            if opener.text == closer.text and opener.can_open:
                either = opener.can_close or closer.can_open
                if not (either and (opener.length + closer.length) % 3 == 0 and not (opener.length % 3 == 0 and closer.length % 3 == 0)):
                    found = probe
                    break
            probe = before[probe]
        if found < 0:
            bottoms[key] = before[position]
            following = after[position]
            if not closer.can_open:
                unlink(position)
            position = following
            continue
        opener = runs[found]
        used = 2 if opener.count >= 2 and closer.count >= 2 else 1
        opener.count -= used
        closer.count -= used
        between = after[found]
        while between != position:
            following = after[between]
            unlink(between)
            between = following
        if opener.count == 0:
            unlink(found)
        if closer.count == 0:
            following = after[position]
            unlink(position)
            position = following


_LINK_SPACE = re.compile(r"[ \t]*(?:\r\n|\r|\n)?[ \t]*")


def _skip_link_space(source: str, index: int) -> int:
    """Skip spaces and tabs with at most one line ending among them."""
    match = _LINK_SPACE.match(source, index)
    return match.end() if match else index


def _inline_link_tail(source: str, start: int) -> int | None:
    """The index after an inline link's ``(destination "title")`` that starts at ``start``, else ``None``.

    A destination is ``<...>``, or text without a space, a tab or a line ending whose parentheses
    balance, nested at most 32 deep; a title is ``"..."``, ``'...'`` or ``(...)`` (with no unescaped ``(``
    inside) after a space or a tab.
    """
    if not source.startswith("(", start):
        return None
    index = _skip_link_space(source, start + 1)
    if source.startswith("<", index):
        index += 1
        while index < len(source) and source[index] not in "<>\n":
            index += 2 if source[index] == "\\" else 1
        if not source.startswith(">", index):
            return None
        index += 1
    else:
        depth = 0
        while index < len(source) and source[index] not in " \t\r\n":
            if source[index] == "\\":
                index += 1
            elif source[index] == "(":
                depth += 1
                if depth > _MAX_DESTINATION_PARENTHESES:
                    return None
            elif source[index] == ")":
                if depth == 0:
                    break
                depth -= 1
            index += 1
        if depth:
            return None
    after = _skip_link_space(source, index)
    if after > index and after < len(source) and source[after] in "\"'(":
        closer = ")" if source[after] == "(" else source[after]
        index = after + 1
        while index < len(source) and source[index] != closer:
            if closer == ")" and source[index] == "(":
                return None
            index += 2 if source[index] == "\\" else 1
        if index >= len(source):
            return None
        after = _skip_link_space(source, index + 1)
    return after + 1 if source.startswith(")", after) else None


def _label_fits(label: str) -> bool:
    """Whether ``label`` is short enough to be a link label: at most 1000 bytes in UTF-8, as cmark-gfm counts."""
    return len(label) <= _MAX_LABEL_BYTES and len(label.encode("utf-8")) <= _MAX_LABEL_BYTES


def _normalize_label(label: str) -> str:
    """A link label as CommonMark matches it: case-folded, its whitespace collapsed."""
    return " ".join(label.split()).casefold()


def _link_tail(source: str, start: int, text_start: int, labels: frozenset[str]) -> int | None:
    """The index after the link whose text is ``source[text_start : start - 1]``, or ``None`` when there is none.

    An inline ``(...)`` tail, a ``[label]`` the document defines, ``[]`` or nothing after a
    defined ``[text]``. A label is at most 1000 bytes (:func:`_label_fits`); a ``[label]`` longer than that
    is not one, and ``[text]`` alone is tried instead, as cmark-gfm does.
    """
    inline = _inline_link_tail(source, start)
    if inline is not None or not labels:
        return inline
    label = _LINK_LABEL.match(source, start)
    if label and not _label_fits(label.group(1)):
        label = None
    if label and label.group(1):
        name = label.group(1)
    elif start - 1 - text_start <= _MAX_LABEL_BYTES and _label_fits(source[text_start : start - 1]):
        name = source[text_start : start - 1]
    else:
        return None
    if _normalize_label(name) not in labels:
        return None
    return label.end() if label else start


def _close_bracket(source: str, index: int, nodes: list[_Inline], brackets: list[int], labels: frozenset[str]) -> int:
    """Handle the ``]`` at ``source[index]``: form a link or an image, or keep the bracket as text."""
    if not brackets or not nodes[brackets[-1]].active:
        if brackets:
            brackets.pop()
        nodes.append(_Inline("text", "]"))
        return index + 1
    opener_index = brackets.pop()
    opener = nodes[opener_index]
    end = _link_tail(source, index + 1, opener.end, labels)
    if end is None:
        nodes.append(_Inline("text", "]"))
        return index + 1
    children = nodes[opener_index + 1 :]
    _resolve_emphasis(children)
    del nodes[opener_index:]
    if opener.image:
        nodes.append(_Inline("image"))
    else:
        nodes.append(_Inline("text", "".join(child.rendered() for child in children)))
        for earlier in reversed(brackets):
            if not nodes[earlier].image:
                if not nodes[earlier].active:
                    break
                nodes[earlier].active = False
    return end


def _backtick_runs(source: str) -> dict[int, list[int]]:
    """Where each maximal run of backticks in ``source`` starts, by its length.

    Indexed once per line, so finding a code span's closer is a lookup, not a rescan of the line.
    """
    runs: dict[int, list[int]] = {}
    for run in _BACKTICK_RUN.finditer(source):
        runs.setdefault(run.end() - run.start(), []).append(run.start())
    return runs


def _code_span_end(source: str, index: int, runs: dict[int, list[int]]) -> tuple[int, int | None]:
    """For the backtick run at ``source[index]``: where it ends, and where its closer starts (``None``: no closer).

    The closer is the next maximal run of the same length; ``runs`` is :func:`_backtick_runs` of ``source``.
    """
    run_end = index
    while run_end < len(source) and source[run_end] == "`":
        run_end += 1
    starts = runs.get(run_end - index, [])
    at = bisect.bisect_left(starts, run_end)
    return run_end, (starts[at] if at < len(starts) else None)


def _code_span(source: str, index: int, runs: dict[int, list[int]]) -> tuple[str, int]:
    """The code span or literal backtick run at ``source[index]``: its text, and the index after it."""
    run_end, close = _code_span_end(source, index, runs)
    if close is None:
        return "`" * (run_end - index), run_end
    content = source[run_end:close].replace("\n", " ")
    if len(content) >= 2 and content[0] == " " and content[-1] == " " and content.strip(" "):
        content = content[1:-1]
    return content, close + run_end - index


def _inline_html_end(source: str, index: int, last: dict[str, int]) -> tuple[int, str] | None:
    """The index after the raw HTML at ``source[index]`` (a tag, comment, processing instruction, declaration or CDATA), and the text it shows.

    ``last`` holds where ``-->``, ``?>``, ``]]>`` and ``>`` last start in ``source``: an opener whose closer
    occurs nowhere after it is not scanned for one, so a line of unclosed openers is read once. A comment is
    ``<!-->``, ``<!--->``, or ``<!--`` up to the first ``-->`` after it. HTML ends it at a ``--!>`` before that
    ``-->``, and what follows the ``--!>`` is HTML again, whose text GitHub shows.
    """
    if source.startswith("<!--", index):
        if source.startswith((">", "->"), index + 4):
            return source.index(">", index + 4) + 1, ""
        closer, start = "-->", index + 4
    elif source.startswith("<?", index):
        closer, start = "?>", index + 2
    elif source.startswith("<![CDATA[", index):
        closer, start = "]]>", index + 9
    elif source.startswith("<!", index) and source[index + 2 : index + 3].isascii() and source[index + 2 : index + 3].isalpha():
        closer, start = ">", index + 3
    else:
        tag = _TAG.match(source, index)
        return (tag.end(), "") if tag else None
    if last[closer] < start:
        return None
    close = source.index(closer, start)
    if closer == "-->" and (bang := source.find("--!>", start, close)) >= 0:
        return close + 3, _html_text(source[bang + 4 : close + 3])
    return close + len(closer), ""


def _rendered_text(source: str, labels: frozenset[str] = frozenset()) -> str:
    """The text a heading's inline markdown renders to, which GitHub's id is made from.

    Markup is removed and its contents kept: emphasis keeps its text, a code span its literal
    content, a link its text. An image, an HTML tag and an HTML comment render no text here. A
    backslash escape and an entity become the character they stand for. ``labels`` are the
    document's link reference labels, so ``[text][label]`` is a link only when ``label`` is defined.
    """
    nodes: list[_Inline] = []
    brackets: list[int] = []
    runs = _backtick_runs(source) if "`" in source else {}
    last = {closer: source.rfind(closer) for closer in ("-->", "?>", "]]>", ">")} if "<" in source else {}
    index = 0
    while index < len(source):
        char = source[index]
        if char == "\\" and index + 1 < len(source) and source[index + 1] in _ASCII_PUNCTUATION:
            nodes.append(_Inline("text", source[index + 1]))
            index += 2
        elif char == "`":
            text, index = _code_span(source, index, runs)
            nodes.append(_Inline("text", text))
        elif char == "<" and (autolink := _AUTOLINK.match(source, index)):
            nodes.append(_Inline("text", autolink.group(1)))
            index = autolink.end()
        elif char == "<" and (raw_html := _inline_html_end(source, index, last)) is not None:
            index, shown = raw_html
            if shown:
                nodes.append(_Inline("text", shown))
        elif char == "&" and (entity := _ENTITY.match(source, index)):
            nodes.append(_Inline("text", html.unescape(entity.group(0))))
            index = entity.end()
        elif char == "[" or (char == "!" and source.startswith("[", index + 1)):
            width = 1 if char == "[" else 2
            brackets.append(len(nodes))
            nodes.append(_Inline("bracket", image=char == "!", end=index + width))
            index += width
        elif char == "]":
            index = _close_bracket(source, index, nodes, brackets, labels)
        elif char in "*_":
            end = index
            while end < len(source) and source[end] == char:
                end += 1
            nodes.append(_delimiter_run(source, index, end))
            index = end
        else:
            end = index + 1
            while end < len(source) and source[end] not in "\\`<&[!]*_":
                end += 1
            nodes.append(_Inline("text", source[index:end]))
            index = end
    _resolve_emphasis(nodes)
    return "".join(node.rendered() for node in nodes)


def _heading_to_anchor(heading_text: str, labels: frozenset[str] = frozenset()) -> str:
    """GitHub's id for a heading whose inline markdown is ``heading_text``, before a repeat is numbered."""
    if _INLINE_SPECIAL.isdisjoint(heading_text):
        return _slug(heading_text)
    return _slug(_rendered_text(heading_text, labels))


def _number_repeats(slugs: list[str]) -> set[str]:
    """Number repeated ids the way github-slugger does: the second ``x`` is ``x-1``, then ``x-2``, skipping a taken one."""
    taken: dict[str, int] = {}
    for base in slugs:
        candidate = base
        while candidate in taken:
            taken[base] += 1
            candidate = f"{base}-{taken[base]}"
        taken[candidate] = 0
    return set(taken)


# A backtick fence's info string holds no backtick (CommonMark), so `` ```js``` marks `` is a paragraph.
_FENCE_OPEN = re.compile(r"^(`{3,}(?=[^`]*$)|~{3,})")
_FENCE_CLOSE = re.compile(r"^(`{3,}|~{3,})\s*$")
_BLOCKQUOTE_MARKER = re.compile(r" {0,3}>[ \t]?")
_ATX_HEADING = re.compile(r" {0,3}(#{1,6})(?:[ \t]+(.*))?")
_LINE_ENDING = re.compile(r"\r\n|\r|\n")
_INDENT = re.compile(r"[ \t]*")
_SETEXT_UNDERLINE = re.compile(r" {0,3}(?:=+|-+)[ \t]*")
_THEMATIC_BREAK = re.compile(r" {0,3}(?:(?:\*[ \t]*){3,}|(?:-[ \t]*){3,}|(?:_[ \t]*){3,})")
_LIST_ITEM = re.compile(r" {0,3}(?:[-+*]|[0-9]{1,9}[.)])(?:[ \t]|$)")
_REFERENCE_DEFINITION = re.compile(r" {0,3}\[((?:[^\[\]\\]|\\.){1,1000})\]:")
_HTML_BLOCK_TAGS = (
    "address|article|aside|base|basefont|blockquote|body|caption|center|col|colgroup|dd|details|dialog|dir|div|dl|dt|fieldset|figcaption|figure|footer|form|frame|frameset"
    "|h[1-6]|head|header|hr|html|iframe|legend|li|link|main|menu|menuitem|nav|noframes|ol|optgroup|option|p|param|section|source|summary|table|tbody|td|tfoot|th|thead|title|tr|track|ul"
)
# CommonMark's seven HTML block starts: (start, end, whether it may interrupt a paragraph). The end is type 1's
# tag pattern, the string types 2 to 5 end at, or None for "at a blank line". GitHub ends an HTML comment block
# only on a line holding ``-->``, though HTML also ends a comment at ``--!>``.
_HTML_BLOCKS: tuple[tuple[re.Pattern[str], re.Pattern[str] | str | None, bool], ...] = (
    (re.compile(r" {0,3}<(?:pre|script|style|textarea)(?:[ \t>]|$)", re.I), re.compile(r"</(?:pre|script|style|textarea)>", re.I), True),
    (re.compile(r" {0,3}<!--"), "-->", True),
    (re.compile(r" {0,3}<\?"), "?>", True),
    (re.compile(r" {0,3}<![A-Za-z]"), ">", True),
    (re.compile(r" {0,3}<!\[CDATA\["), "]]>", True),
    (re.compile(r" {0,3}</?(?:" + _HTML_BLOCK_TAGS + r")(?:[ \t>]|/>|$)", re.I), None, True),
    (re.compile(r" {0,3}(?:" + _OPEN_TAG + "|" + _CLOSING_TAG + r")[ \t]*$"), None, False),
)
_TAG_ATTRIBUTES = re.compile(r"<([A-Za-z][A-Za-z0-9-]*)((?:" + _ATTRIBUTE + r")*)\s*/?>")
_ANCHOR_ATTRIBUTE = re.compile(r"\s(?:id|name)\s*=\s*(?:\"([^\"]*)\"|'([^']*)'|([^\s\"'=<>`]+))", re.I)


def _block_closes(end: re.Pattern[str] | str, line: str) -> bool:
    """Whether ``line`` holds an HTML block's ``end``: type 1's tag pattern, or the string types 2 to 5 end at.

    GitHub looks for it from the start of the line, the block's opener included, so ``<!-->``, ``<!--->`` and
    ``<?>`` open a block and end it on one line.
    """
    return end in line if isinstance(end, str) else end.search(line) is not None


def _fence_closes(fence: str, stripped_line: str) -> bool:
    """Whether ``stripped_line`` closes a code fence opened by ``fence``: the same character, at least as long, alone."""
    close = _FENCE_CLOSE.match(stripped_line)
    return bool(close) and close.group(1)[0] == fence[0] and len(close.group(1)) >= len(fence)


def _indent_columns(text: str) -> int:
    match = _INDENT.match(text)
    return len(match.group(0).expandtabs(4)) if match else 0


def _atx_content(body: str) -> str:
    """An ATX heading's text: the line after its marker, without a closing run of ``#`` that follows a space or a tab."""
    body = body.rstrip(" \t")
    unclosed = body.rstrip("#")
    if len(unclosed) < len(body) and (not unclosed or unclosed[-1] in " \t"):
        body = unclosed
    return body.strip(" \t")


def _without_code_spans(text: str) -> str:
    """``text`` without its code spans, each closer found through :func:`_backtick_runs`."""
    if "`" not in text:
        return text
    runs = _backtick_runs(text)
    pieces: list[str] = []
    kept = 0
    index = text.find("`")
    while index >= 0:
        run_end, close = _code_span_end(text, index, runs)
        if close is None:
            index = text.find("`", run_end)
            continue
        pieces.append(text[kept:index])
        kept = close + run_end - index
        index = text.find("`", kept)
    pieces.append(text[kept:])
    return "".join(pieces)


def _without_comments(text: str) -> str:
    """``text`` without its HTML comments, which end where HTML ends them.

    A comment is ``<!-->``, ``<!--->``, or ``<!--`` up to the first ``-->`` after it; an opener with no ``-->``
    after it is text, and is not scanned for one. A ``--!>`` before that ``-->`` ends the comment, and what follows
    it is HTML again. ``close`` keeps the ``-->`` found last, so each stretch of ``text`` is searched once.
    """
    pieces: list[str] = []
    kept = 0
    close = -1
    index = text.find("<!--")
    while index >= 0:
        start = index + 4
        if text.startswith((">", "->"), start):
            end = text.index(">", start) + 1
        else:
            if close < start:
                close = text.find("-->", start)
                if close < 0:
                    break
            bang = text.find("--!>", start, close)
            end = close + 3 if bang < 0 else bang + 4
        pieces.append(text[kept:index])
        kept = end
        index = text.find("<!--", end)
    pieces.append(text[kept:])
    return "".join(pieces)


def _html_text(fragment: str) -> str:
    """The text HTML ``fragment`` shows: its comments and tags removed and its character references decoded."""
    return html.unescape(_TAG.sub("", _without_comments(fragment)))


def _html_anchors(text: str) -> list[str]:
    """The ``id`` and ``name`` values of the HTML tags in ``text``, outside code spans and comments.

    GitHub renders either attribute as ``user-content-<value>``, lowercased, and ``#<value>`` reaches
    it. The value as written is kept as well: GitHub's documentation says a link reaches a custom
    anchor through the value it was given. GitHub drops an ``<input>`` element, attributes and all.
    """
    if "<" not in text:
        return []
    values: list[str] = []
    for tag in _TAG_ATTRIBUTES.finditer(_without_comments(_without_code_spans(text))):
        if tag.group(1).lower() == "input":
            continue
        for attribute in _ANCHOR_ATTRIBUTE.finditer(tag.group(2)):
            value = next(group for group in attribute.groups() if group is not None)
            values += [value, value.lower()]
    return values


def _scan_markdown(content: str, setext: bool) -> tuple[list[str], list[str], frozenset[str]]:
    """Walk ``content``'s blocks the way GitHub's markdown does, as far as its ids go.

    Returns the inline markdown of each heading in document order, the ``id`` and ``name`` values of
    its HTML tags, and its link reference labels. Lines in fenced code, an HTML comment or another HTML
    block, and indented code hold no heading. ``>`` markers are removed first, so a heading in a block
    quote counts; inside a fence only the fence's own ``>`` markers are, and more are code. A fence closes
    on a run of its character at least as long, indented at most three columns more than its opener. A
    heading is one to six ``#`` after at most three spaces, then a space, a tab or the end of the line, and
    an empty one has no id; ``setext`` adds a paragraph underlined with ``=`` or ``-``. A line ends at a
    line feed or a carriage return only. YAML front matter (a first line ``---`` up to the next ``---``)
    renders as a table.
    """
    headings: list[str] = []
    anchors: list[str] = []
    labels: set[str] = set()
    fence: tuple[int, str, int] | None = None
    html_block: tuple[int, re.Pattern[str] | str | None, bool] | None = None
    paragraph: list[str] | None = None
    paragraph_depth = 0
    underlinable = False
    lines = _LINE_ENDING.split(content)
    if lines and lines[0].rstrip() == "---":
        lines = next((lines[index + 1 :] for index in range(1, len(lines)) if lines[index].rstrip() == "---"), lines)
    for line in lines:
        depth, start = 0, 0
        while (fence is None or depth < fence[0]) and (marker := _BLOCKQUOTE_MARKER.match(line, start)):
            depth, start = depth + 1, marker.end()
        text = line[start:]
        stripped = text.strip()
        if fence is not None:
            if depth >= fence[0]:
                if _fence_closes(fence[1], stripped) and _indent_columns(text) <= fence[2] + 3:
                    fence = None
                continue
            fence = None
        if html_block is not None:
            block_depth, block_end, scan = html_block
            if depth >= block_depth and (block_end is not None or stripped):
                if scan:
                    anchors += _html_anchors(text)
                if block_end is not None and _block_closes(block_end, text):
                    html_block = None
                continue
            html_block = None
        if not stripped:
            paragraph = None
            continue
        first = stripped[0]
        if first in "`~" and (opener := _FENCE_OPEN.match(stripped)):
            fence, paragraph = (depth, opener.group(1), _indent_columns(text)), None
            continue
        if paragraph is None and text[0] in " \t" and _indent_columns(text) >= 4:
            continue
        if first == "#" and (heading := _ATX_HEADING.fullmatch(text)):
            body = _atx_content(heading.group(2) or "")
            if body:
                headings.append(body)
            anchors += _html_anchors(text)
            paragraph = None
            continue
        if paragraph is not None and depth == paragraph_depth and first in "=-" and _SETEXT_UNDERLINE.fullmatch(text):
            if setext and underlinable:
                headings.append("\n".join(paragraph))
                paragraph = None
                continue
            if stripped.startswith("="):
                paragraph.append(stripped)
            else:
                paragraph = None
            continue
        if first in "*-_" and _THEMATIC_BREAK.fullmatch(text):
            paragraph = None
            continue
        block = next(((begin, end, interrupts) for begin, end, interrupts in _HTML_BLOCKS if begin.match(text)), None) if first == "<" else None
        if block is not None and (block[2] or paragraph is None):
            end = block[1]
            if end is None:
                anchors += _html_anchors(text)
            if end is None or not _block_closes(end, text):
                html_block = (depth, end, end is None)
            paragraph = None
            continue
        if paragraph is None and first == "[" and (definition := _REFERENCE_DEFINITION.match(text)) and _label_fits(definition.group(1)):
            labels.add(_normalize_label(definition.group(1)))
            continue
        anchors += _html_anchors(text)
        item = (first in "-+*" or first.isdigit()) and _LIST_ITEM.match(text) is not None
        if paragraph is None or item:
            paragraph, paragraph_depth, underlinable = [stripped], depth, not item
        else:
            paragraph.append(stripped)
    return headings, anchors, frozenset(labels)


def _extract_headings(content: str, *, setext: bool = True) -> set[str]:
    """Return every id a fragment may name in markdown ``content``, the way GitHub renders it.

    Each heading's id is :func:`_heading_to_anchor` of its inline markdown, a repeated id numbered as
    :func:`_number_repeats` does, and an HTML tag's ``id`` or ``name`` is a target too.
    ``setext=False`` leaves out the headings underlined with ``=`` or ``-``: a scanned ``.rst`` or
    ``.txt`` file is not markdown, and its own fragments are checked against its ``#`` headings only.
    """
    texts, anchors, labels = _scan_markdown(content, setext)
    return _number_repeats([_heading_to_anchor(text, labels) for text in texts]) | set(anchors)


def _anchor_found(anchor: str, ids: set[str]) -> bool:
    """Whether the fragment ``anchor`` reaches one of ``ids``: as written, or percent-decoded as a browser does.

    GitHub renders ``#café`` and ``#caf%C3%A9`` as the same link.
    """
    return anchor in ids or unquote(anchor) in ids


def _link_destination(inside: str) -> str:
    """The destination in ``[text](inside)``: a ``<...>`` destination unwrapped, and a title after it dropped.

    GitHub's markdown (CommonMark) lets a destination be written ``<target.md>``, and lets an optional
    ``"title"`` or ``'title'`` follow it after a space or a tab. Neither the brackets nor the title is
    part of the path or the fragment. Anything else is returned as it is.
    """
    angle = re.fullmatch(r"<([^<>\n]*)>(?:[ \t]+(.+))?", inside, re.S)
    if angle and (angle.group(2) is None or _LINK_TITLE.fullmatch(angle.group(2))):
        return angle.group(1)
    titled = re.fullmatch(r"([^ \t<][^ \t]*)[ \t]+(.+)", inside, re.S)
    if titled and _LINK_TITLE.fullmatch(titled.group(2)):
        return titled.group(1)
    return inside


_MARKDOWN_SUFFIXES = (".md", ".markdown")


def _target_headings(path: Path, cache: dict[Path, set[str]] | None) -> set[str] | None:
    """Return the heading anchors of ``path`` when it is a markdown file, else ``None``.

    ``None`` means the link's anchor is not checked: only a markdown file has headings this
    module can compute, so an anchor into any other file (``script.py#L10``, a GitHub line
    anchor) or into a directory is left alone. ``cache``, when given, keeps each file's
    headings for the rest of the run, keyed by its resolved path.
    """
    if path.suffix.lower() not in _MARKDOWN_SUFFIXES or not path.is_file():
        return None
    key = path.resolve()
    if cache is not None and key in cache:
        return cache[key]
    headings = _extract_headings(key.read_text(encoding="utf-8", errors="replace"))
    if cache is not None:
        cache[key] = headings
    return headings


def _find_markdown_files(
    search_paths: list[Path],
    repo_root: Path,
    exclude_dirs: set[str] | None = None,
) -> list[Path]:
    """Find all markdown files in the given paths.

    Dedupes by resolved (real) path so a file reachable both directly and
    via a symlink is only validated once.
    """
    skip = _SKIP_DIRS | (exclude_dirs or set())
    md_files: dict[Path, Path] = {}

    def _add(display_path: Path) -> None:
        real = display_path.resolve()
        if real not in md_files:
            md_files[real] = display_path

    for path in search_paths:
        if path.is_file() and path.suffix in _DOC_EXTENSIONS:
            if path.is_symlink() and not path.exists():
                continue
            try:
                rel = path.relative_to(repo_root)
                if not any(part in skip for part in rel.parts):
                    _add(path)
            except ValueError:
                _add(path)
        elif path.is_dir():
            for ext in _DOC_EXTENSIONS:
                for f in path.rglob(f"*{ext}"):
                    if f.is_symlink() and not f.exists():
                        continue
                    try:
                        rel = f.relative_to(repo_root)
                        if not any(part in skip for part in rel.parts):
                            _add(f)
                    except ValueError:
                        if not any(part in skip for part in f.parts):
                            _add(f)

    return sorted(md_files.values())


def _validate_cross_repo_structure(file_part: str) -> str | None:
    """Check that a cross-repo link doesn't traverse back out of its target.

    Even in skip mode, structurally malformed cross-repo links are rejected.
    This prevents patterns like ``../juniper-data/../../etc/passwd`` from
    being silently skipped.
    """
    parts = Path(file_part).parts
    for i, part in enumerate(parts):
        if part in ECOSYSTEM_REPOS:
            remainder = Path(*parts[i + 1 :]) if i + 1 < len(parts) else Path(".")
            if ".." in remainder.parts:
                return f"cross-repo link escapes target repository: {file_part}"
            break
    return None


def validate_file(
    md_file: Path,
    repo_root: Path,
    *,
    verbose: bool = False,
    cross_repo_mode: str = "check",
    ecosystem_root: Path | None = None,
    strict_repo_boundary: bool = False,
    heading_cache: dict[Path, set[str]] | None = None,
) -> tuple[list[str], int]:
    """Validate all internal links in a single markdown file.

    Args:
        md_file: Path to the markdown file.
        repo_root: Repository root for resolving relative paths.
        verbose: If True, print each link checked.
        cross_repo_mode: How to handle cross-repo links ("skip", "warn",
            or "check").
        ecosystem_root: Path to the Juniper ecosystem parent directory.
            Required for cross-repo link validation in "check" mode.
        strict_repo_boundary: If True, disable ecosystem-root link
            classification. Links like ``../../CLAUDE.md`` fall through
            to the "outside repository boundary" error path. Default is
            False (ecosystem-root links subject to ``cross_repo_mode``
            policy). See plan §3.4.1 / §8.4.
        heading_cache: Optional run-wide cache of each link target's heading
            anchors, keyed by resolved path (:func:`validate_directory` passes
            one per run). With ``None`` a target is read again for every link.

    Returns:
        Tuple of (error message list, cross-repo links skipped/warned count).
    """
    errors: list[str] = []
    cross_repo_skipped = 0
    content = md_file.read_text(encoding="utf-8", errors="replace")
    headings = _extract_headings(content) if md_file.suffix.lower() in _MARKDOWN_SUFFIXES else _extract_headings(content, setext=False)
    file_dir = md_file.parent
    repo_boundary = repo_root.resolve()

    code_fence: str | None = None
    fence_indent = 0
    for line_num, line in enumerate(content.splitlines(), start=1):
        stripped_line = line.strip()

        if code_fence is None:
            fence_match = _FENCE_OPEN.match(stripped_line)
            if fence_match:
                code_fence = fence_match.group(1)
                fence_indent = _indent_columns(line)
                continue
        else:
            if _fence_closes(code_fence, stripped_line) and _indent_columns(line) <= fence_indent + 3:
                code_fence = None
            continue

        check_line = re.sub(r"`[^`]+`", "", line)

        for match in _LINK_PATTERN.finditer(check_line):
            link_text = match.group(1)
            target = _link_destination(match.group(2).strip())

            if any(target.startswith(prefix) for prefix in _EXTERNAL_PREFIXES):
                if verbose:
                    print(f"  SKIP (external): {md_file}:{line_num} -> {target}")
                continue

            if target.startswith("data:") or target.startswith("//"):
                continue

            if "#" in target:
                file_part, anchor = target.split("#", 1)
            else:
                file_part = target
                anchor = None

            if not file_part:
                if anchor and not _anchor_found(anchor, headings):
                    errors.append(f"  {md_file}:{line_num}: broken anchor #{anchor} (heading not found)")
                elif verbose:
                    print(f"  OK (anchor): {md_file}:{line_num} -> #{anchor}")
                continue

            rel_source = md_file.relative_to(repo_root)

            if "\x00" in file_part:
                errors.append(f"  {rel_source}:{line_num}: null byte in link target")
                continue

            if Path(file_part).is_absolute():
                errors.append(f"  {rel_source}:{line_num}: absolute path in documentation link (must be relative)")
                continue

            if file_part.count("..") > MAX_TRAVERSAL_DEPTH:
                errors.append(f"  {rel_source}:{line_num}: excessive directory traversal in link")
                continue

            # --- Cross-repo link classification ---

            cross_repo_match = CROSS_REPO_PATTERN.match(file_part)
            if cross_repo_match:
                structural_error = _validate_cross_repo_structure(file_part)
                if structural_error:
                    errors.append(f"  {rel_source}:{line_num}: {structural_error}")
                    continue

                if cross_repo_mode == "skip":
                    cross_repo_skipped += 1
                    if verbose:
                        print(f"  SKIP (cross-repo): {md_file}:{line_num} -> {file_part}")
                    continue
                elif cross_repo_mode == "warn":
                    cross_repo_skipped += 1
                    print(f"  WARN (cross-repo): {rel_source}:{line_num} -> {file_part}")
                    continue
                elif ecosystem_root is not None:
                    repo_name = cross_repo_match.group(1)
                    intra_repo_path = file_part[cross_repo_match.end() :]
                    target_path_xrepo = (ecosystem_root / repo_name / intra_repo_path).resolve()
                    target_repo_boundary = (ecosystem_root / repo_name).resolve()

                    if not target_path_xrepo.is_relative_to(target_repo_boundary):
                        errors.append(f"  {rel_source}:{line_num}: cross-repo link escapes target repository boundary")
                        continue

                    if target_path_xrepo.exists():
                        headings_there = _target_headings(target_path_xrepo, heading_cache) if anchor else None
                        if headings_there is not None and anchor and not _anchor_found(anchor, headings_there):
                            errors.append(f"  {rel_source}:{line_num}: broken anchor [{link_text}]({target}) -> heading #{anchor} not found in {file_part}")
                        elif verbose:
                            print(f"  OK (cross-repo): {md_file}:{line_num} -> {file_part}")
                    else:
                        errors.append(f"  {rel_source}:{line_num}: broken link [{link_text}]({target}) -> file not found in {repo_name}")
                    continue
                # "check" mode without ecosystem root falls through to normal validation

            # --- Resolve and validate file path ---

            target_path = (file_dir / file_part).resolve()
            target_path_from_root = (repo_root / file_part).resolve()

            file_relative_in_bounds = target_path.is_relative_to(repo_boundary)
            root_relative_in_bounds = target_path_from_root.is_relative_to(repo_boundary)

            if not file_relative_in_bounds and not root_relative_in_bounds:
                # Path escapes the repo. If it lands on a known ecosystem-root
                # item and strict-repo-boundary mode is OFF, classify as
                # cross-repo and apply --cross-repo policy.
                if not strict_repo_boundary:
                    eco_match = ECOSYSTEM_ROOT_PATTERN.match(file_part)
                    if eco_match:
                        if cross_repo_mode == "skip":
                            cross_repo_skipped += 1
                            if verbose:
                                print(f"  SKIP (ecosystem-root): {md_file}:{line_num} -> {file_part}")
                            continue
                        elif cross_repo_mode == "warn":
                            cross_repo_skipped += 1
                            print(f"  WARN (ecosystem-root): {rel_source}:{line_num} -> {file_part}")
                            continue
                        if target_path.exists() or target_path_from_root.exists():
                            if verbose:
                                print(f"  OK (ecosystem-root): {md_file}:{line_num} -> {file_part}")
                        else:
                            errors.append(f"  {rel_source}:{line_num}: broken ecosystem-root link [{link_text}]({target}) -> file not found")
                        continue

                errors.append(f"  {rel_source}:{line_num}: link resolves outside repository boundary")
                continue

            file_exists = file_relative_in_bounds and target_path.exists()
            root_exists = root_relative_in_bounds and target_path_from_root.exists()

            if file_exists or root_exists:
                headings_there = _target_headings(target_path if file_exists else target_path_from_root, heading_cache) if anchor else None
                if headings_there is not None and anchor and not _anchor_found(anchor, headings_there):
                    errors.append(f"  {rel_source}:{line_num}: broken anchor [{link_text}]({target}) -> heading #{anchor} not found in {file_part}")
                elif verbose:
                    print(f"  OK (file): {md_file}:{line_num} -> {file_part}")
            else:
                errors.append(f"  {rel_source}:{line_num}: broken link [{link_text}]({target}) -> file not found")

    return errors, cross_repo_skipped


def validate_directory(
    repo_root: Path,
    *,
    search_paths: list[Path] | None = None,
    exclude_dirs: set[str] | None = None,
    cross_repo_mode: str = "check",
    ecosystem_root: Path | None = None,
    strict_repo_boundary: bool = False,
    verbose: bool = False,
) -> ValidationResult:
    """Validate every markdown file under ``repo_root``.

    The ergonomic library entry point. The CLI in :mod:`juniper_doc_tools.cli`
    wraps this with argparse and printed progress output.

    Args:
        repo_root: Repository root for resolving relative paths.
        search_paths: Specific directories or files to scan. If None,
            scans ``repo_root`` recursively.
        exclude_dirs: Additional directory names to exclude from the scan.
        cross_repo_mode: How to handle cross-repo links ("skip", "warn",
            or "check").
        ecosystem_root: Path to the Juniper ecosystem parent directory.
            Required for cross-repo link validation in "check" mode; if
            ``cross_repo_mode == "check"`` and this is None, the function
            attempts :func:`discover_ecosystem_root` and falls back to
            "skip" mode if no ecosystem root is found.
        strict_repo_boundary: If True, disable ecosystem-root link
            classification (see :func:`validate_file`).
        verbose: If True, print every link checked.

    Returns:
        A :class:`ValidationResult` summarizing the outcome.
    """
    if cross_repo_mode not in CROSS_REPO_MODES:
        raise ValueError(f"cross_repo_mode must be one of {sorted(CROSS_REPO_MODES)!r}, got {cross_repo_mode!r}")

    if cross_repo_mode == "check" and ecosystem_root is None:
        ecosystem_root = discover_ecosystem_root(repo_root)
        if ecosystem_root is None:
            cross_repo_mode = "skip"

    if search_paths is None:
        search_paths = [repo_root]

    md_files = _find_markdown_files(search_paths, repo_root, exclude_dirs)

    all_errors: list[str] = []
    total_skipped = 0
    files_with_errors_count = 0
    heading_cache: dict[Path, set[str]] = {}
    for md_file in md_files:
        errors, skipped = validate_file(
            md_file,
            repo_root,
            verbose=verbose,
            cross_repo_mode=cross_repo_mode,
            ecosystem_root=ecosystem_root,
            strict_repo_boundary=strict_repo_boundary,
            heading_cache=heading_cache,
        )
        if errors:
            files_with_errors_count += 1
        all_errors.extend(errors)
        total_skipped += skipped

    return ValidationResult(
        ok=not all_errors,
        errors=all_errors,
        cross_repo_skipped=total_skipped,
        scanned_files=len(md_files),
        files_with_errors=files_with_errors_count,
    )

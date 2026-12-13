"""Regression pins: a fragment names an id GitHub gives the rendered markdown file.

The Overtoad's rulings S22-Q3 (2026-12-10) and S22-Q6 (2026-12-11, "Follow GitHub") replaced the checker's own
heading rules with GitHub's. Each test below is named for one of GitHub's rules, and each was established from
GitHub itself: its documentation ("Basic writing and formatting syntax", section links and custom anchors), its
rendering of markdown through ``POST /markdown``, its rendering of a repository file through the contents API
(which carries the heading ids), and github-slugger, the reference implementation of its ids. The heading lines
are the ones those sources were checked with.

- A repeated id gets ``-1``, ``-2``; a heading inside fenced code, an HTML comment or an HTML block is not one.
- ``<a id>`` and ``<a name>`` are targets; markup in code is not.
- An HTML comment block ends on a line holding ``-->``, looked for from the start of its first line. Inside a line,
  a comment ends at its first ``-->`` or ``--!>``, and ``<!-->`` and ``<!--->`` end where they stand.
- A heading marker is one to six ``#`` after at most three spaces, then a space or a tab (not a non-breaking
  space). A ``>`` block quote and a ``=`` or ``-`` underline (setext) make headings too. A line ends at a line feed
  or a carriage return only. A fence closes on a run of its character, indented at most three spaces; a ``>`` line
  inside a fence opened outside a quote is code; a backtick fence's first line holds no other backtick.
- The id is the heading's rendered text: markup is removed (emphasis, a code span's backticks, a link's
  destination, an image, an HTML tag or comment, a closing ``#`` run), an entity is its character, letters are
  lowercased and keep their accents, every space is one hyphen, every other whitespace character and every
  symbol or punctuation mark but ``-`` and ``_`` is deleted (GitHub keeps the zero-width non-joiner and joiner),
  and a hyphen at either end stays. A link label is at most 1000 bytes.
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


def _broken(repo: Path, target: str, fragments: list[str]) -> list[str]:
    """Write ``target`` as ``docs/target.md``, link to it with each fragment, and return the fragments reported."""
    _write(repo / "docs" / "target.md", target)
    md = _write(repo / "docs" / "source.md", " ".join(f"[{n}](target.md#{fragment})" for n, fragment in enumerate(fragments)) + "\n")
    errors, skipped = cdl.validate_file(md, repo)
    assert skipped == 0
    reported = []
    for error in errors:
        assert "-> heading #" in error and error.endswith(" not found in target.md"), error
        reported.append(error.split("-> heading #", 1)[1].removesuffix(" not found in target.md"))
    return reported


def test_a_repeated_heading_gets_a_numbered_suffix(make_repo: Callable[..., Path]) -> None:
    """The second ``## Dup`` is ``#dup-1`` and the third ``#dup-2``. There is no fourth."""
    reported = _broken(make_repo(), "# Guide\n\n## Dup\n\n## Dup\n\n## Dup\n", ["dup", "dup-1", "dup-2", "dup-3"])

    assert reported == ["dup-3"]


def test_a_heading_inside_a_fence_is_not_an_id_and_takes_no_number(make_repo: Callable[..., Path]) -> None:
    """A fenced ``# Guide`` neither adds ``#sample-heading`` nor pushes the real repeat to ``#guide-2``."""
    target = "# Guide\n\n```markdown\n# Guide\n## Sample heading\n```\n\n~~~\n## Tilde heading\n~~~\n\n# Guide\n"

    reported = _broken(make_repo(), target, ["guide", "guide-1", "guide-2", "sample-heading", "tilde-heading"])

    assert reported == ["guide-2", "sample-heading", "tilde-heading"]


def test_a_heading_in_an_html_comment_or_an_html_block_is_not_an_id(make_repo: Callable[..., Path]) -> None:
    """GitHub renders a comment as nothing and a ``<details>`` block without a blank line as raw text."""
    target = "# T\n\n<!--\n## Hidden in a comment\n-->\n\n<details>\n## Raw in a block\n</details>\n\n<details>\n\n## Shown after a blank line\n\n</details>\n"

    reported = _broken(make_repo(), target, ["hidden-in-a-comment", "raw-in-a-block", "shown-after-a-blank-line"])

    assert reported == ["hidden-in-a-comment", "raw-in-a-block"]


def test_an_a_id_and_an_a_name_are_link_targets(make_repo: Callable[..., Path]) -> None:
    """GitHub renders ``id`` and ``name`` as ``user-content-<value>``, which ``#<value>`` reaches, here and from another file."""
    repo = make_repo()
    target = '# T\n\n<a id="custom-anchor"></a>\n\nText.\n\n<a name="named-anchor"></a>\n\n[self](#named-anchor) [gone](#nowhere)\n'

    reported = _broken(repo, target, ["custom-anchor", "named-anchor", "nowhere"])
    same_file, _ = cdl.validate_file(repo / "docs" / "target.md", repo)

    assert reported == ["nowhere"]
    assert len(same_file) == 1
    assert "broken anchor #nowhere (heading not found)" in same_file[0]


def test_an_anchor_written_in_code_or_on_an_input_is_not_a_target(make_repo: Callable[..., Path]) -> None:
    """A code span and a fence show the tag as text, and GitHub drops an ``<input>``: none gets an id."""
    target = '# T\n\nThe tag `<a id="in-a-span"></a>` is shown.\n\n```html\n<a id="in-a-fence"></a>\n```\n\n<input name="on-an-input" id="input-id">\n'

    reported = _broken(make_repo(), target, ["in-a-span", "in-a-fence", "on-an-input", "input-id"])

    assert reported == ["in-a-span", "in-a-fence", "on-an-input", "input-id"]


def test_a_non_breaking_space_after_the_marker_is_not_a_heading(make_repo: Callable[..., Path]) -> None:
    """``#``, U+00A0, ``Present heading`` is a paragraph on GitHub. juniper-ml#2810 pinned it as a heading."""
    reported = _broken(make_repo(), "# Present heading\n\n## Real\n", ["present-heading", "real"])

    assert reported == ["present-heading"]


def test_a_tab_inside_a_heading_is_deleted_from_the_id(make_repo: Callable[..., Path]) -> None:
    """Only the ASCII space becomes a hyphen. ``## Left<TAB>right`` is ``#leftright`` (juniper-ml#2810 pinned ``#left-right``)."""
    reported = _broken(make_repo(), "## Left\tright\n", ["leftright", "left-right"])

    assert reported == ["left-right"]


@pytest.mark.parametrize("space", [" ", " "], ids=["ogham-space-mark", "no-break-space"])
def test_a_unicode_space_inside_a_heading_is_deleted_from_the_id(make_repo: Callable[..., Path], space: str) -> None:
    """U+1680 and U+00A0 are separators github-slugger deletes, so the words join (juniper-ml#2810 pinned a hyphen)."""
    reported = _broken(make_repo(), f"## Left{space}right\n", ["leftright", "left-right"])

    assert reported == ["left-right"]


def test_a_letter_outside_ascii_stays_in_the_id_and_is_lowercased(make_repo: Callable[..., Path]) -> None:
    """No NFKD fold and no ASCII class: ``Straße``, ``øl`` and ``Алгоритмы`` keep their letters (carried from juniper-ml#2805)."""
    target = "# Guide\n\n## Straße\n\n## øl\n\n## Алгоритмы\n"

    reported = _broken(make_repo(), target, ["straße", "øl", "алгоритмы", "strasse", "ol", "strae", "l", "Алгоритмы"])

    assert reported == ["strasse", "ol", "strae", "l", "Алгоритмы"]


def test_an_emoji_is_deleted_and_the_space_after_it_stays_a_hyphen(make_repo: Callable[..., Path]) -> None:
    """``## 🚀 Launch`` is ``#-launch`` on GitHub. ``#launch`` names no heading."""
    reported = _broken(make_repo(), "## 🚀 Launch\n", ["-launch", "launch"])

    assert reported == ["launch"]


def test_a_code_span_keeps_its_text(make_repo: Callable[..., Path]) -> None:
    """``### `--cross-repo` `` renders the text ``--cross-repo``: the backticks go and both hyphens stay."""
    reported = _broken(make_repo(), "### `--cross-repo`\n", ["--cross-repo", "cross-repo"])

    assert reported == ["cross-repo"]


def test_a_link_in_a_heading_keeps_its_text(make_repo: Callable[..., Path]) -> None:
    """``## [Guide](x.md) part`` renders ``Guide part``: the destination is not text."""
    reported = _broken(make_repo(), "## [Guide](x.md) part\n", ["guide-part", "guidexmd-part"])

    assert reported == ["guidexmd-part"]


def test_emphasis_markup_is_removed_and_an_underscore_inside_a_word_stays(make_repo: Callable[..., Path]) -> None:
    """``__init__`` is strong ``init``, ``_private_`` is emphasis, and ``foo_bar_`` is not emphasis: its first ``_`` is inside a word."""
    target = "## __init__ and _private_ and snake_case_name\n\n## foo_bar_ baz\n"

    reported = _broken(make_repo(), target, ["init-and-private-and-snake_case_name", "foo_bar_-baz", "__init__-and-_private_-and-snake_case_name", "foobar-baz"])

    assert reported == ["__init__-and-_private_-and-snake_case_name", "foobar-baz"]


def test_an_image_an_html_tag_and_an_html_comment_add_nothing_to_the_id(make_repo: Callable[..., Path]) -> None:
    """The space before each stays, so each id ends or doubles a hyphen there, and the anchor in the heading is a target."""
    target = '## Title <a name="pinned"></a>\n\n## Has ![an image](i.png)\n\n## Before <!-- note --> after\n'

    reported = _broken(make_repo(), target, ["title-", "pinned", "has-", "before--after", "title-a-namepinned-a", "has-an-image", "before-note-after"])

    assert reported == ["title-a-namepinned-a", "has-an-image", "before-note-after"]


def test_a_heading_indented_up_to_three_spaces_is_an_id(make_repo: Callable[..., Path]) -> None:
    """Three spaces before the marker is a heading. Four make indented code."""
    reported = _broken(make_repo(), "# T\n\n   ## Three spaces\n\n    ## Four spaces\n", ["three-spaces", "four-spaces"])

    assert reported == ["four-spaces"]


def test_a_tab_before_a_line_makes_indented_code(make_repo: Callable[..., Path]) -> None:
    """A tab is four columns of indentation, so ``<TAB>## Tab indented`` and ``<TAB>Tab text`` outside a list item are indented code, and ``---`` under it is a rule."""
    reported = _broken(make_repo(), "# T\n\n\t## Tab indented\n\n\tTab text\n---\n", ["tab-indented", "tab-text"])

    assert reported == ["tab-indented", "tab-text"]


def test_a_heading_in_a_block_quote_is_an_id(make_repo: Callable[..., Path]) -> None:
    """``> ## Quoted heading`` is a heading; a fence inside the quote still hides one."""
    target = "# T\n\n> ## Quoted heading\n\n> ```\n> ## In a quoted fence\n> ```\n\n> ```\n> ## In an open quoted fence\n## After the quote\n"

    reported = _broken(make_repo(), target, ["quoted-heading", "in-a-quoted-fence", "in-an-open-quoted-fence", "after-the-quote"])

    assert reported == ["in-a-quoted-fence", "in-an-open-quoted-fence"]


def test_a_setext_heading_is_an_id(make_repo: Callable[..., Path]) -> None:
    """A paragraph underlined with ``-`` or ``=`` is a heading. A list item over ``---`` is a list and a rule."""
    target = "Sub Part\n---\n\nTop Part\n===\n\n- item\n---\n\nText\n***\n---\n"

    reported = _broken(make_repo(), target, ["sub-part", "top-part", "item", "--item", "text"])

    assert reported == ["item", "--item", "text"]


def test_a_closing_hash_run_is_not_part_of_the_id(make_repo: Callable[..., Path]) -> None:
    """``## Closed ##`` is ``#closed``. A ``#`` that does not follow a space is text, and the id deletes it."""
    reported = _broken(make_repo(), "## Closed ##\n\n### Hash# inside ###\n", ["closed", "hash-inside", "closed-"])

    assert reported == ["closed-"]


def test_an_entity_is_the_character_it_names(make_repo: Callable[..., Path]) -> None:
    """``&amp;`` renders ``&``, which the id deletes; ``&eacute;`` renders ``é``, which it keeps."""
    reported = _broken(make_repo(), "## A &amp; B &eacute;\n", ["a--b-é", "a-amp-b-eacute"])

    assert reported == ["a-amp-b-eacute"]


def test_a_percent_encoded_fragment_names_the_same_id(make_repo: Callable[..., Path]) -> None:
    """GitHub renders ``#café-setup`` and ``#caf%C3%A9-setup`` as the same link, in the same file and into another."""
    repo = make_repo()
    reported = _broken(repo, "## Café setup\n\n[a](#caf%C3%A9-setup) [b](#cafe-setup)\n", ["café-setup", "caf%C3%A9-setup", "cafe-setup"])
    same_file, _ = cdl.validate_file(repo / "docs" / "target.md", repo)

    assert reported == ["cafe-setup"]
    assert len(same_file) == 1
    assert "broken anchor #cafe-setup (heading not found)" in same_file[0]


def test_an_angle_bracket_destination_is_the_path_inside(make_repo: Callable[..., Path]) -> None:
    """``[x](<target.md>)`` links ``target.md`` (CommonMark), and ``<my file.md>`` may hold a space."""
    repo = make_repo()
    _write(repo / "docs" / "target.md", "# Target\n\n## Present heading\n")
    _write(repo / "docs" / "my file.md", "# Spaced\n")
    md = _write(
        repo / "docs" / "source.md",
        "[plain](<target.md>) [hashed](<target.md#present-heading>) [spaced](<my file.md#spaced>) [absent](<target.md#absent>)\n",
    )

    errors, _ = cdl.validate_file(md, repo)

    assert errors == ["  docs/source.md:1: broken anchor [absent](target.md#absent) -> heading #absent not found in target.md"]


def test_yaml_front_matter_is_not_a_heading(make_repo: Callable[..., Path]) -> None:
    """GitHub renders the front matter at the top of a file as a table, so its last line is no setext heading."""
    reported = _broken(make_repo(), "---\ntitle: Page\n---\n\n# Real heading\n", ["real-heading", "title-page"])

    assert reported == ["title-page"]


def test_escapes_autolinks_and_reference_links_render_their_text(make_repo: Callable[..., Path]) -> None:
    """An escape is its character, an autolink its address, a defined ``[text][label]`` its text; an undefined one stays text."""
    target = "## *Star* and \\_escaped\\_ words\n\n## See <https://example.com/_a_> now\n\n## [Full][guide] and [Collapsed][] and [Shortcut] and [Missing][nolabel]\n\n[guide]: x.md\n[collapsed]: y.md\n[shortcut]: z.md\n"

    reported = _broken(
        make_repo(),
        target,
        ["star-and-_escaped_-words", "see-httpsexamplecom_a_-now", "full-and-collapsed-and-shortcut-and-missingnolabel", "star-and-escaped-words", "full-and-collapsed-and-shortcut-and-missing", "see-httpsexamplecoma-now"],
    )

    assert reported == ["star-and-escaped-words", "full-and-collapsed-and-shortcut-and-missing", "see-httpsexamplecoma-now"]


def test_a_link_tail_ends_where_github_ends_it(make_repo: Callable[..., Path]) -> None:
    """An angle destination, a title and balanced parentheses stay inside a link; a stray ``]``, a gap before ``(`` and a link inside a link do not form one."""
    target = '## [Angle](<my file.md#top>) and [Titled](t.md "Title") and [Nested](a(b).md)\n\n## Stray ] and [open\n\n## [Not a link] (x.md)\n\n## [Outer [inner](x.md) text](y.md)\n\n## Code ` a ` and ``unclosed\n'

    reported = _broken(
        make_repo(),
        target,
        ["angle-and-titled-and-nested", "stray--and-open", "not-a-link-xmd", "outer-inner-textymd", "code-a-and-unclosed", "angle-my-filemdtop-and-titled-tmd-title-and-nested-abmd", "not-a-link", "outer-inner-text", "code--a--and-unclosed"],
    )

    assert reported == ["angle-my-filemdtop-and-titled-tmd-title-and-nested-abmd", "not-a-link", "outer-inner-text", "code--a--and-unclosed"]


# The tests below pin the rules the code lens's mutants found unpinned (D11-CODE-06) and the fix-up's
# fence, line-ending, joiner and label rules (D11-CODE-01, -03, -04). Each document was rendered by
# GitHub (POST /markdown) and GitHub's ids are the ones asserted.


@pytest.mark.parametrize(
    ("heading", "github_id", "kept"),
    [
        ("## Hazards (resident — do not relocate) – en", "hazards-resident--do-not-relocate--en", "hazards-resident-—-do-not-relocate-–-en"),
        ("## Cost in $ and € and £", "cost-in--and--and-", "cost-in-$-and-€-and-£"),
        ("## Soft­hyphen and zero​width", "softhyphen-and-zerowidth", "soft­hyphen-and-zero​width"),
    ],
    ids=["en-and-em-dash", "currency-sign", "format-character"],
)
def test_a_dash_a_currency_sign_and_a_format_character_are_deleted_from_the_id(make_repo: Callable[..., Path], heading: str, github_id: str, kept: str) -> None:
    """github-slugger deletes dash punctuation other than ``-`` (Pd), currency signs (Sc) and format characters (Cf: a soft hyphen, a zero-width space)."""
    reported = _broken(make_repo(), heading + "\n", [github_id, kept])

    assert reported == [kept]


def test_a_circled_or_squared_letter_stays_in_the_id(make_repo: Callable[..., Path]) -> None:
    """U+24B6 and U+1F130 are symbols with Unicode's Alphabetic property, which github-slugger keeps: ``Ⓐ`` is lowercased to ``ⓐ``."""
    reported = _broken(make_repo(), "## Ⓐ grade and \U0001f130 box\n", ["ⓐ-grade-and-\U0001f130-box", "-grade-and--box"])

    assert reported == ["-grade-and--box"]


def test_a_zero_width_joiner_or_non_joiner_stays_in_the_id(make_repo: Callable[..., Path]) -> None:
    """GitHub keeps U+200D and U+200C, which github-slugger deletes. The joiner that binds the man-and-laptop emoji starts ``## 👨‍💻 Install``'s id."""
    target = "## \U0001f468‍\U0001f4bb Install\n\n## Mi‌xed\n"

    reported = _broken(make_repo(), target, ["%E2%80%8D-install", "‍-install", "mi‌xed", "-install", "mixed"])

    assert reported == ["-install", "mixed"]


@pytest.mark.parametrize("char", ["\v", "\f", "\x1c", "\x1d", "\x1e", "\x85", " ", " "], ids=["vt", "ff", "fs", "gs", "rs", "nel", "line-separator", "paragraph-separator"])
def test_a_line_ends_only_at_a_line_feed_or_a_carriage_return(make_repo: Callable[..., Path], char: str) -> None:
    """``str.splitlines`` also ends a line at these, which cut ``## Left<char>right`` to ``#left``. In the heading the character is deleted."""
    reported = _broken(make_repo(), f"## Left{char}right\n\n## Next\n", ["leftright", "next", "left"])

    assert reported == ["left"]


def test_an_underscore_run_between_two_punctuation_marks_opens_emphasis(make_repo: Callable[..., Path]) -> None:
    """``_`` after ``(`` and before ``"`` is left-flanking because punctuation precedes it, so ``(_"quoted"_)`` is emphasis and both ``_`` go."""
    reported = _broken(make_repo(), '## Note (_"quoted"_) term\n', ["note-quoted-term", "note-_quoted_-term"])

    assert reported == ["note-_quoted_-term"]


def test_an_underscore_inside_a_word_does_not_close_emphasis(make_repo: Callable[..., Path]) -> None:
    """In ``_foo_bar baz`` the second ``_`` is inside a word, so it cannot close the first, and both stay."""
    reported = _broken(make_repo(), "## _foo_bar baz\n", ["_foo_bar-baz", "foobar-baz"])

    assert reported == ["foobar-baz"]


def test_emphasis_follows_the_rule_of_three(make_repo: Callable[..., Path]) -> None:
    """``__`` between two ``"`` can open and close, so it does not pair with a single ``_`` (1 + 2 is a multiple of three): ``_a"__"b_`` is ``a"__"b`` in emphasis."""
    reported = _broken(make_repo(), '## _a"__"b_\n', ["a__b", "ab"])

    assert reported == ["ab"]


def test_a_delimiter_inside_a_matched_emphasis_does_not_pair_outside_it(make_repo: Callable[..., Path]) -> None:
    """In ``*a _b* c_`` the ``*`` pair closes first, and the ``_`` inside it can no longer open, so both ``_`` stay."""
    reported = _broken(make_repo(), "## *a _b* c_\n", ["a-_b-c_", "a-b-c"])

    assert reported == ["a-b-c"]


def test_a_link_may_break_its_line_before_the_destination(make_repo: Callable[..., Path]) -> None:
    """In a setext heading, ``[Guide](`` then ``x.md) part`` is one link: a line ending may stand where a space may."""
    reported = _broken(make_repo(), "[Guide](\nx.md) part\n===\n", ["guide-part", "guidexmd-part"])

    assert reported == ["guidexmd-part"]


def test_a_backslash_escapes_a_character_of_a_link_destination(make_repo: Callable[..., Path]) -> None:
    """``\\>`` inside ``<...>`` and ``\\)`` in a bare destination belong to the destination, so each heading holds one link."""
    reported = _broken(make_repo(), "## [A](<x\\>.md>) b\n\n## [C](x\\).md) d\n", ["a-b", "c-d", "axmd-b", "cmd-d"])

    assert reported == ["axmd-b", "cmd-d"]


def test_a_link_title_may_be_in_parentheses(make_repo: Callable[..., Path]) -> None:
    """``(title)`` after the destination is a title, so ``## [A](x.md (title)) b`` is the link text and ``b``. An unescaped ``(`` inside it is not allowed, and the link is text."""
    target = "## [A](x.md (title)) b\n\n## [C](x.md (ti(tle)) d\n\n## [E](x.md (ti\\(tle)) f\n"

    reported = _broken(make_repo(), target, ["a-b", "cxmd-title-d", "e-f", "axmd-title-b", "c-d", "exmd-title-f"])

    assert reported == ["axmd-title-b", "c-d", "exmd-title-f"]


def test_an_unclosed_link_destination_or_title_is_no_link(make_repo: Callable[..., Path]) -> None:
    """A ``<`` destination with no ``>``, a bare one whose ``(`` stays open, and a title with no closing quote leave the brackets as text."""
    target = '## [A](<x.md b\n\n## [C](x(y z) d\n\n## [E](x.md "open f\n'

    reported = _broken(make_repo(), target, ["axmd-b", "cxy-z-d", "exmd-open-f", "a", "c", "e"])

    assert reported == ["a", "c", "e"]


def test_a_link_makes_every_open_bracket_before_it_text(make_repo: Callable[..., Path]) -> None:
    """``[x``, then the link ``[a](b)``: ``[x`` can no longer open a link, nor can ``[y`` after the link ``[c](d)``, so ``z](e)`` stays text."""
    reported = _broken(make_repo(), "## [x [a](b) [y [c](d) z](e)\n", ["x-a-y-c-ze", "x-a-y-c-z"])

    assert reported == ["x-a-y-c-z"]


def test_a_link_destination_nests_parentheses_at_most_32_deep(make_repo: Callable[..., Path]) -> None:
    """cmark-gfm stops at 33 open parentheses, so that heading has no link and its brackets and parentheses are text, which the id deletes."""
    target = "## [a](" + "(" * 32 + "x" + ")" * 32 + ") b\n\n## [c](" + "(" * 33 + "x" + ")" * 33 + ") d\n"

    reported = _broken(make_repo(), target, ["a-b", "cx-d", "ax-b", "c-d"])

    assert reported == ["ax-b", "c-d"]


def test_a_reference_label_matches_regardless_of_case_and_inner_whitespace(make_repo: Callable[..., Path]) -> None:
    """``[Guide][THE  Label]`` uses ``[the label]: x.md``: a label is case-folded and its whitespace collapsed before it is matched."""
    reported = _broken(make_repo(), "## [Guide][THE  Label] part\n\n[the label]: x.md\n", ["guide-part", "guidethe--label-part"])

    assert reported == ["guidethe--label-part"]


def test_a_reference_link_inside_brackets_stops_the_outer_link(make_repo: Callable[..., Path]) -> None:
    """A link holds no link. A defined ``[Shortcut]``, ``[Collapsed][]`` or ``[Full][guide]`` is the link, so the outer ``[...](y.md)`` stays text."""
    target = "## [outer [Shortcut] text](y.md)\n\n## [outer [Collapsed][] text](y.md)\n\n## [outer [Full][guide] text](y.md)\n\n[shortcut]: z.md\n[collapsed]: z.md\n[guide]: x.md\n"

    reported = _broken(make_repo(), target, ["outer-shortcut-textymd", "outer-collapsed-textymd", "outer-full-textymd", "outer-shortcut-text", "outer-collapsed-text", "outer-full-text"])

    assert reported == ["outer-shortcut-text", "outer-collapsed-text", "outer-full-text"]


def test_a_link_label_is_at_most_1000_bytes(make_repo: Callable[..., Path]) -> None:
    """cmark-gfm takes a label of up to 1000 bytes in UTF-8, counted before case folding.

    1000 ``x`` are a label and 1001 are not. 333 ``ẞ`` (999 bytes) fold to the defined ``ss`` x 333 and are a label; 334
    (1002 bytes) fold to the defined ``ss`` x 334 and are not one, so the outer link forms around them. ``é`` and 999 ``x``
    are 1000 characters but 1001 bytes: no label, and no definition either.
    """
    x1000, x1001, e_x999 = "x" * 1000, "x" * 1001, "\u00e9" + "x" * 999
    sharp333, sharp334, small333, small334 = "\u1e9e" * 333, "\u1e9e" * 334, "\u00df" * 333, "\u00df" * 334
    headings = [f"## [outer [{x1000}] text](y.md)", f"## [outer [t][{x1000}] text](y.md)", f"## [outer [{x1001}] text](y.md)", f"## [outer [{sharp333}] text](y.md)", f"## [outer [{sharp334}] text](y.md)", f"## [outer [u][{sharp334}] text](y.md)", f"## [outer [{e_x999}] text](y.md)"]
    target = "\n\n".join(headings) + f"\n\n[{x1000}]: z.md\n[{'ss' * 333}]: z.md\n[{'ss' * 334}]: z.md\n\n[{e_x999}]: z.md\n"
    github = [f"outer-{x1000}-textymd", "outer-t-textymd", f"outer-{x1001}-text", f"outer-{small333}-textymd", f"outer-{small334}-text", f"outer-u{small334}-text", f"outer-{e_x999}-text"]
    other = [f"outer-{x1000}-text", f"outer-t{x1000}-text", f"outer-{x1001}-textymd", f"outer-{small333}-text", f"outer-{small334}-textymd", "outer-u-textymd", f"outer-{e_x999}-textymd"]

    reported = _broken(make_repo(), target, github + other)

    assert reported == other


def test_a_link_reference_definition_label_is_at_most_1000_bytes(make_repo: Callable[..., Path]) -> None:
    """``[<1001 x>]: z.md`` and ``[<501 é>]: z.md`` are paragraphs, so ``---`` under each makes a heading; under a definition it is a rule."""
    x1000, x1001, e501 = "x" * 1000, "x" * 1001, "é" * 501
    target = f"[{x1000}]: z.md\n---\n\n[{x1001}]: z.md\n---\n\n[{e501}]: z.md\n---\n"

    reported = _broken(make_repo(), target, [f"{x1001}-zmd", f"{e501}-zmd", f"{x1000}-zmd"])

    assert reported == [f"{x1000}-zmd"]


def test_a_link_reference_definition_cannot_interrupt_a_paragraph(make_repo: Callable[..., Path]) -> None:
    """``[label]: x.md`` right under ``Text`` continues the paragraph, so ``[label]`` is not defined and ``[Guide][label]`` stays text."""
    reported = _broken(make_repo(), "Text\n[label]: x.md\n\n## [Guide][label]\n", ["guidelabel", "guide"])

    assert reported == ["guide"]


def test_a_line_ending_in_a_code_span_is_a_space(make_repo: Callable[..., Path]) -> None:
    """A code span may run over two lines of a setext heading; the line ending in it renders a space."""
    reported = _broken(make_repo(), "`a\nb` c\n===\n", ["a-b-c", "ab-c"])

    assert reported == ["ab-c"]


def test_a_code_span_of_spaces_only_keeps_them(make_repo: Callable[..., Path]) -> None:
    """One space is stripped from each end of a code span only when it holds something else: ``## `  ` x`` renders three spaces, then ``x``."""
    reported = _broken(make_repo(), "## `  ` x\n", ["---x", "-x"])

    assert reported == ["-x"]


def test_a_code_span_closes_only_on_a_backtick_run_of_its_own_length(make_repo: Callable[..., Path]) -> None:
    """In ``Tick ` a `` b` `` the double backtick is inside the span that the last single one closes."""
    reported = _broken(make_repo(), "## Tick ` a `` b`\n", ["tick--a--b", "tick-a-b"])

    assert reported == ["tick-a-b"]


def test_a_numeric_character_reference_is_its_character(make_repo: Callable[..., Path]) -> None:
    """``&#32;`` is a space, ``&#x41;`` and ``&#X42;`` are ``A`` and ``B``."""
    reported = _broken(make_repo(), "## A&#32;B &#x41; &#X42;\n", ["a-b-a-b", "a32b-x41-x42"])

    assert reported == ["a32b-x41-x42"]


def test_an_email_autolink_is_its_address(make_repo: Callable[..., Path]) -> None:
    """``<_a_@example.com>`` renders the address as written: its underscores are not emphasis."""
    reported = _broken(make_repo(), "## Mail <_a_@example.com> now\n", ["mail-_a_examplecom-now", "mail-aexamplecom-now"])

    assert reported == ["mail-aexamplecom-now"]


def test_an_unclosed_comment_processing_instruction_declaration_or_cdata_is_text(make_repo: Callable[..., Path]) -> None:
    """Raw HTML needs its closer on the line; without one, ``<!--``, ``<?``, ``<!X`` and ``<![CDATA[`` are text, which the id deletes but for letters."""
    target = "## Before <!-- never closed\n\n## A <? b\n\n## A <!X b\n\n## A <![CDATA[ b\n"

    reported = _broken(make_repo(), target, ["before----never-closed", "a--b", "a-x-b", "a-cdata-b", "before-"])

    assert reported == ["before-"]


def test_a_numbered_id_skips_one_a_heading_already_has(make_repo: Callable[..., Path]) -> None:
    """``## A``, ``## A-1``, ``## A`` are ``a``, ``a-1``, ``a-2``: the second ``A`` passes over ``a-1``, which the heading ``A-1`` holds."""
    reported = _broken(make_repo(), "## A\n\n## A-1\n\n## A\n", ["a", "a-1", "a-2", "a-1-1", "a-3"])

    assert reported == ["a-1-1", "a-3"]


def test_a_heading_with_no_text_has_no_id(make_repo: Callable[..., Path]) -> None:
    """``##`` alone and ``## ###`` (a closing run only) are empty headings, which GitHub gives no anchor, so they take no number."""
    reported = _broken(make_repo(), "## ###\n\n##\n\n## Real\n", ["real", "-1"])

    assert reported == ["-1"]


def test_a_heading_in_a_nested_block_quote_is_an_id(make_repo: Callable[..., Path]) -> None:
    """Every ``>`` marker is removed, so ``> > ## Deep quote`` is a heading."""
    reported = _broken(make_repo(), "> > ## Deep quote\n", ["deep-quote"])

    assert reported == []


def test_an_html_block_in_a_block_quote_ends_with_the_quote(make_repo: Callable[..., Path]) -> None:
    """``## After`` is outside the quote that holds ``<div>``, so the HTML block has ended and the line is a heading."""
    reported = _broken(make_repo(), "> <div>\n> text\n## After\n", ["after"])

    assert reported == []


def test_an_id_on_a_line_of_an_html_block_is_a_target(make_repo: Callable[..., Path]) -> None:
    """GitHub renders an HTML block as it is, ids included: on its first line and on the lines after."""
    reported = _broken(make_repo(), '<div id="div-anchor">\n<a id="in-block"></a>\n</div>\n', ["div-anchor", "in-block", "nowhere"])

    assert reported == ["nowhere"]


def test_a_lone_tag_line_does_not_interrupt_a_paragraph(make_repo: Callable[..., Path]) -> None:
    """``<span id="x">`` alone under ``Text`` is inline HTML in the paragraph, not an HTML block, so ``## Next`` is a heading."""
    reported = _broken(make_repo(), 'Text\n<span id="x">\n## Next\n', ["next", "x"])

    assert reported == []


def test_an_html_comment_ends_at_its_closing_marker(make_repo: Callable[..., Path]) -> None:
    """A comment on one line ends there. One that holds blank lines runs to ``-->``, and a heading inside it is not one."""
    target = "<!-- note -->\n## After a one-line comment\n\n<!--\n\n## Hidden after a blank line\n\n-->\n## Shown\n"

    reported = _broken(make_repo(), target, ["after-a-one-line-comment", "shown", "hidden-after-a-blank-line"])

    assert reported == ["hidden-after-a-blank-line"]


def test_an_id_inside_an_html_comment_is_not_a_target(make_repo: Callable[..., Path]) -> None:
    """A tag inside ``<!-- ... -->`` is comment text. An opener with no ``-->`` after it hides nothing."""
    target = 'Text <!-- <a id="in-inline-comment"></a> --> more\n\nText <!-- unclosed <a id="after-open"></a>\n'

    reported = _broken(make_repo(), target, ["in-inline-comment", "after-open"])

    assert reported == ["in-inline-comment"]


def test_a_bang_closing_marker_does_not_end_an_html_comment_block(make_repo: Callable[..., Path]) -> None:
    """HTML ends a comment at ``--!>`` too, but GitHub ends an HTML comment block only on a line holding ``-->``, anywhere in the line."""
    target = "<!--\n## Hidden\n--!>\n## Hidden after a bang\n--> text after the end\n## Shown\n\n<!-- one line --!>\n## Hidden after a one-line bang\n-->\n## Shown again\n"

    reported = _broken(make_repo(), target, ["shown", "shown-again", "hidden", "hidden-after-a-bang", "hidden-after-a-one-line-bang"])

    assert reported == ["hidden", "hidden-after-a-bang", "hidden-after-a-one-line-bang"]


def test_an_html_block_whose_opener_holds_its_closer_ends_on_its_first_line(make_repo: Callable[..., Path]) -> None:
    """GitHub looks for an HTML block's end from the start of its first line, so ``<!-->``, ``<!--->`` and ``<?>`` end there."""
    target = "<!-->\n## After an empty comment\n<!--->\n## After a dashed comment\n<?>\n## After an empty instruction\n"

    reported = _broken(make_repo(), target, ["after-an-empty-comment", "after-a-dashed-comment", "after-an-empty-instruction", "nowhere"])

    assert reported == ["nowhere"]


def test_a_comment_in_a_line_ends_at_a_bang_closing_marker_or_where_it_is_empty(make_repo: Callable[..., Path]) -> None:
    """HTML ends a comment at its first ``-->`` or ``--!>``, and ``<!-->`` and ``<!--->`` where they stand, so a tag after one is a target."""
    target = 'Text <!-- x --!> <a id="after-bang"></a> -->\n\nText <!-- a --!> <a id="between"></a> <!-- <a id="hidden"></a> --> <a id="after"></a>\n\nText <!--> <a id="after-empty"></a> -->\n\nText <!---> <a id="after-dashed"></a> -->\n'

    reported = _broken(make_repo(), target, ["after-bang", "between", "after", "after-empty", "after-dashed", "hidden"])

    assert reported == ["hidden"]


def test_a_heading_shows_the_html_after_a_bang_closing_marker(make_repo: Callable[..., Path]) -> None:
    """What follows ``--!>`` up to ``-->`` is HTML: its tags show their text, its comments none, ``&amp;`` is ``&``, ``_h_`` is not emphasis and ``-->`` is text."""
    target = "## A <!-- b --!> c --> d\n\n## E <!-- f --!> <b>g</b> &amp; _h_ --> i\n\n## J <!--> k --> l\n\n## M <!---> n --> o\n\n## P <!-- q --!> r <!-- s --> t\n"

    reported = _broken(make_repo(), target, ["a--c----d", "e--g--_h_----i", "j--k----l", "m--n----o", "p--r--t", "a--d", "e--i", "j--l", "m--o", "p--r----s----t"])

    assert reported == ["a--d", "e--i", "j--l", "m--o", "p--r----s----t"]


def test_an_unclosed_backtick_run_hides_no_anchor(make_repo: Callable[..., Path]) -> None:
    """A backtick run with no closing run on the line is text, so the tag after it is HTML and its ``id`` a target."""
    reported = _broken(make_repo(), 'Text `` <a id="after-backticks"></a>\n', ["after-backticks", "nowhere"])

    assert reported == ["nowhere"]


def test_an_unquoted_or_single_quoted_id_is_a_target(make_repo: Callable[..., Path]) -> None:
    """An attribute value may be unquoted or in single quotes."""
    reported = _broken(make_repo(), "<a id=unquoted></a> <a id='single'></a>\n", ["unquoted", "single", "nowhere"])

    assert reported == ["nowhere"]


def test_an_html_id_is_reached_as_written_and_lowercased(make_repo: Callable[..., Path]) -> None:
    """``#MixedCase`` is the value as written, which GitHub's documentation says a link uses; ``#mixedcase`` is the lowercased id of GitHub's file view."""
    reported = _broken(make_repo(), '<a name="MixedCase"></a>\n', ["MixedCase", "mixedcase", "MIXEDCASE"])

    assert reported == ["MIXEDCASE"]


def test_a_setext_underline_belongs_to_the_block_quote_of_its_paragraph(make_repo: Callable[..., Path]) -> None:
    """``> Quoted text`` over ``---`` outside the quote is a quote and a rule, not a heading."""
    reported = _broken(make_repo(), "> Quoted text\n---\n", ["quoted-text"])

    assert reported == ["quoted-text"]


def test_a_setext_underline_is_indented_at_most_three_spaces(make_repo: Callable[..., Path]) -> None:
    """``    ---`` under ``Text`` continues the paragraph."""
    reported = _broken(make_repo(), "Text\n    ---\n", ["text"])

    assert reported == ["text"]


def test_an_ordered_list_item_over_dashes_is_a_list_and_a_rule(make_repo: Callable[..., Path]) -> None:
    """``1. step`` over ``---`` is a list item and a thematic break, as ``- item`` is."""
    reported = _broken(make_repo(), "1. step\n---\n", ["1-step", "step"])

    assert reported == ["1-step", "step"]


def test_a_block_quote_marker_inside_a_fence_is_code(make_repo: Callable[..., Path]) -> None:
    """A fence opened outside a quote holds ``> ```` as code, so it does not close: an alert with a command, shown in a markdown fence."""
    target = "# Guide\n\nHow to write a note with a command in it:\n\n```markdown\n> [!NOTE]\n> ```bash\n> make\n> ```\n```\n\n## Install\n\nRun it.\n"

    reported = _broken(make_repo(), target, ["install"])

    assert reported == []


def test_a_closing_fence_is_indented_at_most_three_spaces(make_repo: Callable[..., Path]) -> None:
    """``    ```` (four spaces) is code inside the fence; ``   ```` (three) closes it."""
    target = "# Guide\n\n```markdown\n1. Build:\n\n    ```bash\n    make\n    ```\n```\n\n## Install\n\n```\n## Hidden\n   ```\n\n## Shown\n"

    reported = _broken(make_repo(), target, ["install", "shown", "hidden"])

    assert reported == ["hidden"]


def test_a_backtick_fence_info_string_holds_no_backtick(make_repo: Callable[..., Path]) -> None:
    """```` ```js``` marks a block. ```` is a paragraph with a code span, not a fence; ``~~~`` may have a backtick in its info string."""
    target = "# Guide\n\n```js``` marks a JavaScript block.\n\n## Install\n\n~~~ `x`\n## In a tilde fence\n~~~\n"

    reported = _broken(make_repo(), target, ["install", "in-a-tilde-fence"])

    assert reported == ["in-a-tilde-fence"]


def test_a_link_follows_the_same_fence_rules(make_repo: Callable[..., Path]) -> None:
    """``    ```` (four spaces) does not close a fence, so the link after it is code; ```` ```js``` ```` text opens none, so the link after it is checked."""
    repo = make_repo()
    md = _write(repo / "docs" / "source.md", "```markdown\n    ```\n[code](missing-one.md)\n```\n\n```js``` marks a block.\n\n[real](missing-two.md)\n")

    errors, _ = cdl.validate_file(md, repo)

    assert errors == ["  docs/source.md:8: broken link [real](missing-two.md) -> file not found"]


def test_a_link_title_needs_a_space_before_it(make_repo: Callable[..., Path]) -> None:
    """``[x](target.md"title")`` has no title: GitHub links ``target.md%22title%22``, a file that is not there."""
    repo = make_repo()
    _write(repo / "docs" / "target.md", "# Target\n")
    md = _write(repo / "docs" / "source.md", '[x](target.md"title")\n')

    errors, _ = cdl.validate_file(md, repo)

    assert errors == ['  docs/source.md:1: broken link [x](target.md"title") -> file not found']


def test_a_title_after_an_angle_bracket_destination_is_not_part_of_it(make_repo: Callable[..., Path]) -> None:
    """``[x](<target.md#present-heading> "Title")`` links ``target.md#present-heading``."""
    repo = make_repo()
    _write(repo / "docs" / "target.md", "# Target\n\n## Present heading\n")
    md = _write(repo / "docs" / "source.md", "[ok](<target.md#present-heading> \"Title\") [bad](<target.md#absent> 'Title')\n")

    errors, _ = cdl.validate_file(md, repo)

    assert errors == ["  docs/source.md:1: broken anchor [bad](target.md#absent) -> heading #absent not found in target.md"]


def test_a_percent_encoded_fragment_into_a_sibling_repository_names_the_same_id(tmp_path: Path) -> None:
    """``--cross-repo check`` decodes a fragment the way a same-repository link does."""
    eco = tmp_path / "ecosystem"
    _write(eco / "juniper-data" / "docs" / "api.md", "# API\n\n## Café setup\n")
    repo = eco / "juniper-ml"
    md = _write(repo / "README.md", "[ok](../juniper-data/docs/api.md#caf%C3%A9-setup) [bad](../juniper-data/docs/api.md#cafe-setup)\n")

    errors, skipped = cdl.validate_file(md, repo, cross_repo_mode="check", ecosystem_root=eco)

    assert skipped == 0
    assert len(errors) == 1
    assert "heading #cafe-setup not found in ../juniper-data/docs/api.md" in errors[0]

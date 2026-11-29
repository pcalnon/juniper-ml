#!/usr/bin/env python3
"""
Pin the classification holes closed in util/ad-hoc/2026-11-28_british_spelling_sweep.py on 2026-11-29.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-11-29
Status: ad-hoc — investigation (a read-only check: imports the sweep tool, changes nothing)
Retire when: RETAINED — ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: the sweep tool's docstring (the holes it lists); the part-1 handoff,
         prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-29_american-spelling-sweep-part-1-landed-tool-holes-and-parts-2-4-next.md,
         § "The tool's open holes", which names each hole's real instances

Each check is a synthetic Markdown snippet shaped like one hole's real instance, because the real lines change as
the sweep converts them. A check names a word, its occurrence in the snippet, and the context and decision the tool
must give it (classify_lines, then rule_decision); a few check a helper directly (slug, link_anchor_refs,
front_matter_end, the suspects pass). The verbatim-quotation check reads tests/test_service_fork_drift.py through
the tool's Corpus, so it runs against this checkout.

Usage:
    python3 util/ad-hoc/2026-11-29_british_spelling_sweep_hole_checks.py --gb-dict PATH
Exit 0 when every check passes, 1 when any fails, 2 on a usage error.
"""

from __future__ import annotations

import argparse
import collections
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
REPO = HERE.parents[2]
TOOL = HERE.parent / "2026-11-28_british_spelling_sweep.py"


def load_tool():
    spec = importlib.util.spec_from_file_location("british_spelling_sweep", TOOL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# (hole, snippet, word, occurrence of that word in the snippet (1-based, case-insensitive), context, decision)
CASES = [
    ("1 code span wraps a line", "  - 3.3 — cascor train-job success ratio (`status ∈ {success, failure,\n    cancelled}`)\n", "cancelled", 1, "code", "keep"),
    ("2 printed phrase wraps a line", "this install reports **BEHAVIOUR\nCHANGE** and refuses\n", "BEHAVIOUR", 1, "identifier", "keep"),
    ("2 quotation wraps a line", 'the reviewer wrote "the behaviour of the\nnormaliser is wrong" and left\n', "normaliser", 1, "quoted", "keep"),
    ("2 prose after a wrapped quotation", 'the reviewer wrote "the behaviour of the\nnormaliser is wrong" and the behaviour stayed\n', "behaviour", 2, "prose", "convert"),
    ("3 a quotation is kept until decided", '*"a toggle neuron that recognises the language consisting of all strings of **odd length**"* (p.23)\n', "recognises", 1, "quoted", "keep"),
    ("3 single-quoted literal", "the flag is set to 'colour' here\n", "colour", 1, "quoted", "keep"),
    ("3 an apostrophe is not a quotation", "the Overtoad's colour and the users' behaviour\n", "behaviour", 1, "prose", "convert"),
    ("4 ALL-CAPS code value", "the keys this file classifies as EQUALISE or OMIT\n", "EQUALISE", 1, "identifier", "keep"),
    ("4 joined label before a period", "Run 3 records which fail: **18 of 18 CAUGHT-BY-BEHAVIOUR**. None was caught\n", "BEHAVIOUR", 1, "identifier", "keep"),
    ("5 fence indented 4 inside a list item", "1. Step one\n\n    ```text\n    the behaviour inside\n    ```\n\n2. the behaviour after\n", "behaviour", 1, "fence", "keep"),
    ("5 fence indented 4: the prose after it", "1. Step one\n\n    ```text\n    the behaviour inside\n    ```\n\n2. the behaviour after\n", "behaviour", 2, "prose", "convert"),
    ("5 fence inside a blockquote", "> ```text\n> the behaviour inside\n> ```\n\nthe behaviour outside\n", "behaviour", 1, "fence", "keep"),
    ("5 blockquote fence: the prose after it", "> ```text\n> the behaviour inside\n> ```\n\nthe behaviour outside\n", "behaviour", 2, "prose", "convert"),
    ("6 an info string does not close a fence", "```markdown\nintro\n```bash\nthe behaviour in the nested block\n```\n\nafter the close, the behaviour\n", "behaviour", 1, "fence", "keep"),
    ("6 the real close ends the fence", "```markdown\nintro\n```bash\nthe behaviour in the nested block\n```\n\nafter the close, the behaviour\n", "behaviour", 2, "prose", "convert"),
    ("7 indented code block", "A paragraph.\n\n    the behaviour in code\n\nProse behaviour.\n", "behaviour", 1, "indented", "keep"),
    ("7 a paragraph's indented continuation is prose", "A paragraph\n    the behaviour continues it\n", "behaviour", 1, "prose", "convert"),
    ("8 HTML comment spanning lines", "<!-- the behaviour\nof the comment -->\nprose behaviour\n", "behaviour", 1, "html", "keep"),
    ("8 prose after an HTML comment", "<!-- the behaviour\nof the comment -->\nprose behaviour\n", "behaviour", 2, "prose", "convert"),
    ("8 <pre> block", "<pre>\nthe behaviour pre\n</pre>\n\nthe behaviour after\n", "behaviour", 1, "code", "keep"),
    ("8 an unclosed comment mention is prose", "mention <!-- here and the behaviour\n", "behaviour", 1, "prose", "convert"),
    ("11 a first-line thematic break is not front matter", "---\n  Handoff Goal\n\n  the behaviour here\n", "behaviour", 1, "prose", "convert"),
    ("11 front matter closed by ...", "---\ntitle: the behaviour\n...\n\nthe behaviour\n", "behaviour", 1, "frontmatter", "keep"),
    ("11 front matter: the body after it", "---\ntitle: the behaviour\n...\n\nthe behaviour\n", "behaviour", 2, "prose", "convert"),
    ("12 a short hyphenated compound is prose", "the well-behaved, re-normalised view\n", "normalised", 1, "prose", "convert"),
    ("12 a long hyphen chain is prose by length alone", "it does create-then-initialise-then-swap-then-shutdown and refuses\n", "initialise", 1, "prose", "convert"),
    ("13 a tally of conclusion values", "outcomes were **16 success / 5 neutral / 1 skipped / 3 cancelled / 1 failure**, the rest\n", "cancelled", 1, "word-review", "keep"),
    ("13 a two-value tally", "cascor 47 runs (46 success / 1 cancelled) since 08-07\n", "cancelled", 1, "word-review", "keep"),
    ("13 cancel prose near a status word", "has `conclusion=failure` (a cancelled build lands here too, as does a failed republish run)\n", "cancelled", 1, "word-review", "convert"),
    ("13 cancel prose after 'the failure ('", "diagnose the failure (cancelled deploy, timed-out job, a failed PyPI job)\n", "cancelled", 1, "word-review", "convert"),
    ("13 cancel in a list of conclusion values", "a failure, cancelled, timed_out or startup_failure run\n", "cancelled", 1, "word-review", "keep"),
    ("13 cancel in a slash list", "the conclusions success/failure/cancelled all count\n", "cancelled", 1, "word-review", "keep"),
    ("13 a run cancelled, then a success", "recurrence #175 involves no failure: a cancelled run, a success 56 s later\n", "cancelled", 1, "word-review", "convert"),
    ("13 cancelled by concurrency, replaced by a success", "A first run cancelled by concurrency and replaced by a success therefore gets dropped.\n", "cancelled", 1, "word-review", "convert"),
    ("13 a roadmap legend is prose", "| Status | Meaning |\n|---|---|\n| Cancelled   | No longer planned |\n", "Cancelled", 1, "word-review", "convert"),
    ("13 GitHub's lowercase value alone in a cell", "| Run | Conclusion |\n|---|---|\n| 41 | cancelled |\n", "cancelled", 1, "word-review", "keep"),
    ("13 after a status field", "the run reported conclusion: cancelled and stopped\n", "cancelled", 1, "word-review", "keep"),
    ("14 analyses before a sentence end", "Three false positives were retracted across Phase 3 and Phase 4 analyses. All four Phase 4 proposals\n", "analyses", 1, "word-review", "keep"),
    ("14 analyses as a verb", "The tool analyses the data it reads\n", "analyses", 1, "word-review", "convert"),
    ("14 analyses as a verb across a line end", "The tool\nanalyses the data it reads\n", "analyses", 1, "word-review", "convert"),
    ("names MITRE", "the MITRE ATT&CK matrix\n", "MITRE", 1, "name", "keep"),
    ("names Security Centre", "the National Cyber Security Centre advisory\n", "Centre", 1, "name", "keep"),
    ("names Ministry of Defence", "the Ministry of Defence guidance\n", "Defence", 1, "name", "keep"),
    ("names Grey mid-sentence is undecided", "as Jane Grey wrote in the review\n", "Grey", 1, "word-review", "keep"),
    ("names Grey opening a sentence converts", "Grey cells mean no data.\n", "Grey", 1, "prose", "convert"),
    ("headings setext heading", "The Behaviour Section\n---------------------\n\ntext\n", "Behaviour", 1, "heading", "convert"),
]


def run_case(tool, mapping, snippet: str, word: str, occurrence: int):
    lines = snippet.split("\n")
    seen = 0
    for hit in tool.classify_lines(lines, mapping):
        if hit.word.lower() == word.lower():
            seen += 1
            if seen == occurrence:
                if hit.word != word:
                    return None, f"the hit's case is {hit.word!r}, not {word!r}"
                decision, reason = tool.rule_decision(hit.ctx, hit.word, lines[hit.idx], hit.start, hit.para, hit.para_start)
                return (hit.ctx, decision), reason
    return None, f"only {seen} hit(s) of {word!r}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0].strip())
    parser.add_argument("--gb-dict", type=Path, required=True, help="codespell's dictionary_en-GB_to_en-US.txt")
    args = parser.parse_args(argv)
    if not args.gb_dict.is_file():
        print(f"ERROR: no dictionary at {args.gb_dict}", file=sys.stderr)
        return 2
    tool = load_tool()
    mapping = tool.load_mapping(args.gb_dict)
    failures = 0

    def check(name: str, ok: bool, got: str) -> None:
        nonlocal failures
        failures += 0 if ok else 1
        print(f"{'PASS' if ok else 'FAIL'}  {name}: {got}")

    for hole, snippet, word, occurrence, ctx, decision in CASES:
        got, reason = run_case(tool, mapping, snippet, word, occurrence)
        check(f"hole {hole} [{word} #{occurrence}]", got == (ctx, decision), f"{got} ({reason}); want {(ctx, decision)}")

    # Hole 3: a quotation a tracked non-Markdown file holds verbatim (tests/test_service_fork_drift.py:303) is a kept
    # literal; a word or two found as some file's string literal is only a hint, never a keep ("labelled" in JSON).
    corpus = tool.Corpus(REPO)
    source, hint = corpus.find("no behavioural test can tell them apart")
    check("hole 3 verbatim source in tracked code", bool(source and "tests/test_service_fork_drift.py" in source), f"{source} / {hint}")
    source, hint = corpus.find("labelled")
    check("hole 3 a one-word quotation is never kept by a code match", source is None, f"{source} / {hint}")
    source, hint = corpus.find("no behavioural test can tell them apart", before="the comment at :205 says ", after=", which the F3 spy refutes")
    check("hole 3 the document's framing does not stop a code source", bool(source), f"{source} / {hint}")

    # Hole 12: a lowercase slug whose snake_case form code holds is an identifier (juniper-data's test name, here as
    # a stand-in code file, so the check needs no sibling checkout).
    corpus.code.append(("stand-in:test_route_order_guard.py", "def test_no_parametrised_route_shadows_a_later_literal(self, router_name):"))
    corpus.code_blob += "\n" + corpus.code[-1][1]
    lines = ["Four pins: the generic no-parametrised-route-shadows-a-later-literal invariant per router", ""]
    hits = [h for h in tool.classify_lines(lines, mapping, corpus) if h.word == "parametrised"]
    check("hole 12 lowercase slug held by code", [(h.ctx, h.detail[:40]) for h in hits] == [("identifier", "slug: code holds its snake_case form (st")], str([(h.ctx, h.detail) for h in hits]))

    # Hole 9: every link shape names its anchor; a pinned absolute link is not 'local'.
    text = (
        "[ref]: #a-behaviour\n[t](#a-behaviour \"title\")\n<a href=\"#a-behaviour\">x</a>\n"
        "see https://github.com/pcalnon/juniper-ml/blob/main/notes/X.md#a-behaviour and\n"
        "[p](https://github.com/pcalnon/juniper-ml/blob/0123abcd/notes/X.md#a-behaviour)\n"
    )
    refs = tool.link_anchor_refs(text, "notes/Y.md")
    got = [(r[2], r[3], r[4]) for r in refs]
    want = [("notes/Y.md", "a-behaviour", "local")] * 3 + [("notes/X.md", "a-behaviour", "local"), ("notes/X.md", "a-behaviour", "pinned:0123abcd")]
    check("hole 9 link shapes", got == want, str(got))

    # Hole 10: setext anchors, and a heading's link, HTML, emphasis and code.
    anchors = tool.heading_anchors(["The Behaviour Section", "---------------------", "", "## The Behaviour Section"])
    check("hole 10 setext + ATX repeat", anchors == [(0, "the-behaviour-section"), (3, "the-behaviour-section-1")], str(anchors))
    s = tool.slug("## See [the behaviour](foo.md) and <b>more</b> _now_ with `max_epochs` ##")
    check("hole 10 slug of a heading with a link, HTML, emphasis and code", s == "see-the-behaviour-and-more-now-with-max_epochs", s)

    # Hole 11: front matter needs YAML and a close.
    check("hole 11 unclosed front matter", tool.front_matter_end(["---", "title: x", "no close"]) is None, "front_matter_end")
    check("hole 11 thematic break, then prose", tool.front_matter_end(["---", "  Handoff Goal", "---"]) is None, "front_matter_end")

    # Suspects: -isable and -tre endings, and an -ant word beside its -ent counterpart.
    suspects = tool.suspects_in("the unrealisable plan and the spectre of it\n", mapping)
    check("suspects -isable", "unrealisable" in suspects or "unrealisable" in mapping, str(dict(suspects)))
    check("suspects -tre", "spectre" in suspects or "spectre" in mapping, str(dict(suspects)))
    pairs = tool.counterpart_suspects(collections.Counter({"pendant": 1, "pendent": 2}), mapping)
    check("suspects -ant beside -ent", "pendant" in pairs, str(dict(pairs)))

    print(f"{'OK' if not failures else 'FAILED'}: {failures} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())

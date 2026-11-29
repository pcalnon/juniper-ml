#!/usr/bin/env python3
"""
Compare the British-spelling sweep tool's layout of each Markdown file with CommonMark's, read by markdown-it-py.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-11-29
Status: ad-hoc — investigation (read-only: imports the sweep tool and markdown-it-py, changes no document)
Retire when: RETAINED — ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-28_british_spelling_sweep.py (layout_of, html_scan); the part-2 handoff's tool holes
         A to E, prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-29_american-spelling-sweep-part-2-landed-parts-3-4-next.md

Every non-blank line of each in-scope tracked Markdown file gets two readings:

  tool    layout_of's whole-line context (fence, indented, frontmatter, or none), whether an HTML-comment span or a
          <pre> span (html_scan, kept in Layout.partial) touches the line, and whether it is a heading line;
  oracle  markdown-it-py (CommonMark, plus GFM tables, front matter and footnotes): a line inside a fence,
          code_block or front_matter token, and whether an HTML comment (in an html_block, or an html_inline comment
          in a paragraph, heading or table cell) or a <pre> html_block touches it.

Headings are compared too (Layout.heading_lines against heading_open token maps, a setext underline left out),
because a heading's anchor is what links name: a heading one reading misses is an anchor move nobody rewrites.

Each line where they disagree is written to DIR/disagreements.tsv with the mapped British words it holds, so a
disagreement that can change a decision is told from one that cannot. A fence the tool reads as indented code (or
the reverse) is a disagreement of kind `code-kind`: both are excluded, so it changes no decision.

markdown-it-py is not a dependency of the sweep tool; run this with a scratch venv that has it:
    pip install markdown-it-py==4.0.0 mdit-py-plugins==0.7.0

Usage:
    VENV/bin/python util/ad-hoc/2026-11-29_british_spelling_sweep_layout_oracle.py --gb-dict PATH --out DIR \
        --include P [...] [--tool TOOL.py]
Exit 0 when the readings agree on every line that holds a mapped word, 1 when they do not, 2 on a usage error.
"""

from __future__ import annotations

import argparse
import collections
import importlib.util
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
TOOL = Path(__file__).resolve().parent / "2026-11-28_british_spelling_sweep.py"


def load(path: Path):
    spec = importlib.util.spec_from_file_location("british_spelling_sweep", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def parser_for():
    try:
        from markdown_it import MarkdownIt
        from mdit_py_plugins.footnote import footnote_plugin
        from mdit_py_plugins.front_matter import front_matter_plugin
    except ImportError:
        raise SystemExit("ERROR: needs markdown-it-py and mdit-py-plugins (pip install markdown-it-py==4.0.0 mdit-py-plugins==0.7.0)")
    return MarkdownIt("commonmark").enable("table").use(front_matter_plugin).use(footnote_plugin)


def comment_lines(text: str, first: int, out: set[int]) -> None:
    """Add the line numbers (first + offset) that each <!-- ... --> in `text` touches."""
    pos = 0
    while True:
        a = text.find("<!--", pos)
        if a == -1:
            return
        b = text.find("-->", a + 4)
        end = len(text) if b == -1 else b + 3
        for k in range(text.count("\n", 0, a), text.count("\n", 0, end) + 1):
            out.add(first + k)
        if b == -1:
            return
        pos = end


def oracle_reading(md, text: str) -> tuple[dict[int, str], set[int], set[int], set[int]]:
    """({line: fence | indented | frontmatter}, lines an HTML comment touches, lines a <pre> block holds, heading
    lines (a setext heading's underline excluded))."""
    whole: dict[int, str] = {}
    comments: set[int] = set()
    pre: set[int] = set()
    headings: set[int] = set()
    for tok in md.parse(text):
        if tok.map is None:
            continue
        a, b = tok.map
        if tok.type == "heading_open":
            headings.update(range(a, b - 1 if tok.markup[:1] in ("=", "-") else b))
        elif tok.type in ("fence", "code_block", "front_matter"):
            kind = {"fence": "fence", "code_block": "indented", "front_matter": "frontmatter"}[tok.type]
            for k in range(a, b):
                whole.setdefault(k, kind)
        elif tok.type == "html_block":
            if tok.content.lstrip().lower().startswith("<pre"):
                pre.update(range(a, b))
            comment_lines(tok.content, a, comments)
        elif tok.type == "inline" and tok.children:
            search = 0
            for child in tok.children:
                if child.type == "html_inline" and child.content.startswith("<!--"):
                    at = tok.content.find(child.content, search)
                    if at == -1:
                        continue
                    search = at + len(child.content)
                    first = a + tok.content.count("\n", 0, at)
                    for k in range(first, first + child.content.count("\n") + 1):
                        comments.add(k)
    return whole, comments, pre, headings


def tool_reading(tool, lines: list[str]) -> tuple[dict[int, str], set[int], set[int], set[int]]:
    lay = tool.layout_of(lines)
    whole = {i: c for i, c in enumerate(lay.ctx) if c is not None}
    comments = {i for i, parts in lay.partial.items() if any(kind == "html" for _a, _b, kind in parts)}
    pre = {i for i, parts in lay.partial.items() if any(kind == "code" for _a, _b, kind in parts)}
    return whole, comments, pre, set(lay.heading_lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0].strip())
    parser.add_argument("--gb-dict", type=Path, required=True, help="codespell's dictionary_en-GB_to_en-US.txt")
    parser.add_argument("--out", type=Path, required=True, help="report directory (under the repo's tmp/)")
    parser.add_argument("--include", action="append", default=[], help="path prefix in scope (repeatable)")
    parser.add_argument("--tool", type=Path, default=TOOL, help="the sweep tool version to read (default: this checkout's)")
    args = parser.parse_args(argv)
    if not args.gb_dict.is_file() or not args.include:
        print("ERROR: needs an existing --gb-dict and at least one --include", file=sys.stderr)
        return 2
    tool = load(args.tool)
    md = parser_for()
    mapping = tool.load_mapping(args.gb_dict)
    files, _links = tool.tracked_markdown(REPO)
    scope = [p for p in files if tool.in_scope(p, args.include)]
    rows = []
    for path in scope:
        with (REPO / path).open(encoding="utf-8", newline="") as fh:
            text = fh.read()
        lines = text.split("\n")
        t_whole, t_comments, t_pre, t_heads = tool_reading(tool, lines)
        o_whole, o_comments, o_pre, o_heads = oracle_reading(md, text)
        for i, line in enumerate(lines):
            if not line.strip():
                continue
            words = sorted({w for w in tool.WORD_RE.findall(line) if w.lower() in mapping})
            found = []
            t_code, o_code = t_whole.get(i), o_whole.get(i)
            if (t_code is None) != (o_code is None):
                found.append(("code", t_code or "-", o_code or "-"))
            elif t_code != o_code:
                found.append(("code-kind", t_code, o_code))
            if t_code is None and o_code is None:
                if (i in t_comments) != (i in o_comments):
                    found.append(("html-comment", "yes" if i in t_comments else "-", "yes" if i in o_comments else "-"))
                if (i in t_pre) != (i in o_pre):
                    found.append(("pre", "yes" if i in t_pre else "-", "yes" if i in o_pre else "-"))
                if (i in t_heads) != (i in o_heads):
                    found.append(("heading", "yes" if i in t_heads else "-", "yes" if i in o_heads else "-"))
            for kind, t, o in found:
                rows.append((path, i + 1, kind, t, o, ",".join(words), line.strip()[:200].replace("\t", " ")))
    args.out.mkdir(parents=True, exist_ok=True)
    with (args.out / "disagreements.tsv").open("w", encoding="utf-8") as fh:
        fh.write("path\tline\tkind\ttool\toracle\tmapped_words\ttext\n")
        for row in rows:
            fh.write("\t".join(str(c) for c in row) + "\n")
    by_kind = collections.Counter((r[2], r[3], r[4]) for r in rows)
    with_words = [r for r in rows if r[5] and r[2] != "code-kind"]
    print(f"in-scope files {len(scope)}; disagreeing lines {len(rows)} in {len({r[0] for r in rows})} files; holding a mapped word (code-kind aside): {len(with_words)}")
    for (kind, t, o), n in by_kind.most_common():
        print(f"  {kind}: tool {t} / oracle {o}: {n}")
    for r in with_words[:20]:
        print(f"  WORDS {r[0]}:{r[1]} {r[2]} tool={r[3]} oracle={r[4]} [{r[5]}] {r[6][:100]}")
    return 1 if with_words else 0


if __name__ == "__main__":
    sys.exit(main())

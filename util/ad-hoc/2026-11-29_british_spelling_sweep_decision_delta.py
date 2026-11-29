#!/usr/bin/env python3
"""
List every hit whose decision differs between two versions of the British-spelling sweep tool.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-11-29
Status: ad-hoc — investigation (read-only: imports both tool versions, changes no document)
Retire when: RETAINED — ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-28_british_spelling_sweep.py (the 2026-11-29 hole fixes this was written to review)

Both versions classify the same tracked Markdown files (the in-scope ones for --include, none of notes/releases/ or
papers/), and each hit, keyed by (path, line, column, word), gets each version's rule decision. No --decisions file
is applied: the point is what the RULES changed. A hit only one version reports (the new one splits on more
contexts, never on fewer words) is listed too. Every changed hit is a reader's to check: old convert -> new keep is a
false conversion the fixes prevent or a new miss; old keep -> new convert is a miss now caught or a new false
conversion.

Either version may have either API, told apart by whether the module defines `Hit`: the 2026-11-28 one
(classify_lines yields 5-tuples; rule_decision takes the line), or the 2026-11-29 one (classify_lines yields Hit
tuples, and rule_decision reads the block and the quotation's source: Corpus, with --sibling-root checkouts). Both
versions read the same Corpus, so a changed decision is the rules' and the layout's, never the sources'.

Usage:
    python3 util/ad-hoc/2026-11-29_british_spelling_sweep_decision_delta.py --old OLD.py --new NEW.py \
        --gb-dict PATH --out DIR --include P [...] [--sibling-root DIR ...]
Writes DIR/delta.tsv and prints a summary. Exit 0, or 2 on a usage error.
"""

from __future__ import annotations

import argparse
import collections
import importlib.util
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def old_decisions(tool, mapping, path: str, lines: list[str]) -> dict:
    out = {}
    for idx, start, word, _american, ctx in tool.classify_lines(lines, mapping):
        decision, reason = tool.rule_decision(ctx, word, lines[idx], start)
        out[(path, idx + 1, start + 1, word)] = (ctx, decision, reason)
    return out


def new_decisions(tool, mapping, corpus, sources: dict, path: str, lines: list[str]) -> dict:
    out = {}
    for hit in tool.classify_lines(lines, mapping, corpus):
        source, hint = tool.quote_source(corpus, sources, hit)
        decision, reason = tool.rule_decision(hit.ctx, hit.word, lines[hit.idx], hit.start, hit.para, hit.para_start, source, hint)
        detail = hit.detail.replace("\n", " ").replace("\t", " ")[:200]
        out[(path, hit.idx + 1, hit.start + 1, hit.word)] = (hit.ctx, decision, f"{reason}{' | ' + detail if detail else ''}")
    return out


def decisions_of(tool, mapping, corpus, sources: dict, path: str, lines: list[str]) -> dict:
    """The tool's rule decision for every hit, through whichever API it has (see the module docstring)."""
    if hasattr(tool, "Hit"):
        return new_decisions(tool, mapping, corpus, sources, path, lines)
    return old_decisions(tool, mapping, path, lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0].strip())
    parser.add_argument("--old", type=Path, required=True, help="the earlier tool version (a copy of the file)")
    parser.add_argument("--new", type=Path, required=True, help="the later tool version")
    parser.add_argument("--gb-dict", type=Path, required=True, help="codespell's dictionary_en-GB_to_en-US.txt")
    parser.add_argument("--out", type=Path, required=True, help="report directory (under the repo's tmp/)")
    parser.add_argument("--include", action="append", default=[], help="path prefix in scope (repeatable)")
    parser.add_argument("--sibling-root", type=Path, action="append", default=[], help="a checkout the new tool may read quotation sources from")
    args = parser.parse_args(argv)
    if not args.gb_dict.is_file() or not args.include:
        print("ERROR: needs an existing --gb-dict and at least one --include", file=sys.stderr)
        return 2
    old, new = load(args.old, "sweep_old"), load(args.new, "sweep_new")
    mapping = new.load_mapping(args.gb_dict)
    files, _links = new.tracked_markdown(REPO)
    scope = [p for p in files if new.in_scope(p, args.include)]
    corpus = new.Corpus(REPO, [p.resolve() for p in args.sibling_root])
    sources: dict = {}
    rows = []
    transitions: collections.Counter = collections.Counter()
    for path in scope:
        with (REPO / path).open(encoding="utf-8", newline="") as fh:
            lines = fh.read().split("\n")
        a = decisions_of(old, mapping, corpus, sources, path, lines)
        b = decisions_of(new, mapping, corpus, sources, path, lines)
        for key in sorted(set(a) | set(b), key=lambda k: (k[1], k[2])):
            before, after = a.get(key, ("-", "absent", "")), b.get(key, ("-", "absent", ""))
            if before[1] != after[1]:
                transitions[(before[1], after[1])] += 1
                rows.append((*key, *before, *after, lines[key[1] - 1].strip()[:240].replace("\t", " ")))
    args.out.mkdir(parents=True, exist_ok=True)
    with (args.out / "delta.tsv").open("w", encoding="utf-8") as fh:
        fh.write("path\tline\tcol\tword\told_ctx\told_decision\told_reason\tnew_ctx\tnew_decision\tnew_reason\ttext\n")
        for row in rows:
            fh.write("\t".join(str(c) for c in row) + "\n")
    print(f"in-scope files {len(scope)}; changed decisions {len(rows)}; sources: {corpus.stats()}")
    for (x, y), n in transitions.most_common():
        print(f"  {x} -> {y}: {n}")
    by_reason = collections.Counter((r[8], r[9].split(" | ")[0][:70]) for r in rows)
    for (decision, reason), n in by_reason.most_common(40):
        print(f"  now {decision}: {reason}: {n}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

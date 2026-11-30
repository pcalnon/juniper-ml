#!/usr/bin/env python3
"""
Census of the shapes the British-spelling sweep tool still misreads, on the tree as it stands.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-11-30
Status: ad-hoc — investigation (read-only)
Retire when: RETAINED — ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-28_british_spelling_sweep.py (its docstring's "Still open" list, from part 3's third
         review); juniper-ml#2718 (part 3, whose PR body cites this census: none changed a decision on 2026-11-29)

Each candidate is printed for a reader, who judges whether the rules read it right:

  A  a cancel word literal_cancel keeps whose block also holds success, failure or neutral (a list walk may have
     crossed into a neighboring clause)
  B  a cancel word written as a tally: "cancelled: 3", "cancelled=3", "cancelled (3)"
  C  status / conclusion / result / state / outcome in the 64 characters before a kept cancel word (a field word
     that may be an English noun)
  D  a hit in a --plain-text document on a line that starts with "|" (laid out as a table row)
  E  a quoted hit whose quotation source is an agent-written .json or .txt file under reports/ or prompts/

Usage:
    python3 util/ad-hoc/2026-11-30_british_spelling_sweep_open_shapes_census.py --gb-dict PATH --include P [...] \
        [--sibling-root DIR ...] [--plain-text PATH ...]
"""

from __future__ import annotations

import argparse
import importlib.util
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
TOOL = REPO / "util" / "ad-hoc" / "2026-11-28_british_spelling_sweep.py"
STATE = re.compile(r"\b(success|failure|neutral)\b", re.I)
TALLY = re.compile(r"\A\s*(?:[:=]\s*\d|\(\s*\d)")
FIELD = re.compile(r"\b(status|conclusion|result|state|outcome)\b", re.I)
AGENT_DATA = re.compile(r"(reports|prompts)/.*\.(json|txt)\Z")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0].strip())
    ap.add_argument("--gb-dict", type=Path, required=True)
    ap.add_argument("--include", action="append", required=True, help="path prefix in scope (repeatable)")
    ap.add_argument("--sibling-root", type=Path, action="append", default=[])
    ap.add_argument("--plain-text", action="append", default=[])
    args = ap.parse_args(argv)
    spec = importlib.util.spec_from_file_location("british_spelling_sweep", TOOL)
    tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)
    mapping = tool.load_mapping(args.gb_dict)
    files, _links = tool.tracked_markdown(REPO)
    scope = [p for p in files if tool.in_scope(p, args.include)] + list(args.plain_text)
    corpus = tool.Corpus(REPO, [p.resolve() for p in args.sibling_root])
    sources: dict = {}
    found: dict[str, list[str]] = {key: [] for key in "ABCDE"}
    for path in scope:
        with (REPO / path).open(encoding="utf-8", newline="") as fh:
            lines = fh.read().split("\n")
        for hit in tool.classify_lines(lines, mapping, corpus):
            source, hint = tool.quote_source(corpus, sources, hit)
            line = lines[hit.idx]
            decision, _reason = tool.rule_decision(hit.ctx, hit.word, line, hit.start, hit.para, hit.para_start, source, hint)
            where = f"{path}:{hit.idx + 1} {hit.word} [{hit.ctx}] {decision}"
            text, pos = (line, hit.start) if hit.para is None else (hit.para, hit.para_start)
            if hit.word.lower() in tool.CANCEL_WORDS and hit.ctx in ("prose", "quoted", "word-review", "heading"):
                kept_literal = decision == "keep" and not hit.word.isupper() and tool.literal_cancel(text, pos, hit.word)
                if kept_literal and STATE.search(text):
                    found["A"].append(f"{where} | {text[max(0, pos - 90):pos + 60]!r}")
                if TALLY.match(line[hit.start + len(hit.word):]):
                    found["B"].append(f"{where} | {line[max(0, hit.start - 60):hit.start + 40]!r}")
                if kept_literal and FIELD.search(text[max(0, pos - 64):pos]):
                    found["C"].append(f"{where} | {text[max(0, pos - 70):pos + 30]!r}")
            if path in args.plain_text and line.lstrip().startswith("|"):
                found["D"].append(f"{where} | {line[:120]!r}")
            if hit.ctx == "quoted" and source and AGENT_DATA.match(str(source)):
                found["E"].append(f"{where} | source {source}")
    print(f"files examined: {len(scope)}")
    for key, rows in found.items():
        print(f"== {key}: {len(rows)}")
        for row in rows[:40]:
            print("  ", row[:330])
    return 0


if __name__ == "__main__":
    sys.exit(main())

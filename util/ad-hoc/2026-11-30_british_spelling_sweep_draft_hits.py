#!/usr/bin/env python3
"""
Run the British-spelling sweep's classifier and rules over one Markdown draft that is not tracked yet.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-11-30
Status: ad-hoc — investigation (read-only)
Retire when: RETAINED — ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-28_british_spelling_sweep.py; the sweep's part-4 handoff
         (prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-30_american-spelling-sweep-part-3-landed-part-4-next.md),
         checked with it before landing

A new document headed for an area the sweep has yet to cover (a handoff in prompts/) should add no convert and no
UNDECIDED hit: write its British examples in code spans. This prints every hit with its rule decision.

Usage:
    python3 util/ad-hoc/2026-11-30_british_spelling_sweep_draft_hits.py GB_DICT DRAFT.md
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
TOOL = REPO / "util" / "ad-hoc" / "2026-11-28_british_spelling_sweep.py"


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__.split("Usage:")[1].strip(), file=sys.stderr)
        return 2
    spec = importlib.util.spec_from_file_location("british_spelling_sweep", TOOL)
    tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)
    mapping = tool.load_mapping(Path(argv[0]))
    lines = Path(argv[1]).read_text(encoding="utf-8").split("\n")
    corpus = tool.Corpus(REPO, [])
    sources: dict = {}
    counts = {"convert": 0, "keep": 0, "undecided": 0}
    for hit in tool.classify_lines(lines, mapping, corpus):
        source, hint = tool.quote_source(corpus, sources, hit)
        decision, reason = tool.rule_decision(hit.ctx, hit.word, lines[hit.idx], hit.start, hit.para, hit.para_start, source, hint)
        counts["undecided" if reason.startswith(tool.UNDECIDED) else decision] += 1
        print(f"L{hit.idx + 1} {hit.word} [{hit.ctx}] {decision}: {reason[:100]}")
    print(f"hits: {sum(counts.values())} {counts}")
    return 0 if counts["convert"] == 0 and counts["undecided"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

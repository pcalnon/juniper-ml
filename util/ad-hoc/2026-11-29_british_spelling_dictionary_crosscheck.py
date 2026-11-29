#!/usr/bin/env python3
"""
List prose words that an American dictionary rejects and a British one accepts: forms the sweep's word list lacks.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-11-29
Status: ad-hoc — investigation (read-only: imports the sweep tool, runs enchant-2, changes no document)
Retire when: RETAINED — ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-28_british_spelling_sweep.py (its suspects pass, which this complements); part 2's
         misses review, which found 12 forms the word list lacked by this cross-check
         (prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-29_american-spelling-sweep-part-2-landed-parts-3-4-next.md)

The sweep's suspects pass matches British-looking endings, and so is blind to any form outside them (greying,
catalogued, misspelt, maths). This reads every PROSE word of the in-scope tracked Markdown the way the sweep does
(suspects_in: outside fences, indented code, front matter, code spans, link targets, tags and HTML comments), drops
the words the sweep already maps, and asks enchant-2 twice: which words en_US rejects, then which of those a British
dictionary (en_GB-ise, en_GB-ize and en_GB) accepts. What is left is a British candidate for a reader to judge; a
proper name or a word no dictionary knows never shows up, since en_GB must accept it.

Usage:
    python3 util/ad-hoc/2026-11-29_british_spelling_dictionary_crosscheck.py --gb-dict PATH --out DIR --include P [...]
Writes DIR/crosscheck.tsv (word, count, files, example file) and prints the candidates. Exit 0, 2 on a usage error.
"""

from __future__ import annotations

import argparse
import collections
import importlib.util
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
TOOL = Path(__file__).resolve().parent / "2026-11-28_british_spelling_sweep.py"
BRITISH = ("en_GB-ise", "en_GB-ize", "en_GB")


def load_tool():
    spec = importlib.util.spec_from_file_location("british_spelling_sweep", TOOL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def rejected(words: list[str], dictionary: str) -> set[str]:
    """The words enchant-2's `dictionary` rejects (enchant-2 -l lists the misspelled words of its input)."""
    proc = subprocess.run(["enchant-2", "-l", "-d", dictionary], input="\n".join(words) + "\n", capture_output=True, text=True, check=True)
    return {w.strip() for w in proc.stdout.split("\n") if w.strip()}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0].strip())
    parser.add_argument("--gb-dict", type=Path, required=True, help="codespell's dictionary_en-GB_to_en-US.txt")
    parser.add_argument("--out", type=Path, required=True, help="report directory (under the repo's tmp/)")
    parser.add_argument("--include", action="append", default=[], help="path prefix in scope (repeatable)")
    args = parser.parse_args(argv)
    if not args.gb_dict.is_file() or not args.include:
        print("ERROR: needs an existing --gb-dict and at least one --include", file=sys.stderr)
        return 2
    if shutil.which("enchant-2") is None:
        print("ERROR: needs enchant-2 with the aspell en_US and en_GB dictionaries", file=sys.stderr)
        return 2
    tool = load_tool()
    mapping = tool.load_mapping(args.gb_dict)
    files, _links = tool.tracked_markdown(REPO)
    scope = [p for p in files if tool.in_scope(p, args.include)]
    counts: collections.Counter = collections.Counter()
    where: dict[str, set] = collections.defaultdict(set)
    for path in scope:
        with (REPO / path).open(encoding="utf-8", newline="") as fh:
            text = fh.read()
        words: collections.Counter = collections.Counter()
        tool.suspects_in(text, mapping, words)
        for w, n in words.items():
            if len(w) >= 4 and w not in mapping:
                counts[w] += n
                where[w].add(path)
    vocabulary = sorted(counts)
    not_us = rejected(vocabulary, "en_US")
    british = set()
    for dictionary in BRITISH:
        british |= set(not_us) - rejected(sorted(not_us), dictionary)
    rows = sorted(british, key=lambda w: (-counts[w], w))
    args.out.mkdir(parents=True, exist_ok=True)
    with (args.out / "crosscheck.tsv").open("w", encoding="utf-8") as fh:
        fh.write("word\tcount\tfiles\texample_file\n")
        for w in rows:
            fh.write(f"{w}\t{counts[w]}\t{len(where[w])}\t{sorted(where[w])[0]}\n")
    print(f"in-scope files {len(scope)}; distinct prose words {len(vocabulary)}; en_US rejects {len(not_us)}; a British dictionary accepts {len(rows)} of those")
    print(", ".join(f"{w} {counts[w]}" for w in rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())

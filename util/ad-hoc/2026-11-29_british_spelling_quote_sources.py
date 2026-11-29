#!/usr/bin/env python3
"""
For each UNDECIDED quotation in a sweep review.tsv, list every file that holds its text: the reader's source hunt.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-11-29
Status: ad-hoc — investigation (read-only: reads the review, this checkout and the sibling checkouts)
Retire when: RETAINED — ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-28_british_spelling_sweep.py (its apply writes the review.tsv this reads; its Corpus
         is the stricter, automatic form of this search)

The sweep keeps a quotation outright only when a code file holds it (Corpus.find); every other one is UNDECIDED and a
reader decides it. This searches wider than Corpus does, because a reader needs to see everything: every tracked
file of this checkout (its Markdown and util/ad-hoc/ scripts included) and every text file of each --sibling-root
checkout, each normalized the way the sweep normalizes sources (emphasis and backtick markers dropped, whitespace
collapsed, a code line's leading comment marker dropped). The quoting file itself is left out of its own list.

Usage:
    python3 util/ad-hoc/2026-11-29_british_spelling_quote_sources.py --review DIR/review.tsv --out TSV \
        [--sibling-root DIR ...]
Writes TSV (path, line, word, occurrence, quotation, sources) and prints it compactly. Exit 0, or 2 on a usage error.
"""

from __future__ import annotations

import argparse
import importlib.util
import os
import subprocess  # nosec B404 - git ls-files, fixed argv
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
TOOL = Path(__file__).resolve().parent / "2026-11-28_british_spelling_sweep.py"


def load_tool():
    spec = importlib.util.spec_from_file_location("british_spelling_sweep", TOOL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def texts(tool, sibling_roots: list[Path]):
    """(label, normalized text) for every tracked file here and every text file in each sibling checkout."""
    out = subprocess.run(["git", "ls-files", "-z"], cwd=REPO, check=True, capture_output=True).stdout  # nosec B603 B607
    for path in out.decode("utf-8").split("\0"):
        if not path or "tmp" in path.split("/")[:-1]:
            continue
        text = tool.read_source(REPO / path)
        if text is not None:
            yield f"juniper-ml:{path}", tool.normalize_source(text, code=not path.endswith((".md", ".markdown")))
    skip = tool.SKIP_DIRS - {"ad-hoc"}
    for root in sibling_roots:
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d not in skip]
            for name in filenames:
                p = Path(dirpath) / name
                if p.suffix in tool.SOURCE_SUFFIXES or name in tool.SOURCE_NAMES:
                    text = tool.read_source(p)
                    if text is not None:
                        yield f"{root.name}:{p.relative_to(root)}", tool.normalize_source(text, code=p.suffix not in (".md", ".markdown"))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0].strip())
    parser.add_argument("--review", type=Path, required=True, help="a review.tsv written by the sweep's apply")
    parser.add_argument("--out", type=Path, required=True, help="TSV to write (under the repo's tmp/)")
    parser.add_argument("--sibling-root", type=Path, action="append", default=[], help="another checkout to read")
    args = parser.parse_args(argv)
    if not args.review.is_file():
        print(f"ERROR: no review at {args.review}", file=sys.stderr)
        return 2
    tool = load_tool()
    rows = []
    with args.review.open(encoding="utf-8") as fh:
        header = fh.readline().rstrip("\n").split("\t")
        col = {name: i for i, name in enumerate(header)}
        for raw in fh:
            c = raw.rstrip("\n").split("\t")
            if c[col["context"]] == "quoted" and c[col["reason"]].startswith(tool.UNDECIDED):
                rows.append((c[col["path"]], c[col["line"]], c[col["word"]], c[col["occurrence"]], c[col["detail"]]))
    needles = {r[4]: tool.normalize_source(r[4]).strip() for r in rows}
    found: dict[str, list[str]] = {q: [] for q in needles}
    for label, text in texts(tool, [p.resolve() for p in args.sibling_root]):
        for q, n in needles.items():
            if n and n in text:
                found[q].append(label)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8") as fh:
        fh.write("path\tline\tword\toccurrence\tquotation\tsources\n")
        for n, (path, line, word, occurrence, quote) in enumerate(rows, 1):
            sources = [s for s in found[quote] if s != f"juniper-ml:{path}"]
            fh.write(f"{path}\t{line}\t{word}\t{occurrence}\t{quote}\t{' '.join(sources)}\n")
            shown = ", ".join(sources[:4]) + (f" (+{len(sources) - 4})" if len(sources) > 4 else "")
            print(f"{n}. {path}:{line} {word}#{occurrence} [{quote[:90]}] <- {shown or 'NONE'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

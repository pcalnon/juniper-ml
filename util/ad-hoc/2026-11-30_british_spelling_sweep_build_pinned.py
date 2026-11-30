#!/usr/bin/env python3
"""
Build the British-spelling sweep's list of pinned documents: those whose exact bytes another tracked file records.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-11-30
Status: ad-hoc — investigation (read-only over the tree; writes only OUT_TSV)
Retire when: RETAINED — ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-28_british_spelling_sweep.py (hash_pins, pin_digests, --pinned);
         util/ad-hoc/2026-11-29_british_spelling_sweep_pinned.tsv (the list it built for parts 3 and 4, juniper-ml#2718)

The Overtoad ruled on 2026-11-29 that a pinned document stays byte-identical. Every tracked Markdown and .txt
document under the named areas that holds a mapped British word is hashed, and those whose sha256 another tracked
file records (in full, or as a prefix of 8 or more hex digits, in either case, of four text forms: hash_pins) are
listed with the records that pin them.

Run it on the UNCONVERTED tree: a list built after a conversion holds the wrong digests and finds nothing.

Usage:
    python3 util/ad-hoc/2026-11-30_british_spelling_sweep_build_pinned.py GB_DICT OUT_TSV [AREA ...]
AREA defaults to reports and prompts. Prints the count by kind.
"""

from __future__ import annotations

import collections
import importlib.util
import subprocess  # nosec B404 - git ls-files only
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
TOOL = REPO / "util" / "ad-hoc" / "2026-11-28_british_spelling_sweep.py"


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__.split("Usage:")[1].strip(), file=sys.stderr)
        return 2
    gb_dict, out_tsv, areas = Path(argv[0]), Path(argv[1]), argv[2:] or ["reports", "prompts"]
    spec = importlib.util.spec_from_file_location("british_spelling_sweep", TOOL)
    tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)
    mapping = tool.load_mapping(gb_dict)
    listed = subprocess.run(["git", "-C", str(REPO), "ls-files", "-z", "--", *areas], capture_output=True, check=True).stdout  # nosec B603 B607
    texts = {}
    for name in listed.decode("utf-8").split("\0"):
        path = REPO / name
        if not name.endswith((".md", ".txt")) or not path.is_file() or path.is_symlink() or "tmp" in Path(name).parts[:-1]:
            continue
        with path.open(encoding="utf-8", newline="") as fh:
            text = fh.read()
        if any(word.lower() in mapping for word in tool.WORD_RE.findall(text)):
            texts[name] = text
    pins = tool.hash_pins(REPO, texts)
    with out_tsv.open("w", encoding="utf-8") as fh:
        fh.write("# Documents the British-spelling sweep leaves byte-identical: their exact bytes are pinned elsewhere, and\n")
        fh.write("# converting them would break the record (the Overtoad's ruling of 2026-11-29). Built by\n")
        fh.write("# util/ad-hoc/2026-11-30_british_spelling_sweep_build_pinned.py over: " + " ".join(areas) + "\n")
        fh.write("path\tpinned_by\n")
        for name in sorted(pins):
            holders = pins[name]
            more = f" (+{len(holders) - 3} more)" if len(holders) > 3 else ""
            fh.write(f"{name}\tsha256 recorded in {', '.join(holders[:3])}{more}\n")
    kinds = collections.Counter(f"{name.split('/')[0]} {Path(name).suffix}" for name in pins)
    print(f"documents with a mapped word: {len(texts)}; pinned: {len(pins)} {dict(sorted(kinds.items()))}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

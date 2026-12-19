#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 6, Lane 16P-R6B (adversarial on round 5's changes, the provenance refs, the trio and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p04_unresolved_ctx.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R6B probe p04: for each token that resolves in neither juniper-ml nor canopy, print
its first citation in the ledger (or the first file citing it) with 110 characters each side,
so each can be classified by hand (another repo's commit, a uuid, a hash, turing's freeze...).
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
EXT = ROOT / "ext"
FILEMAP = {"ledger": "ledger.md", "matrix": "matrix.md", "parent": "parent.md", "h1025": "h1025.md",
           "h1021": "h1021.md", "r4h": "r4h.md", "index": "index.md", "prdraft": "prdraft.md"}
SKIP = set("c626e847 190c896c 566cb72a c741351c 10194b8c 369863cf a77c1c54 68278cf9 f5ebf4e7 6f933d07 f65541a5 71417d33".split())

with open(OUT / "p02_classes.tsv", encoding="utf-8") as fh:
    resolved = {r[0] for r in csv.reader(fh, delimiter="\t")}
texts = {}
for k, v in FILEMAP.items():
    with open(EXT / v, encoding="utf-8") as fh:
        texts[k] = fh.read().split("\n")
with open(OUT / "p01_tokens.tsv", encoding="utf-8") as fh:
    for ln in fh:
        t, n, c = ln.rstrip("\n").split("\t")
        if t in resolved or t in SKIP:
            continue
        cites = c.split(",")
        led = [x for x in cites if x.startswith("ledger:")]
        first = led[0] if led else cites[0]
        f, lno = first.split(":")
        line = texts[f][int(lno) - 1]
        i = line.find(t)
        lo, hi = max(0, i - 110), min(len(line), i + len(t) + 110)
        print(f"{t} [{first}] …{line[lo:hi]}…")

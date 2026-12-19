#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 6, Lane 16P-R6B (adversarial on round 5's changes, the provenance refs, the trio and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p01_hex_tokens.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R6B probe p01: every hex token (7-40 chars) in the ledger, the matrix and the
handoffs at 78e5fd8f, with the files and lines that cite each.

Input: the extractions under ../ext/. Output: ../out/p01_tokens.tsv (token, n_cites, cites),
and ../out/p01_candidates.txt (one token per line), for git to resolve.
A token must contain at least one digit and one letter a-f, and stand alone (no [0-9a-zA-Z_]
on either side), to drop words like 'deadbeef' or plain numbers.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXT = HERE.parent / "ext"
OUT = HERE.parent / "out"
OUT.mkdir(exist_ok=True)

FILES = {
    "ledger": EXT / "ledger.md",
    "matrix": EXT / "matrix.md",
    "parent": EXT / "parent.md",
    "h1025": EXT / "h1025.md",
    "h1021": EXT / "h1021.md",
    "r4h": EXT / "r4h.md",
    "index": EXT / "index.md",
    "prdraft": EXT / "prdraft.md",
}
TOK = re.compile(r"(?<![0-9A-Za-z_])([0-9a-f]{7,40})(?![0-9A-Za-z_])")

cites = {}
for label, path in FILES.items():
    with open(path, encoding="utf-8") as fh:
        for lineno, line in enumerate(fh, 1):
            for m in TOK.finditer(line):
                t = m.group(1)
                if not re.search(r"[0-9]", t) or not re.search(r"[a-f]", t):
                    continue
                cites.setdefault(t, []).append(f"{label}:{lineno}")

with open(OUT / "p01_tokens.tsv", "w", encoding="utf-8") as fh:
    for t in sorted(cites):
        fh.write(f"{t}\t{len(cites[t])}\t{','.join(cites[t])}\n")
with open(OUT / "p01_candidates.txt", "w", encoding="utf-8") as fh:
    for t in sorted(cites):
        fh.write(t + "\n")
by_file = {}
for t, cs in cites.items():
    for c in cs:
        by_file.setdefault(c.split(":")[0], set()).add(t)
print("distinct tokens:", len(cites))
for k in FILES:
    print(f"  {k}: {len(by_file.get(k, ()))}")
sys.exit(0)

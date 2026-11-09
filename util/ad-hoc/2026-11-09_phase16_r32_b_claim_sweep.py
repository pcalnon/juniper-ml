#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32B (adversarial on round 31's changes: the bounding and the dating, the count #2360 owes, O13 and the 14:25Z pull, the trio route, the G5 account, the banners and r31f, and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'claim_sweep.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R32B: sweep extracted copies for claim classes that may have moved since the freeze.

For each file and each class, print the matching line numbers with a 200-character excerpt. For the ledger, each hit
is tagged with the section it falls in: `P16-REC` (Phase 16's Consensus record, a dated record), `P16-LIVE` (the rest of
Phase 16), or `OTHER` (another phase).

Usage: python3 claim_sweep.py <out_file> <ledger> <file> [<file> ...]
"""
import re
import sys
from pathlib import Path

CLASSES = {
    "main_head": r"05f534b4|`main` (is|at|stands|holds)|main's head|`main`'s head|origin/main` (is|at|holds)",
    "fetches": r"fetched|fetch(es)? (to|of|since)|14:42:40Z",
    "open_prs": r"open PRs|PRs? (are|is) open|#2522|#2523|#2514|juniper-ml#2522|juniper-ml#2523|juniper-ml#2514",
    "2360_state": r"DIRTY|0b256139|armed",
    "count": r"\b234\b|\b232\b|full ordered list",
    "primaries": r"63a2f3d7|4f04fc8d|f3dfee8c|c4245a33|53b948d8",
    "ml_branch": r"c6bdfd16|feat/article-draft|8d73d441|4827ef20|a6a5c5f2",
    "rereads": r"14:46:58Z|15:29:12Z|re-read",
}


def ledger_section(lines):
    tags = []
    cur = "OTHER"
    in16 = False
    for s in lines:
        if s.startswith("## "):
            in16 = s.startswith("## Phase 16 ")
            cur = "P16-LIVE" if in16 else "OTHER"
        elif in16 and s.startswith("### "):
            cur = "P16-REC" if s.startswith("### Consensus record") else "P16-LIVE"
        tags.append(cur)
    return tags


out = sys.argv[1]
ledger = sys.argv[2]
files = sys.argv[2:]
res = []
for f in files:
    lines = Path(f).read_text(encoding="utf-8").splitlines()
    tags = ledger_section(lines) if f == ledger else ["-"] * len(lines)
    for cname, pat in CLASSES.items():
        rx = re.compile(pat)
        hits = [(i + 1, tags[i], s) for i, s in enumerate(lines) if rx.search(s)]
        if f == ledger:
            hits = [h for h in hits if h[1] != "OTHER"]
        res.append(f"== {Path(f).name} :: {cname} :: {len(hits)} hits")
        for n, t, s in hits:
            res.append(f"  {n} [{t}] {s.strip()[:200]}")
Path(out).write_text("\n".join(res) + "\n", encoding="utf-8")
print(f"wrote {out}: {len(res)} lines")

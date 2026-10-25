#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4B (adversarial on round 3's changes, the provenance refs and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p02_landing_sim.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4B probe 02: simulate util/ad-hoc/2026-09-24_push_phase9_signed_groups.py's packing on the branch.

Inputs (plain git output saved to freeze/):
  branch_name_status.txt  git diff --name-status f694a450 45f3281f
  lstree_45f3.txt         git ls-tree -r -l 45f3281f
  lstree_f694.txt         git ls-tree -r -l f694a450
Prints: total bytes, the ledger's size at both commits, the largest non-ledger files, the group count and largest
group the tool's pack() would make (path order, <= 250,000 bytes, the ledger alone last), and any LFS-pattern file.
"""
import fnmatch
import sys
from pathlib import Path

D = Path(sys.argv[1]) / "freeze"
LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"


def sizes(p):
    out = {}
    for ln in (D / p).read_text(encoding="utf-8").splitlines():
        meta, path = ln.split("\t", 1)
        parts = meta.split()
        out[path] = int(parts[3]) if parts[3] != "-" else 0
    return out


s45 = sizes("lstree_45f3.txt")
s69 = sizes("lstree_f694.txt")
st = [ln.split("\t") for ln in (D / "branch_name_status.txt").read_text(encoding="utf-8").splitlines() if ln]
files = [s[1] for s in st]
print("files:", len(files), "statuses:", sorted({s[0] for s in st}))
tot = sum(s45[f] for f in files)
print("total bytes at 45f3281f:", tot)
print("ledger bytes: f694a450", s69[LEDGER], "-> 45f3281f", s45[LEDGER], "; base64 ~", int(s45[LEDGER] * 4 / 3))
big = sorted(((s45[f], f) for f in files if f != LEDGER), reverse=True)[:8]
for n, f in big:
    print(f"  {n:>9d}  {f}")
# pack() exactly as the tool does
max_bytes = 250_000
rest = sorted(f for f in files if f != LEDGER)
groups, cur, size = [], [], 0
for f in rest:
    n = s45[f]
    if cur and size + n > max_bytes:
        groups.append(cur)
        cur, size = [], 0
    cur.append(f)
    size += n
if cur:
    groups.append(cur)
groups.append([LEDGER])
gs = [sum(s45[f] for f in g) for g in groups]
print("groups:", len(groups), "largest non-ledger group bytes:", max(gs[:-1]), "files in largest:", len(groups[gs.index(max(gs[:-1]))]))
over = [(i + 1, b) for i, b in enumerate(gs[:-1]) if b > max_bytes]
print("non-ledger groups over max_bytes (a single file larger than the cap):", over)
pats = [ln.split()[0] for ln in (D / "gitattributes.txt").read_text().splitlines() if "filter=lfs" in ln and not ln.startswith("#")]
lfs = [f for f in files if any(fnmatch.fnmatch(Path(f).name, p) for p in pats)]
print("LFS-pattern files on the branch:", lfs)

#!/usr/bin/env python3
# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35B (adversarial on round 35's pre-launch pass and round 34's standing changes: the re-pointed cite and its like, the pre-launch conclusion, what the pass recorded, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing, the G-TMP step, step 2's pin, O13, C6, item 37, the recipe, the G5 account, whether round 34 got answered, its record and what lands next) (lane 'b').
# Its own probe, copied from the lane's scratch path 'fork1/f1_pack_sim.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F1 (Lane 16P-R35B): re-derive the landing's figures from git listings.

For each tag, reads ``ns_<tag>.txt`` (``git diff --name-status f694a450 <rev>``) and ``lstree_r_<tag>.txt``
(``git ls-tree -r -l <rev>``) beside this script. It applies the grouping of
``util/ad-hoc/2026-09-24_push_phase9_signed_groups.py``'s ``pack()`` (``:64-78``: the change's files but the
ledger, sorted by path, packed greedily into groups of at most 250,000 raw bytes, a group closed when the next
file would take it over; the ledger alone, last), and the script's REST calls as read from it and from
``util/push_signed_commit.py``: one to start (``:108``), six per group (``default_branch`` and ``branch_head``
in ``psc.main``, ``read_back``'s head and commit reads, then ``branch_head`` and ``parents_of`` in the
caller), one per path in ``read_back`` and one per path in the last step (``:142-151``). It also reports the
statuses (the script refuses anything but A and M, ``:98-102``), the modes, the ledger's raw size and its
base64 size.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
MAX = 250_000


def load(tag):
    status = []
    for ln in (HERE / f"ns_{tag}.txt").read_text().splitlines():
        if ln:
            status.append(ln.split("\t"))
    sizes, modes = {}, {}
    for ln in (HERE / f"lstree_r_{tag}.txt").read_text().splitlines():
        meta, path = ln.split("\t", 1)
        mode, typ, _sha, size = meta.split()
        if typ == "blob":
            sizes[path] = int(size)
            modes[path] = mode
    return status, sizes, modes


def pack(files, sizes):
    rest = sorted(f for f in files if f != LEDGER)
    groups, cur, size = [], [], 0
    for f in rest:
        n = sizes[f]
        if cur and size + n > MAX:
            groups.append(cur)
            cur, size = [], 0
        cur.append(f)
        size += n
    if cur:
        groups.append(cur)
    if LEDGER in files:
        groups.append([LEDGER])
    return groups


def main(tags):
    for tag in tags:
        status, sizes, modes = load(tag)
        kinds = {}
        for s in status:
            kinds[s[0]] = kinds.get(s[0], 0) + 1
        files = [s[1] for s in status]
        groups = pack(files, sizes)
        p, g = len(files), len(groups)
        calls = 1 + 6 * g + 2 * p
        led = sizes.get(LEDGER)
        enc = 4 * math.ceil(led / 3) if led else None
        mode_counts = {}
        for f in files:
            mode_counts[modes[f]] = mode_counts.get(modes[f], 0) + 1
        over = [(f, sizes[f]) for f in files if f != LEDGER and sizes[f] > MAX]
        print(f"{tag}: paths {p} {kinds} modes {mode_counts} groups {g} (non-ledger {g - 1}) REST {calls} = 1 + 6*{g} + 2*{p}; ledger {led} bytes, base64 {enc}")
        print(f"  largest non-ledger group {max(sum(sizes[f] for f in gr) for gr in groups[:-1])} bytes; files over {MAX} alone: {over[:5]}")
        print(f"  last two non-ledger groups: {len(groups[-3])} files {sum(sizes[f] for f in groups[-3])} bytes; {len(groups[-2])} files {sum(sizes[f] for f in groups[-2])} bytes")


if __name__ == "__main__":
    main(sys.argv[1:] or ["36ef", "4963", "1e5a", "57ab", "9645"])

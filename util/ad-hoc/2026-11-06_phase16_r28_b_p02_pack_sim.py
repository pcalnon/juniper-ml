#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 28, Lane 16P-R28B (adversarial on round 27's changes: O13 and C6 with the owner's answer of 2026-11-06, round 26's record as corrected, item 29's .sha time, the G5 account at 97, the banners, the records, the pre-freeze HEAD move and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p02_pack_sim.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed; renamed: sha -> _sha, typ -> _typ.
"""Lane 16P-R28B probe p02: simulate util/ad-hoc/2026-09-24_push_phase9_signed_groups.py's pack() on the
freeze's blob sizes (from `git ls-tree -r -l c5e1a1bb`) for the paths `git diff --name-status f694a450 c5e1a1bb`
lists, without reading the working tree or touching the network. Also checks modes and odd path characters.

Usage: python3 -I p02_pack_sim.py <lstree.txt> <branch_names.txt> [max_bytes]
"""
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"


def main():
    lstree, names = sys.argv[1], sys.argv[2]
    max_bytes = int(sys.argv[3]) if len(sys.argv) > 3 else 250_000
    size, mode = {}, {}
    for line in _p16_lines(lstree, encoding="utf-8"):
        meta, path = line.rstrip("\n").split("\t", 1)
        m, _typ, _sha, sz = meta.split()
        size[path] = int(sz) if sz != "-" else 0
        mode[path] = m
    status = [ln.rstrip("\n").split("\t") for ln in _p16_lines(names, encoding="utf-8") if ln.strip()]
    files = [s[1] for s in status]
    kinds = {}
    for s in status:
        kinds[s[0]] = kinds.get(s[0], 0) + 1
    rest = sorted(f for f in files if f != LEDGER)
    groups, cur, tot = [], [], 0
    for f in rest:
        n = size[f]
        if cur and tot + n > max_bytes:
            groups.append(cur)
            cur, tot = [], 0
        cur.append(f)
        tot += n
    if cur:
        groups.append(cur)
    if LEDGER in files:
        groups.append([LEDGER])
    print("paths", len(files), "kinds", kinds, "groups", len(groups))
    print("last group", groups[-1], size[groups[-1][0]])
    big = max(groups[:-1], key=lambda g: sum(size[f] for f in g))
    print("largest non-ledger group bytes", sum(size[f] for f in big), "files", len(big))
    over = [g for g in groups[:-1] if sum(size[f] for f in g) > max_bytes]
    print("non-ledger groups over max (single big file)", [(g[0], size[g[0]]) for g in over])
    modes = {}
    for f in files:
        modes[mode[f]] = modes.get(mode[f], 0) + 1
    print("modes", modes)
    odd = [f for f in files if any(c in f for c in ' \t"\\\n') or not f.isascii()]
    print("odd paths", odd[:5], len(odd))


if __name__ == "__main__":
    main()

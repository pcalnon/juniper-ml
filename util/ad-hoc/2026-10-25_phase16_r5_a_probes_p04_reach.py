#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 5, Lane 16P-R5A (replay and re-derivation of round 4's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p04_reach.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Classify the cited freezes by reachability from rev-list dumps.

Usage: p04_reach.py OUTDIR
Reads OUTDIR/{freezes20.txt, freezes20_catfile.txt, revlist_all.txt, revlist_all_minus2.txt, revlist_reflog.txt,
revlist_refsonly.txt (optional)}.
"""
import sys
from pathlib import Path


def load(p):
    return set(Path(p).read_text().split()) if Path(p).exists() else None


def main():
    d = Path(sys.argv[1])
    short = Path(d / "freezes20.txt").read_text().split()
    full = {}
    for line in Path(d / "freezes20_catfile.txt").read_text().splitlines():
        parts = line.split()
        if len(parts) == 3:
            full[parts[0][:8]] = parts[0]
    after = load(d / "revlist_all.txt")
    before = load(d / "revlist_all_minus2.txt")
    reflog = load(d / "revlist_reflog.txt")
    refsonly = load(d / "revlist_refsonly.txt")
    phase = {}
    for s in short[:5]:
        phase[s] = 10
    for s in short[5:11]:
        phase[s] = 11
    for s in short[11:13]:
        phase[s] = 12
    for s in short[13:17]:
        phase[s] = 13
    for s in short[17:]:
        phase[s] = 14
    print(f"{'sha':8} ph exists  all-before all-after refs-only reflog")
    for s in short:
        f = full.get(s)
        if not f:
            print(f"{s} {phase[s]:2} missing")
            continue
        print(f"{s} {phase[s]:2} yes     {str(f in before):10} {str(f in after):9} {str((f in refsonly) if refsonly is not None else '-'):9} {f in reflog}")
    extra = after - before
    print(f"\nadded by the two refs: {len(extra)}")
    for c in sorted(extra):
        print("  ", c[:12], "freeze" if c[:8] in full else "OTHER")
    print(f"\nreflog-only (in reflog, not in all-before): {len(reflog - before)}; not in all-after: {len(reflog - after)}")


if __name__ == "__main__":
    main()

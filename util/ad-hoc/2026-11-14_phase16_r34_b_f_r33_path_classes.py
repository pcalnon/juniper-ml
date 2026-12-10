#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_r33/path_classes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34B, fork f_r33: class the paths of a name-status listing (out/ns_<tag>.txt).

Usage: path_classes.py <tag> [--r33]
Prints counts by class for the whole PR (f694a450..<commit>) or, with --r33, for round 33's own change.
"""
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent


def cls(p):
    if p.startswith("util/ad-hoc/"):
        b = p.split("/", 2)[2]
        m = re.match(r"(\d{4}-\d{2}-\d{2})_phase16_r(\d+)_([a-z]+)_(.*)$", b)
        if m:
            ext = b.rsplit(".", 1)[-1]
            return f"adhoc phase16 r{int(m.group(2)):02d} lane {m.group(3)} .{ext}"
        if re.match(r"\d{4}-\d{2}-\d{2}_phase16_ledger_round\d+(_prelaunch)?_corrections\.py$", b):
            return "adhoc phase16 round pass"
        if re.match(r"2026-10-10_phase12_ledger_round\d+_corrections\.py$", b):
            return "adhoc 2026-10-10 phase12 pass"
        if re.match(r"2026-10-10_phase12_r\d+_", b):
            return "adhoc 2026-10-10 phase12 lane probe"
        if b.startswith("2026-10-26_phase16_orchestrator_"):
            return "adhoc orchestrator gate helper"
        return "adhoc other: " + b
    if p.startswith("prompts/thread-handoff_automated-prompts/"):
        b = p.rsplit("/", 1)[1]
        if re.match(r"HANDOFF_\d{4}-\d{2}-\d{2}_canopy-phase16-round\d+", b):
            return "handoff: phase16 round handoff"
        return "handoff other: " + b
    if p.startswith("reports/e2e-canopy-2026-09-02/consensus/"):
        b = p.rsplit("/", 1)[1]
        return "consensus: " + ("phase16" if "phase16" in b else "phase12 (2026-10-10)")
    if p.startswith("reports/e2e-canopy-2026-09-02/drafts/"):
        b = p.rsplit("/", 1)[1]
        if b.startswith("lane16P"):
            return "drafts: lane16P briefs"
        if b.startswith("lane12"):
            return "drafts: lane12 briefs (2026-10-10)"
        return "drafts other: " + b
    if p.startswith("reports/e2e-canopy-2026-09-02/pacer-merged-live/"):
        return "pacer-merged-live"
    if p.startswith("reports/e2e-canopy-2026-09-02/phase16-port/"):
        return "phase16-port"
    return "other: " + p


def main():
    tag = sys.argv[1]
    name = f"ns_{tag}.txt"
    rows = [ln.split("\t") for ln in (HERE / "out" / name).read_text().splitlines() if ln]
    c = Counter()
    st = Counter()
    for s, p in rows:
        k = cls(p)
        c[k] += 1
        st[(k, s)] += 1
    print(f"{name}: {len(rows)} paths")
    for k in sorted(c):
        parts = ", ".join(f"{s}:{st[(k, s)]}" for s in ("A", "M", "D") if st[(k, s)])
        print(f"  {c[k]:5d}  {k}  [{parts}]")
    return 0


if __name__ == "__main__":
    sys.exit(main())

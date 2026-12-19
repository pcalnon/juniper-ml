#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 14, Lane 16P-R14A (replay and re-derivation of round 13's pass, records, probes, the G5 tool's three new refusals and the archive of round 12's rebuild check) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p19_parent_widths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R14A p19: the parent handoff's prose line widths at c5bb0300 (ext/c5bb0300): how many lines exceed 120,
140 and 150 characters, and the widest, to judge "the parent is wrapped near 140 throughout"."""

from pathlib import Path

HERE = Path(__file__).resolve().parent
P = HERE / "ext" / "c5bb0300" / "prompts" / "thread-handoff_automated-prompts" / "HANDOFF_2026-10-03_canopy-consolidated.md"


def main():
    lines = P.read_text(encoding="utf-8").splitlines()
    code, prose = False, []
    for i, ln in enumerate(lines, 1):
        if ln.lstrip().startswith("```"):
            code = not code
            continue
        if code or ln.lstrip().startswith("|") or not ln.strip():
            continue
        prose.append((len(ln), i))
    widths = sorted(w for w, _ in prose)
    print(f"prose lines {len(prose)}; median {widths[len(widths) // 2]}; p90 {widths[int(len(widths) * 0.9)]}; max {widths[-1]}")
    for cut in (120, 140, 150, 160):
        print(f"  over {cut}: {sum(1 for w in widths if w > cut)}")


if __name__ == "__main__":
    main()

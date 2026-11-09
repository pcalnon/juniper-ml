# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_windows/unchanged_ends.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R33A windows fork: how many of each window's old lines come out unchanged at its two ends.

For every block of the built spec (tmp/phase16-round32/orch/r32_spec.txt, scratch copy), counts the leading and
trailing lines its new text shares with its old text, so a window's needless span (lines rewrapped back to themselves)
is visible.

Usage (from the lane's f_windows directory): python3 -B unchanged_ends.py
"""

import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("cw", HERE / "check_windows.py")
cw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cw)


def main():
    for k, p in enumerate(cw.parse_spec(), 1):
        old, new = p["old"], p["new"]
        lead = 0
        while lead < min(len(old), len(new)) and old[lead] == new[lead]:
            lead += 1
        trail = 0
        while trail < min(len(old), len(new)) - lead and old[-1 - trail] == new[-1 - trail]:
            trail += 1
        print(f"[{k}] {p['head'][1]:12s} old {len(old):3d} new {len(new):3d}: unchanged leading {lead}, trailing {trail}; rewritten old lines {len(old) - lead - trail}")


if __name__ == "__main__":
    main()

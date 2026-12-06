# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'sweep_view.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R33A: print the living-document matches of chosen classes from round 32's kept _final sweep outputs,
each as file:lines and the 160 characters around the match, to judge "finds no other".

Usage: python3 -B sweep_view.py <orch dir> <class> [<class> ...]
"""

import re
import sys
from pathlib import Path


def main():
    orch = Path(sys.argv[1])
    for cls in sys.argv[2:]:
        text = (orch / f"r32_para_sweep_{cls}_final.txt").read_text(encoding="utf-8")
        section = text.split("== handoffs")[0]
        lines = section.split("\n")
        head = lines[0]
        m0 = re.search(r"regex '(.*)': \d+ match", head) or re.search(r'regex "(.*)": \d+ match', head)
        rx = m0.group(1).encode().decode("unicode_escape")
        print(f"## {cls}: {head[:60]}…  regex {rx}")
        for ln in lines[1:]:
            if not ln.strip():
                continue
            loc, _, body = ln.partition(": …")
            m = re.search(rx, body)
            if m:
                a, b = max(0, m.start() - 90), min(len(body), m.end() + 70)
                print(f"  {loc.split('/')[-1][:60]}: …{body[a:b]}…")
            else:
                print(f"  {loc.split('/')[-1][:60]}: (no match in excerpt) {body[:120]}")


if __name__ == "__main__":
    main()

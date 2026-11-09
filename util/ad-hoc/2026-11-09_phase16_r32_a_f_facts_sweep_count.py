# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_facts/sweep_count.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Count the AskUserQuestion calls ("=== " headers) and questions ("Q[" lines) in an ask-sweep output, and print
each call's time, session and line, with its number of questions and headers (Lane 16P-R32A, f_facts).
No question or answer text is printed beyond the short header in brackets.

Usage: python3 -B sweep_count.py <sweep output> [...]
"""

import re
import sys
from pathlib import Path


def main():
    for p in sys.argv[1:]:
        calls = []
        for ln in Path(p).read_text(encoding="utf-8").splitlines():
            if ln.startswith("=== "):
                calls.append([ln[4:].strip(), []])
            else:
                m = re.match(r"\s+Q\[([^\]]*)\]", ln)
                if m and calls:
                    calls[-1][1].append(m.group(1))
        nq = sum(len(c[1]) for c in calls)
        print(f"{p}: calls {len(calls)}, questions {nq}")
        for head, qs in calls:
            print(f"   {head[:90]} | {len(qs)}: {', '.join(q[:24] for q in qs)}")


if __name__ == "__main__":
    main()

# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_probes/probe_counts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Count archived probes in an extracted util/ad-hoc/ (top level only) the way round 31 Lane 16P-R31A's fork did
(its f_facts/probe_counts.py): Phase 12 = names with "phase12" ending .py, less the "ledger_round" passes; Phase 16 =
names matching _phase16_r<N>_ ending .py; and the _phase16_r<N>_ .bash files. Also splits round 31's.

Usage: python3 -B probe_counts.py <util/ad-hoc dir> [<label>]
"""

import re
import sys
from pathlib import Path


def main():
    d = Path(sys.argv[1])
    names = sorted(p.name for p in d.iterdir() if p.is_file())
    p12 = [n for n in names if "phase12" in n and n.endswith(".py")]
    p12_passes = [n for n in p12 if "ledger_round" in n]
    p16 = [n for n in names if re.search(r"_phase16_r\d+_", n) and n.endswith(".py")]
    p16b = [n for n in names if re.search(r"_phase16_r\d+_", n) and n.endswith(".bash")]
    r31 = [n for n in p16 if "_phase16_r31_" in n]
    print(f"{sys.argv[2] if len(sys.argv) > 2 else d}: Phase 12 probes {len(p12) - len(p12_passes)} (phase12 .py {len(p12)}, passes {len(p12_passes)}); "
          f"Phase 16 .py {len(p16)}; total {len(p12) - len(p12_passes) + len(p16)}; .bash {len(p16b)} {[n[:40] for n in p16b]}")
    print(f"   round 31 .py: {len(r31)} (a {sum('_r31_a_' in n for n in r31)}, b {sum('_r31_b_' in n for n in r31)}, o {sum('_r31_o_' in n for n in r31)})")


if __name__ == "__main__":
    main()

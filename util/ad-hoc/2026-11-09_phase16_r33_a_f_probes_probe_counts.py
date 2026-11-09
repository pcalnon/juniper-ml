# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_probes/probe_counts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R33A (probes fork): count archived probes in a ``git ls-tree --name-only <rev> util/ad-hoc/`` listing the
way rounds 31's and 32's Lane A forks did (their ``f_*/probe_counts.py``): Phase 12 = names with "phase12" ending .py,
less the "ledger_round" passes; Phase 16 = names matching ``_phase16_r<N>_`` ending .py; and the ``_phase16_r<N>_``
.bash files. Also splits round 32's by lane. Usage:
    python3 -B probe_counts.py <listing> [<listing> ...]
"""

import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()



def main():
    for path in sys.argv[1:]:
        names = [ln.rsplit("/", 1)[-1] for ln in _p16_read(path, encoding="utf-8").splitlines() if ln.strip()]
        p12 = [n for n in names if "phase12" in n and n.endswith(".py")]
        p12_passes = [n for n in p12 if "ledger_round" in n]
        p16 = [n for n in names if re.search(r"_phase16_r\d+_", n) and n.endswith(".py")]
        p16b = [n for n in names if re.search(r"_phase16_r\d+_", n) and n.endswith(".bash")]
        r32 = [n for n in p16 if "_phase16_r32_" in n]
        print(f"{path}: Phase 12 probes {len(p12) - len(p12_passes)} (phase12 .py {len(p12)}, passes {len(p12_passes)}); "
              f"Phase 16 .py {len(p16)}; total {len(p12) - len(p12_passes) + len(p16)}; .bash {len(p16b)}")
        for n in p16b:
            print(f"   bash: {n}")
        print(f"   round 32 .py: {len(r32)} (a {sum('_r32_a_' in n for n in r32)}, b {sum('_r32_b_' in n for n in r32)}, o {sum('_r32_o_' in n for n in r32)})")
        passes16 = [n for n in names if "_phase16_ledger_round" in n]
        print(f"   phase16 ledger passes (not counted): {len(passes16)}")


if __name__ == "__main__":
    main()

# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f1/s/lane_o_sets.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F1 probe: compare lane o's archived names at a commit with the tools-run lists and the o/ directory.

Usage: python3 -B lane_o_sets.py <ad-hoc ls-tree list> <tools_run file> <fc_tools_run file> <round35 o dir>
Prints set sizes and differences of names only. Writes nothing.
"""

import re
import sys
from pathlib import Path

PFX = "util/ad-hoc/2026-11-15_phase16_r35_o_"


def names_from_run(p):
    out = {}
    for ln in Path(p).read_text(encoding="utf-8").splitlines():
        m = re.match(r"^(RAN|NEVER)\s+(\S+)", ln)
        if m:
            out[m.group(2)] = m.group(1)
    return out


def main():
    tree = [ln.strip() for ln in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines() if ln.strip()]
    arch = sorted(p[len(PFX):] for p in tree if p.startswith(PFX))
    fc = [n for n in arch if n.startswith("r35_fc_")]
    o_arch = [n for n in arch if not n.startswith("r35_fc_")]
    py = [n for n in o_arch if n.endswith(".py")]
    bash = [n for n in o_arch if n.endswith(".bash")]
    print(f"archived under {PFX}*: {len(arch)} = fc {len(fc)} + o .py {len(py)} + o .bash {len(bash)}")
    r1 = names_from_run(sys.argv[2])
    r2 = names_from_run(sys.argv[3])
    print(f"tools_run names {len(r1)} (RAN {sum(v == 'RAN' for v in r1.values())}); fc_tools_run names {len(r2)} (RAN {sum(v == 'RAN' for v in r2.values())})")
    print("same name sets:", set(r1) == set(r2))
    s_arch = set(py) | set(bash)
    print("in run list, not archived:", sorted(set(r1) - s_arch))
    print("archived, not in run list:", sorted(s_arch - set(r1)))
    odir = Path(sys.argv[4])
    on = sorted(p.name for p in odir.iterdir() if p.is_file() and p.suffix in (".py", ".bash"))
    print(f"o/ now holds {len(on)} .py/.bash files")
    print("in o/, not in run list:", sorted(set(on) - set(r1)))
    print("in run list, not in o/:", sorted(set(r1) - set(on)))
    print("fc archived:", fc)


if __name__ == "__main__":
    main()

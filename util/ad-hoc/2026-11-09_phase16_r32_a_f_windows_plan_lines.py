# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_windows/plan_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R32A fork f_windows: print the consolidated plan's lines that the parent's O13 (round 31's window) cites,
from the plan extracted at 2fa15d25, 58397dbb and 05f534b4 (plan_*.md.txt, by plain ``git show`` redirects), and
whether the plan is the same file at 58397dbb and 05f534b4.

Usage: python3 -B plan_lines.py   (from this directory)
"""

from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    p = {k: (HERE / f"plan_{k}.md.txt").read_text(encoding="utf-8").split("\n") for k in ("2fa1", "5839", "05f5")}
    for k, ns in (("2fa1", (615, 836, 1085)), ("5839", (616, 845, 1097)), ("05f5", (616, 845, 1097))):
        for n in ns:
            print(f"{k} :{n} ({len(p[k][n - 1])}) {p[k][n - 1][:150]!r}")
    print("plan same at 58397dbb and 05f534b4:", p["5839"] == p["05f5"])
    for k in p:
        hits = [i + 1 for i, ln in enumerate(p[k]) if "canopy primary" in ln and ("open" in ln or "four primaries" in ln)]
        print(k, "lines naming the canopy primary with 'open' or 'four primaries':", hits[:10])


if __name__ == "__main__":
    main()

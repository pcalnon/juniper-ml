# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f1/s/report_contain.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F1 probe: is each lane's read text verbatim in the report archive, and what are its finding counts by class?

Usage: python3 -B report_contain.py <archive.md> <laneA.md> <laneB.md>
Counts findings by headings/bullets that open with a class word (BLOCKER/MAJOR/MINOR/NIT) followed by a number, and
prints the verdict line and the count of each class's distinct numbers. Prints no finding text. Writes nothing.
"""

import re
import sys
from pathlib import Path


def classes(text):
    out = {}
    for cls in ("BLOCKER", "MAJOR", "MINOR", "NIT"):
        nums = set(re.findall(r"(?m)^\s*(?:[-*]\s*)?(?:#+\s*)?\**\s*" + cls + r"\s+(\d+)\b", text))
        out[cls] = sorted(nums, key=int)
    return out


def main():
    arch = Path(sys.argv[1]).read_text(encoding="utf-8")
    for name in sys.argv[2:]:
        t = Path(name).read_text(encoding="utf-8")
        body = t.rstrip("\n")
        print(f"{Path(name).name}: {len(body)} chars; verbatim in archive: {body in arch}")
        print("   verdict:", t.strip().splitlines()[0][:60])
        for cls, nums in classes(t).items():
            print(f"   {cls}: {len(nums)} numbered {nums[:3]}...{nums[-3:] if nums else ''}")


if __name__ == "__main__":
    main()

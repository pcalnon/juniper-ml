# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF2/finding_refs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""List which of round 34's numbered findings round 34's record (ledger :17891-18181 at 57ab577a) mentions.

Tracks the last lane named ("Lane 16P-R34A" / "Lane 16P-R34B") so that "its MINOR 13" resolves to it.  Counts
'MAJOR n', 'MINOR n', 'NITs a, b and c', 'NITs a to b', 'NIT n'.  Prints the findings never mentioned."""
import re
from pathlib import Path

F2 = Path(__file__).parent
L = (F2 / "t57ab/notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md").read_text(encoding="utf-8").split("\n")
text = " ".join(x.strip() for x in L[17890:18181])

seen = {"A": set(), "B": set()}
lane = None
tok = re.compile(r"Lane 16P-R34([AB])|(MAJORs?|MINORs?|NITs?)\s+((?:\d+(?:\s*(?:,|and|to)\s*)?)+)")
for m in tok.finditer(text):
    if m.group(1):
        lane = m.group(1)
        continue
    kind = m.group(2).rstrip("s")
    nums = m.group(3)
    found = []
    for a, b in re.findall(r"(\d+)\s*to\s*(\d+)", nums):
        found += list(range(int(a), int(b) + 1))
    found += [int(x) for x in re.findall(r"\d+", re.sub(r"\d+\s*to\s*\d+", "", nums))]
    if lane:
        for n in found:
            seen[lane].add((kind, n))

want = {"A": [("MAJOR", n) for n in (1, 2)] + [("MINOR", n) for n in range(1, 14)] + [("NIT", n) for n in range(1, 35)],
        "B": [("MAJOR", n) for n in (1, 2, 3)] + [("MINOR", n) for n in range(4, 22)]}
for ln in "AB":
    miss = [f"{k} {n}" for k, n in want[ln] if (k, n) not in seen[ln]]
    extra = sorted(f"{k} {n}" for k, n in seen[ln] if (k, n) not in want[ln])
    print(f"Lane {ln}: mentioned {len(seen[ln])}; never mentioned: {miss}; mentioned but not a finding: {extra}")
print("unnumbered 'Lane 16P-R34B's NIT' mentions:", len(re.findall(r"Lane 16P-R34B's NITs?(?!\s*\d)", text)), "; 'its NIT' (unnumbered):", len(re.findall(r"its NITs?(?![\s\d]*\d)", text)))

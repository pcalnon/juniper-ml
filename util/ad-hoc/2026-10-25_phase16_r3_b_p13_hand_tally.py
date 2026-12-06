#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3B (adversarial on round 2's changes, the handoff chain and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p13_hand_tally.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R3B: re-derive the hand reading (101 at the merge: 39 moved, 62 unchanged; 20 elsewhere; 15 renderer)
from the regenerated JSONL and the port README's own lists of misattributions and NOFILE readings."""
import json
from collections import Counter
from pathlib import Path

OUT = Path(__file__).resolve().parent / "out"
rows = [json.loads(x) for x in (OUT / "reloc_5b6f.jsonl").read_text().splitlines()]
moved = unchanged = elsewhere = renderer = 0
detail = Counter()
for r in rows:
    st, f, a, rev = r["status"], r.get("file"), tuple(r["old"]), r.get("rev")
    if st == "PORT":
        continue
    if st == "SKIPPED":
        ctx = r["context"]
        if (f and "dash_renderer" in f) or rev == ":966" or "dash_renderer" in ctx[:200]:
            renderer += 1
            detail[("SKIPPED->renderer", f, rev)] += 1
        else:
            elsewhere += 1
            detail[("SKIPPED->elsewhere", f, rev)] += 1
        continue
    if st == "NOFILE":
        if a in {(474, 474), (2491, 2491), (4762, 4762), (171, 172), (276, 276)}:
            elsewhere += 1
            detail[("NOFILE->elsewhere", a)] += 1
        elif a == (2893, 2900):
            moved += 1
            detail[("NOFILE->moved", a)] += 1
        else:
            unchanged += 1
            detail[("NOFILE->unchanged", a)] += 1
        continue
    # MOVED / UNCHANGED rows: apply the README's known misattributions
    mis = (
        (f == "CHANGELOG.md" and a in {(474, 474), (2500, 2500), (4747, 4750)})
        or (f == "metrics_panel.py" and a in {(474, 474), (2500, 2500), (4747, 4750), (4761, 4761)})
        or (f == "dashboard_manager.py" and a in {(3527, 3529), (3748, 3750)})
        or (f == "canopy_constants.py" and a == (476, 491))
    )
    if mis:
        elsewhere += 1
        detail[("misattributed->elsewhere", f, a, st)] += 1
    elif st == "MOVED":
        moved += 1
    elif st == "UNCHANGED":
        unchanged += 1
    else:
        detail[("OTHER", st)] += 1
print(f"at the merge {moved + unchanged} (moved {moved}, unchanged {unchanged}); elsewhere {elsewhere}; renderer {renderer}; total {moved + unchanged + elsewhere + renderer}")
for k, v in sorted(detail.items(), key=str):
    print("  ", v, k)

#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29A (replay and re-derivation of round 28's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'supersedes_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""For each handoff named in h1025's Supersedes line (at 2c433c1b), check that the file exists in the freeze and carries
a SUPERSEDED (round handoffs) or PORTED banner in its first lines; count the round handoffs named."""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = HERE / "handoffs_2c43/prompts/thread-handoff_automated-prompts"
h1025 = (HERE / "ref2c43/prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md").read_text(encoding="utf-8").split("\n")
sup = "\n".join(h1025[10:34])
names = re.findall(r"`(HANDOFF_[^`]+\.md)`", sup)
rounds = [n for n in names if "phase16" in n]
print("names in the Supersedes line:", len(names), "| Phase 16 round handoffs:", len(rounds))
for n in names:
    f = D / n
    if not f.exists():
        print("MISSING", n)
        continue
    head = "\n".join(f.read_text(encoding="utf-8").split("\n")[:6])
    kind = "SUPERSEDED" if "**SUPERSEDED**" in head else "PORTED" if "PORTED" in head else "NONE"
    if kind == "NONE" or (n in rounds and kind != "SUPERSEDED"):
        print("NO BANNER", kind, n)
print("checked")

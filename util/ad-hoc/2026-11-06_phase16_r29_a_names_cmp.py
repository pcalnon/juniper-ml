#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29A (replay and re-derivation of round 28's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'names_cmp.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Compare the r28_*.py names that the archive record's Round 28 section names with lane o's 35 archived files, and with
the scripts in tmp/phase16-round28/o/ and orch/."""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
WT = HERE.parents[2]
text = (HERE / "ref2c43/reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md").read_text(encoding="utf-8")
sec = text[text.index("## Round 28 (archived 2026-11-06)"):]
named = set(re.findall(r"`(r28_[a-z0-9_]+\.(?:py|bash))`", sec))
arch = {p.name.split("_r28_o_", 1)[1] for p in (HERE / "arch61/util/ad-hoc").glob("2026-11-06_phase16_r28_o_*")}
src_o = {p.name for p in (WT / "tmp/phase16-round28/o").glob("*.py")} | {p.name for p in (WT / "tmp/phase16-round28/o").glob("*.bash")}
orch_py = {p.name for p in (WT / "tmp/phase16-round28/orch").glob("*.py")}
print("named in the section:", len(named))
print("archived lane-o files:", len(arch), "| sources in o/:", len(src_o), "| scripts in orch/:", sorted(orch_py))
print("archived but not named:", sorted(arch - named))
print("named but not archived:", sorted(named - arch))
print("in o/ but not archived:", sorted(src_o - arch))

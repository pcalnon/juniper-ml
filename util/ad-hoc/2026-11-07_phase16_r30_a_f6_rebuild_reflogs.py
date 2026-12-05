# Archived 2026-11-07: Phase 16 review, round 30, Lane 16P-R30A (replay and re-derivation of round 29's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and one-off, and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f6/rebuild_reflogs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Rebuild lane a's reflogs.py under the archiver's header and compare it with its pre-fix copy (orch/pre_codeql/),
which r29_g5_before_a_reflogs.py.txt equals; G5's rewrite then gives the archived copy.

Usage (from the juniper-ml worktree root): python3 -I tmp/phase16-round30/lane16PR30A/f6/rebuild_reflogs.py
"""

from pathlib import Path

LABEL = "Lane 16P-R29A (replay and re-derivation of round 28's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and banners)"
src = Path("tmp/phase16-round29/lane16PR29A/reflogs.py").read_text(encoding="utf-8")
first, _, body = src.partition("\n")
head = (
    f"# Archived 2026-11-06: Phase 16 review, round 29, {LABEL} (lane 'a').\n"
    "# Its own probe, copied from the lane's scratch path 'reflogs.py'; content unchanged below this header.\n"
    "# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.\n"
)
rebuilt = first + "\n" + head + body
pre = Path("tmp/phase16-round29/orch/pre_codeql/2026-11-06_phase16_r29_a_reflogs.py").read_text(encoding="utf-8")
print("reflogs rebuilt == pre-fix copy:", rebuilt == pre)

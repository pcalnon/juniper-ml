#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29A (replay and re-derivation of round 28's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'bash_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Check the hand-archived gate script: the archived file minus its three header lines (after the shebang) equals its
source byte for byte; the header's label equals lane o's label; and write a copy for shellcheck into this lane's sc/.
"""
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
WT = HERE.parents[2]
arch = HERE / "arch61/util/ad-hoc/2026-11-06_phase16_r28_o_r28_rebuild_and_gate.bash"
src = WT / "tmp/phase16-round28/o/r28_rebuild_and_gate.bash"
a = arch.read_text(encoding="utf-8").split("\n")
s = src.read_text(encoding="utf-8")
print("shebang first:", a[0] == "#!/usr/bin/env bash")
body = "\n".join([a[0]] + a[4:])
print("archived minus header == source:", body == s)
label = (WT / "tmp/phase16-round28/orch/r28_o_label.txt").read_text(encoding="utf-8").rstrip("\n")
print("header line 1 holds lane o's label:", label in a[1], "| line 3 names round 28:", "round 28" in a[3])
print("header 3:", a[3])
out = HERE / "sc"
out.mkdir(exist_ok=True)
shutil.copyfile(arch, out / "r28_rebuild_and_gate_archived.bash")
shutil.copyfile(src, out / "r28_rebuild_and_gate_source.bash")
print("copies written to", out)

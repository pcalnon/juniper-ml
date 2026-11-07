#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29A (replay and re-derivation of round 28's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'setup_testroot.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lay out a scratch root for round 28's archived builder test: copies (read-only sources) of the earlier rounds'
specs, sources, build outputs and trees, round 22's and round 27's builders, and the archived round-28 builder and
test (extracted beforehand into build/tmp/phase16-round28/o/ and arch61/).

    python3 setup_testroot.py <scratch root>
"""
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WT = HERE.parents[2]
root = Path(sys.argv[1]).resolve()


def cp(rel_src, rel_dst=None, base=WT):
    s = base / rel_src
    d = root / (rel_dst or rel_src)
    d.parent.mkdir(parents=True, exist_ok=True)
    if s.is_dir():
        shutil.copytree(s, d, dirs_exist_ok=True)
    else:
        shutil.copyfile(s, d)


cp("tmp/phase16-round22/o/r22_spec_build.py")
for f in ("r25_spec_src.txt", "r25_spec.txt"):
    cp(f"tmp/phase16-round25/orch/{f}")
for f in ("r26_spec_src.txt", "r26_spec.txt", "r26_build_stdout.txt", "tree_c356"):
    cp(f"tmp/phase16-round26/orch/{f}")
for f in ("r27_spec_src.txt", "r27_spec.txt", "r27_build_stdout.txt", "tree_1956"):
    cp(f"tmp/phase16-round27/orch/{f}")
cp("tmp/phase16-round27/o/r27_spec_build.py")
cp("tmp/phase16-round28/orch/tree_bec1")
cp("build/tmp/phase16-round28/o/r28_spec_build.py", "tmp/phase16-round28/o/r28_spec_build.py", base=HERE)
cp("arch61/util/ad-hoc/2026-11-06_phase16_r28_o_r28_test_builder.py", "tmp/phase16-round28/o/r28_test_builder.py", base=HERE)
print("laid out", sum(1 for p in root.rglob("*") if p.is_file()), "files under", root)

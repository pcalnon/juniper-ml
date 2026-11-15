#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkA1/a1_run_features.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork A1 of Lane 16P-R34A: run a1_builder_features.py on round 33's spec source (as P2 does) and on the pre-launch
pass's spec source, each in its scratch root, and print both feature summaries.

usage: a1_run_features.py   (from forkA1/; needs chk_root/ and build_final/)
"""
import re
import subprocess  # nosec B404 - fixed argv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FEAT = HERE / "a1_builder_features.py"


def consts(path):
    return re.findall(r'^(\w+) = "([^"]+)"$', Path(path).read_text(encoding="utf-8"), re.MULTILINE)


def run(root, src, out, pairs, prefix=""):
    argv = [sys.executable, "-B", str(FEAT), "tmp/phase16-round34/o/r34_spec_build.py", src, out] + [f"{c}={prefix}{p}" for c, p in pairs]
    r = subprocess.run(argv, cwd=root, capture_output=True, text=True, check=False)  # nosec B603
    print(r.stdout)
    if r.returncode:
        print("EXIT", r.returncode, r.stderr[-800:])


r33 = HERE / "chk_root"
run(r33, "tmp/phase16-round33/orch/r33_spec_src.txt", "a1_feat_r33_spec.txt", consts(r33 / "tmp/phase16-round33/orch/template_mid_consts.txt"), "tmp/phase16-round34/orch/tree_36ef/")
pre = HERE / "build_final"
run(pre, "tmp/phase16-round34/orch/r34_pre_spec_src.txt", "a1_feat_pre_spec.txt", consts(pre / "tmp/phase16-round34/orch/r34_pre_template_mid_consts.txt"))
for root, name, kept in ((r33, "a1_feat_r33_spec.txt", "tmp/phase16-round33/orch/r33_spec.txt"), (pre, "a1_feat_pre_spec.txt", "tmp/phase16-round34/orch/r34_pre_spec.txt")):
    print(name, "equals the builder's own spec:", (root / name).read_bytes() == (root / kept).read_bytes())

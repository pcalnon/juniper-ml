#!/usr/bin/env python3
"""Round-2 lane b: C3 cell c011 (linear/gcv, run 20261202T013916Z-b720), the one cell whose harness/service fold r2
differed by 6.9e-13 at 1 BLAS thread (note B.1, G.3). Re-derive it at 2 threads (the service's; J.1 says bit-exact) and
at 1 thread (G.3 says max |diff| 6.9e-13), through a harcot-style fixture copy of the run.
Writes only under tmp/validation-r2-b/fx_parity_c3/. Run from the worktree root."""
from __future__ import annotations

import glob
import json
import os
import shutil
import subprocess

W = os.getcwd()
B = os.path.join(W, "tmp", "validation-r2-b")
FX = os.path.join(B, "fx_parity_c3")
H = os.path.join(W, "util", "ad-hoc", "2026-12-01_lmu_equities_harness.py")
RUN = os.path.expanduser("~/.local/state/juniper-experiments/20261202T013916Z-b720")


def main() -> int:
    shutil.rmtree(FX, ignore_errors=True)
    dst = os.path.join(FX, "cells", "c011-fixture", os.path.basename(RUN))
    for rel in ("artifacts/results/crossval_response.json", "config/experiment.yaml", "manifest.json"):
        os.makedirs(os.path.dirname(os.path.join(dst, rel)), exist_ok=True)
        shutil.copy2(os.path.join(RUN, rel), os.path.join(dst, rel))
    os.makedirs(os.path.join(dst, "data"))
    for p in glob.glob(os.path.join(RUN, "data", "*.npz")):
        shutil.copy2(p, os.path.join(dst, "data", os.path.basename(p)))
    for threads in ("2", "1"):
        out = os.path.join(FX, f"parity_t{threads}.jsonl")
        subprocess.run(["bash", os.path.join(B, "pyharness.bash"), H, "--blas-threads", threads, "parity", "--harcot-study", FX, "--out", out], capture_output=True, text=True)
        rec = json.loads(open(out).readline())
        print(f"threads {threads}: exact {rec['exact']} max|d| {rec['max_abs_diff']:.3g} diagnostics equal {rec['diagnostics_equal']} cfg {rec['cfg'].get('readout')}/{rec['cfg'].get('ridge')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

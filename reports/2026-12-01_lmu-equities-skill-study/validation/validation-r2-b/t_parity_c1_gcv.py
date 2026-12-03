#!/usr/bin/env python3
"""Round-2 lane b: re-derive one record of validation/parity_confirmation_service_threads.jsonl -- the C1-rerun
linear/gcv cell of run 20261202T014355Z-11f4 (the GCV path is the one that amplifies BLAS ordering) -- at native
threads, through a harcot-style fixture copy of the run (so --cells-free, single-run parity), and compare with the
committed record. Writes only under tmp/validation-r2-b/fx_parity_c1/. Run from the worktree root."""
from __future__ import annotations

import glob
import json
import os
import shutil
import subprocess

W = os.getcwd()
B = os.path.join(W, "tmp", "validation-r2-b")
FX = os.path.join(B, "fx_parity_c1")
H = os.path.join(W, "util", "ad-hoc", "2026-12-01_lmu_equities_harness.py")
RUN = os.path.expanduser("~/.local/state/juniper-experiments/20261202T014355Z-11f4")
COMMITTED = os.path.join(W, "reports", "2026-12-01_lmu-equities-skill-study", "validation", "parity_confirmation_service_threads.jsonl")


def main() -> int:
    shutil.rmtree(FX, ignore_errors=True)
    dst = os.path.join(FX, "cells", "c002-fixture", os.path.basename(RUN))
    for rel in ("artifacts/results/crossval_response.json", "config/experiment.yaml", "manifest.json"):
        os.makedirs(os.path.dirname(os.path.join(dst, rel)), exist_ok=True)
        shutil.copy2(os.path.join(RUN, rel), os.path.join(dst, rel))
    os.makedirs(os.path.join(dst, "data"))
    for p in glob.glob(os.path.join(RUN, "data", "*.npz")):
        shutil.copy2(p, os.path.join(dst, "data", os.path.basename(p)))
    out = os.path.join(FX, "parity.jsonl")
    r = subprocess.run(["bash", os.path.join(B, "pyharness.bash"), H, "--blas-threads", "native", "parity", "--harcot-study", FX, "--out", out], capture_output=True, text=True)
    print(f"parity exit {r.returncode}: {r.stdout.strip().splitlines()[0][:200] if r.stdout.strip() else r.stderr[-300:]}")
    mine = json.loads(open(out).readline())
    ref = next(json.loads(line) for line in open(COMMITTED) if json.loads(line)["run"].endswith(os.path.basename(RUN)))
    print(f"cfg {mine['cfg']}; exact vs service {mine['exact']}; harness fold r2 equal to the committed record's: {mine['harness_fold_r2'] == ref['harness_fold_r2']}; stored equal: {mine['stored_fold_r2'] == ref['stored_fold_r2']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

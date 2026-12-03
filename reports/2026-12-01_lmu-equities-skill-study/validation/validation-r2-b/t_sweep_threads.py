#!/usr/bin/env python3
"""Round-2 lane b: the sweep's resume check compares only the harness file's sha256. Resume a 1-thread sweep at
--blas-threads 2 (a fingerprint field that changes results: note B.1, up to 6.9e-13 on a GCV cell) and see whether
it is refused. Two configurations on one small dataset: the first is run at 1 thread, the resume adds the second.
Writes only under tmp/validation-r2-b/fx_sweep_threads/. Run from the worktree root."""
from __future__ import annotations

import json
import os
import shutil
import subprocess

W = os.getcwd()
B = os.path.join(W, "tmp", "validation-r2-b")
FX = os.path.join(B, "fx_sweep_threads")
H = os.path.join(W, "util", "ad-hoc", "2026-12-01_lmu_equities_harness.py")
REG = os.path.join(W, "reports", "2026-12-01_lmu-equities-skill-study", "datasets.json")


def harness(*args: str, label: str) -> None:
    r = subprocess.run(["bash", os.path.join(B, "pyharness.bash"), H, *args], capture_output=True, text=True)
    print(f"--- {label}: exit {r.returncode}")
    for line in (r.stdout + r.stderr).strip().splitlines()[-3:]:
        print(f"    {line[:200]}")


def main() -> int:
    shutil.rmtree(FX, ignore_errors=True)
    os.makedirs(FX)
    one = {"datasets": ["aapl_2015-2022_lb8"], "blocks": [{"name": "t", "base": {"readout": "linear", "ridge": "gcv", "d": 4, "theta": None}}]}
    two = {"datasets": ["aapl_2015-2022_lb8"], "blocks": [{"name": "t", "base": {"readout": "linear", "ridge": "gcv", "d": 4, "theta": None}}, {"name": "u", "base": {"readout": "linear", "ridge": "gcv", "d": 6, "theta": None}}]}
    for name, grid in (("one.json", one), ("two.json", two)):
        with open(os.path.join(FX, name), "w") as fh:
            json.dump(grid, fh)
    out = os.path.join(FX, "out.jsonl")
    harness("--blas-threads", "1", "sweep", "--registry", REG, "--grid", os.path.join(FX, "one.json"), "--out", out, "--workers", "1", label="first config at 1 BLAS thread")
    harness("--blas-threads", "2", "sweep", "--registry", REG, "--grid", os.path.join(FX, "two.json"), "--out", out, "--workers", "1", label="resume at 2 BLAS threads, adding the second config")
    recs = [json.loads(line) for line in open(out)]
    print(f"    out.jsonl: {len(recs)} records; blas_threads per record {[r['fingerprint']['blas_threads'] for r in recs]}; harness shas {[r['fingerprint']['harness_sha256'][:8] for r in recs]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

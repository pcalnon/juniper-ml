#!/usr/bin/env python3
"""Round-2 lane b: harness ``parity`` / ``holdout-parity`` (round-1: pick the run's own NPZ through the manifest's
dataset id; exit 1 when nothing is compared; holdout records carry the fingerprint).

Fixtures are copies of the L1 run of aapl 2015-2022 look-back 8 (crossval_response, experiment.yaml, manifest) with
NPZs arranged per case; the service ran L1 at 2 BLAS threads, so parity runs at --blas-threads 2. Live suite dirs are
only read. Writes only under tmp/validation-r2-b/fx_parity/. Run from the worktree root.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys

W = os.getcwd()
B = os.path.join(W, "tmp", "validation-r2-b")
FX = os.path.join(B, "fx_parity")
H = os.path.join(W, "util", "ad-hoc", "2026-12-01_lmu_equities_harness.py")
R = os.path.join(W, "reports", "2026-12-01_lmu-equities-skill-study")
SUITES = os.path.expanduser("~/.local/state/juniper-experiments/suites")
HARCOT = "/home/pcalnon/Development/python/Juniper/juniper-harcot/reports/studies/first-readout-sweep-20261118T010315Z"


def run(args: list[str], label: str) -> int:
    r = subprocess.run(["bash", os.path.join(B, "pyharness.bash"), H, *args], capture_output=True, text=True)
    print(f"--- {label}: exit {r.returncode}")
    for line in (r.stdout + r.stderr).strip().splitlines()[-4:]:
        print(f"    {line[:230]}")
    return r.returncode


def make_run(case: str, npzs: list[str], manifest: bool = True) -> str:
    reg = json.load(open(os.path.join(R, "datasets.json")))
    src = reg["aapl_2015-2022_lb8"]["source_run"]
    run_dir = os.path.join(FX, case, "cells", "c000-fixture", os.path.basename(src))
    for rel in ("artifacts/results/crossval_response.json", "config/experiment.yaml") + (("manifest.json",) if manifest else ()):
        os.makedirs(os.path.dirname(os.path.join(run_dir, rel)), exist_ok=True)
        shutil.copy2(os.path.join(src, rel), os.path.join(run_dir, rel))
    os.makedirs(os.path.join(run_dir, "data"), exist_ok=True)
    for name in npzs:
        p = reg[name]["path"]
        shutil.copy2(p, os.path.join(run_dir, "data", os.path.basename(p)))
    return run_dir


def main() -> int:
    shutil.rmtree(FX, ignore_errors=True)
    os.makedirs(FX)
    out = lambda name: os.path.join(FX, name + ".jsonl")  # noqa: E731

    run(["--blas-threads", "2", "parity", "--harcot-study", os.path.join(SUITES, "lmu-equities-c1-confirmation-2015-2022-20261202T013550Z"), "--out", out("P1")], "P1 first C1 run (its crossval runs hold no NPZ)")
    run(["--blas-threads", "2", "parity", "--harcot-study", os.path.join(SUITES, "lmu-equities-c3-confirmation-2019-2026-20261202T013704Z"), "--cells", "c011", "--out", out("P2")], "P2 live C3 suite, --cells c011")

    make_run("P3", ["aapl_2015-2022_lb8", "aapl_2015-2022_lb16"])
    run(["--blas-threads", "2", "parity", "--harcot-study", os.path.join(FX, "P3"), "--out", out("P3")], "P3 own + foreign NPZ, manifest names own")
    make_run("P4", ["aapl_2015-2022_lb8", "aapl_2015-2022_lb16"], manifest=False)
    run(["--blas-threads", "2", "parity", "--harcot-study", os.path.join(FX, "P4"), "--out", out("P4")], "P4 own + foreign NPZ, no manifest")
    make_run("P5", ["aapl_2015-2022_lb16"])
    run(["--blas-threads", "2", "parity", "--harcot-study", os.path.join(FX, "P5"), "--out", out("P5")], "P5 a single FOREIGN NPZ (manifest names lb8)")
    for case in ("P3", "P5"):
        if os.path.exists(out(case)):
            for rec in (json.loads(line) for line in open(out(case))):
                print(f"    {case} record: cell_id={rec['cell_id']} exact={rec['exact']} max_abs_diff={rec['max_abs_diff']} folds stored/harness={len(rec['stored_fold_r2'])}/{len(rec['harness_fold_r2'])}")

    # README section 2: "holdout-parity ... --cells c003 c004 c005 c015 ... # records equal holdout_parity_native.jsonl"
    run(["--blas-threads", "native", "holdout-parity", "--harcot-study", HARCOT, "--cells", "c003", "--out", out("H1")], "H1 holdout-parity c003 (native threads)")
    committed = [json.loads(line) for line in open(os.path.join(R, "holdout_parity_native.jsonl"))]
    mine = [json.loads(line) for line in open(out("H1"))]
    c_rec = next(r for r in committed if r["cell_id"].startswith("c003"))
    m_rec = mine[0]
    print(f"    record equal to the committed one: {m_rec == c_rec}")
    print(f"    keys only in the new record: {sorted(set(m_rec) - set(c_rec))}; keys only in the committed: {sorted(set(c_rec) - set(m_rec))}")
    print(f"    equal after dropping 'fingerprint': {({k: v for k, v in m_rec.items() if k != 'fingerprint'}) == c_rec}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""J.1 lane C row C1 / README section 9: regenerate the four figures into this directory with the README's commands and
compare them byte for byte with the committed ones (round-2 lane a). Writes only under tmp/validation-r2-a/."""

import filecmp
import os
import subprocess

from vlib import OUT, REP, WT

PY = "/opt/miniforge3/envs/JuniperCascor1/bin/python"
P = os.path.join(WT, "util", "ad-hoc", "2026-12-01_lmu_equities_plots.py")
R = REP
jobs = {
    "s1_rff_knobs.png": [f"{R}/results/s1_ofat.jsonl.gz", "--grid", f"{R}/grids/g01_ofat_service_knobs.json", "--registry", f"{R}/datasets.json", "--block", "rff-ridge", "--block", "rff-features-r1", "--block", "rff-gamma-r1",
                         "--block", "d-rff-r1", "--block", "theta-rff-r1", "--metrics", "cv_r2,ic,dm_t", "--clip", "-0.3", "--title", "S1: RFF readout knobs (mean over each universe's 4 datasets; cv r2 clipped at -0.3)"],
    "s1_linear_knobs.png": [f"{R}/results/s1_ofat.jsonl.gz", "--grid", f"{R}/grids/g01_ofat_service_knobs.json", "--registry", f"{R}/datasets.json", "--block", "linear-ridge", "--block", "d-linear-gcv", "--block", "theta-linear-gcv",
                            "--metrics", "cv_r2,ic,dm_t", "--clip", "-1.0", "--title", "S1: linear readout knobs (cv r2 clipped at -1.0; the clipped points are catastrophic folds)"],
    "s2_return_prototypes.png": [f"{R}/results/g02_prototypes.jsonl.gz", "--grid", f"{R}/grids/g02_prototypes.json", "--registry", f"{R}/datasets.json", "--block", "feat-linear-1000", "--block", "feat-rff-1", "--block", "subset-linear-gcv",
                                 "--metrics", "cv_r2,ic,dm_t", "--clip", "-0.3", "--title", "S2: input representations on the return target, one row per alignment (cv r2 clipped at -0.3)"],
    "s3_volatility_trends.png": [f"{R}/results/g03_volatility_control_trends.jsonl.gz", "--grid", f"{R}/grids/g03_volatility_control_trends.json", "--registry", f"{R}/datasets.json", "--block", "vol-d", "--block", "vol-theta",
                                 "--block", "vol-readout-linear", "--block", "vol-benchmark-rollmean", "--metrics", "cv_r2,r2os,ic,dm_t", "--title",
                                 "S3: positive control (target |next-day log return|; absret_range inputs, alignment current) -- LMU trends where signal exists"],
}
os.makedirs(os.path.join(OUT, "figures"), exist_ok=True)
for name, args in jobs.items():
    out = os.path.join(OUT, "figures", name)
    r = subprocess.run([PY, "-B", P, *args, "--out", out], capture_output=True, text=True)
    same = os.path.exists(out) and filecmp.cmp(out, os.path.join(R, "figures", name), shallow=False)
    print(f"{name}: exit {r.returncode}; byte-identical to the committed figure: {same}; stderr tail: {r.stderr.strip().splitlines()[-1:] if r.stderr.strip() else ''}")

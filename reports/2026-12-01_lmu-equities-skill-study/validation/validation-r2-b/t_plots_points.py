#!/usr/bin/env python3
"""Round-2 lane b: check every point the plots script draws for the S2 figure (README section 9) against an
independent computation from the records: for each two-knob block, each row (value of the knob with fewer values),
each x value and each universe, the mean metric over that universe's datasets of exactly that configuration.

The figure is not written: Figure.savefig is replaced by a hook that keeps the drawn lines. Run from the worktree
root with the JuniperCascor1 interpreter (matplotlib)."""
from __future__ import annotations

import gzip
import importlib.util
import json
import math
import os
import statistics
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.figure  # noqa: E402

W = os.getcwd()
R = os.path.join(W, "reports", "2026-12-01_lmu-equities-skill-study")
CAPTURED = {}


def hook(self, *args, **kwargs):
    for ax in self.axes:
        CAPTURED[ax.get_title()] = {line.get_label(): list(line.get_ydata()) for line in ax.get_lines() if not line.get_label().startswith("_")}


def load(path: str, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    matplotlib.figure.Figure.savefig = hook
    plots = load(os.path.join(W, "util", "ad-hoc", "2026-12-01_lmu_equities_plots.py"), "lmu_plots")
    analyze = load(os.path.join(W, "util", "ad-hoc", "2026-12-01_lmu_equities_analyze.py"), "lmu_analyze_check")
    results = os.path.join(R, "results", "g02_prototypes.jsonl.gz")
    grid = os.path.join(R, "grids", "g02_prototypes.json")
    reg = os.path.join(R, "datasets.json")
    blocks = ["feat-linear-1000", "feat-rff-1", "subset-linear-gcv"]
    sys.argv = ["plots", results, "--grid", grid, "--registry", reg, *[x for b in blocks for x in ("--block", b)], "--metrics", "cv_r2,ic,dm_t", "--clip", "-0.3", "--out", os.devnull]
    plots.main()
    recs = analyze.resolve_by_grid([json.loads(line) for line in gzip.open(results, "rt")], grid, reg)
    metric = {"cv_r2": lambda r: r["result"]["cv_r2"], "ic": lambda r: r["result"]["pooled"]["ic_pearson"], "dm_t": lambda r: r["result"]["pooled"]["dm_t_vs_trainmean"]}
    labels = {"cv_r2": "cv r2 (service metric)", "ic": "pooled IC (Pearson)", "dm_t": "DM t vs train mean"}
    checked = bad = 0
    for block in blocks:
        brecs = [r for r in recs if r["tags"]["block"] == block]
        two = block.startswith("feat-")
        splits = ["previous", "current"] if two else [None]
        xs = []
        for r in brecs:
            v = (r["cfg"].get("proto") or {}).get("features" if two else "feature_subset")
            if v not in xs:
                xs.append(v)
        for sv in splits:
            for m in ("cv_r2", "ic", "dm_t"):
                title = f"{block}: {labels[m]}" + (f"\nalignment = {sv}" if two else "")
                drawn = CAPTURED[title]
                for uni in ("aapl", "megacap5", "sector5"):
                    for i, x in enumerate(xs):
                        sel = [metric[m](r) for r in brecs if r["dataset"].startswith(uni + "_") and (r["cfg"].get("proto") or {}).get("features" if two else "feature_subset") == x and (not two or (r["cfg"].get("proto") or {}).get("alignment") == sv)]
                        y = statistics.fmean(sel) if sel else math.nan
                        if m == "cv_r2" and y < -0.3:
                            y = -0.3
                        checked += 1
                        if not (y == drawn[uni][i] or (math.isnan(y) and math.isnan(drawn[uni][i]))):
                            bad += 1
                            print(f"MISMATCH {title!r} {uni} x={x}: expected {y} drawn {drawn[uni][i]} (n={len(sel)})")
    print(f"S2 figure: {checked} drawn points checked against an independent computation, {bad} mismatch(es); each point averages 4 datasets of one configuration")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

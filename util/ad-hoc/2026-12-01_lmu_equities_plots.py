#!/usr/bin/env python3
"""
Trend figures for the LMU x equities study: one row of small multiples per sweep block (metric vs the varied knob; a
block varying two knobs gets one row per value of the knob with fewer values;
one line per universe, each line the mean over that universe's windows and look-backs).

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-01
Status: ad-hoc -- investigation (LMU equities skill study)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md

Static PNGs for a markdown note: one y-axis per panel (no dual axes), at most three series per panel in the
reference palette's first three categorical slots (blue, orange, aqua -- the slots that validate all-pairs), a
legend on every multi-series panel, a dashed zero line where zero is the constant predictor's level.

Usage (any interpreter with matplotlib):
    python util/ad-hoc/2026-12-01_lmu_equities_plots.py RESULTS.jsonl [...] --block NAME [--block NAME ...] --out FIG.png
"""

from __future__ import annotations

import argparse
import json
import math
import statistics

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

SERIES = {"aapl": "#257de0", "megacap5": "#f47230", "sector5": "#00b894"}
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
METRICS = (("cv_r2", "cv r2 (service metric)"), ("r2os", "pooled R2 vs train mean"), ("ic", "pooled IC (Pearson)"), ("dm_t", "DM t vs train mean"))


def flatten(cfg: dict, prefix: str = "") -> dict:
    out = {}
    for k, v in cfg.items():
        if isinstance(v, dict):
            out.update(flatten(v, prefix + k + "."))
        else:
            out[prefix + k] = v
    return out


def metric(rec: dict, name: str):
    r = rec["result"]
    return {"cv_r2": r["cv_r2"], "r2os": r["pooled"]["r2_os_vs_trainmean"], "ic": r["pooled"]["ic_pearson"], "dm_t": r["pooled"]["dm_t_vs_trainmean"]}[name]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("results", nargs="+")
    ap.add_argument("--block", action="append", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--title", default=None)
    ap.add_argument("--metrics", default="cv_r2,r2os,ic,dm_t")
    ap.add_argument("--clip", type=float, default=None, help="raise cv_r2 / r2os values below this to this value, so the plateau stays readable (clipped points are not marked)")
    ap.add_argument("--grid", default=None, help="re-tag results by this grid (a configuration shared by two blocks appears in both); needs --registry")
    ap.add_argument("--registry", default=None)
    args = ap.parse_args()
    recs = []
    for path in args.results:
        import gzip

        opener = gzip.open if path.endswith(".gz") else open
        with opener(path, "rt") as fh:
            recs += [json.loads(line) for line in fh if line.strip()]
    recs = [r for r in recs if r.get("ok")]
    if args.grid:
        import importlib.util
        import os

        spec = importlib.util.spec_from_file_location("lmu_analyze", os.path.join(os.path.dirname(os.path.abspath(__file__)), "2026-12-01_lmu_equities_analyze.py"))
        analyze = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(analyze)
        recs = analyze.resolve_by_grid(recs, args.grid, args.registry)
    wanted = [m for m in METRICS if m[0] in args.metrics.split(",")]
    rows = []
    for block in args.block:
        brecs = [r for r in recs if r["tags"].get("block") == block]
        if not brecs:
            raise SystemExit(f"block {block!r}: no records")
        flat = [flatten(r["cfg"]) for r in brecs]
        keys = sorted({k for f in flat for k in f})
        distinct = {k: len({json.dumps(f.get(k), sort_keys=True) for f in flat}) for k in keys}
        varied = [k for k in keys if distinct[k] > 1]
        # A point must be ONE configuration (averaged over a universe's datasets only). Until round-1 lane C, a block
        # varying two knobs was plotted against the first and each point silently averaged over the second
        # (s2_return_prototypes.png, fixed 2026-12-02). Two knobs now give one row per value of the knob with fewer
        # values; more than two are refused.
        if len(varied) > 2:
            raise SystemExit(f"block {block!r} varies {varied}: a row shows one knob on x and may split on one more; refusing to average over the rest")
        if len(varied) == 2:
            key = max(varied, key=lambda k: (distinct[k], -varied.index(k)))
            split = next(k for k in varied if k != key)
            split_values = []
            for f in flat:
                if f.get(split) not in split_values:
                    split_values.append(f.get(split))
            for sv in split_values:
                idx = [i for i, f in enumerate(flat) if f.get(split) == sv]
                rows.append((block, f"{split.rsplit('.', 1)[-1]} = {sv}", key, [brecs[i] for i in idx], [flat[i] for i in idx]))
        else:
            rows.append((block, None, varied[0] if varied else None, brecs, flat))
    fig, axes = plt.subplots(len(rows), len(wanted), figsize=(4.0 * len(wanted), 3.0 * len(rows)), squeeze=False)
    for row, (block, subtitle, key, brecs, flat) in enumerate(rows):
        values = []
        for f in flat:
            v = f.get(key)
            if v not in values:
                values.append(v)
        numeric = all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in values)
        xs = list(range(len(values))) if not numeric else values
        for col, (mname, mlabel) in enumerate(wanted):
            ax = axes[row][col]
            for uni, color in SERIES.items():
                ys = []
                for v in values:
                    sel = [metric(r, mname) for r, f in zip(brecs, flat) if f.get(key) == v and r["dataset"].startswith(uni + "_")]
                    sel = [s for s in sel if s is not None]
                    y = statistics.fmean(sel) if sel else math.nan
                    if args.clip is not None and mname in ("cv_r2", "r2os") and y < args.clip:
                        y = args.clip
                    ys.append(y)
                ax.plot(xs, ys, color=color, linewidth=2.0, marker="o", markersize=4, label=uni)
            if mname in ("cv_r2", "r2os", "ic"):
                ax.axhline(0.0, color=TEXT2, linewidth=1.0, linestyle="--")
            if mname == "dm_t":
                ax.axhline(2.0, color=TEXT2, linewidth=1.0, linestyle=":")
                ax.axhline(0.0, color=TEXT2, linewidth=1.0, linestyle="--")
            if numeric and min(values) > 0 and max(values) / min(values) >= 30:
                ax.set_xscale("log")
            if not numeric:
                ax.set_xticks(xs)
                ax.set_xticklabels([json.dumps(v) if not isinstance(v, str) else v for v in values], rotation=30, ha="right", fontsize=7)
            ax.set_title(f"{block}: {mlabel}" + (f"\n{subtitle}" if subtitle else ""), fontsize=9, color=TEXT)
            ax.set_xlabel(key or "", fontsize=8, color=TEXT2)
            ax.tick_params(labelsize=7, colors=TEXT2)
            ax.grid(True, color=GRID, linewidth=0.6)
            for side in ("top", "right"):
                ax.spines[side].set_visible(False)
            if col == 0:
                ax.legend(fontsize=7, frameon=False)
    if args.title:
        fig.suptitle(args.title, fontsize=11, color=TEXT)
    fig.tight_layout()
    fig.savefig(args.out, dpi=130, facecolor="white")
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

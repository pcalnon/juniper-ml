#!/usr/bin/env python3
"""
Trend tables for the LMU x equities harness results (one JSONL per sweep, written by 2026-12-01_lmu_equities_harness.py).

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-01
Status: ad-hoc -- investigation (LMU equities skill study)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md

For each sweep block and each value of its varied key, over the datasets the block ran on:

* ``cv_r2``      -- mean over datasets of the service metric (mean of the fold r2, each against its eval fold's mean);
* ``wins``       -- datasets on which cv_r2 > 0;
* ``r2os``       -- mean pooled out-of-sample R2 against each fold's TRAIN mean (Campbell-Thompson);
* ``ic``         -- mean pooled Pearson correlation of prediction and target;
* ``hit``/``hitB`` -- mean pooled sign hit rate of the model / of the fold's train mean;
* ``dm_t``       -- mean Diebold-Mariano t (squared error vs the train mean, per date, Newey-West); ``dm>2`` counts datasets;
* ``null``       -- fraction of folds whose GCV selection was the null model (GCV rows only).

Standard library only (reads JSON). Usage:
    python3 util/ad-hoc/2026-12-01_lmu_equities_analyze.py RESULTS.jsonl [MORE.jsonl ...] [--by dataset] [--markdown OUT.md]
"""

from __future__ import annotations

import argparse
import json
import statistics
from collections import OrderedDict


def open_text(path: str):
    """A results file, plain or gzip-compressed (the study commits ``results/*.jsonl.gz``)."""
    import gzip

    opener = gzip.open if path.endswith(".gz") else open
    return opener(path, "rt")


def load(paths: list[str]) -> list[dict]:
    recs = []
    for path in paths:
        with open_text(path) as fh:
            for line in fh:
                line = line.strip()
                if line:
                    recs.append(json.loads(line))
    return recs


def varied_key(block_recs: list[dict]) -> list[str]:
    """The cfg keys (dotted, proto flattened) whose values differ inside a block."""
    flat = [flatten(r["cfg"]) for r in block_recs]
    keys = sorted({k for f in flat for k in f})
    return [k for k in keys if len({json.dumps(f.get(k), sort_keys=True) for f in flat}) > 1]


def flatten(cfg: dict, prefix: str = "") -> dict:
    out = {}
    for k, v in cfg.items():
        if isinstance(v, dict):
            out.update(flatten(v, prefix + k + "."))
        else:
            out[prefix + k] = v
    return out


def _mean(values):
    values = [v for v in values if v is not None]
    return statistics.fmean(values) if values else None


def _fmt(v, spec="+.4f"):
    return "--" if v is None else format(v, spec)


def summarize(recs: list[dict], by_dataset: bool = False, by_universe: bool = False) -> list[str]:
    lines: list[str] = []
    ok = [r for r in recs if r.get("ok")]
    bad = [r for r in recs if not r.get("ok")]
    blocks: "OrderedDict[str, list]" = OrderedDict()
    for r in ok:
        blocks.setdefault(r["tags"].get("block", ""), []).append(r)
    for block, brecs in blocks.items():
        keys = varied_key(brecs)
        lines.append(f"### block `{block}` -- varied: {', '.join(keys) or '(none)'}; {len({r['dataset'] for r in brecs})} datasets")
        lines.append("")
        lines.append("| value | n | cv_r2 | wins | r2os | ic | hit | hitB | dm_t | dm>2 | null |")
        lines.append("|---|---|---|---|---|---|---|---|---|---|---|")
        groups: "OrderedDict[str, list]" = OrderedDict()
        for r in brecs:
            f = flatten(r["cfg"])
            groups.setdefault(json.dumps([f.get(k) for k in keys]), []).append(r)
        for value, grecs in groups.items():
            res = [g["result"] for g in grecs]
            nulls = [fold["diagnostics"].get("null_model") for x in res for fold in x["folds"]]
            nulls = [n for n in nulls if n is not None]
            dm = [x["pooled"]["dm_t_vs_trainmean"] for x in res]
            lines.append(
                f"| {value} | {len(res)} | {_fmt(_mean([x['cv_r2'] for x in res]))} | {sum(1 for x in res if x['cv_r2'] > 0)} | "
                f"{_fmt(_mean([x['pooled']['r2_os_vs_trainmean'] for x in res]))} | {_fmt(_mean([x['pooled']['ic_pearson'] for x in res]))} | "
                f"{_fmt(_mean([x['pooled']['hit_rate'] for x in res]), '.4f')} | {_fmt(_mean([x['pooled']['hit_rate_trainmean'] for x in res]), '.4f')} | "
                f"{_fmt(_mean(dm), '+.2f')} | {sum(1 for t in dm if t is not None and t > 2)} | {_fmt(sum(nulls) / len(nulls) if nulls else None, '.2f')} |"
            )
            if by_universe:
                universes: dict[str, list] = {}
                for g in grecs:
                    universes.setdefault(g["dataset"].split("_")[0], []).append(g["result"])
                for uni in sorted(universes):
                    xs = universes[uni]
                    dms = [x["pooled"]["dm_t_vs_trainmean"] for x in xs if x["pooled"]["dm_t_vs_trainmean"] is not None]
                    lines.append(
                        f"|   {uni} ({len(xs)}) | | {_fmt(_mean([x['cv_r2'] for x in xs]))} | {sum(1 for x in xs if x['cv_r2'] > 0)} | {_fmt(_mean([x['pooled']['r2_os_vs_trainmean'] for x in xs]))} | "
                        f"{_fmt(_mean([x['pooled']['ic_pearson'] for x in xs]))} | | | {_fmt(min(dms) if dms else None, '+.2f')}..{_fmt(max(dms) if dms else None, '+.2f')} | {sum(1 for t in dms if t > 2)} | |"
                    )
            if by_dataset:
                for g in sorted(grecs, key=lambda g: g["dataset"]):
                    x = g["result"]
                    lines.append(f"|   {g['dataset']} | | {_fmt(x['cv_r2'])} | | {_fmt(x['pooled']['r2_os_vs_trainmean'])} | {_fmt(x['pooled']['ic_pearson'])} | {_fmt(x['pooled']['hit_rate'], '.4f')} | {_fmt(x['pooled']['hit_rate_trainmean'], '.4f')} | {_fmt(x['pooled']['dm_t_vs_trainmean'], '+.2f')} | | |")
        lines.append("")
    if bad:
        lines.append(f"**{len(bad)} task(s) failed**:")
        for r in bad[:20]:
            lines.append(f"- {r['dataset']} {json.dumps(r['cfg'], sort_keys=True)}: {r['error']}")
    return lines


def expand_grid(grid: dict) -> list[tuple[dict, dict]]:
    """The harness's own grid expansion (a block's ``base`` with its ``axes`` crossed; dotted keys nest)."""
    import itertools

    out = []
    for block in grid["blocks"]:
        axes = block.get("axes") or {}
        keys = list(axes)
        for combo in itertools.product(*[axes[k] for k in keys]) if keys else [()]:
            cfg = json.loads(json.dumps(block.get("base") or {}))
            for key, value in zip(keys, combo):
                target = cfg
                parts = key.split(".")
                for part in parts[:-1]:
                    target = target.setdefault(part, {})
                target[parts[-1]] = value
            out.append((cfg, {"block": block.get("name", ""), **(block.get("tags") or {})}))
    return out


def resolve_by_grid(recs: list[dict], grid_path: str, registry_path: str) -> list[dict]:
    """Re-tag results by the GRID: a configuration shared by two blocks (one task id) is reported under both."""
    import hashlib

    with open(grid_path) as fh:
        grid = json.load(fh)
    with open(registry_path) as fh:
        registry = json.load(fh)
    by_id = {}
    for r in recs:
        if r.get("ok"):
            by_id.setdefault(r["task_id"], r)
    datasets = grid.get("datasets") or sorted(registry)
    out, missing = [], 0
    for cfg, tags in expand_grid(grid):
        for ds in grid.get("block_datasets", {}).get(tags["block"], datasets):
            blob = json.dumps({"checksum": registry[ds]["checksum"], "cfg": cfg}, sort_keys=True)
            tid = hashlib.sha256(blob.encode()).hexdigest()[:16]
            if tid in by_id:
                out.append({**by_id[tid], "cfg": cfg, "tags": tags, "dataset": ds})
            else:
                missing += 1
    if missing:
        print(f"WARNING: {missing} grid task(s) have no result")
    return out


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("results", nargs="+")
    parser.add_argument("--by", choices=["dataset", "universe"], default=None, help="add per-dataset rows, or per-universe rows (mean cv_r2, wins, r2os, ic, dm_t min..max, datasets with dm_t > 2)")
    parser.add_argument("--markdown", default=None)
    parser.add_argument("--block", action="append", default=None, help="only these blocks")
    parser.add_argument("--grid", default=None, help="re-tag results by this grid (needs --registry)")
    parser.add_argument("--registry", default=None)
    args = parser.parse_args()
    recs = load(args.results)
    if args.grid:
        recs = resolve_by_grid(recs, args.grid, args.registry)
    if args.block:
        recs = [r for r in recs if r.get("tags", {}).get("block") in args.block]
    lines = summarize(recs, by_dataset=args.by == "dataset", by_universe=args.by == "universe")
    text = "\n".join(lines)
    print(text)
    if args.markdown:
        with open(args.markdown, "w") as fh:
            fh.write(text + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

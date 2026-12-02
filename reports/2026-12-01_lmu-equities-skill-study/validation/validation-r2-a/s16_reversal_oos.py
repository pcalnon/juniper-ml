"""Part D reversal paragraph: does the out-of-sample (g10 confirmation) evidence hold within folds, the statistic D used
in sample, and how does each pooled IC compare with the train-mean predictor's own pooled IC (the between-fold artefact
of C.2)? Round-2 lane a."""

import json
import statistics

from vlib import C, D, Index, cfgkey, ic, load_results, p, po, r2

mean = statistics.fmean
g10 = Index(load_results("g10_posthoc_dev.jsonl.gz") + load_results("g10_posthoc_confirm.jsonl.gz"))
null = {}
for fn in ("null_reference_ticker_dev.json", "null_reference_ticker_confirm.json"):
    for e in json.load(open(p("results", fn))):
        if e["target"] == "y":
            null[e["dataset"]] = e["train_mean"]["pooled"]["ic_pearson"]
for feat in ("returns_min", "ret_range"):
    k = cfgkey(readout="linear", ridge=1000.0, d=16, theta=None, proto={"features": feat})
    for lab, dss in (("D", D), ("C", C)):
        rs = [g10.get(k, ds) for ds in dss]
        wf = [x for r in rs for x in po(r, "ic_per_fold")]
        neg_ds_within = sum(1 for r in rs if mean(po(r, "ic_per_fold")) < 0)
        below_tm = sum(1 for r in rs if ic(r) < null[r["dataset"]])
        print(f"{feat:11s} {lab}: pooled IC negative {sum(1 for r in rs if ic(r) < 0)}/{len(rs)}; within-fold IC mean {mean(wf):+.4f}, negative folds {sum(1 for x in wf if x < 0)}/{len(wf)}; "
              f"datasets with negative mean within-fold IC {neg_ds_within}/{len(rs)}; pooled IC below the train-mean predictor's pooled IC on {below_tm}/{len(rs)}")
        if lab == "C":
            for r in rs:
                print(f"     {r['dataset']:24s} pooled IC {ic(r):+.4f} (train-mean's {null[r['dataset']]:+.4f}) within-fold {[round(x, 3) for x in po(r, 'ic_per_fold')]} mean {mean(po(r, 'ic_per_fold')):+.4f} R2 {r2(r):+.4f}")

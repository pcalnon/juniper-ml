"""F.1 / H.2 R4 / I.2: is rawvol-rff-1000's negative pooled IC on C a ranking failure, or the between-fold artefact
that the train-mean predictor shows too? (round-2 lane a)"""

import json
import statistics

from vlib import C, D, Index, cfgkey, ic, load_results, p, po, r2

mean = statistics.fmean
g10 = Index(load_results("g10_posthoc_dev.jsonl.gz") + load_results("g10_posthoc_confirm.jsonl.gz"))
g06 = Index(load_results("g06_confirmation.jsonl.gz"))
g03 = Index(load_results("g03_volatility_control_trends.jsonl.gz"))
rv = cfgkey(readout="rff", ridge=1000.0, rff_features=256, rff_gamma="median", d=16, theta=None, proto={"target": "abs"})
pc = cfgkey(readout="linear", ridge="gcv", d=16, theta=None, proto={"target": "abs", "features": "ret_range", "alignment": "current"})
nulls = {}
for fn in ("null_reference_ticker_dev.json", "null_reference_ticker_confirm.json"):
    for e in json.load(open(p("results", fn))):
        if e["target"] == "abs":
            nulls[e["dataset"]] = e
print(f"{'dataset':24s} {'rawvol pooled IC':>16s} {'train-mean pooled IC':>21s} {'ticker-mean pooled IC':>22s} {'rawvol within-fold IC mean':>27s} {'posctl within-fold':>18s} {'rawvol R2':>10s} {'ticker-mean R2':>15s}")
above = 0
for ds in C + D:
    r = g10.get(rv, ds)
    e = nulls[ds]
    tm = e["train_mean"]["pooled"]["ic_pearson"]
    tk = e["ticker_train_mean"]["pooled"]["ic_pearson"]
    wf = mean(po(r, "ic_per_fold"))
    src = g06 if ds in C else g03
    pcw = mean(po(src.get(pc, ds), "ic_per_fold"))
    above += ic(r) > tm
    print(f"{ds:24s} {ic(r):+16.4f} {tm:+21.4f} {tk if tk is None else format(tk, '+.4f'):>22s} {wf:+27.4f} {pcw:+18.4f} {r2(r):+10.5f} {e['ticker_train_mean']['pooled']['r2_os_vs_trainmean']:+15.5f}")
print(f"rawvol pooled IC above the train-mean predictor's pooled IC on {above} of {len(C + D)} datasets")
cc = [ds for ds in C]
print(f"C: rawvol within-fold IC mean over the 8: {mean(mean(po(g10.get(rv, ds), 'ic_per_fold')) for ds in cc):+.4f}; folds positive {sum(1 for ds in cc for x in po(g10.get(rv, ds), 'ic_per_fold') if x > 0)}/40")
print(f"C: train-mean cv_r2 mean over the 8 (|y|): {mean(nulls[ds]['train_mean']['cv_r2'] for ds in cc):+.4f}; rawvol mean cv_r2 {mean(g10.get(rv, ds)['result']['cv_r2'] for ds in cc):+.4f}")

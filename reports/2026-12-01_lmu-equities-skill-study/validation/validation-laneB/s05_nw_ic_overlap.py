"""Lane B: (1) Newey-West lag sensitivity of the positive control's dm_t; (2) pooled-IC artefact of the constant
train-mean predictor on returns; (3) within-fold IC of the 'reversal' rows; (4) per-dataset raw-input |y| IC;
(5) C3 / D row overlap and D's test partitions inside C3's crossval pool."""
import gzip
import importlib.util
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
spec = importlib.util.spec_from_file_location("harness", os.path.join(ROOT, "util", "ad-hoc", "2026-12-01_lmu_equities_harness.py"))
H = importlib.util.module_from_spec(spec)
sys.modules["harness"] = H
spec.loader.exec_module(H)
import numpy as np  # noqa: E402

R = os.path.join(ROOT, "reports", "2026-12-01_lmu-equities-skill-study")
REG = json.load(open(os.path.join(R, "datasets.json")))
REGC = json.load(open(os.path.join(R, "datasets_confirmation.json")))
D = ["aapl_2015-2022_lb32", "aapl_2015-2022_lb64", "aapl_2017-2024_lb32", "aapl_2017-2024_lb64", "megacap5_2015-2022_lb32", "megacap5_2015-2022_lb64", "megacap5_2017-2024_lb32", "megacap5_2017-2024_lb64", "sector5_2015-2022_lb32", "sector5_2015-2022_lb64", "sector5_2017-2024_lb32", "sector5_2017-2024_lb64"]
C = ["c1_2015-2022_lb32", "c1_2015-2022_lb64", "c2_2015-2022_lb32", "c2_2015-2022_lb64", "megacap5_2019-2026_lb32", "megacap5_2019-2026_lb64", "sector5_2019-2026_lb32", "sector5_2019-2026_lb64"]
part = sys.argv[1] if len(sys.argv) > 1 else "all"


def path(ds):
    return (REG.get(ds) or REGC[ds])["path"]


def nw_t(x, lag):
    x = np.asarray(x, dtype=float)
    n = len(x)
    xc = x - x.mean()
    var = float(np.dot(xc, xc)) / n
    for k in range(1, lag + 1):
        var += 2.0 * (1.0 - k / (lag + 1.0)) * float(np.dot(xc[k:], xc[:-k])) / n
    return float(x.mean() / math.sqrt(var / n)) if var > 0 else float("nan")


def per_date(rows):
    y, p, m, dates = (np.asarray(rows[k]) for k in ("y", "pred", "train_mean", "date"))
    diff = (y - m) ** 2 - (y - p) ** 2
    order = np.argsort(dates, kind="stable")
    _u, starts = np.unique(dates[order], return_index=True)
    return np.add.reduceat(diff[order], starts)


if part in ("all", "nw"):
    POS = {"d": 16, "proto": {"alignment": "current", "features": "ret_range", "target": "abs"}, "readout": "linear", "ridge": "gcv", "theta": None}
    print("positive control dm_t by Newey-West lag (harness lag rule first)")
    n_pass = {7: 0, 15: 0, 30: 0, 60: 0, 120: 0}
    for ds in D + C:
        res = H.run_crossval(H.load_arrays(path(ds)), POS, keep_predictions=True, fast=True)
        rows = {k: np.asarray(v) for k, v in res["_rows"].items()}
        x = per_date(rows)
        lag0 = res["pooled"]["dm_nw_lag"]
        ts = {L: nw_t(x, L) for L in (lag0, 15, 30, 60, 120)}
        ac = [float(np.corrcoef(x[k:], x[:-k])[0, 1]) for k in (1, 5, 20)]
        for L in n_pass:
            n_pass[L] += int(ts.get(L, ts[lag0] if L == 7 else float("nan")) > 2)
        print(f"  {ds:26s} T={len(x)} R2os {res['pooled']['r2_os_vs_trainmean']:+.4f}  " + "  ".join(f"lag{L}:{t:+.2f}" for L, t in ts.items()) + f"   acf(1,5,20) of loss diff {ac[0]:+.3f} {ac[1]:+.3f} {ac[2]:+.3f}")
    print("  datasets with dm_t > 2 by lag:", n_pass)

if part in ("all", "ic"):
    print("\npooled IC of the CONSTANT train-mean predictor on returns (pure between-fold artefact)")
    for ds in D + C:
        arrays = H.load_arrays(path(ds))
        seq, _X, y = H.prepare_pool(arrays, dict(H.PROTO_DEFAULTS))
        folds, _ = H.build_folds(seq, n_folds=5, scheme="expanding", embargo=None, min_train=None, embargo_days=None)
        y = np.asarray(y, dtype=float).reshape(-1)
        ys, ms = [], []
        for f in folds:
            tr, ev = np.asarray(f.train_idx), np.asarray(f.eval_idx)
            ys.append(y[ev])
            ms.append(np.full(len(ev), y[tr].mean()))
        ys, ms = np.concatenate(ys), np.concatenate(ms)
        print(f"  {ds:26s} IC(train-mean predictor, y) = {np.corrcoef(ms, ys)[0, 1]:+.4f}")

if part in ("all", "records"):
    def load(name):
        with gzip.open(os.path.join(R, "results", name + ".jsonl.gz"), "rt") as fh:
            return [json.loads(line) for line in fh if line.strip()]

    g02 = [r for r in load("g02_prototypes") if r.get("ok")]
    print("\nreturn rows with features returns_min / ret_range: pooled IC vs mean WITHIN-fold IC (mean over 12 datasets)")
    acc = {}
    for r in g02:
        pr = r["cfg"].get("proto") or {}
        if pr.get("target", "y") != "y" or pr.get("features") not in ("returns_min", "ret_range"):
            continue
        k = f"{r['cfg']['readout']}/{r['cfg']['ridge']} {pr.get('features')} {pr.get('alignment')}"
        pf = [x for x in r["result"]["pooled"]["ic_per_fold"] if x is not None]
        acc.setdefault(k, []).append((r["result"]["pooled"]["ic_pearson"], float(np.mean(pf)), sum(x < 0 for x in pf), len(pf), r["dataset"]))
    for k, v in sorted(acc.items()):
        pooled = np.mean([a for a, *_ in v])
        within = np.mean([b for _, b, *_ in v])
        negfold = sum(c for _, _, c, _, _ in v)
        nf = sum(d for *_, d, _ in v)
        neg_ds = sum(b < 0 for _, b, *_ in v)
        print(f"  {k:44s} pooled IC {pooled:+.4f}  within-fold IC {within:+.4f}  datasets with within-fold IC<0 {neg_ds}/{len(v)}  folds IC<0 {negfold}/{nf}")
    g03 = [r for r in load("g03_volatility_control_trends") if r.get("ok")]
    print("\n|y| raw inputs, linear/gcv, previous (F.1 raw row): per-dataset pooled IC and within-fold IC")
    for r in sorted(g03, key=lambda r: r["dataset"]):
        pr = r["cfg"].get("proto") or {}
        if r["tags"]["block"] == "vol-features" and pr.get("features") == "raw" and pr.get("alignment") == "previous":
            pf = [x for x in r["result"]["pooled"]["ic_per_fold"] if x is not None]
            print(f"  {r['dataset']:26s} pooled IC {r['result']['pooled']['ic_pearson']:+.3f}  within-fold IC {np.mean(pf):+.3f}  R2os {r['result']['pooled']['r2_os_vs_trainmean']:+.3g}")

if part in ("all", "overlap"):
    print("\nC3 vs D overlap of (ticker, window_end_date) rows")

    def keys(ds, split):
        arrays = H.load_arrays(path(ds))
        seq = H.sequence_data_from_arrays(arrays, split)
        vocab = [str(s) for s in arrays["ticker_vocab"]]
        return {(vocab[int(t)], int(d)) for t, d in zip(seq.ticker_code, seq.window_end_date)}, (int(min(seq.window_end_date)), int(max(seq.window_end_date)))

    for u in ("megacap5", "sector5"):
        for lb in ("32", "64"):
            c3, c3_rng = keys(f"{u}_2019-2026_lb{lb}", "trainval")
            d_tv, d_rng = keys(f"{u}_2017-2024_lb{lb}", "trainval")
            d_te, d_te_rng = keys(f"{u}_2017-2024_lb{lb}", "test")
            print(f"  {u} lb{lb}: C3 crossval pool {len(c3)} rows {c3_rng}; shared with D 2017-2024 crossval pool {len(c3 & d_tv)} ({len(c3 & d_tv) / len(c3):.0%}); D test partition {d_te_rng} rows {len(d_te)}, of which inside C3's crossval pool {len(c3 & d_te)}")

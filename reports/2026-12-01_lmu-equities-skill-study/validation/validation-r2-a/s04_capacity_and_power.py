"""Lane B: (1) can the CARRIED rows detect the forecastable |y| target on raw inputs? (2) oracle power on returns;
(3) per-ticker-mean predictor on |y| (between-ticker component); (4) target_dt alone on |y|.

Imports the study harness read-only; writes only to this directory.
"""
import importlib.util
import json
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


# ---------------------------------------------------------------- (1) capacity of carried rows on |y|, raw inputs
if part in ("all", "capacity"):
    cfgs = {
        "(a) rff ridge 1e5": {"d": 16, "readout": "rff", "rff_features": 256, "rff_gamma": "median", "ridge": 100000.0, "proto": {"target": "abs"}},
        "(c) rff ridge 1.0": {"d": 16, "readout": "rff", "rff_features": 256, "rff_gamma": "median", "ridge": 1.0, "theta": None, "proto": {"target": "abs"}},
        "rff ridge 1000": {"d": 16, "readout": "rff", "rff_features": 256, "rff_gamma": "median", "ridge": 1000.0, "theta": None, "proto": {"target": "abs"}},
        "linear ridge 1e4": {"d": 16, "readout": "linear", "ridge": 10000.0, "theta": None, "proto": {"target": "abs"}},
        "linear ridge 1e6": {"d": 16, "readout": "linear", "ridge": 1000000.0, "theta": None, "proto": {"target": "abs"}},
    }
    for name, cfg in cfgs.items():
        cv, r2, dm, ic, skill = [], [], [], [], 0
        for ds in D:
            res = H.run_crossval(H.load_arrays(path(ds)), cfg, fast=True)
            p = res["pooled"]
            cv.append(res["cv_r2"])
            r2.append(p["r2_os_vs_trainmean"])
            dm.append(p["dm_t_vs_trainmean"])
            ic.append(p["ic_pearson"] or 0.0)
            skill += int(p["r2_os_vs_trainmean"] > 0 and (p["dm_t_vs_trainmean"] or -9) > 2)
        print(f"|y| raw inputs {name:20s} mean cv_r2 {np.mean(cv):+.4f}  R2os {np.mean(r2):+.4f} [{min(r2):+.4f},{max(r2):+.4f}]  dm_t {np.mean(dm):+.2f} [{min(dm):+.2f},{max(dm):+.2f}]  IC {np.mean(ic):+.3f}  skill {skill}/12", flush=True)

# ---------------------------------------------------------------- shared: pooled eval rows of the CV protocol
def eval_rows(ds, target="y"):
    arrays = H.load_arrays(path(ds))
    proto = {**H.PROTO_DEFAULTS, "target": target}
    seq, _X, y = H.prepare_pool(arrays, proto)
    folds, _ = H.build_folds(seq, n_folds=5, scheme="expanding", embargo=None, min_train=None, embargo_days=None)
    y = np.asarray(y, dtype=float).reshape(-1)
    out = {"y": [], "train_mean": [], "date": [], "ticker": [], "fold": [], "tdt": [], "tr_idx": [], "ev_idx": []}
    tcode = np.asarray(seq.ticker_code) if seq.ticker_code is not None else np.zeros(len(y), dtype=int)
    tdt = np.asarray(seq.fit_kwargs()["target_dt"], dtype=float)
    for k, f in enumerate(folds):
        tr, ev = np.asarray(f.train_idx), np.asarray(f.eval_idx)
        out["y"].append(y[ev])
        out["train_mean"].append(np.full(len(ev), y[tr].mean()))
        out["date"].append(np.asarray(seq.window_end_date)[ev])
        out["ticker"].append(tcode[ev])
        out["fold"].append(np.full(len(ev), k))
        out["tdt"].append(tdt[ev])
        out["tr_idx"].append(tr)
        out["ev_idx"].append(ev)
    return y, tcode, tdt, folds, {k: (np.concatenate(v) if k not in ("tr_idx", "ev_idx") else v) for k, v in out.items()}


# ---------------------------------------------------------------- (2) oracle power on the return target
if part in ("all", "power"):
    rng = np.random.default_rng(20261201)
    levels = [0.0005, 0.001, 0.002, 0.005, 0.01, 0.02, 0.05]
    reps = 200
    summary = {}
    for ds in D + C:
        _y, _t, _tdt, _f, rows = eval_rows(ds, "y")
        yv = rows["y"]
        sig_y = yv.std()
        res_ds = {}
        for rho in levels:
            hits, dms = 0, []
            s_sd = sig_y * np.sqrt(rho / (1.0 - rho))
            for _ in range(reps):
                s = rng.normal(0.0, s_sd, size=len(yv))
                y2 = yv + s  # the real returns are the noise; s is a perfectly known signal
                # the benchmark: each fold's train mean of y2 -- approximated by the fold's train mean of y (s has mean 0)
                m = rows["train_mean"]
                pm = H.pooled_metrics({"y": y2, "pred": m + s, "train_mean": m, "date": rows["date"], "ticker": rows["ticker"], "fold": rows["fold"]})
                dm = pm["dm_t_vs_trainmean"]
                dms.append(dm)
                hits += int(pm["r2_os_vs_trainmean"] > 0 and dm is not None and dm > 2)
            res_ds[rho] = (hits / reps, float(np.median(dms)))
        summary[ds] = res_ds
        print(f"{ds:26s} n_eval {len(yv):5d} n_dates {len(np.unique(rows['date'])):5d}  " + "  ".join(f"R2={rho:g}: P(skill)={v[0]:.2f} med_dm={v[1]:+.2f}" for rho, v in res_ds.items()), flush=True)
    json.dump({ds: {str(k): v for k, v in r.items()} for ds, r in summary.items()}, open(os.path.join(HERE, "s04_power.json"), "w"), indent=1)

# ---------------------------------------------------------------- (3) between-ticker component of |y|; (4) target_dt alone
if part in ("all", "between"):
    for ds in D + C:
        y, tcode, tdt, folds, rows = eval_rows(ds, "abs")
        preds_pt, preds_tdt = [], []
        for tr, ev in zip(rows["tr_idx"], rows["ev_idx"]):
            # per-ticker train-fold mean of |y|
            p = np.empty(len(ev))
            for c in np.unique(tcode[ev]):
                sel_tr = tcode[tr] == c
                p[tcode[ev] == c] = y[tr][sel_tr].mean() if sel_tr.any() else y[tr].mean()
            preds_pt.append(p)
            # |y| ~ a + b * target_dt, OLS on the train fold
            A = np.column_stack([np.ones(len(tr)), tdt[tr]])
            coef, *_ = np.linalg.lstsq(A, y[tr], rcond=None)
            preds_tdt.append(coef[0] + coef[1] * tdt[ev])
        base = {k: rows[k] for k in ("y", "train_mean", "date", "ticker", "fold")}
        pm_pt = H.pooled_metrics({**base, "pred": np.concatenate(preds_pt)})
        pm_td = H.pooled_metrics({**base, "pred": np.concatenate(preds_tdt)})
        print(f"{ds:26s} |y|: per-ticker train mean R2os {pm_pt['r2_os_vs_trainmean']:+.4f} dm_t {pm_pt['dm_t_vs_trainmean'] if pm_pt['dm_t_vs_trainmean'] is None else round(pm_pt['dm_t_vs_trainmean'], 2)} IC {pm_pt['ic_pearson'] if pm_pt['ic_pearson'] is None else round(pm_pt['ic_pearson'], 3)} | target_dt only R2os {pm_td['r2_os_vs_trainmean']:+.4f} dm_t {pm_td['dm_t_vs_trainmean']:+.2f} IC {pm_td['ic_pearson']:+.3f}", flush=True)

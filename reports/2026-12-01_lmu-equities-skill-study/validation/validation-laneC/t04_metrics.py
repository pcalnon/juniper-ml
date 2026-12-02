"""Independent re-derivation of pooled_metrics, and the abstention edge case for the DM statistic."""
import json
import math
import sys

sys.path.insert(0, "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/mossy-swimming-beaver/tmp/validation-laneC")
from hload import load_harness, registry  # noqa: E402

H = load_harness()
import numpy as np  # noqa: E402
from scipy import stats  # noqa: E402


def nw_t_indep(x):
    """Newey-West t of the mean, written from the textbook formula (Bartlett kernel)."""
    x = np.asarray(x, float)
    T = len(x)
    L = int(math.floor(4 * (T / 100.0) ** (2.0 / 9.0)))
    e = x - x.mean()
    s = np.sum(e * e) / T
    for k in range(1, L + 1):
        s += 2 * (1 - k / (L + 1)) * np.sum(e[k:] * e[:-k]) / T
    return x.mean() / math.sqrt(s / T), L


def pooled_indep(rows):
    y, p, m, dates = (np.asarray(rows[k], float) if k != "date" else np.asarray(rows[k]) for k in ("y", "pred", "train_mean", "date"))
    out = {}
    out["r2_os_vs_trainmean"] = 1 - np.sum((y - p) ** 2) / np.sum((y - m) ** 2)
    out["r2_os_vs_zero"] = 1 - np.sum((y - p) ** 2) / np.sum(y ** 2)
    out["r2_pooled"] = 1 - np.sum((y - p) ** 2) / np.sum((y - y.mean()) ** 2)
    out["ic_pearson"] = stats.pearsonr(p, y)[0]
    out["ic_spearman"] = stats.spearmanr(p, y)[0]
    nz = y != 0
    out["hit_rate"] = np.mean(np.sign(p[nz]) == np.sign(y[nz]))
    out["hit_rate_trainmean"] = np.mean(np.sign(m[nz]) == np.sign(y[nz]))
    per = {}
    for d, v in zip(dates.tolist(), ((y - m) ** 2 - (y - p) ** 2).tolist()):
        per[d] = per.get(d, 0.0) + v
    series = [per[d] for d in sorted(per)]
    out["dm_t_vs_trainmean"], out["dm_nw_lag"] = nw_t_indep(series)
    out["n_dates"] = len(series)
    return out


reg = registry()
for DS, cfg in [
    ("megacap5_2015-2022_lb32", {"readout": "rff", "ridge": 1.0, "rff_features": 256, "rff_gamma": "median", "d": 16, "theta": None}),
    ("megacap5_2015-2022_lb32", {"readout": "linear", "ridge": "gcv", "d": 16, "theta": None, "proto": {"target": "abs", "features": "ret_range", "alignment": "current"}}),
    ("aapl_2015-2022_lb32", {"readout": "linear", "ridge": 1000.0, "d": 16, "theta": None, "proto": {"features": "returns_min"}}),
]:
    arrays = H.load_arrays(reg[DS]["path"])
    res = H.run_crossval(arrays, cfg, keep_predictions=True, fast=True)
    rows = {k: np.asarray(v) for k, v in res["_rows"].items()}
    mine = pooled_indep(rows)
    theirs = res["pooled"]
    print(DS, json.dumps(cfg))
    for k, v in mine.items():
        t = theirs[k]
        rel = abs(v - t) / max(1e-300, abs(v)) if t is not None else None
        print(f"   {k:22s} harness={t!r:>26} indep={v!r:>26} rel={rel}")

# Abstention: is the abstained prediction EXACTLY the train mean the DM uses?
print("\n--- abstention edge case ---")
DS = "aapl_2017-2024_lb64"
arrays = H.load_arrays(reg[DS]["path"])
for cfg in [
    {"readout": "linear", "ridge": "gcv", "d": 16, "theta": 21.0, "proto": {"null_abstain": True}},
    {"readout": "linear", "ridge": "gcv", "d": 16, "theta": 182.0, "proto": {"null_abstain": True}},
    {"readout": "linear", "ridge": "gcv", "d": 16, "theta": 365.0, "proto": {"const_guard": 1e-8, "null_abstain": True}},
]:
    res = H.run_crossval(arrays, cfg, keep_predictions=True, fast=True)
    rows = {k: np.asarray(v) for k, v in res["_rows"].items()}
    nulls = [f["diagnostics"]["null_model"] for f in res["folds"]]
    for f in range(len(res["folds"])):
        sel = rows["fold"] == f
        dpm = rows["pred"][sel] - rows["train_mean"][sel]
        print(f"   fold {f} null={nulls[f]} max|pred-train_mean|={np.max(np.abs(dpm)):.3e} n_nonzero={int(np.sum(dpm != 0))}/{int(sel.sum())}")
    print("   dm_t", res["pooled"]["dm_t_vs_trainmean"], "r2os", res["pooled"]["r2_os_vs_trainmean"], "cv_r2", res["cv_r2"], json.dumps(cfg))

# np.mean of (n,1) vs mean(axis=0): the two train means the harness compares
rng = np.random.default_rng(0)
cnt = 0
for _ in range(2000):
    n = int(rng.integers(100, 5000))
    a = (rng.standard_normal((n, 1)) * 0.02).astype(np.float32).astype(float)
    if float(np.mean(a)) != float(a.mean(axis=0)[0]):
        cnt += 1
print("\nnp.mean(a) != a.mean(axis=0) for (n,1) arrays:", cnt, "of 2000")

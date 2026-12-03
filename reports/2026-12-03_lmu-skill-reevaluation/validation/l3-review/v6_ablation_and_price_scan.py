"""L3 result review, two checks under the pins (one process, 1 BLAS thread):

1. V6's "fold 2 (r2 -0.81) is driven by total_shares, order 15": refit carried row (d) linear/gcv fold 2 of
   aapl_2017-2024_lb64 (must equal the stored S1 fold r2 bit for bit), then measure each feature's share of the
   prediction's variance and the fold r2 with that feature's terms (or the single column) removed, i.e. its
   standardised columns set to their train mean 0.
2. No third-party price rows in the committed L3 outputs: every number in the committed JSON, DOT and Mermaid files
   is looked up among the distinct values of that dataset's X and y arrays (all partitions).
Writes tmp/reeval-l3-review/v6_ablation_and_price_scan.json. Prints no data values.
"""

import gzip
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
OUT = REPO / "tmp" / "reeval-l3-review" / "v6_ablation_and_price_scan.json"
L3 = REPO / "reports" / "2026-12-03_lmu-skill-reevaluation" / "l3"
S1 = REPO / "reports" / "2026-12-01_lmu-equities-skill-study" / "results" / "s1_ofat.jsonl.gz"
HELPER = REPO / "util" / "ad-hoc" / "2026-12-03_lmu_reeval_pinned_env.py"
NAME = "aapl_2017-2024_lb64"

spec = importlib.util.spec_from_file_location("lmu_reeval_pinned_env", HELPER)
pinned = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = pinned
spec.loader.exec_module(pinned)
record = pinned.activate(blas_threads="1")
H = pinned.load_harness()
arch = pinned.archive_paths()
import numpy as np  # noqa: E402

registry = json.loads(Path(arch["datasets_registry"]).read_text(encoding="utf-8"))
entry = registry[NAME]
npz = Path(entry["path"])
assert hashlib.sha256(npz.read_bytes()).hexdigest() == entry["npz_sha256"], "archive member does not match its registry sha256"
arrays = H.load_arrays(str(npz))

# the stored S1 record of carried row (d): linear, gcv, d 16, theta auto, no RFF keys, no proto
stored = []
with gzip.open(S1, "rt", encoding="utf-8") as fh:
    for line in fh:
        rec = json.loads(line)
        cfg = rec.get("cfg") or {}
        if rec.get("dataset") == NAME and rec.get("ok") and not cfg.get("proto") and cfg.get("readout") == "linear" and cfg.get("ridge") == "gcv" and cfg.get("d") == 16 and cfg.get("theta") is None and not cfg.get("rff_features"):
            stored.append(rec)
assert stored and all(r["result"]["fold_r2"] == stored[0]["result"]["fold_r2"] for r in stored)
cfg = stored[0]["cfg"]
proto = {**H.PROTO_DEFAULTS, **(cfg.get("proto") or {})}
protocol = {**H.PROTOCOL_DEFAULTS, **{k: cfg[k] for k in H.PROTOCOL_DEFAULTS if k in cfg}}
seq, X, y = H.prepare_pool(arrays, proto)
folds, _ = H.build_folds(seq, n_folds=protocol["n_folds"], scheme=protocol["scheme"], embargo=protocol["embargo"], min_train=protocol["min_train"], embargo_days=protocol["embargo_days"])
aux = {k: np.asarray(v) for k, v in seq.fit_kwargs().items()}
y2 = y if y.ndim > 1 else y[:, None]
feats = list(H.FEATURE_NAMES)
d = 16
result = {"activate_model": record["pins_verified"]["model"]["version"], "dataset": NAME, "stored_task_ids": [r["task_id"] for r in stored], "folds": []}
for k in range(len(folds)):
    tr = np.asarray(folds[k].train_idx)
    ev = np.asarray(folds[k].eval_idx)
    model = H.make_model(cfg)
    model.fit(X[tr], y2[tr], X_val=None, y_val=None, on_event=None, **{a: v[tr] for a, v in aux.items()})
    ev_aux = {a: v[ev] for a, v in aux.items()}
    pred = np.asarray(model.predict(X[ev], **ev_aux), dtype=float).reshape(-1, 1)
    yev = y2[ev]
    r2 = H.regression_metrics(yev, pred)["r2"]
    ro = model._readout
    M = model._memory_block(X[ev], ev_aux.get("dt"), ev_aux.get("readout_mask"), ev_aux.get("seq_lengths"))
    mz = (M - ro._mean) / ro._std
    coef = ro.coef[:, 0]
    terms = mz * coef[: len(feats) * d][None, :]
    var_pred = float(np.var(pred[:, 0]))
    per_feature = []
    for f, name in enumerate(feats):
        tf = terms[:, f * d : (f + 1) * d].sum(axis=1)
        p_wo = pred[:, 0] - tf
        per_feature.append({
            "feature": name,
            "cov_share_of_pred_variance": float(np.cov(tf, pred[:, 0], bias=True)[0, 1] / var_pred) if var_pred > 0 else None,
            "r2_without_feature_terms": H.regression_metrics(yev, p_wo[:, None])["r2"],
        })
    j_star = int(np.argmax(np.max(np.abs(terms), axis=0)))
    p_wo_col = pred[:, 0] - terms[:, j_star]
    tr_mean = float(np.mean(y2[tr]))
    row = {
        "fold": k,
        "r2": r2,
        "r2_equals_stored": r2 == stored[0]["result"]["fold_r2"][k],
        "largest_single_column": {"feature": feats[j_star // d], "order": j_star % d, "r2_without_that_column": H.regression_metrics(yev, p_wo_col[:, None])["r2"], "cov_share_of_pred_variance": float(np.cov(terms[:, j_star], pred[:, 0], bias=True)[0, 1] / var_pred)},
        "r2_intercept_only_train_mean": H.regression_metrics(yev, np.full_like(pred, tr_mean))["r2"],
        "per_feature_sorted_by_cov_share": sorted(per_feature, key=lambda e: -(e["cov_share_of_pred_variance"] or 0.0))[:5],
    }
    result["folds"].append(row)

# ---- price-row scan ----
values = set()
for key in ("X_train", "X_val", "X_test", "y_train", "y_val", "y_test"):
    if key in arrays:
        a = np.asarray(arrays[key], dtype=float).ravel()
        values.update(float(v) for v in np.unique(a[np.isfinite(a)]))
result["distinct_data_values"] = len(values)


def numbers(node, path, out):
    if isinstance(node, dict):
        for k2, v in node.items():
            numbers(v, f"{path}/{k2}", out)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            numbers(v, f"{path}[{i}]", out)
    elif isinstance(node, (int, float)) and not isinstance(node, bool):
        out.append((path, float(node)))


hits = {}
counts = {}
for p in sorted(L3.iterdir()):
    found = []
    if p.suffix == ".json":
        numbers(json.loads(p.read_text(encoding="utf-8")), "", found)
    elif p.suffix in (".dot", ".mmd"):
        found = [(f"token{i}", float(t)) for i, t in enumerate(re.findall(r"-?\d+(?:\.\d+)?(?:e-?\d+)?", p.read_text(encoding="utf-8")))]
    else:
        continue
    counts[p.name] = len(found)
    matched = [(path, v) for path, v in found if v in values]
    nontrivial = [(path, v) for path, v in matched if not (float(v).is_integer() and abs(v) <= 4096)]
    hits[p.name] = {"numbers": len(found), "matches_any_data_value": len(matched), "nontrivial_matches": len(nontrivial), "nontrivial_paths": [path for path, _ in nontrivial][:20]}
result["price_scan"] = hits
OUT.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
print(json.dumps(result, indent=1))

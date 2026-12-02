"""Part B parity checks, recomputed from stored vs harness fold values."""
import json
import os
import re
import statistics

from vlib import R


def rd(fn):
    with open(os.path.join(R, fn)) as fh:
        return [json.loads(line) for line in fh if line.strip()]


def chk(fn):
    recs = rd(fn)
    n = len(recs)
    exact = 0
    mx = 0.0
    diag = 0
    flag_mismatch = 0
    folds = []
    for r in recs:
        a, b = r["stored_fold_r2"], r["harness_fold_r2"]
        assert len(a) == len(b)
        d = max(abs(x - y) for x, y in zip(a, b))
        e = all(x == y for x, y in zip(a, b))
        exact += e
        mx = max(mx, d)
        diag += bool(r["diagnostics_equal"])
        if e != r["exact"] or abs(d - r["max_abs_diff"]) > 0:
            flag_mismatch += 1
        folds.append(len(a))
    cells = [r.get("cell_id") or re.search(r"/cells/(c\d+)", r["run"]).group(1) for r in recs]
    print(f"{fn}: n={n} exact={exact} max|d|={mx:.3g} diag_equal={diag} self-flag mismatches={flag_mismatch} folds={sorted(set(folds))}")
    return recs, cells


r1, c1 = chk("parity_blas1.jsonl")
print("  readouts:", sorted({(r["cfg"]["readout"], str(r["cfg"]["ridge"])) for r in r1}))
print("  thread fp:", sorted({r["fingerprint"]["blas_threads"] for r in r1}))
print("  exact cells:", [c for c, r in zip(c1, r1) if r["stored_fold_r2"] == r["harness_fold_r2"]])
rn, cn = chk("parity_blas_native.jsonl")
print("  cells:", cn, "service_thread_env:", [r.get("service_thread_env") for r in rn], "fp:", sorted({r["fingerprint"]["blas_threads"] for r in rn}))
rl, cl = chk("parity_l1_blas2.jsonl")
print("  fp:", sorted({r["fingerprint"]["blas_threads"] for r in rl}), "service env sample:", rl[0].get("service_thread_env"))
print("  4-fold cells:", [(c, len(r["stored_fold_r2"])) for c, r in zip(cl, rl) if len(r["stored_fold_r2"]) != 5])
print("  cfgs:", sorted({json.dumps(r["cfg"], sort_keys=True) for r in rl}))
print("  runs sample:", rl[0]["run"])
h = rd("holdout_parity_native.jsonl")
for r in h:
    print("holdout", r["cell_id"], "exact_pred", r["exact_predictions"], "max|d|", r["max_abs_pred_diff"], "diag", r["diagnostics_equal"], "train_metrics", r["train_metrics_equal"], "n_test", r["n_test"])

fc = rd("fast_check.jsonl")
print("\nfast_check records", len(fc), "keys", sorted(fc[0].keys()))
for r in fc[:2]:
    print(json.dumps({k: v for k, v in r.items() if k not in ("fingerprint",)}, sort_keys=True)[:800])

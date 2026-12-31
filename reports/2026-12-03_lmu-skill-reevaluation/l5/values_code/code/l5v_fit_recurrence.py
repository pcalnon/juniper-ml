#!/usr/bin/env python3
"""
Compute V11's HAR and train-mean half (q's L_trainmean, L_har_full and L_har_lagged) for line L5 in JuniperRecurrence by two independent paths.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-21
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L5 values code, lane L5VC)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: tmp/reeval/l5/values_code_rev6b/DESIGN.md; tmp/reeval/l5/values_code_rev6b/FIT_INTERFACE.md;
         tmp/reeval/s14/l5_preregistration_DRAFT_v0_3_rev8.md (L5-1.1 (c), L5-2.4 (b), L5-7.2);
         tmp/reeval/s14/VALUES_SPEC_v0_3_rev8.txt (G3, V11); pinned to rev8 as landed (lane L5VC6B round 11, 2026-12-26; the section numbers above are rev8's, unchanged from rev7's); rev7 as landed (tmp/reeval/s14/*_rev7.*) and rev6 as landed (tmp/reeval/s13/) superseded (l5v_common.py DRAFT, VALUES_SPEC); tmp/reeval/l5/prereg_v0_3_rev/REPIN_LIST_rev3.txt (R12, R13b, R17)

R17 (lane L5VC): lane L5VP's tmp/reeval/l5/values_prep/code/l5v_fit_recurrence.py split; this file, under the same name, keeps its HAR and
train-mean code (_q_path_a and _q_path_b without their GARCH parts, har_fit_a, har_fit_b, _b_har_value, _har_design,
_rv_a) and imports neither arch nor the model nor the harness; the GARCH(1,1) part moved to l5v_fit_garch.py, which
runs in JuniperCascor1 (ruling L5V-Q10), and q_combine_a / q_combine_b moved to l5v_path_a.py / l5v_path_b.py, where
the driver combines the two processes' outputs. HAR's target and pooling are the options g2_h1_target and
g3_har_pooling (ruled rv1 and per_ticker: L5V-Q2 A, L5V-Q3 A; R13b, nothing else changed).

Run it in JuniperRecurrence, one process, one BLAS thread:

    PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
      /opt/miniforge3/envs/JuniperRecurrence/bin/python -B -s l5v_fit_recurrence.py --inputs FIT_INPUTS.npz \
      --inputs-sha256 HEX --out HAR_OUTPUTS.json [--max-datasets N]

Path A: statsmodels OLS, vectorized numpy, numpy.mean. Path B: numpy.linalg.lstsq, per-row loops, math.fsum. Shared:
the inputs and HAR's regressors. Exit 0, 2 on a refusal, 1 otherwise.
"""

from __future__ import annotations

import argparse
import importlib.util
import math
import os
import sys
from importlib import metadata
from pathlib import Path
from typing import Any

import numpy as np
from statsmodels.regression.linear_model import OLS

HERE = Path(__file__).resolve().parent
_SPEC = importlib.util.spec_from_file_location("l5v_fit_shared", HERE / "l5v_fit_shared.py")
if _SPEC is None or _SPEC.loader is None:
    raise SystemExit("cannot load l5v_fit_shared.py")
SH = importlib.util.module_from_spec(_SPEC)
sys.modules["l5v_fit_shared"] = SH
_SPEC.loader.exec_module(SH)
Refusal = SH.Refusal

SCHEMA_OUT = "l5v-har-outputs-1"
TIMING_KEYS = ("har_fit_seconds_a", "har_fit_seconds_b")
FORBIDDEN_MODULES = ("arch", "juniper_recurrence_model", "juniper_recurrence", "juniper_data_client")


def _har_design(past: np.ndarray, lagged: bool) -> np.ndarray:
    """Shared HAR regressors [1, |r| over 1, mean |r| over 5, mean |r| over 22 sessions]: columns 0, 0..4, 0..21 (full)
    or 1, 1..5, 1..22 (lagged: day t removed)."""
    absolute = np.abs(past)
    c0 = 1 if lagged else 0
    return np.column_stack([np.ones(past.shape[0]), absolute[:, c0], absolute[:, c0 : c0 + 5].mean(axis=1), absolute[:, c0 : c0 + 22].mean(axis=1)])


# --- path A ---------------------------------------------------------------------------------------------------------


def har_fit_a(design: np.ndarray, target: np.ndarray) -> np.ndarray:
    """Path A: HAR's least squares by statsmodels OLS (pinv)."""
    return np.asarray(OLS(np.asarray(target, dtype=np.float64), np.asarray(design, dtype=np.float64)).fit().params, dtype=np.float64)


def _rv_a(y1: np.ndarray, last_row: np.ndarray, ticker: np.ndarray, h: int) -> np.ndarray:
    sq = y1 * y1
    n = sq.shape[0]
    rv = np.zeros(n)
    for lag in range(h):
        rv[: n - lag] += sq[lag:]
    rv[np.arange(n) + h - 1 > last_row[ticker]] = np.nan
    return rv


def _q_har_a(ds: dict[str, Any], h: int, options: dict[str, Any], designs: dict[str, np.ndarray], timings: dict[str, list[Any]]) -> dict[str, Any]:
    """Path A at one (dataset, h): the train-mean and HAR (full and lagged) mean QLIKE, vectorized numpy."""
    y1, tick = ds["y1"], ds["ticker"]
    n_t = len(ds["tickers"])
    rv = _rv_a(y1, ds["last_row"], tick, h)
    absret = h == 1 and options["g2_h1_target"] == "absret_k_g2"
    target = np.abs(y1) if absret else rv
    per_ticker = options["g3_har_pooling"] == "per_ticker"
    qff = options["qlike_floor_fraction"]
    losses: dict[str, list[np.ndarray]] = {"tm": [], "full": [], "lagged": []}
    dropped = 0
    har_coef: dict[str, list[Any]] = {"full": [], "lagged": []}
    har_k: dict[str, list[Any]] | None = {"full": [], "lagged": []} if absret else None
    for k in range(SH.N_FOLDS):
        tr, ev = ds["train"][(h, k)], ds["eval"][(h, k)]
        tr_code, ev_code = tick[tr], tick[ev]
        has_eval = np.array([bool(np.any(ev_code == j)) for j in range(n_t)])
        tm = np.array([float(np.mean(rv[tr[tr_code == j]])) if np.any(tr_code == j) else np.nan for j in range(n_t)])
        floor_row = qff * tm[ev_code]
        forecasts: dict[str, np.ndarray] = {"tm": tm[ev_code]}
        for variant in ("full", "lagged"):
            design = designs[variant]
            if per_ticker:
                fc = np.full(ev.shape[0], np.nan)
                coefs: list[Any] = []
                ks: list[Any] = []
                for j in range(n_t):
                    if not has_eval[j]:
                        coefs.append(None)
                        ks.append(None)
                        continue
                    rows_j = tr[tr_code == j]
                    start = SH._clock()
                    coef = har_fit_a(design[rows_j], target[rows_j])
                    timings["har_fit_seconds_a"].append([int(rows_j.shape[0]), *SH._since(start)])
                    mask = ev_code == j
                    g = design[ev[mask]] @ coef
                    k_factor = None
                    if absret:
                        k_factor = float(np.mean(y1[rows_j] ** 2) / np.mean((design[rows_j] @ coef) ** 2))
                        g = k_factor * g * g
                    fc[mask] = g
                    coefs.append(coef.tolist())
                    ks.append(k_factor)
                har_coef[variant].append(coefs)
                if har_k is not None:
                    har_k[variant].append(ks)
            else:
                start = SH._clock()
                coef = har_fit_a(design[tr], target[tr])
                timings["har_fit_seconds_a"].append([int(tr.shape[0]), *SH._since(start)])
                g = design[ev] @ coef
                k_factor = None
                if absret:
                    k_factor = float(np.mean(y1[tr] ** 2) / np.mean((design[tr] @ coef) ** 2))
                    g = k_factor * g * g
                fc = g
                har_coef[variant].append(coef.tolist())
                if har_k is not None:
                    har_k[variant].append(k_factor)
            forecasts[variant] = fc
        proxy = rv[ev]
        keep = proxy != 0.0
        dropped += int(np.sum(~keep))
        for name, fc in forecasts.items():
            floored = np.maximum(fc, floor_row)[keep]
            ratio = proxy[keep] / floored
            losses[name].append(ratio - np.log(ratio) - 1.0)
    means = {name: float(np.mean(np.concatenate(parts))) for name, parts in losses.items()}
    return {"L_trainmean": means["tm"], "L_har_full": means["full"], "L_har_lagged": means["lagged"], "n_rows": int(sum(part.shape[0] for part in losses["tm"])), "dropped_rv0": dropped, "har_coef": har_coef, "har_k": har_k}


# --- path B ---------------------------------------------------------------------------------------------------------


def har_fit_b(design: np.ndarray, target: np.ndarray) -> np.ndarray:
    """Path B: HAR's least squares by numpy.linalg.lstsq."""
    coef, _, _, _ = np.linalg.lstsq(np.asarray(design, dtype=np.float64), np.asarray(target, dtype=np.float64), rcond=None)
    return np.asarray(coef, dtype=np.float64)


def _b_har_value(coef: list[float], x: list[float]) -> float:
    """Path B: one row's HAR value, coef . x, written out."""
    return coef[0] * x[0] + coef[1] * x[1] + coef[2] * x[2] + coef[3] * x[3]


def _q_har_b(ds: dict[str, Any], h: int, options: dict[str, Any], designs: dict[str, np.ndarray], timings: dict[str, list[Any]]) -> dict[str, Any]:
    """Path B at one (dataset, h): per-row Python loops, RV_h by math.fsum, means by math.fsum, numpy lstsq for HAR."""
    y1_list = [float(v) for v in ds["y1"].tolist()]
    codes = [int(v) for v in ds["ticker"].tolist()]
    n_t = len(ds["tickers"])
    last_rows = [int(v) for v in ds["last_row"].tolist()]
    absret = h == 1 and options["g2_h1_target"] == "absret_k_g2"
    per_ticker = options["g3_har_pooling"] == "per_ticker"
    qff = float(options["qlike_floor_fraction"])
    rv_cache: dict[int, float] = {}
    terms: dict[str, list[float]] = {"tm": [], "full": [], "lagged": []}
    dropped = 0
    har_coef: dict[str, list[Any]] = {"full": [], "lagged": []}
    har_k: dict[str, list[Any]] | None = {"full": [], "lagged": []} if absret else None
    design_rows = {variant: designs[variant].tolist() for variant in ("full", "lagged")}

    def rv_of(row: int) -> float:
        if row not in rv_cache:
            if row + h - 1 > last_rows[codes[row]]:
                raise ValueError("RV_h past the ticker's last row")
            rv_cache[row] = math.fsum(v * v for v in y1_list[row : row + h])
        return rv_cache[row]

    def target_of(row: int) -> float:
        return abs(y1_list[row]) if absret else rv_of(row)

    def har_rows(variant: str, rows: list[int], eval_rows: list[int], out: dict[int, float]) -> tuple[list[float], Any]:
        x_rows = design_rows[variant]
        start = SH._clock()
        coef = har_fit_b(designs[variant][rows], np.array([target_of(t) for t in rows])).tolist()
        timings["har_fit_seconds_b"].append([len(rows), *SH._since(start)])
        k_factor = None
        if absret:
            fitted_sq = [_b_har_value(coef, x_rows[t]) ** 2 for t in rows]
            k_factor = (math.fsum(y1_list[t] ** 2 for t in rows) / len(rows)) / (math.fsum(fitted_sq) / len(rows))
        for t in eval_rows:
            g = _b_har_value(coef, x_rows[t])
            out[t] = k_factor * g * g if absret else g
        return coef, k_factor

    for k in range(SH.N_FOLDS):
        train_by: list[list[int]] = [[] for _ in range(n_t)]
        eval_by: list[list[int]] = [[] for _ in range(n_t)]
        for row in ds["train"][(h, k)].tolist():
            train_by[codes[row]].append(int(row))
        for row in ds["eval"][(h, k)].tolist():
            eval_by[codes[row]].append(int(row))
        train_mean = [math.fsum(rv_of(t) for t in rows_j) / len(rows_j) if rows_j else float("nan") for rows_j in train_by]
        har_fc: dict[str, dict[int, float]] = {"full": {}, "lagged": {}}
        for variant in ("full", "lagged"):
            if per_ticker:
                coefs: list[Any] = []
                ks: list[Any] = []
                for j in range(n_t):
                    if not eval_by[j]:
                        coefs.append(None)
                        ks.append(None)
                        continue
                    c, kf = har_rows(variant, train_by[j], eval_by[j], har_fc[variant])
                    coefs.append(c)
                    ks.append(kf)
                har_coef[variant].append(coefs)
                if har_k is not None:
                    har_k[variant].append(ks)
            else:
                rows_all = [t for j in range(n_t) for t in train_by[j]]
                c, kf = har_rows(variant, rows_all, [t for j in range(n_t) for t in eval_by[j]], har_fc[variant])
                har_coef[variant].append(c)
                if har_k is not None:
                    har_k[variant].append(kf)
        for j in range(n_t):
            floor_j = qff * train_mean[j]
            for t in eval_by[j]:
                proxy = rv_of(t)
                if proxy == 0.0:
                    dropped += 1
                    continue
                for name, raw_fc in (("tm", train_mean[j]), ("full", har_fc["full"][t]), ("lagged", har_fc["lagged"][t])):
                    fc = raw_fc if (math.isnan(raw_fc) or raw_fc >= floor_j) else floor_j
                    ratio = proxy / fc
                    terms[name].append(ratio - math.log(ratio) - 1.0 if math.isfinite(ratio) and ratio > 0.0 else float("nan"))
    n_rows = len(terms["tm"])
    means = {name: (math.fsum(values) / n_rows if n_rows else float("nan")) for name, values in terms.items()}
    return {"L_trainmean": means["tm"], "L_har_full": means["full"], "L_har_lagged": means["lagged"], "n_rows": n_rows, "dropped_rv0": dropped, "har_coef": har_coef, "har_k": har_k}


# --- orchestration ------------------------------------------------------------------------------------------------------


def _env_record() -> dict[str, Any]:
    return {
        "role": "har (JuniperRecurrence; L5-1.1 (c))",
        "python": sys.version,
        "executable": sys.executable,
        "numpy": np.__version__,
        "scipy": metadata.version("scipy"),
        "statsmodels": metadata.version("statsmodels"),
        "forbidden_modules_loaded": sorted(m for m in sys.modules if m.split(".")[0] in FORBIDDEN_MODULES),
        "thread_env": {key: os.environ.get(key) for key in SH.THREAD_ENV},
        "flags": {"dont_write_bytecode": bool(sys.flags.dont_write_bytecode), "no_user_site": bool(sys.flags.no_user_site), "isolated": bool(sys.flags.isolated), "ignore_environment": bool(sys.flags.ignore_environment)},
    }


def run(inputs_path: str | Path, inputs_sha256: str, out_path: str | Path, max_datasets: int | None = None) -> dict[str, Any]:
    if max_datasets is not None and (not SH._is_int(max_datasets) or max_datasets < 1):
        raise Refusal(f"--max-datasets {max_datasets!r} is not a positive integer")
    utc_start = SH._utc_now()
    loaded = SH._load_inputs(inputs_path, inputs_sha256)
    options = loaded["options"]
    datasets = loaded["datasets"] if max_datasets is None else loaded["datasets"][:max_datasets]
    timings: dict[str, list[Any]] = {key: [] for key in TIMING_KEYS}
    q_out: dict[str, Any] = {}
    for ds in datasets:
        designs = {"full": _har_design(ds["past"], lagged=False), "lagged": _har_design(ds["past"], lagged=True)}
        q_out[ds["name"]] = {str(h): {"rows": SH.kept_rows_digest(ds, h), "path_a": _q_har_a(ds, h, options, designs, timings), "path_b": _q_har_b(ds, h, options, designs, timings)} for h in ds["horizons"]}
        print(f"[l5v_fit_recurrence {SH._utc_now()}] V11 HAR {ds['name']} done", file=sys.stderr, flush=True)
    output = {"schema": SCHEMA_OUT, "role": "har", "inputs": SH.inputs_record(loaded), "env": _env_record(), "options": options, "max_datasets": max_datasets, "utc_start": utc_start, "utc_end": SH._utc_now(), "timings": timings, "q": q_out}
    SH._write_json_atomic(Path(out_path), output)
    return output


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Line L5's V11 HAR and train-mean half by two paths in JuniperRecurrence.")
    parser.add_argument("--inputs", required=True)
    parser.add_argument("--inputs-sha256", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--max-datasets", type=int, default=None)
    args = parser.parse_args(argv)
    try:
        run(args.inputs, args.inputs_sha256, args.out, max_datasets=args.max_datasets)
    except Refusal as exc:
        print(f"l5v_fit_recurrence: REFUSED: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())

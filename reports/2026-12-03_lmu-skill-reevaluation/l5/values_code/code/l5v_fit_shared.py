#!/usr/bin/env python3
"""
Line L5's fit scripts' shared, numpy-only helpers: the fit-inputs NPZ reader and its refusals, b_PW and the stationary-bootstrap resample indices both paths share, and the eval-row bookkeeping both fit processes record.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-21
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L5 values code, lane L5VC)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: tmp/reeval/l5/values_code_rev6b/FIT_INTERFACE.md; tmp/reeval/l5/values_code_rev6b/code/l5v_fit_garch.py (JuniperCascor1);
         tmp/reeval/l5/values_code_rev6b/code/l5v_fit_recurrence.py (JuniperRecurrence); tmp/reeval/s14/l5_preregistration_DRAFT_v0_3_rev8.md;
         tmp/reeval/s14/VALUES_SPEC_v0_3_rev8.txt; pinned to rev8 as landed (lane L5VC6B round 11, 2026-12-26; the section numbers above are rev8's, unchanged from rev7's); rev7 as landed (tmp/reeval/s14/*_rev7.*) and rev6 as landed (tmp/reeval/s13/) superseded (l5v_common.py DRAFT, VALUES_SPEC); tmp/reeval/l5/prereg_v0_3_rev/REPIN_LIST_rev3.txt (R17)

R17 (lane L5VC): lane L5VP's l5v_fit_recurrence.py lines 144 to 475 moved here unchanged except the option registry
(R6: g1_garch_convention has one choice, line L2's floor_m2 form; p8e_pooled_fits gains reuse_where_rows_equal, R9b)
and kept_rows_digest, so that the GARCH process (JuniperCascor1) and the HAR process (JuniperRecurrence) read the same
inputs the same way. It imports numpy and the standard library only. Nothing here computes a value of either path.
"""

from __future__ import annotations

import datetime
import hashlib
import io
import json
import math
import os
import time
from pathlib import Path
from typing import Any

import numpy as np

SCHEMA_IN = "l5v-fit-inputs-2"
N_PAST = 23
N_FOLDS = 5
NO_FOLD_KEY = 9
MIN_FIT_ROWS = 10
MIN_TRAIN_ROWS = 10
PERCENTILES = (2.5, 97.5)
#: R6/R10: the one GARCH convention left, line L2's floor_m2 (L5V-Q1 A): returns demeaned by their sample mean, the
#: recursion started at their sample variance, L2's bounds and three fixed starts. Lane L5VP's two arch conventions
#: are gone with arch (R17), so neither is admissible in any mode.
CONV_L2 = "l2_floor_m2_sample_variance_start"

OPTION_CHOICES = {
    "p8a_fit_unit": ("dataset_ticker_eval_rows", "per_fold_eval_rows"),
    "p8b_b_rule": ("max_2_15_bpw", "max_2h_15_bpw"),
    "p8b_b_and_2b": ("wider_of_b_and_2b", "b_only"),
    "p8c_table_read": ("linear_in_inv_nu", "linear_in_nu", "nearest_grid_nu"),
    "p8d_pool_nf": ("row_own_ticker", "dataset_mean_of_tickers"),
    "p8e_pooled_fits": ("reuse_where_rows_equal", "reuse_source_datasets", "own_fits"),
    "g1_garch_convention": (CONV_L2,),
    "g2_har_variant": ("full", "lagged", "stronger_of_both"),
    "g2_h1_target": ("rv1", "absret_k_g2"),
    "g3_har_pooling": ("per_ticker", "pooled_over_tickers"),
}
OPTION_INTS = ("p8b_B", "seed_entropy")
OPTION_FLOATS = ("delta_3", "qlike_floor_fraction")
DATASET_KEYS = ("name", "index", "lookback", "tickers", "horizons", "role", "pooled_sources")
THREAD_ENV = ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "PYTHONDONTWRITEBYTECODE")


class Refusal(Exception):
    """An input this script refuses (exit 2)."""


# --- shared helpers (no value arithmetic of either path) -------------------------------------------------------------


def _utc_now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _jsonable(obj: Any) -> Any:
    """Plain JSON types; float nan and inf become null."""
    if isinstance(obj, dict):
        return {str(k): _jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_jsonable(v) for v in obj]
    if isinstance(obj, np.ndarray):
        return [_jsonable(v) for v in obj.tolist()]
    if isinstance(obj, (bool, np.bool_)):
        return bool(obj)
    if isinstance(obj, (int, np.integer)):
        return int(obj)
    if isinstance(obj, (float, np.floating)):
        value = float(obj)
        return value if math.isfinite(value) else None
    return obj


def _write_json_atomic(path: Path, payload: dict[str, Any]) -> None:
    partial = path.with_name(path.name + ".partial")
    with open(partial, "w", encoding="utf-8") as fh:
        json.dump(_jsonable(payload), fh, indent=1, allow_nan=False)
        fh.write("\n")
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(partial, path)


def _clock() -> tuple[float, float]:
    return time.perf_counter(), time.process_time()


def _since(start: tuple[float, float]) -> tuple[float, float]:
    return time.perf_counter() - start[0], time.process_time() - start[1]


def _str0(npz: Any, key: str) -> str:
    if key not in npz.files:
        raise Refusal(f"the inputs lack the key {key!r}")
    arr = npz[key]
    if arr.ndim != 0 or arr.dtype.kind != "U":
        raise Refusal(f"{key!r} must be a 0-d str array (got ndim {arr.ndim}, dtype {arr.dtype})")
    return str(arr.item())


def _array(npz: Any, key: str, dtype: Any, ndim: int) -> np.ndarray:
    if key not in npz.files:
        raise Refusal(f"the inputs lack the key {key!r}")
    arr = npz[key]
    if arr.dtype != np.dtype(dtype) or arr.ndim != ndim:
        raise Refusal(f"{key!r} must be {np.dtype(dtype)} with {ndim} dimension(s) (got {arr.dtype}, {arr.ndim})")
    return np.ascontiguousarray(arr)


def _json_field(text: str, key: str) -> Any:
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise Refusal(f"{key!r} is not valid JSON: {exc}") from exc


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _check_options(raw: Any) -> dict[str, Any]:
    """Every option named, none unknown, each value valid; there are no defaults."""
    if not isinstance(raw, dict):
        raise Refusal("options_json is not a JSON object")
    required = list(OPTION_CHOICES) + list(OPTION_INTS) + list(OPTION_FLOATS)
    problems = []
    missing = [key for key in required if key not in raw]
    if missing:
        problems.append("missing options (no defaults): " + ", ".join(missing))
    unknown = sorted(key for key in raw if key not in required)
    if unknown:
        problems.append("unknown options: " + ", ".join(unknown))
    for key, allowed in OPTION_CHOICES.items():
        if key in raw and raw[key] not in allowed:
            problems.append(f"{key}={raw[key]!r} is not one of {list(allowed)}")
    for key in OPTION_INTS:
        if key in raw and not _is_int(raw[key]):
            problems.append(f"{key}={raw[key]!r} is not an integer")
    if _is_int(raw.get("p8b_B")) and raw["p8b_B"] < 1:
        problems.append("p8b_B must be at least 1")
    if _is_int(raw.get("seed_entropy")) and raw["seed_entropy"] < 0:
        problems.append("seed_entropy must be non-negative")
    for key in OPTION_FLOATS:
        if key in raw:
            value = raw[key]
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
                problems.append(f"{key}={value!r} is not a finite number")
    qff = raw.get("qlike_floor_fraction")
    if isinstance(qff, (int, float)) and not isinstance(qff, bool) and math.isfinite(float(qff)) and not 0.0 < float(qff) < 1.0:
        problems.append("qlike_floor_fraction must lie in (0, 1)")
    if problems:
        raise Refusal("; ".join(problems))
    out = dict(raw)
    for key in OPTION_FLOATS:
        out[key] = float(out[key])
    return out


def _load_table(npz: Any) -> dict[str, Any]:
    nus = _array(npz, "floor_nu", np.float64, 1)
    hs = _array(npz, "floor_h", np.int64, 1)
    vals = _array(npz, "floor_vals", np.float64, 2)
    source = _str0(npz, "floor_source")
    if hs.shape != (8,):
        raise Refusal(f"floor_h must have shape (8,) (got {hs.shape})")
    if nus.shape[0] < 2 or vals.shape != (8, nus.shape[0]):
        raise Refusal(f"floor_vals must have shape (8, K) with K = len(floor_nu) >= 2 (got {vals.shape}, K {nus.shape[0]})")
    if np.any(np.isnan(nus)) or np.any(nus == -np.inf) or np.any(nus[np.isfinite(nus)] <= 2.0):
        raise Refusal("floor_nu must hold finite values above 2 and at most one +inf (the Gaussian)")
    if int(np.sum(np.isinf(nus))) > 1 or np.unique(nus).shape[0] != nus.shape[0]:
        raise Refusal("floor_nu must not repeat a value (at most one +inf)")
    if np.any(hs < 1) or np.unique(hs).shape[0] != hs.shape[0]:
        raise Refusal("floor_h must hold distinct positive horizons")
    if not np.all(np.isfinite(vals)):
        raise Refusal("floor_vals must be finite")
    return {"nu": nus.astype(np.float64), "h": [int(v) for v in hs.tolist()], "vals": vals.astype(np.float64), "source": source}


def _load_datasets(npz: Any, raw: Any, table: dict[str, Any]) -> list[dict[str, Any]]:
    if not isinstance(raw, list) or not raw:
        raise Refusal("datasets_json must be a non-empty JSON list")
    out: list[dict[str, Any]] = []
    names: set[str] = set()
    indices: set[int] = set()
    for spec in raw:
        if not isinstance(spec, dict) or set(spec) != set(DATASET_KEYS):
            raise Refusal(f"each dataset must name exactly {list(DATASET_KEYS)} (got {sorted(spec) if isinstance(spec, dict) else type(spec).__name__})")
        name, index, lookback = spec["name"], spec["index"], spec["lookback"]
        tickers, horizons, role, sources = spec["tickers"], spec["horizons"], spec["role"], spec["pooled_sources"]
        if not isinstance(name, str) or not name or name in names:
            raise Refusal(f"dataset name {name!r} is empty, not a string or repeated")
        if not _is_int(index) or index < 0 or index in indices:
            raise Refusal(f"dataset {name}: index {index!r} is not a new non-negative integer")
        if not _is_int(lookback) or lookback < 1:
            raise Refusal(f"dataset {name}: lookback {lookback!r} is not a positive integer")
        if not isinstance(tickers, list) or not tickers or not all(isinstance(s, str) and s for s in tickers) or len(set(tickers)) != len(tickers):
            raise Refusal(f"dataset {name}: tickers must be distinct non-empty strings")
        if not isinstance(horizons, list) or not horizons or not all(_is_int(h) and h >= 1 for h in horizons) or len(set(horizons)) != len(horizons):
            raise Refusal(f"dataset {name}: horizons must be distinct positive integers")
        if 1 not in horizons:
            raise Refusal(f"dataset {name}: horizons must include 1 (M2 is fitted on the eval rows at h 1)")
        missing_h = [h for h in horizons if h not in table["h"]]
        if missing_h:
            raise Refusal(f"dataset {name}: horizons {missing_h} are not in floor_h {table['h']}")
        if role == "study":
            if sources is not None:
                raise Refusal(f"dataset {name}: a study dataset's pooled_sources must be null")
        elif role == "pooled":
            if not isinstance(sources, list) or len(sources) != len(tickers) or not all(isinstance(p, list) and len(p) == 2 and all(isinstance(x, str) for x in p) for p in sources):
                raise Refusal(f"dataset {name}: pooled_sources must list one [source dataset, symbol] per ticker")
        else:
            raise Refusal(f"dataset {name}: role {role!r} is not 'study' or 'pooled'")
        names.add(name)
        indices.add(index)
        out.append(_load_dataset_arrays(npz, dict(spec)))
    by_name = {ds["name"]: ds for ds in out}
    for ds in out:
        if ds["role"] != "pooled":
            continue
        for src, sym in ds["pooled_sources"]:
            if src not in by_name or by_name[src]["role"] != "study" or sym not in by_name[src]["tickers"]:
                raise Refusal(f"dataset {ds['name']}: pooled source [{src}, {sym}] is not a study dataset's ticker")
    return out


def _load_dataset_arrays(npz: Any, ds: dict[str, Any]) -> dict[str, Any]:
    pre = f"d{ds['index']}_"
    name = ds["name"]
    ticker = _array(npz, pre + "ticker", np.int32, 1).astype(np.int64)
    date = _array(npz, pre + "date", np.int32, 1).astype(np.int64)
    y1 = _array(npz, pre + "y1", np.float64, 1)
    past = _array(npz, pre + "past", np.float64, 2)
    n = ticker.shape[0]
    n_t = len(ds["tickers"])
    if n < 1 or date.shape != (n,) or y1.shape != (n,) or past.shape != (n, N_PAST):
        raise Refusal(f"dataset {name}: arrays disagree in length or past is not (n, {N_PAST})")
    if not (np.all(np.isfinite(y1)) and np.all(np.isfinite(past))):
        raise Refusal(f"dataset {name}: y1 and past must be finite")
    if ticker.min() < 0 or ticker.max() >= n_t or np.unique(ticker).shape[0] != n_t:
        raise Refusal(f"dataset {name}: ticker codes must be exactly 0..{n_t - 1}")
    if np.any(np.diff(ticker) < 0):
        raise Refusal(f"dataset {name}: rows are not sorted by ticker code")
    same = np.diff(ticker) == 0
    if np.any(np.diff(date)[same] <= 0):
        raise Refusal(f"dataset {name}: dates are not strictly increasing within a ticker")
    first_row = np.searchsorted(ticker, np.arange(n_t), side="left").astype(np.int64)
    last_row = (np.searchsorted(ticker, np.arange(n_t), side="right") - 1).astype(np.int64)
    last_of_row = last_row[ticker]
    first_of_row = first_row[ticker]
    train: dict[tuple[int, int], np.ndarray] = {}
    evals: dict[tuple[int, int], np.ndarray] = {}
    for h in ds["horizons"]:
        for k in range(N_FOLDS):
            tr = np.sort(_array(npz, f"{pre}h{h}_f{k}_train", np.int64, 1))
            ev = np.sort(_array(npz, f"{pre}h{h}_f{k}_eval", np.int64, 1))
            for label, rows in (("train", tr), ("eval", ev)):
                if rows.size and (rows[0] < 0 or rows[-1] >= n or np.any(np.diff(rows) == 0)):
                    raise Refusal(f"dataset {name}: h {h} fold {k} {label} rows are out of range or repeated")
                if rows.size and np.any(rows + h - 1 > last_of_row[rows]):
                    raise Refusal(f"dataset {name}: h {h} fold {k} {label} rows reach past their ticker's last row (RV_h undefined)")
            if np.intersect1d(tr, ev).size:
                raise Refusal(f"dataset {name}: h {h} fold {k} train and eval rows overlap")
            if ev.size and np.any(ev == first_of_row[ev]):
                raise Refusal(f"dataset {name}: h {h} fold {k} has an eval row at its ticker's first row (no variance forecast origin)")
            for code in np.unique(ticker[ev]).tolist():
                if int(np.sum(ticker[tr] == code)) < MIN_TRAIN_ROWS:
                    raise Refusal(f"dataset {name}: h {h} fold {k} ticker code {code} has eval rows but fewer than {MIN_TRAIN_ROWS} training rows")
            train[(h, k)] = tr
            evals[(h, k)] = ev
    ds.update({"ticker": ticker, "date": date, "y1": y1, "past": past, "n": n, "first_row": first_row, "last_row": last_row, "train": train, "eval": evals})
    return ds


def _load_inputs(inputs_path: str | Path, inputs_sha256: str) -> dict[str, Any]:
    path = Path(inputs_path)
    with open(path, "rb") as fh:
        raw_bytes = fh.read()
    sha_read = hashlib.sha256(raw_bytes).hexdigest()
    sha_given = str(inputs_sha256).strip().lower()
    if sha_read != sha_given:
        raise Refusal(f"the inputs' sha256 {sha_read} differs from --inputs-sha256 {sha_given}")
    try:
        npz = np.load(io.BytesIO(raw_bytes), allow_pickle=False)
    except (ValueError, OSError) as exc:
        raise Refusal(f"the inputs are not a readable NPZ without pickles: {exc}") from exc
    schema = _str0(npz, "schema")
    if schema != SCHEMA_IN:
        raise Refusal(f"schema {schema!r} is not {SCHEMA_IN!r}")
    options = _check_options(_json_field(_str0(npz, "options_json"), "options_json"))
    table = _load_table(npz)
    datasets = _load_datasets(npz, _json_field(_str0(npz, "datasets_json"), "datasets_json"), table)
    return {"path": str(path), "sha256_given": sha_given, "sha256_read": sha_read, "options": options, "table": table, "datasets": datasets}


# --- shared: the stationary bootstrap (indices used by both paths) and b_PW -----------------------------------------


def pw_block_length(x: np.ndarray) -> dict[str, float]:
    """Politis and White's (2004) automatic block length with Patton, Politis and White's (2009) correction: b_sb for the
    stationary bootstrap (D_SB = 2 g(0)^2), b_cb for the circular block bootstrap ((4/3) g(0)^2). m_hat is the smallest m
    with |rho(m + k)| < 2 sqrt(log10(N) / N) for k = 1..K_N, K_N = max(5, ceil(sqrt(log10 N))); M = min(max(2 m_hat, 2),
    m_max), m_max = ceil(sqrt(N)) + K_N; flat-top weights; the length is capped at ceil(min(3 sqrt(N), N / 3))."""
    arr = np.asarray(x, dtype=np.float64)
    n = int(arr.shape[0])
    if n < 4:
        return {"b_sb": 1.0, "b_cb": 1.0, "m_hat": 0, "M": 0}
    k_n = max(5, int(math.ceil(math.sqrt(math.log10(n)))))
    m_max = int(math.ceil(math.sqrt(n))) + k_n
    crit = 2.0 * math.sqrt(math.log10(n) / n)
    centered = arr - arr.mean()
    max_lag = min(m_max + k_n, n - 1)
    acv = np.array([float(np.dot(centered[: n - lag], centered[lag:])) / n for lag in range(max_lag + 1)])
    acv = np.concatenate([acv, np.zeros(m_max + k_n + 1 - acv.shape[0])])
    if acv[0] <= 0.0:
        return {"b_sb": 1.0, "b_cb": 1.0, "m_hat": 0, "M": 0}
    rho = acv / acv[0]
    m_hat = m_max
    for m in range(m_max + 1):
        if np.all(np.abs(rho[m + 1 : m + k_n + 1]) < crit):
            m_hat = m
            break
    big_m = min(max(2 * m_hat, 2), m_max)
    lags = np.arange(1, big_m + 1, dtype=np.float64)
    ratio = np.abs(lags / big_m)
    weights = np.where(ratio <= 0.5, 1.0, np.where(ratio <= 1.0, 2.0 * (1.0 - ratio), 0.0))
    g_cap = 2.0 * float(np.sum(weights * lags * acv[1 : big_m + 1]))
    g_zero = float(acv[0] + 2.0 * np.sum(weights * acv[1 : big_m + 1]))
    b_max = float(math.ceil(min(3.0 * math.sqrt(n), n / 3.0)))
    if g_zero <= 0.0:
        return {"b_sb": b_max, "b_cb": b_max, "m_hat": m_hat, "M": big_m}
    b_sb = ((2.0 * g_cap**2) / (2.0 * g_zero**2)) ** (1.0 / 3.0) * n ** (1.0 / 3.0)
    b_cb = ((2.0 * g_cap**2) / ((4.0 / 3.0) * g_zero**2)) ** (1.0 / 3.0) * n ** (1.0 / 3.0)
    return {"b_sb": float(min(b_sb, b_max)), "b_cb": float(min(b_cb, b_max)), "m_hat": m_hat, "M": big_m}


def stationary_bootstrap_indices(n: int, mean_block: float, reps: int, rng: np.random.Generator) -> np.ndarray:
    """Politis and Romano's stationary bootstrap: ``reps`` resamples of positions 0..n-1, each a run of blocks with a
    uniform start and a geometric length of mean ``mean_block`` (p = 1 / mean_block), wrapping circularly, cut at n.
    Per resample the starts and lengths are drawn as arrays of k = ceil(3 n p) + 40, extended by k at a time until
    they cover n. Returns an int64 array (reps, n)."""
    p = 1.0 / max(float(mean_block), 1.0)
    k = int(math.ceil(3.0 * n * p)) + 40
    positions = np.arange(n, dtype=np.int64)
    out = np.empty((reps, n), dtype=np.int64)
    for rep in range(reps):
        starts = rng.integers(0, n, size=k)
        lengths = rng.geometric(p, size=k)
        ends = np.cumsum(lengths)
        while ends[-1] < n:
            starts = np.concatenate([starts, rng.integers(0, n, size=k)])
            lengths = np.concatenate([lengths, rng.geometric(p, size=k)])
            ends = np.cumsum(lengths)
        block = np.searchsorted(ends, positions, side="right")
        offset = positions - (ends[block] - lengths[block])
        out[rep] = (starts[block] + offset) % n
    return out


def _resample_sets(n: int, b_pw: float, ds_index: int, code: int, fold_key: int, horizons: list[int], options: dict[str, Any], timings: dict[str, list[Any]]) -> list[dict[str, Any]]:
    """The resample index sets of one fit unit, drawn ONCE and used by both paths: SeedSequence(entropy=seed_entropy,
    spawn_key=(10, dataset index, ticker code, fold or 9, 0 for b / 1 for 2b, h or 0))."""
    flags = (0, 1) if options["p8b_b_and_2b"] == "wider_of_b_and_2b" else (0,)
    set_horizons = [0] if options["p8b_b_rule"] == "max_2_15_bpw" else list(horizons)
    sets = []
    for h in set_horizons:
        b = max(2.0, 15.0, b_pw) if h == 0 else max(2.0 * h, 15.0, b_pw)
        for flag in flags:
            mean_block = b if flag == 0 else 2.0 * b
            key = (10, int(ds_index), int(code), int(fold_key), int(flag), int(h))
            start = _clock()
            rng = np.random.default_rng(np.random.SeedSequence(entropy=int(options["seed_entropy"]), spawn_key=key))
            idx = stationary_bootstrap_indices(n, mean_block, int(options["p8b_B"]), rng)
            wall, cpu = _since(start)
            timings["resample_draw_seconds"].append([n, int(options["p8b_B"]), wall, cpu])
            sets.append({"flag": flag, "h": h, "b": b, "mean_block": mean_block, "key": list(key), "idx": idx})
    return sets


def _b_value(b_by_set: dict[int, float], options: dict[str, Any]) -> Any:
    if options["p8b_b_rule"] == "max_2_15_bpw":
        return b_by_set.get(0)
    return {str(h): b for h, b in sorted(b_by_set.items())}


def fit_rows_h1(ds: dict[str, Any], code: int, fold: int | None) -> np.ndarray:
    """The unit's eval rows at h 1 for one ticker (all five folds, or one), ascending row index = date order."""
    parts = []
    for k in range(N_FOLDS) if fold is None else (fold,):
        ev = ds["eval"][(1, k)]
        parts.append(ev[ds["ticker"][ev] == code])
    return np.unique(np.concatenate(parts)) if parts else np.zeros(0, dtype=np.int64)


def kept_rows_digest(ds: dict[str, Any], h: int) -> dict[str, Any]:
    """Bookkeeping both fit processes record so that the driver can check they scored the SAME rows (R17): per fold, the
    eval rows at h whose RV_h is not zero (the rows every baseline's loss is taken on), their count, the zero-RV count
    and the sha256 of the concatenated int64 row indices. RV_h is formed here only to decide which rows are dropped,
    never to compute a value."""
    y1 = ds["y1"]
    kept: list[np.ndarray] = []
    dropped = 0
    for k in range(N_FOLDS):
        ev = ds["eval"][(h, k)]
        rv = np.zeros(ev.shape[0])
        for lag in range(h):
            rv += y1[ev + lag] ** 2
        keep = rv != 0.0
        dropped += int(np.sum(~keep))
        kept.append(ev[keep].astype(np.int64))
    rows = np.concatenate(kept) if kept else np.zeros(0, dtype=np.int64)
    return {"n_rows": int(rows.shape[0]), "dropped_rv0": dropped, "rows_sha256": hashlib.sha256(np.ascontiguousarray(rows).tobytes()).hexdigest()}


def inputs_record(loaded: dict[str, Any]) -> dict[str, Any]:
    return {"path": loaded["path"], "sha256_given": loaded["sha256_given"], "sha256_read": loaded["sha256_read"]}

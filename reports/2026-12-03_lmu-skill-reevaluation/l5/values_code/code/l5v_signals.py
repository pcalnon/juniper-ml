#!/usr/bin/env python3
"""
T1.2's injected signals for p_h (L5-4.4's structures): the draws both paths of V3 count, saved once with their seeds.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-14
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L5 values preparation, lane L5VP; lane L5VC,
        2026-12-21; lane L5VC6, 2026-12-22: rulings L5V-Q12 A and L5V-Q13 B, the fixed signs, T3.4's builders)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: tmp/reeval/l5/values_code_rev6b/DESIGN.md (V3; gaps L5VP-G4 and L5VP-G7; R9, R9c; lane L5VC6's section); draft v0.3
         rev8's L5-4.4, L5-1.10 (b), L5-4.12, L5-7.1, L5-7.3, L5-7.4, L5-7.7, L5-7.9 (c)
         (tmp/reeval/s14/l5_preregistration_DRAFT_v0_3_rev8.md); pinned to rev8 as landed (lane L5VC6B round 11, 2026-12-26; the section numbers above are rev8's, unchanged from rev7's); rev7 as landed (tmp/reeval/s14/*_rev7.*) and rev6 as landed (tmp/reeval/s13/) superseded (l5v_common.py DRAFT, VALUES_SPEC); tmp/reeval/l5/e5_span/CODE_IMPACT.txt;
         tmp/reeval/l5/t33_sign/CODE_IMPACT.txt

VALUES_SPEC.txt (V3) asks that "the signal generator of L5-4.4 [be] written before the values lane runs and [be] the
code T1.2 calls (proposed)". This module is that generator as far as the rules fix it; every choice they leave is an
argument the caller must name (DESIGN.md's gap L5VP-G4): the standardization's scope, the column scaling, the pooled
common arm. R9 (lane L5VC): the in-span structures of E5's standard predictors whose feature vectors draft v0.3 rev4 (and rev5)
fixes (T3.1's four, T3.3's two: e5_feature_matrix). Lane L5VC6 (draft v0.3 rev6): T3.4's arms (i), (iii) and (iv)
built here from days up to t - 1 as L5-7.4 (a) and (b) fix them (arm (ii) is the returns_min configuration's memory
block, which the caller builds as for any configuration); the pooled idiosyncratic arm 'shared_xs_demeaned' (ruling
L5V-Q13 B); a fixed sign for the coefficient-free one-column predictors (L5-7.7: T3.1 (i), T3.3's two statistics).

The memory comes from the harness's ``_BlockCache`` (d 16) or N3's reference memory (block D, d 32) passed in by the
caller after ``activate()``; ``check_memory_against_model_api`` compares the harness's block with the model API's
``VariableStepLMUMemory.rollout_batch`` on the same pool (they must be equal: the harness's fast-check).
"""

from __future__ import annotations

from typing import Any, Callable

import numpy as np

#: The harness's FEATURE_NAMES order (EQUITIES_FEATURE_COLUMNS of juniper-data).
FEATURE_NAMES = ("open", "high", "low", "close", "volume", "week52_high", "week52_low", "total_shares", "market_cap", "cost_basis", "dividend", "split_ratio", "days_since_week52_high", "days_since_week52_low", "days_since_report")


def theta_for_fold(dt: np.ndarray, train_idx: np.ndarray) -> float:
    """LMURegressor.fit's data-driven theta, as the harness's _fast_fit_predict resolves it for ``theta: null``."""
    theta = float(np.median(np.sum(np.asarray(dt[train_idx], dtype=float), axis=1)))
    return theta if theta > 0 else float(dt.shape[1])


def allowed_feature_columns(features_mode: str, rulings: dict[str, Any] | None) -> list[int]:
    """The transformed input columns whose source column LD has NOT found defective on the dataset (L5-4.4 (b)): for
    raw and logrel inputs, every column whose LD ruling is USABLE; returns_min and ret_range read only open, high, low
    and close, USABLE on every dataset."""
    if features_mode in ("returns_min", "absret"):
        return [0]
    if features_mode in ("ret_range", "absret_range"):
        return [0, 1]
    if features_mode not in ("raw", "logrel"):
        raise ValueError(f"no column rule for features {features_mode!r}")
    if rulings is None:  # never silently allow a defective column: raw and logrel inputs need the dataset's rulings
        raise ValueError(f"features {features_mode!r} read LD's affected columns: the dataset's LD rulings are required")
    cols = rulings["columns"]
    return [i for i, name in enumerate(FEATURE_NAMES) if cols.get(name, {}).get("ruling") == "USABLE"]


def memory_column_mask(n_features: int, d: int, allowed: list[int]) -> np.ndarray:
    """The harness's memory layout is (feature, order) flattened: column f * d + k."""
    mask = np.zeros(n_features * d, dtype=bool)
    for f in allowed:
        mask[f * d : (f + 1) * d] = True
    return mask


def standardize(x: np.ndarray, ticker: np.ndarray, scope: str) -> np.ndarray:
    """Gap L5VP-G4 (a): 'per_ticker_pool_rows' (each ticker's series to mean 0, sd 1 over its pool rows) or
    'dataset_pool_rows' (over every row of the dataset's pool). ``x`` is (draws, rows)."""
    out = np.empty_like(x)
    if scope == "dataset_pool_rows":
        mu = x.mean(axis=1, keepdims=True)
        sd = x.std(axis=1, keepdims=True)
        return (x - mu) / np.where(sd > 0, sd, 1.0)
    if scope != "per_ticker_pool_rows":
        raise ValueError(f"unknown standardization scope {scope!r}")
    for t in np.unique(ticker):
        sel = ticker == t
        mu = x[:, sel].mean(axis=1, keepdims=True)
        sd = x[:, sel].std(axis=1, keepdims=True)
        out[:, sel] = (x[:, sel] - mu) / np.where(sd > 0, sd, 1.0)
    return out


def unit_directions(rng: np.random.Generator, n_cols: int, mask: np.ndarray, count: int) -> np.ndarray:
    """``count`` directions uniform on the unit sphere over the masked columns (zero elsewhere)."""
    w = np.zeros((count, n_cols))
    g = rng.standard_normal((count, int(mask.sum())))
    w[:, mask] = g / np.linalg.norm(g, axis=1, keepdims=True)
    return w


def scale_columns(m: np.ndarray, train_idx: np.ndarray, scaling: str) -> np.ndarray:
    """Gap L5VP-G4 (b): 'raw_columns' (the memory as the readout sees it before its own standardization) or
    'standardized_columns' (each column to the fold's training mean 0 and sd 1, a constant column left at 0)."""
    if scaling == "raw_columns":
        return m
    if scaling != "standardized_columns":
        raise ValueError(f"unknown column scaling {scaling!r}")
    mu = m[train_idx].mean(axis=0)
    sd = m[train_idx].std(axis=0)
    return (m - mu) / np.where(sd > 0, sd, np.inf)


def rng_for(seed_sequence: Callable[..., Any], entropy: int, key: tuple[int, ...]) -> np.random.Generator:
    return np.random.default_rng(seed_sequence(entropy=entropy, spawn_key=key))


def fixed_directions(n_cols: int, mask: np.ndarray, count: int, sign: int) -> np.ndarray:
    """Lane L5VC6 (L5-7.7): a coefficient-free one-column predictor's direction draws no sign: ``sign`` (+1 or -1) on its
    one column, for every ticker and every draw (no random number is drawn)."""
    if int(mask.sum()) != 1 or sign not in (1, -1):
        raise ValueError(f"a fixed sign needs exactly one column and sign +1 or -1, not {int(mask.sum())} columns, sign {sign!r}")
    w = np.zeros((count, n_cols))
    w[:, mask] = float(sign)
    return w


ARMS = ("shared", "idiosyncratic", "common", "shared_xs_demeaned")


def in_span_signal(memory_by_fold: list[np.ndarray], train_by_fold: list[np.ndarray], eval_by_fold: list[np.ndarray], ticker: np.ndarray, mask: np.ndarray, keys: list[tuple[int, ...]], entropy: int, scope: str, scaling: str, *, nonlinear: bool = False, arm: str = "shared", date: np.ndarray | None = None, fixed_sign: int | None = None) -> list[np.ndarray]:
    """L5-4.4 (b) and (c): per draw (one seed key each) a direction w; per fold k the signal M_k w over the pool's rows,
    standardized (G4 (a)); the non-linear structure He2(u) = u^2 - 1 of that standardized u, standardized again.
    ``arm``: 'shared' (one direction for the dataset's tickers: blocks A to G), 'idiosyncratic' (an independent
    direction per ticker: the pooled idiosyncratic arm of a unit fitted per ticker, L5-7.9 (c)), 'common' (one direction
    applied to the cross-sectional mean of the tickers' memory, identical for every ticker: gap L5VP-G4 (c),
    xs_mean_memory), 'shared_xs_demeaned' (lane L5VC6, ruling L5V-Q13 B: one direction shared by the tickers over each
    row's columns less the date's cross-sectional mean over the tickers whose rows hold the date, so that before the
    per-ticker standardization the signal sums to zero across the tickers on every date: the pooled idiosyncratic arm
    of a unit fitted with one coefficient set, or read with one sign on each date, across the pool).
    ``scaling`` is applied per fold on fold k's training rows before the arm's averaging or demeaning (L5-7.4, ruling
    L5V-Q12 A, lane L5TS's per-fold reading). ``fixed_sign`` (+1 or -1): no direction is drawn (fixed_directions).
    Returns per fold the (draws, eval rows) signal at that fold's eval rows."""
    if arm not in ARMS:
        raise ValueError(f"unknown arm {arm!r} (one of {ARMS})")
    n_cols = memory_by_fold[0].shape[1]
    tickers = np.unique(ticker)
    n_dir = len(tickers) if arm == "idiosyncratic" else 1
    dirs = []
    for key in keys:
        if fixed_sign is not None:
            dirs.append(fixed_directions(n_cols, mask, n_dir, fixed_sign))
        else:
            rng = rng_for(np.random.SeedSequence, entropy, key)
            dirs.append(unit_directions(rng, n_cols, mask, n_dir))
    out = []
    for m_raw, tr, ev in zip(memory_by_fold, train_by_fold, eval_by_fold):
        m = scale_columns(m_raw, tr, scaling)
        if arm == "common":
            m = _xs_mean_memory(m, date)
        elif arm == "shared_xs_demeaned":
            m = m - _xs_mean_memory(m, date)
        sig = np.empty((len(keys), m.shape[0]))
        for i, w in enumerate(dirs):
            if arm == "idiosyncratic":
                for j, t in enumerate(tickers):
                    sel = ticker == t
                    sig[i, sel] = m[sel] @ w[j]
            else:
                sig[i] = m @ w[0]
        sig = standardize(sig, ticker, scope)
        if nonlinear:
            sig = standardize(sig**2 - 1.0, ticker, scope)
        out.append(sig[:, ev])
    return out


def _xs_mean_memory(m: np.ndarray, date: np.ndarray | None) -> np.ndarray:
    """Each row's memory replaced by the mean of the memory rows of every ticker on the same window-end date (gap
    L5VP-G4 (c), xs_mean_memory): identical for every ticker on a date, whatever tickers that date holds."""
    if date is None:
        raise ValueError("the common arm needs the rows' window-end dates")
    uniq, inv = np.unique(date, return_inverse=True)
    sums = np.zeros((len(uniq), m.shape[1]))
    np.add.at(sums, inv, m)
    counts = np.bincount(inv, minlength=len(uniq)).astype(float)
    return (sums / counts[:, None])[inv]


def iid_signal(eval_by_fold: list[np.ndarray], n_rows: int, keys: list[tuple[int, ...]], entropy: int) -> list[np.ndarray]:
    """L5-4.4 (a): an independent standard normal per ticker and date (one series per draw over the pool's rows)."""
    full = np.empty((len(keys), n_rows))
    for i, key in enumerate(keys):
        full[i] = rng_for(np.random.SeedSequence, entropy, key).standard_normal(n_rows)
    return [full[:, ev] for ev in eval_by_fold]


def o3_signal(window_end_return: np.ndarray, ticker: np.ndarray, eval_by_fold: list[np.ndarray], scope: str) -> list[np.ndarray]:
    """L5-4.4 (d): the standardized window-end day's return r_t (deterministic: one 'draw')."""
    s = standardize(np.asarray(window_end_return, dtype=float)[None, :], ticker, scope)
    return [s[:, ev] for ev in eval_by_fold]


def check_memory_against_model_api(x: np.ndarray, dt: np.ndarray, d: int, theta: float, harness: Any, memory_cls: Any, rows: int = 64) -> dict[str, Any]:
    """The harness's final_memory_block against the model API's VariableStepLMUMemory.rollout_batch (last step) on the
    first ``rows`` windows: they must be equal (the harness's fast-check asserts exact equality)."""
    xs = np.asarray(x[:rows], dtype=float)
    dts = np.asarray(dt[:rows], dtype=float)
    a = harness.final_memory_block(xs, dts, d, theta)
    traj = memory_cls(d, theta).rollout_batch(xs, dts)
    b = np.asarray(traj)[:, -1].reshape(xs.shape[0], xs.shape[2] * d)
    diff = float(np.max(np.abs(a - b))) if a.size else 0.0
    return {"rows": int(xs.shape[0]), "d": d, "theta": theta, "max_abs_diff": diff, "equal": bool(np.array_equal(a, b))}


def lag1_autocorr(sig_by_fold: list[np.ndarray]) -> float:
    """The structure's lag-1 autocorrelation over consecutive eval rows (L5-4.4: measured and reported), pooled."""
    num, den = 0.0, 0.0
    for s in sig_by_fold:
        x = s - s.mean(axis=1, keepdims=True)
        num += float(np.sum(x[:, 1:] * x[:, :-1]))
        den += float(np.sum(x * x))
    return num / den if den > 0 else float("nan")


# --------------------------------------------------------------------------------------------------------------------
# R9 (lane L5VC): E5's standard predictors' own feature vectors (L5-7.7: "a random direction of its own feature vector")
# --------------------------------------------------------------------------------------------------------------------


def e5_feature_matrix(pred: str, ret_window: np.ndarray, ticker: np.ndarray, date: np.ndarray, xs_feature: str | None = None, *, x_raw: np.ndarray | None = None, target_dt: np.ndarray | None = None, source: np.ndarray | None = None) -> np.ndarray:
    """The (rows, k) feature matrix of one E5 predictor on a pool, from the window's daily returns ``ret_window`` (rows,
    look-back), its last column r_t (the window-end day's return, known at t): T3.1 (i) the ticker's historical mean of
    r through t (expanding, from its first pool row, recursively updated: L5-7.1 (i)); (ii) and T3.3's lag-1
    autocorrelation r_t; (iii) the trailing 5-session return (L5P-Q4 A); (iv) the own lagged returns 1 to 21; T3.3's
    cross-sectional reversal per ``xs_feature`` (L5VC-N1 as lane L5NT settled it: window_end_r_t, r_t itself; the
    rejected forms r_t less the date's cross-sectional mean, or its per-date rank scaled to [-1/2, 1/2], kept for tests).
    Lane L5VC6, T3.4's arms (L5-7.4 (a), (b)): (i) the returns_min inputs at lags 1 to the look-back (with the last day)
    or 2 to the look-back (without); (iii) and (iv) from ``x_raw`` (the raw windows, FEATURE_NAMES order),
    ``target_dt`` and, for (iv), ``source`` (each row's source pool): t34_engineered and t34_market. Arm (ii), the
    memory block, is the caller's (the harness's block cache)."""
    r = np.asarray(ret_window, dtype=float)
    r_t = r[:, -1]
    if pred == "t31_hist_mean":
        out = np.empty(r_t.shape[0])
        for t in np.unique(ticker):
            sel = np.flatnonzero(ticker == t)
            sel = sel[np.argsort(date[sel], kind="stable")]
            out[sel] = np.cumsum(r_t[sel]) / np.arange(1, sel.shape[0] + 1)
        return out[:, None]
    if pred in ("t31_ar1", "t33_lag1_autocorr"):
        return r_t[:, None]
    if pred == "t31_reversal":
        if r.shape[1] < 5:
            raise ValueError("the reversal predictor needs 5 sessions of window returns")
        return r[:, -5:].sum(axis=1)[:, None]
    if pred == "t31_ridge_lags":
        if r.shape[1] < 21:
            raise ValueError("the lagged-returns predictor needs 21 sessions of window returns")
        return r[:, -21:][:, ::-1].copy()
    if pred == "t33_xs_reversal":
        if xs_feature == "window_end_r_t":
            return r_t[:, None]
        uniq, inv = np.unique(date, return_inverse=True)
        if xs_feature == "xs_demeaned_r_t":
            sums = np.bincount(inv, weights=r_t, minlength=len(uniq))
            counts = np.bincount(inv, minlength=len(uniq)).astype(float)
            return (r_t - (sums / counts)[inv])[:, None]
        if xs_feature == "xs_rank_r_t":
            out = np.zeros(r_t.shape[0])
            for k in range(len(uniq)):
                sel = np.flatnonzero(inv == k)
                if sel.shape[0] > 1:
                    ranks = np.argsort(np.argsort(r_t[sel], kind="stable"), kind="stable").astype(float)
                    out[sel] = ranks / (sel.shape[0] - 1) - 0.5
            return out[:, None]
        raise ValueError(f"T3.3's cross-sectional feature {xs_feature!r} is not named (L5VC-N1)")
    if pred == "t34_i_ridge_ar_with_last_day":
        return _lag_columns(r, 1, r.shape[1])
    if pred == "t34_i_ridge_ar_without_last_day":
        return _lag_columns(r, 2, r.shape[1])
    if pred in ("t34_iii_linear_engineered", "t34_iii_gbt_engineered", "t34_iv_linear_engineered_market", "t34_iv_gbt_engineered_market"):
        if x_raw is None or target_dt is None:
            raise ValueError(f"{pred} needs the raw windows and target_dt (L5-7.4 (b))")
        own = t34_engineered(r, x_raw, date, target_dt)
        if pred.startswith("t34_iii"):
            return own
        if source is None:
            raise ValueError(f"{pred} needs each row's source pool (L5-7.4 (b), arm (iv))")
        return np.concatenate([own, t34_market(r, date, source)], axis=1)
    raise ValueError(f"no feature builder for E5 predictor {pred!r} here (T3.4 (ii) is the returns_min memory block, built by the caller)")


# --------------------------------------------------------------------------------------------------------------------
# lane L5VC6: T3.4's arms (L5-7.4 (a) and (b), lane L5ES-2 as lane L5Q13C corrected it), every column from days up to
# t - 1 except arm (i)'s with-last-day variant; lag l is the window's column -l (lag 1 = r_t, the window-end day)
# --------------------------------------------------------------------------------------------------------------------

_I_HIGH, _I_LOW, _I_CLOSE, _I_VOLUME, _I_W52H = (FEATURE_NAMES.index(n) for n in ("high", "low", "close", "volume", "week52_high"))
#: L5-7.4 (b)'s column order for arm (iii), then arm (iv)'s ten.
T34_ENGINEERED_COLUMNS = tuple(f"ret_lag{k}" for k in range(2, 22)) + ("log_range_t-1", "log_volume_t-1_over_window_mean_to_t-1", "log_close_t-1_over_week52_high_t-1", "target_weekday_tue", "target_weekday_wed", "target_weekday_thu", "target_weekday_fri")
T34_MARKET_COLUMNS = tuple(f"mean20_ret_lag{k}" for k in range(2, 7)) + tuple(f"pool_mean_ret_lag{k}" for k in range(2, 7))


def _lag_columns(r: np.ndarray, first: int, last: int) -> np.ndarray:
    """Columns lag ``first`` to ``last`` of the window returns, lag l the window's column -l, in that order."""
    if r.shape[1] < last:
        raise ValueError(f"lags {first} to {last} need {last} window returns, not {r.shape[1]}")
    return np.stack([r[:, -lag] for lag in range(first, last + 1)], axis=1)


def _log_ratio(num: np.ndarray, den: np.ndarray) -> np.ndarray:
    """log(num / den), 0 where either is not positive (the harness's _safe_log_ratio, re-implemented here)."""
    num, den = np.asarray(num, dtype=float), np.asarray(den, dtype=float)
    ok = (num > 0) & (den > 0)
    out = np.zeros(np.broadcast(num, den).shape, dtype=float)
    np.log(np.where(ok, num, 1.0) / np.where(ok, den, 1.0), out=out, where=ok)
    return out


def yyyymmdd_to_datetime64(ymd: np.ndarray) -> np.ndarray:
    """YYYYMMDD integers to numpy datetime64[D] (vectorized)."""
    v = np.asarray(ymd).astype(np.int64)
    months = (v // 10000 - 1970) * 12 + (v // 100 % 100 - 1)
    first_of_month = np.datetime64("1970-01", "M") + months.astype("timedelta64[M]")
    return first_of_month.astype("datetime64[D]") + (v % 100 - 1).astype("timedelta64[D]")


def target_weekday(window_end_date: np.ndarray, target_dt: np.ndarray) -> np.ndarray:
    """The weekday (Monday 0 .. Sunday 6) of each row's target's first session: the window-end date plus target_dt
    calendar days (the archive's keys window_end_date_* and target_dt_*: L5-7.4 (b)). The rounding (np.rint) is kept: every
    target_dt in the 44 archived NPZs is a finite whole number (tmp/reeval/s13/target_dt_integrality.json, by
    util/ad-hoc/2026-12-22_lmu_reeval_s13_target_dt_integrality_check.py), so it codes every row as flooring or refusing a
    fraction would (point L5VC6-N2, settled)."""
    first = yyyymmdd_to_datetime64(window_end_date) + np.rint(np.asarray(target_dt, dtype=float)).astype(np.int64).astype("timedelta64[D]")
    return ((first.astype(np.int64) + 3) % 7).astype(np.int64)  # 1970-01-01 was a Thursday (3)


def t34_engineered(r: np.ndarray, x_raw: np.ndarray, date: np.ndarray, target_dt: np.ndarray) -> np.ndarray:
    """Arm (iii)'s 27 columns (T34_ENGINEERED_COLUMNS): lagged returns 2 to 21 (close to close); log(high / low) of day
    t - 1; log of day t - 1's volume over the mean volume of the window's days up to t - 1; log(close / week52_high) on
    day t - 1; the target's first session's weekday as four indicators, Tuesday to Friday, Monday the reference."""
    x = np.asarray(x_raw, dtype=float)
    if x.shape[1] < 22 or r.shape[1] < 22:
        raise ValueError("arm (iii) needs a look-back of at least 22 sessions")
    lags = _lag_columns(r, 2, 21)
    rng = _log_ratio(x[:, -2, _I_HIGH], x[:, -2, _I_LOW])
    vol = _log_ratio(x[:, -2, _I_VOLUME], x[:, :-1, _I_VOLUME].mean(axis=1))
    to_hi = _log_ratio(x[:, -2, _I_CLOSE], x[:, -2, _I_W52H])
    wd = target_weekday(date, target_dt)
    dow = np.stack([(wd == k).astype(float) for k in (1, 2, 3, 4)], axis=1)
    return np.concatenate([lags, rng[:, None], vol[:, None], to_hi[:, None], dow], axis=1)


def _group_mean(values: np.ndarray, keys: np.ndarray) -> np.ndarray:
    """Each row's value replaced by the mean over the rows sharing its key."""
    _u, inv = np.unique(keys, return_inverse=True)
    sums = np.bincount(inv, weights=values)
    counts = np.bincount(inv).astype(float)
    return (sums / counts)[inv]


def t34_market(r: np.ndarray, date: np.ndarray, source: np.ndarray) -> np.ndarray:
    """Arm (iv)'s ten columns (T34_MARKET_COLUMNS): at lags 2 to 6, the equal-weighted mean of the close-to-close log
    returns of the pool's tickers whose rows hold the date, then of the tickers of the row's source pool whose rows hold
    the date (L5-7.4 (b): the pooled design's 20 tickers and the five of the source pool that holds the row's ticker)."""
    date = np.asarray(date).astype(np.int64)
    src = np.asarray(source).astype(np.int64)
    pool_key = date * 1000 + src
    lags = _lag_columns(r, 2, 6)
    mkt = np.stack([_group_mean(lags[:, i], date) for i in range(lags.shape[1])], axis=1)
    pool = np.stack([_group_mean(lags[:, i], pool_key) for i in range(lags.shape[1])], axis=1)
    return np.concatenate([mkt, pool], axis=1)


def tickers_dates_differ(ticker: np.ndarray, date: np.ndarray, vocab: list[str] | None = None) -> list[dict[str, Any]]:
    """R9c (ruling L5V-Q5 A's consequence): each ticker whose pool-row dates differ from the union of the pool's dates,
    with how many of those dates it lacks; the common arm's copies are identical only where the dates are the same."""
    union = set(np.unique(date).tolist())
    out = []
    for t in np.unique(ticker).tolist():
        own = set(date[ticker == t].tolist())
        if own != union:
            out.append({"ticker_code": int(t), "symbol": vocab[int(t)] if vocab else None, "n_dates": len(own), "lacks": len(union - own)})
    return out

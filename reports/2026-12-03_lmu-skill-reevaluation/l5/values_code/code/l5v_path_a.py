#!/usr/bin/env python3
"""
Path A of line L5's values computation: the study harness's and the app's own code (the model's trainval view, the
app's build_folds, the harness's memory), numpy float64 and vectorized arithmetic.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-13
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L5 values preparation, lane L5VP; lane L5VC6B,
        round 8, 2026-12-24: q_printed_nf_a and q_l_garch_a, path A's own q combinations, L5VR6B4-1)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: tmp/reeval/l5/values_prep/DESIGN.md (V1 to V13, path A); tmp/reeval/l5/values_prep/code/l5v_path_b.py (the
         independent path); tmp/reeval/l5/values_prep/code/l5v_driver.py (compares them)

Nothing here imports the model or the harness: the driver passes the functions it obtained after ``activate()``
(``sequence_data_from_arrays``, ``build_folds``) as arguments, so this module can never import them early. Path A
never calls path B and shares with it only l5v_common's constants.
"""

from __future__ import annotations

import dataclasses
import math
from typing import Any, Callable

import numpy as np

# --------------------------------------------------------------------------------------------------------------------
# pools, folds, targets and blocks (V2, V3)
# --------------------------------------------------------------------------------------------------------------------


def pool_a(arrays: dict[str, np.ndarray], sequence_data_from_arrays: Callable[..., Any]) -> dict[str, np.ndarray]:
    """The cross-validation pool through the model's own ``trainval`` view (train then val, entity-major)."""
    seq = sequence_data_from_arrays(arrays, "trainval")
    y = np.asarray(seq.y, dtype=float)
    return {"seq": seq, "y1": (y[:, 0] if y.ndim > 1 else y).astype(float), "date": np.asarray(seq.window_end_date).astype(np.int64), "ticker": np.asarray(seq.ticker_code).astype(np.int64), "target_dt": np.asarray(seq.target_dt, dtype=float), "lookback": int(seq.X.shape[1])}


def ticker_positions_a(ticker: np.ndarray, date: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Each row's position in its ticker's date-ordered rows, and each row's ticker row count (vectorized)."""
    order = np.lexsort((date, ticker))
    pos = np.empty(len(ticker), dtype=np.int64)
    counts = np.bincount(ticker, minlength=int(ticker.max()) + 1)
    starts = np.concatenate([[0], np.cumsum(counts)[:-1]])
    sorted_t = ticker[order]
    pos[order] = np.arange(len(ticker)) - starts[sorted_t]
    return pos, counts[ticker]


def target_dt_h_a(pool: dict[str, np.ndarray], h: int, date_days: np.ndarray) -> np.ndarray:
    """The h-session target's calendar span per row (PR-1.2d, PR-1.2e): the span to row p + h - 1's own next session;
    a row without p + h - 1 in the pool keeps h times its own span (such rows are never training rows)."""
    ticker, date = pool["ticker"], pool["date"]
    order = np.lexsort((date, ticker))
    pos, count = ticker_positions_a(ticker, date)
    inv = np.empty_like(order)
    inv[order] = np.arange(len(order))
    span = np.asarray(pool["target_dt"], dtype=float) * h
    ok = pos + h - 1 <= count - 1
    rows = np.flatnonzero(ok)
    ahead = order[inv[rows] + h - 1]
    span[rows] = (date_days[ahead] - date_days[rows]) + pool["target_dt"][ahead]
    return span


def folds_a(pool: dict[str, np.ndarray], h: int, build_folds: Callable[..., Any], yyyymmdd_to_days: Callable[[np.ndarray], np.ndarray]) -> list[dict[str, np.ndarray]]:
    """The app's build_folds at h: embargo max(L, h), target_dt the h-span; then the eval rows whose h-session target
    runs past the ticker's pool dropped (PR-1.2b)."""
    seq = pool["seq"]
    days = yyyymmdd_to_days(pool["date"]).astype(float)
    seq_h = dataclasses.replace(seq, target_dt=target_dt_h_a(pool, h, days))
    folds, _spec = build_folds(seq_h, n_folds=5, scheme="expanding", embargo=max(pool["lookback"], h), min_train=None, embargo_days=None)
    pos, count = ticker_positions_a(pool["ticker"], pool["date"])
    out = []
    for fold in folds:
        ev = np.asarray(fold.eval_idx, dtype=np.int64)
        keep = pos[ev] + h - 1 <= count[ev] - 1
        out.append({"train": np.sort(np.asarray(fold.train_idx, dtype=np.int64)), "eval": np.sort(ev[keep])})
    return out


def yh_a(pool: dict[str, np.ndarray], h: int) -> np.ndarray:
    """y_h(t) = y_1(t) + ... + y_1(t+h-1) along each ticker's date-ordered rows (NaN where it would overrun)."""
    ticker, date, y1 = pool["ticker"], pool["date"], pool["y1"]
    order = np.lexsort((date, ticker))
    ys = y1[order]
    ts = ticker[order]
    csum = np.concatenate([[0.0], np.cumsum(ys)])
    out_sorted = np.full(len(ys), np.nan)
    idx = np.arange(len(ys))
    end = idx + h
    ok = end <= len(ys)
    ok[ok] = ts[end[ok] - 1] == ts[idx[ok]]
    out_sorted[ok] = csum[end[ok]] - csum[idx[ok]]
    out = np.empty_like(out_sorted)
    out[order] = out_sorted
    return out


def blocks_a(pool: dict[str, np.ndarray], folds: list[dict[str, np.ndarray]], h: int) -> list[dict[int, np.ndarray]]:
    """Per fold, per ticker: the block start rows (in-fold, floor(n_k / h) blocks from the ticker's first eval row)."""
    out = []
    for fold in folds:
        ev = fold["eval"]
        per: dict[int, np.ndarray] = {}
        for t in np.unique(pool["ticker"][ev]):
            rows = ev[pool["ticker"][ev] == t]
            rows = rows[np.argsort(pool["date"][rows], kind="stable")]
            n_b = len(rows) // h
            per[int(t)] = rows[np.arange(n_b) * h]
        out.append(per)
    return out


def block_rows_a(pool: dict[str, np.ndarray], folds: list[dict[str, np.ndarray]], h: int) -> list[dict[int, np.ndarray]]:
    """Per fold, per ticker: the (blocks, h) matrix of each block's eval rows."""
    out = []
    for fold in folds:
        ev = fold["eval"]
        per: dict[int, np.ndarray] = {}
        for t in np.unique(pool["ticker"][ev]):
            rows = ev[pool["ticker"][ev] == t]
            rows = rows[np.argsort(pool["date"][rows], kind="stable")]
            n_b = len(rows) // h
            per[int(t)] = rows[: n_b * h].reshape(n_b, h)
        out.append(per)
    return out


def m_h_a(pool: dict[str, np.ndarray], folds: list[dict[str, np.ndarray]], h: int, unit: str) -> dict[str, Any]:
    """PR-2.1's m_h: the mean absolute deviation of y_h from each scored block's later-block mean (the mean of the same
    ticker's later blocks' y_h in its fold, the fold's last block included), pooled over tickers and folds.
    ``unit`` per open point P14: 'per_block' (y_h at each scored block's first row) or 'per_row' (y_h at every eval row
    of each scored block)."""
    yh = yh_a(pool, h)
    devs = []
    n_scored = 0
    for per in block_rows_a(pool, folds, h):
        for _t, mat in per.items():
            starts = mat[:, 0]
            yb = yh[starts]
            n_b = len(yb)
            if n_b < 2:
                continue
            rev_csum = np.cumsum(yb[::-1])[::-1]
            later_mean = rev_csum[1:] / np.arange(n_b - 1, 0, -1)
            scored = np.arange(n_b - 1)
            n_scored += len(scored)
            if unit == "per_block":
                devs.append(np.abs(yb[scored] - later_mean))
            else:
                devs.append(np.abs(yh[mat[scored]] - later_mean[:, None]).reshape(-1))
    allv = np.concatenate(devs) if devs else np.zeros(0)
    return {"m_h": float(np.mean(allv)) if allv.size else None, "n_terms": int(allv.size), "n_scored_blocks": int(n_scored)}


def p_h_a(signal_by_fold: list[np.ndarray], eval_rows_by_fold: list[np.ndarray], pool: dict[str, np.ndarray], folds: list[dict[str, np.ndarray]], h: int) -> dict[str, Any]:
    """L5-2.2 (a) as ruled (L5D-Q23): per draw, the fraction of consecutive SCORED in-fold block pairs whose summed
    signals differ in sign, pooled over tickers and folds; then the mean over draws. ``signal_by_fold[k]`` is
    (draws, len(eval_rows_by_fold[k])), aligned to those eval rows (the signal of fold k's memory)."""
    n_draws = signal_by_fold[0].shape[0]
    changes = np.zeros(n_draws, dtype=np.int64)
    pairs = 0
    for k, per in enumerate(block_rows_a(pool, folds, h)):
        col = {int(r): i for i, r in enumerate(eval_rows_by_fold[k])}
        sig = signal_by_fold[k]
        for _t, mat in per.items():
            n_b = mat.shape[0]
            if n_b < 3:  # scored blocks are all but the last; a pair needs two scored blocks
                continue
            idx = np.vectorize(col.__getitem__)(mat[: n_b - 1])
            sums = sig[:, idx].sum(axis=2)
            s = np.sign(sums)
            changes += np.sum(s[:, 1:] != s[:, :-1], axis=1)
            pairs += n_b - 2
    # every draw has the same pairs, so the mean over draws of changes / pairs is one division of two integers
    return {"p_h": int(changes.sum()) / (pairs * n_draws) if pairs else None, "pairs_per_draw": int(pairs), "changes": changes.tolist(), "n_draws": int(n_draws)}


# --------------------------------------------------------------------------------------------------------------------
# SESOI arithmetic (V1, V4, V5, V6), float64
# --------------------------------------------------------------------------------------------------------------------


def sesoi_u2_a(h: int, sharpe_a: str, delta_s2_a: str, sessions_per_year: str) -> float:
    frac = h / float(sessions_per_year)
    s2 = float(sharpe_a) ** 2 * frac
    ds2 = float(delta_s2_a) * frac
    return ds2 / (1.0 + s2 + ds2)


def sesoi_u1_a(c: str, p_h: float, m_h: float) -> float:
    return (float(c) * p_h / m_h) ** 2


def sesoi_u1_half_a(c: str, m_h: float) -> float:
    return (float(c) / (2.0 * m_h)) ** 2


def sesoi_u5_a(u1: float, u2: float) -> float:
    return min(u1, u2)


# --------------------------------------------------------------------------------------------------------------------
# the idiosyncratic share (V7)
# --------------------------------------------------------------------------------------------------------------------


def share_a(returns: np.ndarray, estimator: str) -> dict[str, Any]:
    """``returns`` (dates, tickers), every date complete. 'one_minus_mean_pairwise_corr': 1 - the mean of the
    off-diagonal Pearson correlations; 'demeaned_variance_share': sum_i var(r_i - mean_j r_j) / sum_i var(r_i)."""
    r = np.asarray(returns, dtype=float)
    n = r.shape[1]
    if estimator == "one_minus_mean_pairwise_corr":
        corr = np.corrcoef(r, rowvar=False)
        iu = np.triu_indices(n, 1)
        mean_corr = float(np.mean(corr[iu]))
        return {"share": 1.0 - mean_corr, "mean_pairwise_corr": mean_corr, "pairs": int(len(iu[0])), "dates": int(r.shape[0]), "tickers": int(n)}
    dem = r - r.mean(axis=1, keepdims=True)
    share = float(np.sum(np.var(dem, axis=0)) / np.sum(np.var(r, axis=0)))
    return {"share": share, "dates": int(r.shape[0]), "tickers": int(n)}


# --------------------------------------------------------------------------------------------------------------------
# PES and C3-16 (V8, V9): from determinability.json's listed values
# --------------------------------------------------------------------------------------------------------------------

C3_16_METRICS = ("mean_cs_rank_ic", "mean_cs_pearson_ic")


def median_a(values: list[float], even_rule: str) -> float:
    v = np.sort(np.asarray(values, dtype=float))
    n = len(v)
    if n % 2:
        return float(v[n // 2])
    if even_rule == "mean_of_two_middle":
        return float(np.mean(v[n // 2 - 1 : n // 2 + 1]))
    return float(v[n // 2 - 1] if even_rule == "lower_middle" else v[n // 2])


def c3_16_member_a(effect: dict[str, Any], p15: str) -> bool:
    """An effect whose mapped R2 is the cross-sectionally demeaned target's (PR-2.3's form for a mean of per-date
    cross-sectional ICs), read from its metric and mapping, never from r2_raw_return_equivalent's presence; a mean
    cross-sectional R2 per open point P15."""
    metric = effect.get("metric")
    if metric in C3_16_METRICS:
        return bool(effect.get("mapping", {}).get("mapped"))
    if metric == "mean_cs_r2":
        return p15 == "demeaned_form"
    return False


def pes_a(det: dict[str, Any], effects_by_id: dict[str, dict[str, Any]], share: float, options: dict[str, str]) -> dict[str, Any]:
    """Each cell's PES: the median of ``counted_values_listed_never_a_median``'s R2 values, an own-ticker or
    market-wide cell's C3-16 effects multiplied by the share (L5D-Q9), and the as-mapped median beside (V9)."""
    out: dict[str, Any] = {}
    for cell, row in det["pes_by_h_kind"].items():
        kind = cell.split("|", 1)[1]
        listed = row["counted_values_listed_never_a_median"]
        vals, vals_as_mapped, members, mixes = [], [], [], []
        for _src, entry in sorted(listed.items()):
            eid = entry["effect"]
            r2 = float(entry["r2"])
            eff = effects_by_id[eid]
            member = kind in ("own-ticker", "market-wide") and c3_16_member_a(eff, options["p15_mean_cs_r2"])
            if kind in ("own-ticker", "market-wide") and eff.get("metric") == "mean_cs_r2" and options["p15_mean_cs_r2"] == "assert_none_counted":
                raise RuntimeError(f"open point P15: {eid} (mean_cs_r2) is counted in {cell}; the run named assert_none_counted")
            vals.append(r2 * share if member else r2)
            vals_as_mapped.append(r2)
            mixes.append(entry.get("kind"))
            if member:
                l1_equiv = eff.get("mapping", {}).get("r2_raw_return_equivalent")
                members.append({"effect": eid, "as_mapped": r2, "multiplied": r2 * share, "l1_r2_raw_return_equivalent": l1_equiv, "l1_implied_share": (l1_equiv / r2) if (l1_equiv is not None and r2 != 0) else None})
        rule = options["p9_even_median"]
        out[cell] = {
            "class": row.get("class"),
            "effects": row["effects"],
            "groups": row["groups"],
            "counted_effect_ids": sorted(e["effect"] for e in listed.values()),
            "kind_mix": sorted({str(m) for m in mixes}),
            "pes": median_a(vals, rule) if vals else None,
            "c3_16_members": members,
            "pes_as_mapped": median_a(vals_as_mapped, rule) if (members and vals_as_mapped) else None,
            "n_values": len(vals),
        }
    return out


# --------------------------------------------------------------------------------------------------------------------
# V12 (extraction) and V13 (levels)
# --------------------------------------------------------------------------------------------------------------------


def v12_lists_a(catalog: dict[str, Any], table: list[dict[str, Any]], grid: tuple[int, ...], targets: list[str] | None = None) -> dict[str, Any]:
    """For each (predictor or statistic, h): the table's catalog ids whose effect is screened PASS and has a class at h,
    classes 0 and 1 first then 2 and 3, each with its sign and mapped size (or 'not mapped'); 'none detectable' if
    none. ``table`` rows: {"target": name, "effect": catalog id} (gap L5VP-G8's reviewed match). ``targets`` (lane
    L5VC6): every target to list, a target with no row among them; None lists the targets the rows name."""
    found: dict[str, dict[str, Any]] = {}
    for src in catalog["sources"]:
        for eff in src.get("effects") or []:
            found[eff["id"]] = eff
    out: dict[str, Any] = {}
    for target in sorted(targets) if targets is not None else sorted({row["target"] for row in table}):
        ids = [row["effect"] for row in table if row["target"] == target]
        for h in grid:
            rows = []
            for eid in ids:
                eff = found.get(eid)
                if eff is None or eff.get("screen_v11_result") != "PASS":
                    continue
                cls = (eff.get("classes") or {}).get(str(h))
                if cls is None:
                    continue
                m = eff.get("mapping") or {}
                value = eff.get("value")
                sign = None if value is None else (1 if value > 0 else (-1 if value < 0 else 0))
                rows.append({"effect": eid, "class": cls, "sign": sign, "mapped_r2": m.get("r2") if m.get("mapped") else "not mapped"})
            rows.sort(key=lambda r: (r["class"], r["effect"]))
            out[f"{target}|{h}"] = rows or "none detectable"
    return out


def levels_a(unit_values: list[float], base_grid: tuple[str, ...]) -> dict[str, Any]:
    """L5-4.3: the unit's value levels less any equal to a base-grid level (exact float equality), sorted, deduplicated;
    a PES at or below 0 injects no level (the caller passes only positive PES)."""
    base = {float(x) for x in base_grid}
    kept = sorted({float(v) for v in unit_values if float(v) not in base})
    return {"levels": kept, "n": len(kept), "over_seven": len(kept) > 7, "dropped_equal_to_base": sorted({float(v) for v in unit_values if float(v) in base})}


def finite_or_none(x: float | None) -> float | None:
    return x if (x is not None and math.isfinite(x)) else None


# --------------------------------------------------------------------------------------------------------------------
# V11: q from the two fit processes' outputs (R17: moved here from lane L5VP's l5v_fit_recurrence.py, unchanged)
# --------------------------------------------------------------------------------------------------------------------


def q_combine_a(l_trainmean: float, l_har_full: float, l_har_lagged: float, l_garch: float, nf_mean: float, variant: str, delta_3: float) -> dict[str, Any]:
    """Path A: L_har per g2_har_variant, the stronger baseline, q = (L_strong - NF) / (L_trainmean - NF), m_U3 = delta_3 q."""
    if variant == "full":
        l_har, used = l_har_full, "full"
    elif variant == "lagged":
        l_har, used = l_har_lagged, "lagged"
    else:
        used = "full" if l_har_full <= l_har_lagged else "lagged"
        l_har = l_har_full if used == "full" else l_har_lagged
    strong = "har" if l_har <= l_garch else "garch"
    l_strong = l_har if strong == "har" else l_garch
    den = l_trainmean - nf_mean
    q = (l_strong - nf_mean) / den if den != 0.0 else float("nan")
    return {"q": q, "m_u3": delta_3 * q, "strong": strong, "har_used": used, "L_har": l_har, "L_strong": l_strong}


def _grid_a(rows: list[list[Any]], shape: tuple[int, ...]) -> np.ndarray:
    """A (fold, ticker code) grid of floats from a nested list (null -> nan)."""
    out = np.full(shape, np.nan)
    for k, row in enumerate(rows):
        for j, v in enumerate(row):
            out[k, j] = np.nan if v is None else float(v)
    return out


def q_printed_nf_a(kept_rows: list[list[int]], printed: dict[tuple[int, int], float], pool: str, n_tickers: int) -> float:
    """Path A (lane L5VC6B round 8, lane L5VR6B4's L5VR6B4-1): q's noise floor under the Overtoad's ruling L5V-Q15 of
    2026-12-24T00:54:06Z (A): the row-weighted mean (draft L5-2.4 (b)) of V10's printed NF_h over path A's own kept rows,
    vectorized numpy. `printed` (which (fold, ticker) NF_h V10 printed, and its value) is the driver's shared reading;
    the pooling is path A's own. pool: row_own_ticker (each row its ticker's NF_h) or dataset_mean_of_tickers (each row
    its fold's mean over the tickers)."""
    kept = np.asarray(kept_rows, dtype=np.float64).reshape(len(kept_rows), n_tickers)
    vals = np.full(kept.shape, np.nan)
    for (k, j), v in printed.items():
        if k < kept.shape[0] and j < kept.shape[1]:
            vals[k, j] = v
    n_rows = float(np.sum(kept))
    if n_rows == 0.0:
        return float("nan")
    if pool == "row_own_ticker":
        has = kept > 0
        return float(np.sum(kept[has] * vals[has]) / n_rows)
    fold_rows = np.sum(kept, axis=1)
    with_rows = fold_rows > 0
    return float(np.sum(fold_rows[with_rows] * np.mean(vals[with_rows], axis=1)) / n_rows)


def q_l_garch_a(kept_rows: list[list[int]], resolved: set[tuple[int, int]], l_garch: Any, l_garch_at_higher: Any, sum_own: Any, sum_higher: Any) -> float | None:
    """Path A (lane L5VC6B round 8, L5VR6B4-1): q's L_garch fit by fit (draft L5-1.11, VALUES_SPEC G2 under ruling
    L5V-Q7 A; lane L5R7C's L5R7C-6), numpy over path A's own record. `resolved` (the baseline fits whose maxima disagree
    and whose same-function check passed, keyed (fold, ticker code)) is the driver's shared judgment; every other fit is
    read at path A's own estimate. No resolved fit with rows: the L_garch path A's fit wrote; every fit with rows
    resolved: its L_garch_at_higher as written; otherwise the mean of the per-fit loss sums over the kept rows. None
    when that mean is needed and the record lacks the per-fit sums."""
    kept = np.asarray(kept_rows, dtype=np.float64)
    if kept.ndim != 2 or kept.size == 0:
        return float("nan") if l_garch is None else float(l_garch)
    is_res = np.zeros(kept.shape, dtype=bool)
    for k, j in resolved:
        if 0 <= k < kept.shape[0] and 0 <= j < kept.shape[1]:
            is_res[k, j] = True
    has = kept > 0
    if not np.any(is_res & has):
        return float("nan") if l_garch is None else float(l_garch)
    if np.all(is_res[has]):
        return float("nan") if l_garch_at_higher is None else float(l_garch_at_higher)
    if sum_own is None or sum_higher is None:
        return None
    sums = np.where(is_res, _grid_a(sum_higher, kept.shape), _grid_a(sum_own, kept.shape))
    return float(np.sum(sums[has]) / np.sum(kept))

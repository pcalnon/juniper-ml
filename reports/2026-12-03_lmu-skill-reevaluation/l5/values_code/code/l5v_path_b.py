#!/usr/bin/env python3
"""
Path B of line L5's values computation: independent re-implementations (the pool, folds and blocks from the NPZ's
dates and tickers by explicit loops; exact rational arithmetic; math.fsum sums; the catalog re-read and re-pooled).

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-13
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L5 values preparation, lane L5VP; lane L5VC6B,
        2026-12-23: groups_b by ORCID else full name, effect_r2_b map-then-median: values_run_diag/FINDINGS.md C1, C2;
        round 4, 2026-12-24: given names as an in-order subsequence, all-capitals initials rule removed: L5VR6B2-1, -6;
        round 8, 2026-12-24: q_printed_nf_b and q_l_garch_b, path B's own q combinations, L5VR6B4-1)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: tmp/reeval/l5/values_prep/DESIGN.md (V1 to V13, path B); tmp/reeval/l5/values_prep/code/l5v_path_a.py

Path B imports neither the model, the app nor the harness, and never calls path A: it re-derives each step from the
written rules (PR-1.2b, PR-1.2e, PR-1.3's U1 metric, PR-2.1, PR-2.2, PR-2.3, L5-1.4, L5-2.2 (a)) and from what
walk_forward_folds and build_folds are documented to do (DESIGN.md, "Facts", items 2 to 4).
"""

from __future__ import annotations

import datetime
import math
import re
import unicodedata
from fractions import Fraction
from typing import Any

import numpy as np

_EPOCH = datetime.date(1970, 1, 1).toordinal()

# --------------------------------------------------------------------------------------------------------------------
# pools, folds, targets and blocks (V2, V3)
# --------------------------------------------------------------------------------------------------------------------


def pool_b(arrays: dict[str, np.ndarray]) -> dict[str, Any]:
    """train then val, each key concatenated, then a STABLE sort on the ticker code (Python's sorted is stable)."""
    parts = [s for s in ("train", "val") if f"X_{s}" in arrays]
    cat = {}
    for base in ("y_reg", "window_end_date", "ticker_code", "target_dt"):
        cat[base] = np.concatenate([np.asarray(arrays[f"{base}_{s}"]).reshape(len(arrays[f"{base}_{s}"]), -1)[:, 0] for s in parts])
    order = sorted(range(len(cat["ticker_code"])), key=cat["ticker_code"].__getitem__)
    out = {k: np.asarray([v[i] for i in order]) for k, v in cat.items()}
    lookback = int(np.asarray(arrays[f"X_{parts[0]}"]).shape[1])
    return {"y1": out["y_reg"].astype(float), "date": out["window_end_date"].astype(np.int64), "ticker": out["ticker_code"].astype(np.int64), "target_dt": out["target_dt"].astype(float), "lookback": lookback, "order": order}


def days_b(yyyymmdd: int) -> int:
    y, rest = divmod(int(yyyymmdd), 10000)
    m, d = divmod(rest, 100)
    return datetime.date(y, m, d).toordinal() - _EPOCH


def _ticker_rows(pool: dict[str, Any]) -> dict[int, list[int]]:
    """Each ticker's rows in date order (dates unique per ticker)."""
    rows: dict[int, list[int]] = {}
    for i, t in enumerate(pool["ticker"].tolist()):
        rows.setdefault(t, []).append(i)
    return {t: sorted(r, key=pool["date"].__getitem__) for t, r in rows.items()}


def folds_b(pool: dict[str, Any], h: int) -> list[dict[str, np.ndarray]]:
    """Five expanding folds over the date-sorted pool (fold size n // 6 over all rows), the per-ticker embargo of
    max(L, h) windows on the training side, the label filter at the h-span, then the eval rows whose y_h would run past
    the ticker's pool dropped."""
    n = len(pool["ticker"])
    dates = pool["date"].tolist()
    order = sorted(range(n), key=dates.__getitem__)  # stable: ties keep the pool's own order
    fs = n // 6
    embargo = max(pool["lookback"], h)
    trows = _ticker_rows(pool)
    pos = {}
    for rows in trows.values():
        for p, r in enumerate(rows):
            pos[r] = (p, len(rows), rows)
    span = []
    for r in range(n):
        p, cnt, rows = pos[r]
        if p + h - 1 <= cnt - 1:
            ahead = rows[p + h - 1]
            span.append((days_b(dates[ahead]) - days_b(dates[r])) + float(pool["target_dt"][ahead]))
        else:
            span.append(float(pool["target_dt"][r]) * h)
    out = []
    for i in range(5):
        ev = order[(i + 1) * fs : (i + 2) * fs]
        cand = order[: (i + 1) * fs]
        by_t: dict[int, list[int]] = {}
        for r in cand:
            by_t.setdefault(int(pool["ticker"][r]), []).append(r)
        drop = set()
        for _t, rs in by_t.items():
            drop.update(rs[-embargo:] if embargo > 0 else [])
        cut = min(days_b(dates[r]) for r in ev)
        train = [r for r in cand if r not in drop and days_b(dates[r]) + span[r] < cut]
        ev_kept = [r for r in ev if pos[r][0] + h - 1 <= pos[r][1] - 1]
        out.append({"train": np.asarray(sorted(train), dtype=np.int64), "eval": np.asarray(sorted(ev_kept), dtype=np.int64)})
    return out


def yh_b(pool: dict[str, Any], h: int) -> dict[int, float]:
    """y_h by explicit sums along each ticker's rows (rows that would overrun are absent)."""
    out: dict[int, float] = {}
    y1 = pool["y1"].tolist()
    for _t, rows in _ticker_rows(pool).items():
        for p in range(len(rows) - h + 1):
            out[rows[p]] = math.fsum(y1[rows[p + j]] for j in range(h))
    return out


def blocks_b(pool: dict[str, Any], folds: list[dict[str, np.ndarray]], h: int) -> list[dict[int, list[list[int]]]]:
    """Per fold, per ticker: the list of blocks, each the list of its h eval rows (in-fold, from the first eval row)."""
    out = []
    dates = pool["date"]
    for fold in folds:
        per: dict[int, list[int]] = {}
        for r in fold["eval"].tolist():
            per.setdefault(int(pool["ticker"][r]), []).append(r)
        blocks: dict[int, list[list[int]]] = {}
        for t, rs in per.items():
            rs = sorted(rs, key=dates.__getitem__)
            blocks[t] = [rs[b * h : (b + 1) * h] for b in range(len(rs) // h)]
        out.append(blocks)
    return out


def m_h_b(pool: dict[str, Any], folds: list[dict[str, np.ndarray]], h: int, unit: str) -> dict[str, Any]:
    yh = yh_b(pool, h)
    terms: list[float] = []
    n_scored = 0
    for per in blocks_b(pool, folds, h):
        for _t, blocks in per.items():
            n_b = len(blocks)
            for b in range(n_b - 1):  # every block but the fold's last is scored
                later = [yh[blocks[j][0]] for j in range(b + 1, n_b)]
                mbar = math.fsum(later) / len(later)
                n_scored += 1
                if unit == "per_block":
                    terms.append(abs(yh[blocks[b][0]] - mbar))
                else:
                    terms.extend(abs(yh[r] - mbar) for r in blocks[b])
    return {"m_h": math.fsum(terms) / len(terms) if terms else None, "n_terms": len(terms), "n_scored_blocks": n_scored}


def p_h_b(signal_by_fold: list[np.ndarray], eval_rows_by_fold: list[np.ndarray], pool: dict[str, Any], folds: list[dict[str, np.ndarray]], h: int) -> dict[str, Any]:
    n_draws = signal_by_fold[0].shape[0]
    changes = [0] * n_draws
    pairs = 0
    for k, per in enumerate(blocks_b(pool, folds, h)):
        where = {int(r): i for i, r in enumerate(eval_rows_by_fold[k].tolist())}
        sig = signal_by_fold[k]
        for _t, blocks in per.items():
            scored = blocks[:-1]
            if len(scored) < 2:
                continue
            pairs += len(scored) - 1
            for dr in range(n_draws):
                row = sig[dr]
                prev = None
                for blk in scored:
                    total = 0.0
                    for r in blk:
                        total += float(row[where[r]])
                    s = (total > 0) - (total < 0)
                    if prev is not None and s != prev:
                        changes[dr] += 1
                    prev = s
    total = 0
    for c in changes:
        total += c
    return {"p_h": total / (pairs * n_draws) if pairs else None, "pairs_per_draw": pairs, "changes": changes, "n_draws": n_draws}


# --------------------------------------------------------------------------------------------------------------------
# SESOI arithmetic (V1, V4, V5, V6): exact rationals, rounded once
# --------------------------------------------------------------------------------------------------------------------


def sesoi_u2_b(h: int, sharpe_a: str, delta_s2_a: str, sessions_per_year: str) -> tuple[float, Fraction]:
    frac = Fraction(h) / Fraction(sessions_per_year)
    s2 = Fraction(sharpe_a) ** 2 * frac
    ds2 = Fraction(delta_s2_a) * frac
    exact = ds2 / (1 + s2 + ds2)
    return float(exact), exact


def sesoi_u1_b(c: str, p_h: float, m_h: float) -> tuple[float, Fraction]:
    exact = (Fraction(c) * Fraction(p_h) / Fraction(m_h)) ** 2
    return float(exact), exact


def sesoi_u1_half_b(c: str, m_h: float) -> tuple[float, Fraction]:
    exact = (Fraction(c) / (2 * Fraction(m_h))) ** 2
    return float(exact), exact


def sesoi_u5_b(u1: Fraction, u2: Fraction) -> tuple[float, Fraction]:
    exact = u1 if u1 <= u2 else u2
    return float(exact), exact


# --------------------------------------------------------------------------------------------------------------------
# the idiosyncratic share (V7): explicit loops
# --------------------------------------------------------------------------------------------------------------------


def _mean(xs: list[float]) -> float:
    return math.fsum(xs) / len(xs)


def share_b(returns: np.ndarray, estimator: str) -> dict[str, Any]:
    cols = [list(map(float, returns[:, j])) for j in range(returns.shape[1])]
    n, t_len = len(cols), len(cols[0])
    if estimator == "one_minus_mean_pairwise_corr":
        means = [_mean(c) for c in cols]
        dev = [[x - mu for x in c] for c, mu in zip(cols, means)]
        ss = [math.fsum(x * x for x in d) for d in dev]
        corrs = []
        for i in range(n):
            for j in range(i + 1, n):
                corrs.append(math.fsum(a * b for a, b in zip(dev[i], dev[j])) / math.sqrt(ss[i] * ss[j]))
        mc = _mean(corrs)
        return {"share": 1.0 - mc, "mean_pairwise_corr": mc, "pairs": len(corrs), "dates": t_len, "tickers": n}
    xs_mean = [_mean([cols[i][t] for i in range(n)]) for t in range(t_len)]

    def var(xs: list[float]) -> float:
        mu = _mean(xs)
        return math.fsum((x - mu) ** 2 for x in xs) / len(xs)

    num = math.fsum(var([cols[i][t] - xs_mean[t] for t in range(t_len)]) for i in range(n))
    den = math.fsum(var(cols[i]) for i in range(n))
    return {"share": num / den, "dates": t_len, "tickers": n}


# --------------------------------------------------------------------------------------------------------------------
# PES and C3-16 (V8, V9): the catalog re-read, each effect's R2 recomputed, the classes re-pooled
# --------------------------------------------------------------------------------------------------------------------


# The statistics PR-2.3 maps to themselves (an R2 as reported, v1.5 line 492; mean_cs_r2, the R2 of the
# cross-sectionally demeaned target that C3-16 reads, c3_16_member_b): for these a median's value is the same in either
# order (PR-2.2, lines 445-447), so no median of them is refused for lack of its specifications.
_R2_METRICS_B = ("oos_r2_vs_hist_mean", "mean_cs_r2")


def _signed_square_b(rho: float) -> float:
    return rho * abs(rho)


def map_one_b(metric: str, value: float, eff: dict[str, Any]) -> float:
    """One specification's raw statistic mapped by PR-2.3's closed form (v1.5 lines 504-523), the sign kept (ruling (a)
    of 2026-12-04T01:35:00Z): a Pearson IC rho |rho|; a rank IC through rho = 2 sin(pi rho_s / 6); a hit rate through
    rho = sin(pi (p - 1/2)), p - p0 + 1/2 with the effect's p0; a Sharpe-ratio increment (or 2 gamma Delta(CER)) through
    the PR-2.1 identity solved for R2, DeltaS2 / (1 + S^2 + DeltaS2); an R2 (_R2_METRICS_B) maps to itself. Path B's own
    forms; nothing of line L1 is called."""
    if metric in _R2_METRICS_B:
        return value
    if metric in ("pearson_ic", "mean_cs_pearson_ic"):
        return _signed_square_b(value)
    if metric in ("rank_ic", "mean_cs_rank_ic"):
        return _signed_square_b(2.0 * math.sin(math.pi * value / 6.0))
    if metric in ("hit_rate_zero_mean", "hit_rate_with_p0"):
        p = value - float(eff["p0"]) + 0.5 if metric == "hit_rate_with_p0" else value
        return _signed_square_b(math.sin(math.pi * (p - 0.5)))
    if metric in ("sharpe_increment", "cer_gain"):
        s2 = float(eff["baseline_sharpe"]) ** 2
        ds2 = value if metric == "sharpe_increment" else 2.0 * float(eff["gamma"]) * value
        return ds2 / (1.0 + s2 + ds2)
    raise RuntimeError(f"{eff.get('id')}: metric {metric!r} has no PR-2.3 form path B maps a specification by")


def _median_of_two_middle_b(values: list[float]) -> float:
    """L5-2.3: the median of an even count is the mean of its two middle mapped values (open point P9, ruled
    mean_of_two_middle: l5v_common.py RULED; a real run refuses any other choice)."""
    v = sorted(values)
    mid = len(v) // 2
    return v[mid] if len(v) % 2 else (v[mid - 1] + v[mid]) / 2.0


def effect_r2_b(eff: dict[str, Any]) -> tuple[float, str]:
    """An effect's mapped R2. A median over specifications whose raw values the catalog records (mapping.r5's
    specifications): each specification mapped by PR-2.3 first (map_one_b), then their median (v1.5 PR-2.2, ruling R5
    of 2026-12-08T04:30:09Z; VALUES_SPEC V8 and V9's mapped value), route r5_map_then_median. Otherwise PR-2.3's closed
    form where the catalog records the correlation it maps (mapping.rho: rho |rho|, the sign kept), else line L1's
    second computation (mapping.r2_check), so marked. A median of a statistic PR-2.3 does not map to itself (any metric
    outside _R2_METRICS_B) whose specifications are not recorded and whose count is not recorded odd is refused (PR-2.2:
    an even-count median "needs each specification's value", ruling Q4 of 2026-12-10T22:53:54Z; rho |rho| of a median
    rho, or r2_check, is the superseded median-then-map order). An odd count is the same in either order."""
    m = eff["mapping"]
    r5 = m.get("r5")
    specs = r5.get("specifications") if isinstance(r5, dict) else None
    if eff.get("median_of_specs") and isinstance(specs, list) and specs:
        return _median_of_two_middle_b([map_one_b(str(eff.get("metric")), float(v), eff) for v in specs]), "r5_map_then_median"
    if eff.get("median_of_specs") and str(eff.get("metric")) not in _R2_METRICS_B:
        n = eff.get("n_specs")
        if not (isinstance(n, int) and n % 2 == 1):
            raise RuntimeError(f"{eff.get('id')}: a median over specifications (n_specs {n!r}, not odd) of {eff.get('metric')!r} without mapping.r5's specifications: PR-2.2 (ruling R5) needs each specification's value")
    if m.get("rho") is not None:
        rho = float(m["rho"])
        return rho * abs(rho), "rho*|rho|"
    return float(m["r2_check"]), "r2_check"


_ORCID_FORM_B = re.compile(r"(\d{4})-?(\d{4})-?(\d{4})-?(\d{3}[\dX])")
# Lower-case words that open a multi-part family name ('Dick van Dijk': 'van Dijk'): read as part of the family name
# when a name gives no family field and they stand between the given names and the last word.
_PARTICLES_B = frozenset({"van", "von", "de", "der", "den", "del", "della", "di", "da", "du", "dos", "das", "le", "la", "ter", "ten", "al", "el", "bin", "ibn"})


def _orcid_b(raw: Any) -> str | None:
    """An ORCID iD as its 16 characters, or None when the field holds no ORCID. Accepted: the bare iD with or without
    hyphens, or a resolver URL (http or https, with or without www., orcid.org). The last character must be the iD's
    ISO 7064 MOD 11-2 check character, so a placeholder ('none found', P3-6's word for no ORCID), an all-zero iD or a
    mistyped one is not an ORCID and the names decide."""
    if not isinstance(raw, str):
        return None
    text = raw.strip().upper()
    for prefix in ("HTTPS://", "HTTP://", "WWW.", "ORCID.ORG/"):
        if text.startswith(prefix):
            text = text[len(prefix):]
    hit = _ORCID_FORM_B.fullmatch(text)
    if hit is None:
        return None
    digits = "".join(hit.groups())
    total = 0
    for ch in digits[:-1]:
        total = (total + int(ch)) * 2
    check = (12 - total % 11) % 11
    return digits if digits[-1] == ("X" if check == 10 else str(check)) else None


def _words_b(text: str) -> list[str]:
    """A name's raw words: whitespace, hyphens and periods separate words (P3-6 compares full names; 'Garcia-Lopez'
    and 'Garcia Lopez' are one family name, 'J.-P.' two initials). Case is kept here (initials are read from it)."""
    return str(text or "").replace("-", " ").replace(".", " ").split()


def _fold_word_b(word: str) -> str:
    """One word with case and diacritics folded (P3-6: names compared 'after folding case and diacritics')."""
    decomposed = unicodedata.normalize("NFKD", word)
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch)).casefold()


def _given_tokens_b(words: list[str]) -> list[str]:
    """Given-name words, folded. A one-letter word is an initial (with or without its period: _words_b drops periods).
    Round 4 (NOTE L5VR6B2-6): the earlier rule reading an all-capitals word of two or three letters ('JA') as a run of
    initials is removed; P3-6 and PR-5.3 do not settle it, so such a word is a given name like any other."""
    return [t for t in (_fold_word_b(w) for w in words) if t]


def _person_b(name: str, family: str | None, given: str | None) -> dict[str, Any]:
    """One author's name as P3-6 reads it: the given names in order and the family name, each a list of folded words.
    'fixed' says the family name is known (a family field, or the 'Family, Given' form); otherwise it is read from the
    name's tail: the last word with any particle words just before it."""
    if family:
        fam = [_fold_word_b(w) for w in _words_b(family)]
        if given:
            giv = _given_tokens_b(_words_b(given))
        else:
            words = _words_b(name)
            folded = [_fold_word_b(w) for w in words]
            giv = _given_tokens_b(words[: len(words) - len(fam)]) if fam and folded[-len(fam):] == fam else []
        return {"given": giv, "family": fam, "fixed": True}
    if "," in str(name):
        fam_text, giv_text = str(name).split(",", 1)
        return {"given": _given_tokens_b(_words_b(giv_text)), "family": [_fold_word_b(w) for w in _words_b(fam_text)], "fixed": True}
    words = _words_b(name)
    if not words:
        return {"given": [], "family": [], "fixed": False}
    cut = len(words) - 1
    while cut > 1 and words[cut - 1] in _PARTICLES_B:
        cut -= 1
    return {"given": _given_tokens_b(words[:cut]), "family": [_fold_word_b(w) for w in words[cut:]], "fixed": False}


def identities_b(src: dict[str, Any]) -> list[dict[str, Any]]:
    """A source's authors as PR-5.3 identities (v1.5 line 799: 'by ORCID where the sources give one, otherwise by full
    name, given and family'), from the catalog's 'authors' records (orcid; name; family and given where recorded). A
    source with no 'authors' records falls back to its 'author_group' entries, each read as a name ('Family, Given'
    split at the comma; a bare family name has no given name)."""
    out = []
    for a in src.get("authors") or []:
        person = _person_b(str(a.get("name") or ""), a.get("family"), a.get("given"))
        out.append({"orcid": _orcid_b(a.get("orcid")), **person})
    if out:
        return out
    for entry in src.get("author_group") or []:
        text = str(entry)
        if "," in text:
            person = _person_b(text, None, None)
        else:
            person = {"given": [], "family": [_fold_word_b(w) for w in _words_b(text)], "fixed": True}
        out.append({"orcid": None, **person})
    return out


def _word_match_b(x: str, y: str) -> str | None:
    """Two given-name words: 'name' when equal whole names, 'ambiguous' when an initial decides (an initial agrees with
    a name it begins, or with the same initial), None otherwise."""
    if x == y and len(x) > 1:
        return "name"
    if (len(x) == 1 or len(y) == 1) and x[0] == y[0]:
        return "ambiguous"
    return None


def _given_agree_b(ga: list[str], gb: list[str]) -> str | None:
    """P3-6 on the given names ('the full names agree ..., a middle name or initial present in only one being
    ignored'): the shorter list must be an order-preserving subsequence of the longer, each of its words matching a
    later word of the other list (_word_match_b); the longer list's unmatched words are the names present in only one,
    wherever they stand (L5VR6B2-1: 'Albert Smith' / 'J. Albert Smith', 'Anna Maria Rosa Bauer' / 'Anna Rosa Bauer').
    Two lists of equal length align word by word, so different middle names in both are two people. 'name' when some
    alignment matches whole names only; 'ambiguous' when every alignment needs an initial, or a side has no given name
    (P3-6: only initials resolvable, the conservative choice: the same person); None when no alignment exists."""
    if not ga or not gb:
        return "ambiguous"
    short, long_ = (ga, gb) if len(ga) <= len(gb) else (gb, ga)
    rank = {None: 0, "ambiguous": 1, "name": 2}
    memo: dict[tuple[int, int], str | None] = {}

    def best(i: int, j: int) -> str | None:
        if i == len(short):
            return "name"
        if len(long_) - j < len(short) - i:
            return None
        if (i, j) not in memo:
            found = best(i, j + 1)  # long_[j] present in only one: ignored
            m = _word_match_b(short[i], long_[j])
            if m is not None:
                rest = best(i + 1, j + 1)
                if rest is not None:
                    here = "ambiguous" if "ambiguous" in (m, rest) else "name"
                    found = here if rank[here] > rank[found] else found
            memo[(i, j)] = found
        return memo[(i, j)]

    return best(0, 0)


def author_match_b(a: dict[str, Any], b: dict[str, Any]) -> str | None:
    """PR-5.3 with protocol_part3.md P3-6, read from their text. 'orcid' when both give an ORCID and they are equal, None
    when both give one and they differ. Otherwise the full names: the family names must agree, then the given names
    (_given_agree_b). Where a side's family name is read from its name's tail, the other side's family name is tried
    as the trailing words of that name instead (the longer reading first), so 'Dick van Dijk' matches family 'van Dijk'
    and 'Maria Cruz' matches 'Maria de la Cruz' (a particle in one only, like a middle name). Two known family names
    must be equal."""
    if a["orcid"] and b["orcid"]:
        return "orcid" if a["orcid"] == b["orcid"] else None
    candidates = []
    if a["fixed"] and b["fixed"]:
        candidates = [a["family"]] if a["family"] == b["family"] else []
    else:
        options = [p["family"] for p in (a, b) if p["fixed"]] or [a["family"], b["family"]]
        candidates = sorted({tuple(f) for f in options if f}, key=len, reverse=True)
    for fam in candidates:
        fam = list(fam)
        sides = []
        for p in (a, b):
            if p["fixed"]:
                sides.append(p["given"] if p["family"] == fam else None)
                continue
            full = p["given"] + p["family"]
            sides.append(full[: len(full) - len(fam)] if len(full) >= len(fam) and full[len(full) - len(fam):] == fam else None)
        if sides[0] is None or sides[1] is None:
            continue
        kind = _given_agree_b(sides[0], sides[1])
        if kind is not None:
            return kind
    return None


def same_author_b(a: dict[str, Any], b: dict[str, Any]) -> bool:
    """True when author_match_b finds one person (by ORCID, by full name, or in P3-6's ambiguous case)."""
    return author_match_b(a, b) is not None


def groups_detail_b(identity_lists: list[list[dict[str, Any]]]) -> tuple[int, list[tuple[int, int]]]:
    """PR-5.3's independent author groups: the connected components of the graph whose nodes are the sources and whose
    edges join two sources that share an author, found by an explicit depth-first search over adjacency lists. Also
    the source pairs joined only through P3-6's ambiguous case (listed, as P3-6 asks: 'Each ambiguous case is
    listed'), by index into identity_lists."""
    n = len(identity_lists)
    adjacent: list[list[int]] = [[] for _ in range(n)]
    ambiguous: list[tuple[int, int]] = []
    for i in range(n):
        for j in range(i + 1, n):
            kinds = {author_match_b(a, b) for a in identity_lists[i] for b in identity_lists[j]} - {None}
            if kinds:
                adjacent[i].append(j)
                adjacent[j].append(i)
                if kinds == {"ambiguous"}:
                    ambiguous.append((i, j))
    seen = [False] * n
    components = 0
    for start in range(n):
        if seen[start]:
            continue
        components += 1
        stack = [start]
        seen[start] = True
        while stack:
            node = stack.pop()
            for nxt in adjacent[node]:
                if not seen[nxt]:
                    seen[nxt] = True
                    stack.append(nxt)
    return components, ambiguous


def groups_b(identity_lists: list[list[dict[str, Any]]]) -> int:
    """The number of independent author groups (groups_detail_b's components)."""
    return groups_detail_b(identity_lists)[0]


def median_b(values: list[Fraction], even_rule: str) -> Fraction:
    v = sorted(values)
    n = len(v)
    mid = n // 2
    if n % 2:
        return v[mid]
    if even_rule == "mean_of_two_middle":
        return (v[mid - 1] + v[mid]) / 2
    return v[mid - 1] if even_rule == "lower_middle" else v[mid]


def c3_16_member_b(eff: dict[str, Any], p15: str) -> bool:
    metric = str(eff.get("metric"))
    mapped = bool((eff.get("mapping") or {}).get("mapped"))
    if metric.startswith("mean_cs_") and metric.endswith("_ic"):
        return mapped
    if metric == "mean_cs_r2":
        return p15 == "demeaned_form"
    return False


def _ambiguous_record_b(entries: list[dict[str, Any]], pairs: list[tuple[int, int]]) -> dict[str, Any]:
    """P3-6's 'Each ambiguous case is listed': the source pairs of a pool joined only through an ambiguous identity
    (an initial, or a missing given name), as source ids, and their count. Path B's diagnostic; no value."""
    listed = sorted(sorted((entries[i]["source"], entries[j]["source"])) for i, j in pairs)
    return {"count": len(listed), "source_pairs": listed}


def pes_b(det: dict[str, Any], catalog: dict[str, Any], share: float, options: dict[str, str]) -> dict[str, Any]:
    """From each cell's counted_effects (every class): each effect's R2 recomputed (effect_r2_b), the nearest class
    holding at least three effects from at least two independent author groups (classes 0 to 3, pooled outward),
    the multiplication of C3-16's set in own-ticker and market-wide cells by the share (as rationals), the median."""
    effects: dict[str, tuple[dict[str, Any], dict[str, Any]]] = {}
    for src in catalog["sources"]:
        for eff in src.get("effects") or []:
            effects[eff["id"]] = (src, eff)
    share_q = Fraction(share)
    out: dict[str, Any] = {}
    for cell, row in det["pes_by_h_kind"].items():
        kind = cell.split("|", 1)[1]
        entries = []
        for src_id, ce in sorted(row["counted_effects"].items()):
            src, eff = effects[ce["effect"]]
            r2, route = effect_r2_b(eff)
            entries.append({"effect": ce["effect"], "class": int(ce["class"]), "r2": r2, "route": route, "authors": identities_b(src), "source": src_id, "eff": eff})
        chosen = None
        for c in range(4):
            pool = [e for e in entries if e["class"] <= c]
            if len(pool) >= 3:
                g, amb = groups_detail_b([e["authors"] for e in pool])
                if g >= 2:
                    chosen = (c, pool, g, amb)
                    break
        if chosen is None:
            g, amb = groups_detail_b([e["authors"] for e in entries])
            out[cell] = {"class": None, "effects": len(entries), "groups": g if entries else 0, "pes": None, "state": "UNDETERMINED", "identity_ambiguous": _ambiguous_record_b(entries, amb)}
            continue
        c, pool, g, amb = chosen
        vals, as_mapped, members = [], [], []
        for e in pool:
            q = Fraction(e["r2"])
            member = kind in ("own-ticker", "market-wide") and c3_16_member_b(e["eff"], options["p15_mean_cs_r2"])
            if kind in ("own-ticker", "market-wide") and str(e["eff"].get("metric")) == "mean_cs_r2" and options["p15_mean_cs_r2"] == "assert_none_counted":
                raise RuntimeError(f"open point P15: {e['effect']} (mean_cs_r2) is counted in {cell}; the run named assert_none_counted")
            vals.append(q * share_q if member else q)
            as_mapped.append(q)
            if member:
                members.append({"effect": e["effect"], "as_mapped": float(q), "multiplied": float(q * share_q)})
        rule = options["p9_even_median"]
        out[cell] = {
            "class": c,
            "effects": len(pool),
            "groups": g,
            "counted_effect_ids": sorted(e["effect"] for e in pool),
            "identity_ambiguous": _ambiguous_record_b(pool, amb),
            "effect_r2": {e["effect"]: {"r2": e["r2"], "route": e["route"]} for e in pool},
            "pes": float(median_b(vals, rule)),
            "c3_16_members": sorted(members, key=lambda m: m["effect"]),
            "pes_as_mapped": float(median_b(as_mapped, rule)) if members else None,
            "n_values": len(vals),
        }
    return out


# --------------------------------------------------------------------------------------------------------------------
# V12 and V13
# --------------------------------------------------------------------------------------------------------------------


def v12_lists_b(catalog: dict[str, Any], table: list[dict[str, Any]], grid: tuple[int, ...], targets: list[str] | None = None) -> dict[str, Any]:
    index: dict[str, dict[str, Any]] = {}
    for src in catalog["sources"]:
        for eff in src.get("effects") or []:
            index.setdefault(eff["id"], eff)
    by_target: dict[str, list[str]] = {t: [] for t in (targets or [])}  # lane L5VC6: a target with no row still listed
    for row in table:
        by_target.setdefault(row["target"], []).append(row["effect"])
    out: dict[str, Any] = {}
    for target in sorted(by_target):
        for h in grid:
            picked = []
            for eid in by_target[target]:
                eff = index.get(eid)
                if not eff or eff.get("screen_v11_result") != "PASS":
                    continue
                cls = (eff.get("classes") or {}).get(str(h))
                if cls is None:
                    continue
                v = eff.get("value")
                sign = None if v is None else (v > 0) - (v < 0)
                mp = eff.get("mapping") or {}
                picked.append((cls, eid, {"effect": eid, "class": cls, "sign": sign, "mapped_r2": mp["r2"] if mp.get("mapped") else "not mapped"}))
            picked.sort(key=lambda x: (x[0], x[1]))
            out[f"{target}|{h}"] = [p[2] for p in picked] if picked else "none detectable"
    return out


def levels_b(unit_values: list[float], base_grid: tuple[str, ...]) -> dict[str, Any]:
    """A sorted merge with duplicates removed, on exact rationals of the floats; base-grid equality on rationals."""
    base = sorted(Fraction(float(x)) for x in base_grid)
    vals = sorted(Fraction(float(v)) for v in unit_values)
    kept: list[Fraction] = []
    dropped: list[Fraction] = []
    bi = 0
    for v in vals:
        while bi < len(base) and base[bi] < v:
            bi += 1
        if bi < len(base) and base[bi] == v:
            if not dropped or dropped[-1] != v:
                dropped.append(v)
            continue
        if not kept or kept[-1] != v:
            kept.append(v)
    return {"levels": [float(v) for v in kept], "n": len(kept), "over_seven": len(kept) > 7, "dropped_equal_to_base": [float(v) for v in dropped]}


# --------------------------------------------------------------------------------------------------------------------
# V11: q from the two fit processes' outputs (R17: moved here from lane L5VP's l5v_fit_recurrence.py, unchanged)
# --------------------------------------------------------------------------------------------------------------------


def q_combine_b(l_trainmean: float, l_har_full: float, l_har_lagged: float, l_garch: float, nf_mean: float, variant: str, delta_3: float) -> dict[str, Any]:
    """Path B: as q_combine_a, written apart; q as exact rationals of the float inputs, rounded once."""
    candidates = {"full": l_har_full, "lagged": l_har_lagged}
    used = min(("full", "lagged"), key=candidates.__getitem__) if variant == "stronger_of_both" else variant
    l_har = candidates[used]
    strong = "garch" if l_garch < l_har else "har"
    l_strong = l_garch if strong == "garch" else l_har
    values = (l_trainmean, l_strong, nf_mean)
    if not all(v is not None and math.isfinite(v) for v in values):
        q = float("nan")
    else:
        den = Fraction(l_trainmean) - Fraction(nf_mean)
        q = float((Fraction(l_strong) - Fraction(nf_mean)) / den) if den != 0 else float("nan")
    m_u3 = float(Fraction(delta_3) * Fraction(q)) if math.isfinite(q) else float("nan")
    return {"q": q, "m_u3": m_u3, "strong": strong, "har_used": used, "L_har": l_har, "L_strong": l_strong}


def q_printed_nf_b(kept_rows: list[list[int]], printed: dict[tuple[int, int], float], pool: str, n_tickers: int) -> float:
    """Path B (lane L5VC6B round 8, lane L5VR6B4's L5VR6B4-1): as q_printed_nf_a, written apart: Python loops over path
    B's own kept rows, sums by math.fsum. Under the Overtoad's ruling L5V-Q15 of 2026-12-24T00:54:06Z (A) both paths'
    q read V10's printed NF_h; `printed` is the driver's shared reading, the pooling is path B's own."""
    terms: list[float] = []
    counts: list[int] = []
    for k, row in enumerate(kept_rows):
        fold_rows = 0
        for c in row:
            fold_rows += int(c)
        counts.append(fold_rows)
        if pool == "row_own_ticker":
            for j, c in enumerate(row):
                if c:
                    terms.append(int(c) * float(printed[(k, j)]))
        elif fold_rows:
            fold_mean = math.fsum(float(printed[(k, j)]) for j in range(n_tickers)) / n_tickers
            terms.append(fold_rows * fold_mean)
    n_rows = sum(counts)
    return math.fsum(terms) / n_rows if n_rows else float("nan")


def q_l_garch_b(kept_rows: list[list[int]], resolved: set[tuple[int, int]], l_garch: Any, l_garch_at_higher: Any, sum_own: Any, sum_higher: Any) -> float | None:
    """Path B (lane L5VC6B round 8, L5VR6B4-1): as q_l_garch_a, written apart: the fits with kept rows listed one by
    one, each read at the per-fit higher estimate if it is in `resolved` (the driver's shared judgment) and at path B's
    own otherwise, summed by math.fsum and divided by the kept rows."""

    def num(v: Any) -> float:
        return float("nan") if v is None else float(v)

    cells = []
    for k, row in enumerate(kept_rows):
        for j, c in enumerate(row):
            if c > 0:
                cells.append((k, j, int(c)))
    n_resolved = len([1 for k, j, _ in cells if (k, j) in resolved])
    if n_resolved == 0:
        return num(l_garch)
    if n_resolved == len(cells):
        return num(l_garch_at_higher)
    if sum_own is None or sum_higher is None:
        return None
    total = math.fsum(num(sum_higher[k][j]) if (k, j) in resolved else num(sum_own[k][j]) for k, j, _ in cells)
    return total / sum(c for _, _, c in cells)

#!/usr/bin/env python3
"""
Line L1, part 2, part A: check the pre-registration's PROPOSED Q6 parameter values against raw-fetched sources.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-04
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L1 part 2: PR-1.3's "Reasoning for the proposed
        values", each value checked under L1's claim discipline before the Overtoad ratifies it)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: tmp/reeval/briefs/L1_PART2.md (part A); reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md
         (PR-1.3, PR-2.1, PR-2.3); util/ad-hoc/2026-12-03_lmu_reeval_l1_common.py;
         util/ad-hoc/2026-12-04_lmu_reeval_l1_part2_edits.py (adds the q6- claims to existing entries);
         reports/2026-12-03_lmu-skill-reevaluation/l1/q6_values_check.json and q6_values_check.md (outputs)

Run with ``python -I -B``. Every number taken from a source is a catalogue claim (tmp/reeval/l1/cat/, verified by
util/ad-hoc/2026-12-03_lmu_reeval_l1_verify_citations.py); the script copies each claim's excerpt, page and locator
from the catalogue and stops if a cited claim is missing. ``--require-verified`` also stops unless every cited claim
is PASS in reports/2026-12-03_lmu-skill-reevaluation/l1/verify_results.json (the whole-catalogue verify run).

Every derived number (a round trip from a one-way cost, a fee over 63 sessions, an annualized Sharpe ratio, the
Sharpe-ratio rise a reported R2 implies through Campbell and Thompson's identity, a loss ratio) is computed by two
independent paths -- floating point and exact rational arithmetic (fractions.Fraction), or a closed form and bisection
on the forward relation -- and the script stops if they differ by more than 1e-9 relative.

These sources are not E5 or PES evidence (PR-1.3): nothing here is a PES value, an E5 verdict or a SESOI value, and the
verdicts are L1's reading of the sources for the Overtoad, who ratifies or changes each value (PR-0.4).

Revised by part 2's result review (2026-12-04; reports/2026-12-03_lmu-skill-reevaluation/validation/l1-review-p2/,
brief tmp/reeval/briefs/L1P2_EDITOR.md, decision E2): lane F2's corrections (the 0.39-0.46 Sharpe ratios are
2007-2014's; the decile fees; the BEK stars against GARCH(1,1); Hagstromer's weighting; the we2023 ratio without a
risk-free rate; Patton's and Brini's settings; zhang2023 used), two sources lane C2 found (Kourtis, Markellos and
Symeonidis 2016 for delta_3; the FEDS paper of Huang, Jorion, Lee and Schwarz 2024 for c's commission at small size),
and each verdict now names the setting it holds for where the sources disagree by setting. The Overtoad ratified PR-1.3's
values at 2026-12-04T01:35:00Z, before this check was read; anything it contradicts goes back to the Overtoad as a
logged amendment before any result is read against it (reports/2026-12-03_lmu-skill-reevaluation/
preregistration_phase1_log.md).
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import platform
import sys
from fractions import Fraction as F
from pathlib import Path
from typing import Any

_COMMON = Path(__file__).resolve().with_name("2026-12-03_lmu_reeval_l1_common.py")


def load_common() -> Any:
    """Load the shared helpers by path (the ad-hoc directory is not a package)."""
    spec = importlib.util.spec_from_file_location("lmu_reeval_l1_common", _COMMON)
    if spec is None or spec.loader is None:
        raise SystemExit(f"cannot load {_COMMON}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


C = load_common()
TOL = 1e-9


def two_paths(name: str, fast: float, exact: F | float) -> float:
    """Return the float result after checking it against the second, independent path."""
    other = float(exact)
    if abs(fast - other) > TOL * max(1.0, abs(other)):
        raise SystemExit(f"{name}: paths disagree, {fast!r} against {other!r}")
    return fast


def bisect_increasing(func, target: float, lo: float, hi: float) -> float:
    """Root of func(x) = target on [lo, hi] for an increasing func."""
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if func(mid) < target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def ct_rise(s_month: float, r2: float, base_annual: float | None = None) -> dict[str, float]:
    """Campbell and Thompson's identity, S*^2 = (S^2 + R2)/(1 - R2) at the monthly horizon, annualized by x 12 (i.i.d.
    months assumed). Returns the annual Delta(S^2) and the annual Sharpe ratio before and after; with base_annual the
    rise is applied to that baseline instead (S*^2 = base^2 + Delta(S^2))."""
    ds2_m = r2 * (1.0 + s_month**2) / (1.0 - r2)
    # Second path: invert the forward relation by bisection and recover the R2 the closed form started from.
    two_paths("CT identity inverted to R2", bisect_increasing(lambda x: (s_month**2 + x) / (1.0 - x) - s_month**2, ds2_m, 0.0, 0.5), r2)
    ds2_a = two_paths("CT Delta S^2 annual", 12.0 * ds2_m, F(12) * F(r2) * (1 + F(s_month) ** 2) / (1 - F(r2)))
    base = s_month * math.sqrt(12.0) if base_annual is None else base_annual
    after = math.sqrt(base**2 + ds2_a)
    after_check = bisect_increasing(lambda x: x * x - base * base, ds2_a, base, base + 1.0)
    two_paths("CT Sharpe after", after, after_check)
    return {"delta_s2_annual": ds2_a, "sharpe_before": base, "sharpe_after": after, "rise": after - base}


def derived() -> dict[str, Any]:
    """Every derived number of the check, each by two paths."""
    out: dict[str, Any] = {}
    # Value 1: round trips (bp). A one-way cost doubles; a full effective spread already is a round trip.
    out["v1"] = {
        "hagstromer_round_trip_midpoint_bp": two_paths("hag mid", 3.22, F("3.22")),
        "hagstromer_round_trip_microprice_bp": two_paths("hag micro", 2.73, F("2.73")),
        "chen_velikov_round_trip_nyse_mode_bp": two_paths("cz mode", 2 * (5.0 / 2), F(5)),
        "chen_velikov_round_trip_nyse_mean_bp": two_paths("cz mean", 2 * (16.0 / 2), F(16)),
        "fim_round_trip_nyse_amex_is_mean_bp": two_paths("fim nyse mean", 2 * 10.04, 2 * F("10.04")),
        "fim_round_trip_nyse_amex_is_median_bp": two_paths("fim nyse median", 2 * 8.28, 2 * F("8.28")),
        "fim_round_trip_large_cap_mi_mean_bp": two_paths("fim lc", 2 * 11.21, 2 * F("11.21")),
        "fim_round_trip_all_is_mean_bp": two_paths("fim all", 2 * 13.0, 2 * F(13)),
        "becker_round_trip_recent_bp": two_paths("becker recent", 0.03 * 100, F("0.03") * 100),
        "becker_round_trip_2004_bp": two_paths("becker early", 0.05 * 100, F("0.05") * 100),
        "proposed_over_becker_recent": two_paths("ratio becker", 10.0 / (0.03 * 100), F(10) / (F("0.03") * 100)),
        "proposed_over_hagstromer_midpoint": two_paths("ratio hag", 10.0 / 3.22, F(10) / F("3.22")),
        "proposed_over_nyse_mode": two_paths("ratio cz", 10.0 / 5.0, F(10) / F(5)),
        "proposed_over_fim_nyse_amex_mean": two_paths("ratio fim", 10.0 / (2 * 10.04), F(10) / (2 * F("10.04"))),
    }
    # Value 2: a fee f a year over a 63-session short, f x 63/252, in bp (PR-1.3's own arithmetic).
    fees = {"davolio_gc_vw_mean": "0.0017", "dd_decile_1_3bp": "0.0003", "dd_decile_7_19bp": "0.0019", "dd_decile_8_31bp": "0.0031", "dkr_bucket_25bp": "0.0025", "dkr_bucket_37_5bp": "0.00375", "dkr_mode_2016_50bp": "0.0050"}
    out["v2"] = {f"cost_63_sessions_bp_{k}": two_paths(f"fee {k}", float(v) * 63 / 252 * 1e4, F(v) * 63 / 252 * 10000) for k, v in fees.items()}
    # Value 3: annualized Sharpe ratios, and Delta(S^2) for a +0.10 rise from each baseline.
    ct_annual = two_paths("CT annual Sharpe", 0.108 * math.sqrt(12.0), bisect_increasing(lambda x: x * x, 12 * 0.108**2, 0.0, 2.0))
    out["v3"] = {
        "ct_annualized_from_monthly_0_108": ct_annual,
        "delta_s2_for_rise_0_10_from_0_50": two_paths("ds2 0.50", 0.60**2 - 0.50**2, F("0.60") ** 2 - F("0.50") ** 2),
        "delta_s2_for_rise_0_10_from_0_42": two_paths("ds2 0.42", 0.52**2 - 0.42**2, F("0.52") ** 2 - F("0.42") ** 2),
        "delta_s2_for_rise_0_10_from_0_374": two_paths("ds2 0.374", 0.474**2 - 0.374**2, F("0.474") ** 2 - F("0.374") ** 2),
    }
    # Value 4: the Sharpe-ratio rises the literature's "economically meaningful / significant" R2 imply (CT identity),
    # the rises it calls substantial or large, and the proposal's Delta(S^2) = 0.11 in certainty-equivalent terms.
    ep = ct_rise(0.108, 0.0025)
    half = ct_rise(0.108, 0.005)
    out["v4"] = {
        "ct_ep_r2_0_25pct_from_0_374": ep,
        "ct_ep_r2_0_25pct_from_0_50": ct_rise(0.108, 0.0025, base_annual=0.50),
        "nrtz_r2_0_5pct_from_0_374": half,
        "nrtz_r2_0_5pct_from_0_50": ct_rise(0.108, 0.005, base_annual=0.50),
        "ct_ep_average_return_rise_gamma3_pct_a_year": two_paths("CT check gamma 3", 100 * ep["delta_s2_annual"] / 3, F(100) * F(ep["delta_s2_annual"]) / 3),
        "mm_rise_25pct_of_0_42": two_paths("mm", 0.42 * 0.25, F("0.42") * F("0.25")),
        "gkx_rise_formula": two_paths("gkx formula", 0.71 - 0.51, F("0.71") - F("0.51")),
        "gkx_rise_strategy": two_paths("gkx strategy", 0.77 - 0.51, F("0.77") - F("0.51")),
        "proposal_delta_cer_pct_a_year_gamma3": two_paths("cer 3", 100 * 0.11 / 6, F(100) * F("0.11") / 6),
        "proposal_delta_cer_pct_a_year_gamma5": two_paths("cer 5", 100 * 0.11 / 10, F(100) * F("0.11") / 10),
        "proposal_average_return_rise_gamma3_pct_a_year": two_paths("ret 3", 100 * 0.11 / 3, F(100) * F("0.11") / 3),
        "proposal_over_ct_ep_delta_s2": two_paths("ratio ep", 0.11 / ep["delta_s2_annual"], F("0.11") / F(ep["delta_s2_annual"])),
        "proposal_over_nrtz_delta_s2": two_paths("ratio nrtz", 0.11 / half["delta_s2_annual"], F("0.11") / F(half["delta_s2_annual"])),
    }
    # Value 5: BEK's S&P 500 QL losses at one day under the two proxies (Table 6), as ratios to GARCH(1,1); the APARCH
    # and NGARCH rows (claims q6-bek-c12, q6-bek-c13) were added by part 2's result review (F2-3).
    models = ("TGARCH", "EGARCH", "APARCH", "NGARCH", "HIS")
    ql = {"r2": {"GARCH": "1.462", "TGARCH": "1.415", "EGARCH": "1.420", "APARCH": "1.417", "NGARCH": "1.422", "HIS": "1.518"}, "rv": {"GARCH": "0.273", "TGARCH": "0.243", "EGARCH": "0.234", "APARCH": "0.249", "NGARCH": "0.244", "HIS": "0.314"}}
    ratios = {p: {m: two_paths(f"ratio {p} {m}", float(v) / float(ql[p]["GARCH"]), F(v) / F(ql[p]["GARCH"])) for m, v in d.items() if m != "GARCH"} for p, d in ql.items()}
    shrink = {m: two_paths(f"shrink {m}", (ratios["r2"][m] - 1.0) / (ratios["rv"][m] - 1.0), (F(ql["r2"][m]) / F(ql["r2"]["GARCH"]) - 1) / (F(ql["rv"][m]) / F(ql["rv"]["GARCH"]) - 1)) for m in models}
    additive = {m: two_paths(f"kappa {m}", float(ql["r2"][m]) - float(ql["rv"][m]), F(ql["r2"][m]) - F(ql["rv"][m])) for m in ("GARCH",) + models}
    # Kourtis, Markellos and Symeonidis (Table 6, Panel B; claims q6-kms-c9 to c11): one-day mean QLIKE (log form, on
    # realized volatility), GJR-GARCH(1,1) minus HAR, per market. A difference of means in the log form equals the
    # difference in Patton's normalized form (the two differ by a term that does not depend on the forecast); a ratio
    # in the normalized form would need the mean of log RV, which the source does not report.
    markets = ("AEX", "CAC 40", "DAX", "DJIA", "EURO STOXX 50", "FTSE 100", "HANG SENG", "KOSPI", "NIKKEI 225", "NASDAQ", "RUSSELL 2000", "SMI", "S&P 500")
    gjr = ("-3.734", "-3.655", "-3.600", "-3.805", "-3.590", "-3.917", "-3.723", "-3.638", "-3.685", "-3.743", "-3.446", "-3.870", "-3.787")
    har = ("-3.771", "-3.685", "-3.618", "-3.808", "-3.605", "-3.968", "-3.840", "-3.707", "-3.784", "-3.818", "-3.517", "-3.904", "-3.798")
    gap = {m: two_paths(f"kms {m}", float(g) - float(r), F(g) - F(r)) for m, g, r in zip(markets, gjr, har)}
    ordered = sorted(gap.values())
    out["v5"] = {
        "bek_ratio_to_garch_1d": ratios,
        "bek_r2_difference_as_share_of_rv_difference": shrink,
        "bek_ql_r2_minus_ql_rv_1d": additive,
        "margin_0_02_on_r2_as_rv_difference_range": [two_paths("margin lo", 0.02 / max(shrink.values()), F("0.02") / F(max(shrink.values()))), two_paths("margin hi", 0.02 / min(shrink.values()), F("0.02") / F(min(shrink.values())))],
        "kms_gjr_minus_har_qlike_1d": gap,
        "kms_gjr_minus_har_qlike_1d_min_median_max": [ordered[0], two_paths("kms median", ordered[len(ordered) // 2], sorted(F(g) - F(r) for g, r in zip(gjr, har))[len(ordered) // 2]), ordered[-1]],
        "zhang_har_d_augmented_over_single_qlike_1d": two_paths("zhang ratio", 0.180 / 0.190, F("0.180") / F("0.190")),
    }
    return out


# Per value: what the pre-registration proposes, the sources (catalogue key, claim ids, the setting), and the verdict.
VALUES: tuple[dict[str, Any], ...] = (
    {
        "id": "c", "proposed": "c = 10 basis points per round trip (5 per side): half-spread, commission and impact at small size, liquid US large-capitalization stocks, a period overlapping 2015 to 2024",
        "sources": [
            {"source_id": "hagstromer2021", "claims": ["q6-hag-c1", "q6-hag-c2", "q6-hag-c3", "q6-hag-c4"], "setting": "S&P 500 constituents (506 stocks), every trade, December 7 to 11, 2015 (one week); TAQ-type trade and quote data", "statistic": "effective spread (a full spread: twice the trade's distance from the midpoint), dollar-weighted across each stock's trades and again across stocks (Table 1 note), trades in the first and last five minutes of the day and block trades excluded: 3.22 bp from the midpoint, 2.73 bp from the micro-price (stock-level midpoint percentiles: median 3.02, 95th 7.78 bp); a round trip at the spread pays one effective spread; no commission"},
            {"source_id": "cz2022", "claims": ["q6-cz-c1", "q6-cz-c2", "q6-cz-c3", "q6-cz-c4", "q6-cz-c5"], "setting": "NYSE stocks (all sizes), stock-months of 2014, effective spreads from TAQ (high-frequency data 1983-2016)", "statistic": "effective spread distribution in 2014: mode about 5 bp, mean 16 bp; the paper charges half the spread per weight change, so a round trip pays one spread"},
            {"source_id": "fim2012", "claims": ["q6-fim-c1", "q6-fim-c2", "q6-fim-c3", "q6-fim-c4", "q6-fim-c5", "q6-fim-c6", "q6-fim-c7", "q6-fim-c8"], "setting": "one institutional manager's live trades, 19 developed markets, August 1998 to December 2011, institutional order sizes; commissions included", "statistic": "per trade (one way): implementation shortfall NYSE-AMEX mean 10.04, median 8.28 bp; market impact of large-cap (Russell 1000 or MSCI) trades mean 11.21 bp; all trades IS mean 13.00 bp"},
            {"source_id": "nmv2016", "claims": ["q6-nmv-c2"], "setting": "methodological: what an effective spread measures", "statistic": "the effective spread is a small liquidity demander's cost, without the price impact of large trades"},
            {"source_id": "becker2018", "claims": ["bl-c5"], "setting": "the 30 DJIA stocks of January 1996, 2004 to 2017; the costs the paper charges its trading strategies", "statistic": "the stocks' average relative bid-ask spread, about 0.05% early in the period and about 0.03% in recent years (a full quoted spread, so a round trip at it costs 3 to 5 bp)"},
            {"source_id": "huang2024feds", "claims": ["q6-hjls-c1", "q6-hjls-c2", "q6-hjls-c3", "q6-hjls-c4", "q6-hjls-c5", "q6-hjls-c6", "q6-hjls-c7", "q6-hjls-c8"], "setting": "about 150,000 round-trip $100 market orders (mostly odd lots) at seven retail accounts, December 21, 2021 to May 31, 2023, in 128 stocks drawn at random from size, volatility, turnover and price bins (every size, not large caps only); a FEDS working paper, not peer reviewed", "statistic": "commission zero at every account but IBKR Pro (most retail brokers stopped charging commissions in late 2019); the effective spread paid averaged 0.093 to 0.527 of the quoted NBBO spread by broker (E/Q, Table 3): no bp level"},
        ],
        "verdict": "HIGH for small trades (spread 3 to 5 bp a round trip, 2014-2017; commission zero at most retail brokers from late 2019); the total UNSOURCEABLE before late 2019 (commission at small size unpriced); LOW against institutional round trips (17 to 22 bp, 1998-2011)",
        "range": "spread component, a round trip at small size: about 3 bp for DJIA stocks in the years to 2017 (5 bp in 2004), 2.7 to 3.2 bp for S&P 500 stocks (December 2015) and about 5 bp at the 2014 NYSE mode (16 bp at the NYSE mean, small stocks included); retail $100 market orders, December 2021 to May 2023, paid 9% to 53% of the quoted spread on average by broker (every stock size); commission at small size: zero at most retail brokers from late 2019, unpriced by any source before; with institutional-size impact and commissions, 1998-2011: about 17 to 22 bp (two one-way trades: NYSE-AMEX, and large caps across all 19 markets)",
        "reading": "PR-1.3 defines c as a round trip's half-spreads, commission and impact at small size. The spread component is 3 to 5 bp a round trip in 2014-2017, so 10 bp is HIGH for it: about three times the 2015 S&P 500 round trip and the DJIA stocks' recent spread, and twice the 2014 NYSE mode. Commission at small size is zero at most retail brokers from late 2019 (the FEDS paper's seven accounts, all but IBKR Pro, 2021-2023), and the effective spread prices a small trade without the impact of a large one (Novy-Marx and Velikov), so from late 2019 c's total at small size is the spread component alone: 10 bp is HIGH there too, on the 2014-2017 spread levels (no source here gives the large-cap spread in bp after 2017; the FEDS paper's retail orders, in stocks of every size, paid only part of the quoted spread). Before late 2019 no source prices commission at small size, so the total is UNSOURCEABLE for 2015-2019: 10 bp is HIGH only if such a commission was below about 5 to 7 bp a round trip. Against institutional round trips of 1998-2011, which include impact at large size and an earlier, costlier period, 10 bp is LOW (half of 17 to 22 bp). The study's megacap universes trade at the tight end of these ranges. A larger c raises SESOI_U1,h, which PR-1.3's own rationale says biases verdicts toward absence. Two retail-cost sources the part-2 result review named, Dyhrberg, Shkilko and Werner (2025) and Schwarz et al. (2025), refused this client (HTTP 403) and are not used.",
    },
    {
        "id": "short_borrow_fee", "proposed": "a short-borrow fee for general-collateral stocks of a typical 0.25% to 0.5% a year (a reviewer's estimate; PR-1.3 sets no fee in c)",
        "sources": [
            {"source_id": "davolio2002", "claims": ["q6-dav-c1", "q6-dav-c2", "q6-dav-c3"], "setting": "one large lending institution's loans of US stocks, April 2000 to September 2001", "statistic": "general collateral (fee below 1%): 91% of lent stocks, value-weighted mean fee 17 bp a year; S&P 500 constituents almost always general collateral"},
            {"source_id": "dd2014", "claims": ["q6-dd-c1", "q6-dd-c2", "q6-dd-c3", "q6-dd-c4", "q6-dd-c5", "q6-dd-c6"], "setting": "a multi-lender database (Markit Securities Finance: actual loan rates, not quoted ones) covering over 95% of US equities in CRSP, 2004 to 2012, monthly fee deciles of stocks above the tenth percentile of size and price", "statistic": "average fee per fee-sorted decile, deciles 1 to 8: 3, 9, 11, 12, 13, 15, 19 and 31 bp a year (Table 2, Panel A; decile 1 holds the largest stocks on average, mean capitalization 15.33 billion dollars); 'below 31 bp' is decile 8's value, not a typical fee"},
            {"source_id": "dkr2025", "claims": ["q6-dkr-c1", "q6-dkr-c2", "q6-dkr-c3", "q6-dkr-c4", "q6-dkr-c5"], "setting": "Markit indicative fees, US common stocks, January 2010 to June 2025 (a preliminary draft, not peer reviewed)", "statistic": "most stocks at or near the general-collateral rate; indicative fees in coarse buckets of 25 and 37.5 bp until 2018; the mode sometimes 50 bp in 2016; 68% of 2024-2025 observations below 1%"},
        ],
        "verdict": "HIGH against realized loan fees (0.17%, 2000-2001; 0.03% to 0.19% in fee deciles 1 to 7, 2004-2012); reached only by Markit's indicative-fee buckets (0.25% and 0.375%, 2010-2018)",
        "range": "realized general-collateral fees of about 0.03% to 0.19% (fee deciles 1 to 7, 2004-2012; 0.31% in decile 8) and 0.17% (value-weighted, 2000-2001); Markit indicative fees rounded into buckets such as 0.25% and 0.375% until 2018, the distribution's mode at times 0.50% in 2016",
        "reading": "Realized general-collateral loan fees sit below 0.25%: 0.17% value-weighted in 2000-2001 and 0.03% to 0.19% across the seven cheapest fee deciles in 2004-2012 (decile 8: 0.31%). Only Markit's indicative fee, a rounded estimate, reaches 0.25% to 0.375%, and 0.5% only as a 2016 mode. A 63-session short therefore costs about 1 to 5 bp at realized fees (0.75 bp in decile 1 to 4.75 bp in decile 7; 6 to 9 bp at the indicative buckets), not PR-1.3's 6 to 13 bp, so PR-1.3's conclusion that the fee is of the order of c at h 63 holds only at the indicative level. Large-capitalization names are general collateral (D'Avolio).",
    },
    {
        "id": "market_sharpe", "proposed": "0.50 as the order of a broad equity market's long-run annualized Sharpe ratio",
        "sources": [
            {"source_id": "ct2008", "claims": ["q6-ct-c1"], "setting": "US stock market (S&P series, CRSP total returns from 1927), monthly data 1871 to 2003; the paper's regressions forecast the S&P 500's excess return, and the risk-free rate is not restated beside the Sharpe ratio", "statistic": "monthly Sharpe ratio 0.108, annualized 0.374 (x sqrt 12)"},
            {"source_id": "mm2017", "claims": ["q6-mm-c1", "q6-mm-c2", "q6-mm-c3"], "setting": "the Fama-French market factor Mkt (from Ken French's website; an excess return, the risk-free rate not restated in the paper), monthly, 1926 to 2015", "statistic": "annualized Sharpe ratio 0.42"},
            {"source_id": "gkx2020", "claims": ["q6-gkx-c1"], "setting": "S&P 500, monthly, the 30-year out-of-sample period 1987 to 2016 (the paper's risk-free proxy is the Treasury-bill rate, stated for its stock returns)", "statistic": "buy-and-hold annualized Sharpe ratio 0.51"},
            {"source_id": "rrz2016", "claims": ["rrz-c5", "rrz-c5b", "rrz-c5c"], "setting": "S&P 500, buy-and-hold at the paper's four rebalancing horizons; the excerpt's 0.39 to 0.46 is the 2007-2014 subperiod (the Global Financial Crisis); Table 7 gives 0.45 to 0.52 over 1990-2014 and 0.48 to 0.59 over 1990-2006", "statistic": "annualized Sharpe ratios 0.39 to 0.46 (2007-2014)"},
            {"source_id": "we2023", "claims": ["we-c4"], "setting": "the S&P 500 index as the benchmark of a stock-picking study, weekly, out of sample 2002 to 2021; the source's Sharpe ratio is return p.a. over volatility p.a. with no risk-free rate subtracted (Table 4: 6.60% over 16.70%)", "statistic": "annualized return-to-volatility ratio 0.40 (not an excess-return Sharpe ratio)"},
        ],
        "verdict": "HIGH against the century-long samples (0.37, 1871-2003; 0.42, 1926-2015); SUPPORTED for the 25- to 30-year S&P 500 windows ending in 2014 and 2016 (0.45 to 0.52)",
        "range": "0.37 (1871-2003) and 0.42 (1926-2015) over the century-long samples; 0.51 over 1987-2016 and 0.45 to 0.52 over 1990-2014 (S&P 500; 0.39 to 0.46 in 2007-2014); 0.40 over 2002-2021 is a return-to-volatility ratio without the risk-free rate",
        "reading": "0.50 is about 0.1 above the century-long samples (0.37, 0.42), the long-run setting PR-1.3 names, and inside the 25- to 30-year S&P 500 windows ending in 2014 and 2016 (0.45 to 0.52); the 2002-2021 figure (0.40) is not an excess-return Sharpe ratio. HIGH holds against the century-long samples only. Within PR-2.1 the baseline enters SESOI_U2,h through S_h^2 in the denominator (small at h <= 63) and through Delta(S^2) when the rise is fixed in Sharpe units: +0.10 from 0.42 gives Delta(S^2) 0.094, not 0.11.",
    },
    {
        "id": "sharpe_increment", "proposed": "a rise of 0.10 in the annualized Sharpe ratio (0.50 to 0.60, Delta(S^2) = 0.11 a year) as the smallest rise a mean-variance investor is proposed to act on",
        "sources": [
            {"source_id": "ct2008", "claims": ["ct-c1", "q6-ct-c2"], "setting": "US stock market, monthly, 1927-2003 out of sample, mean-variance investor", "statistic": "a monthly out-of-sample R2 of 0.25% (the earnings-price ratio) is called economically meaningful: about 1% a year more average return at relative risk aversion 3"},
            {"source_id": "nrtz2014", "claims": ["q6-nrtz-c1", "q6-nrtz-c2"], "setting": "US equity risk premium, monthly, 1966-2011 out of sample", "statistic": "a monthly out-of-sample R2 near 0.5% is called economically significant (after Campbell and Thompson); certainty-equivalent gains are read as an annual management fee"},
            {"source_id": "mm2017", "claims": ["q6-mm-c4", "q6-mm-c5"], "setting": "US market, monthly 1926-2015, volatility timing", "statistic": "a 25% rise in the market's Sharpe ratio (0.42 to about 0.52), called substantial"},
            {"source_id": "gkx2020", "claims": ["q6-gkx-c1", "q6-gkx-c2"], "setting": "S&P 500 timing with neural-network forecasts, 1987-2016", "statistic": "a rise of 0.20 (Campbell-Thompson formula, 0.51 to 0.71) or 0.26 (trading strategy, to 0.77), called large"},
        ],
        "verdict": "HIGH against the smallest rises the sources call economically meaningful or significant (annualized Sharpe-ratio rises of 0.03 to 0.07; monthly market-index timing, 1927-2011); inside, at the lower end, the rises they call substantial or large (0.10 to 0.26)",
        "range": "the smallest rises the sources call economically meaningful or significant: monthly R2 of 0.25% to 0.5%, which by Campbell and Thompson's identity are Delta(S^2) of 0.030 to 0.061 a year, a Sharpe-ratio rise of 0.04 to 0.07 from 0.374 (0.03 to 0.06 from 0.50); rises the sources call substantial or large: 0.10 to 0.26",
        "reading": "0.50 to 0.60 sits inside the range of rises the literature reports and praises, at its lower end, but it is about 1.8 to 3.6 times (in Delta(S^2)) the smallest rise the predictability literature calls economically meaningful. In certainty-equivalent terms the proposal is 1.8% a year at relative risk aversion 3 (1.1% at 5); Campbell and Thompson's meaningful example is about 1% a year of average return at 3, half that in certainty equivalent. The Kandel and Stambaugh working paper (NBER w4997) was retrieved but has no text layer, so it is not used. A larger Delta(S^2) raises SESOI_U2,h, which makes absence easier to conclude (PR-1.3's rationale on larger SESOIs). All four sources concern timing the market index at a monthly horizon, not single stocks at 1 to 63 sessions, and none states a minimum rise an investor acts on: 'economically meaningful' and 'economically significant' describe the reported R2, so they are read here as the smallest rises the sources name, not as thresholds.",
    },
    {
        "id": "delta_3", "proposed": "delta_3 = 0.02, a 2% margin on the ratio of mean QLIKE losses against HAR and GARCH(1,1)",
        "sources": [
            {"source_id": "bek2011", "claims": ["q6-bek-c1", "q6-bek-c2", "q6-bek-c3", "q6-bek-c4", "q6-bek-c5", "q6-bek-c6", "q6-bek-c7", "q6-bek-c8", "q6-bek-c9", "q6-bek-c10", "q6-bek-c11", "q6-bek-c12", "q6-bek-c13"], "setting": "S&P 500, daily, out of sample 2001-2008, GARCH-family models and 60-day historical variance, one day ahead; QL (QLIKE) under two proxies, daily squared returns (r2) and realized variance (rv)", "statistic": "QL ratio to GARCH(1,1): TGARCH 0.968, EGARCH 0.971, APARCH 0.969, NGARCH 0.973, HIS 1.038 with r2; 0.890, 0.857, 0.912, 0.894 and 1.150 with rv; each asymmetric model significantly below GARCH(1,1) at 1% under both proxies (Table 6's stars)"},
            {"source_id": "brini2026", "claims": ["q6-brini-c3", "q6-brini-c4", "q6-brini-c5"], "setting": "50 assets (40 US large-capitalization stocks, named in Section 3, with complete 2015-2026 data; 5 currency pairs and 5 futures with longer histories), daily realized variance from 5-minute returns, point-in-time targets at h 1, 5 and 22; equities' out-of-sample window 1,764 days at h 1", "statistic": "means over the 50 assets of per-asset QLIKE ratios (Table 6; not a ratio of pooled mean losses), HAR-J and HAR-RS against the regression HAR of footnote 10: HAR-J and HAR-RS within 3% of HAR at every horizon; HARQ about 7% behind at one day; regression HAR against Log-HAR 1.187, 1.137 and 1.049"},
            {"source_id": "patton2011", "claims": ["q6-patton-c6", "q6-patton-c7", "q6-patton-c8"], "setting": "IBM, daily conditional variance; data January 1993 to December 2003, the comparison January 1994 to December 2003 (Table 4 note; the first 272 observations start RiskMetrics); RiskMetrics against a 60-day rolling window", "statistic": "QLIKE Diebold-Mariano-West t 1.94 with the daily-squared-return proxy (significant at 10%), significant at 5% with each intraday realized-variance proxy"},
            {"source_id": "zhang2023", "claims": ["q6-zhang-c1", "zhang-c3"], "setting": "93 of the 100 largest S&P 500 stocks with data over 2011-2021 (survivors), daily realized variance from intraday prices, test July 2015 to June 2021, one day ahead", "statistic": "mean QLIKE at one day: HAR-D fitted per stock 0.190, pooled ('Universal') 0.190, pooled with market features ('Augmented') 0.180, a 5% gap between close HAR variants (Table 3, Panel A; zhang-c3 holds the twelve HAR-D numbers F2-10 named)"},
            {"source_id": "kourtis2016", "claims": ["q6-kms-c1", "q6-kms-c2", "q6-kms-c3", "q6-kms-c4", "q6-kms-c5", "q6-kms-c6", "q6-kms-c7", "q6-kms-c8", "q6-kms-c9", "q6-kms-c10", "q6-kms-c11"], "setting": "13 equity indexes from 10 countries, January 2000 to October 2012 (shorter for some), daily realized VOLATILITY from 5-minute returns (Oxford-Man library), rolling 800-day windows, one day ahead; QLIKE in the log form (mean of log F + RV/F) on volatility, not variance", "statistic": "mean one-day QLIKE, GJR-GARCH(1,1) minus HAR: 0.003 (DJIA) to 0.117 (Hang Seng), 0.011 for the S&P 500; HAR best in every market and GJR-GARCH(1,1) significantly worse at 5% in all 13; no ratio in Patton's normalized form (it needs the mean of log RV, not reported)"},
        ],
        "verdict": "SUPPORTED on realized-variance and noise-floor-removed ratios (ruling (d)): close competitors differ by 0% to 5% (HAR variants, 2015-2026 and 2015-2021); on the raw daily-squared-return ratio at short h a caution, not a verdict",
        "range": "between close competitors, 0% to 3% on a realized-variance proxy (HAR variants, 40 US large caps among 50 assets, 2015-2026) and 5% (HAR-D variants on 93 large S&P 500 stocks, 2015-2021), and 3% to 4% on daily squared returns (GARCH variants: the four asymmetric models 2.7% to 3.2% below GARCH(1,1), each significant at 1% at one day in BEK's Table 6; the 60-day historical variance 3.8% above; S&P 500, 2001-2008); between a weaker and a stronger model, 5% to 19% (regression HAR against Log-HAR) and 9% to 14% (GARCH(1,1) against the four asymmetric models) on realized variance; HAR against GJR-GARCH(1,1) on 13 indexes, 2000-2012: a mean-QLIKE difference of 0.003 to 0.117 (log form, on realized volatility), not a ratio",
        "reading": "On realized-variance proxies 2% is the order of the differences between close competitors, so the margin would be SUPPORTED there. On a daily squared-return proxy, which is U3's at h 1 (RV_1 = y_1^2), the same pair of models shows 20% to 35% of its realized-variance difference (BEK, one index and period, the four asymmetric models and the 60-day historical variance), so a 2% margin on that proxy corresponds to about 6% to 10% on realized variance: L1's inference, not a figure a source reports. BEK's Table 6 marks the four asymmetric models' 2.7% to 3.2% gains over GARCH(1,1) on squared returns as significant at 1%, so gaps of that size were told apart there, and 2% lies below them. The Overtoad's ruling (d) states delta_3 on the ratio after the proxy's measured noise floor is removed, which answers the compression L1F-9 named; on such ratios the realized-variance figures are the guide, and 2% sits at the close-competitor end (Brini; and zhang2023's HAR-D variants on 93 large S&P 500 stocks, 2015-2021, 0% to 5% apart at one day). The additive part of the loss is near-constant across models (QL with r2 minus QL with rv: 1.17 to 1.20), the mechanism L1F-9 names. The one source here that compares HAR with a GARCH-family model by QLIKE on the same daily data, Kourtis, Markellos and Symeonidis (13 indexes, 2000-2012), finds HAR best in every market and GJR-GARCH(1,1) significantly worse in all 13 at one day, by 0.003 to 0.117 in mean QLIKE; but its QLIKE is the log form on realized volatility, so its differences carry over to Patton's normalized form while a ratio would need the mean of log RV, which it does not report, and its GARCH is the asymmetric GJR, not the GARCH(1,1) U3 names. No source here gives a QLIKE ratio between HAR and GARCH(1,1) itself. At long h, where RV_h averages many squared returns, the realized-variance figures are the closer guide.",
    },
)


def _entries() -> dict[str, dict[str, Any]]:
    by_key: dict[str, dict[str, Any]] = {}
    for path in sorted((C.L1_TMP / "cat").glob("*.json")):
        entry = json.loads(path.read_text(encoding="utf-8"))
        by_key[entry["key"]] = dict(entry, _stem=path.stem)
    return by_key


def build(require_verified: bool) -> dict[str, Any]:
    prereg = C.check_prereg()
    entries = _entries()
    verified: dict[str, Any] = {}
    vpath = C.OUT / "verify_results.json"
    if require_verified:
        verified = json.loads(vpath.read_text(encoding="utf-8"))
    values = []
    for value in VALUES:
        rows = []
        for src in value["sources"]:
            entry = entries.get(src["source_id"])
            if entry is None:
                raise SystemExit(f"{value['id']}: catalogue key {src['source_id']} not found")
            claims = {c["id"]: c for c in entry.get("claims", [])}
            cited = []
            for cid in src["claims"]:
                if cid not in claims:
                    raise SystemExit(f"{value['id']}: claim {cid} not in {src['source_id']}")
                if require_verified:
                    status = ((verified.get("sources") or {}).get(src["source_id"]) or {}).get("excerpts", {}).get(f"claim {cid}", "")
                    if not status.startswith("PASS"):
                        raise SystemExit(f"{value['id']}: claim {cid} of {src['source_id']} is not PASS in {C.rel(vpath)}: {status!r}")
                c = claims[cid]
                cited.append({"claim": cid, "text": c["text"], "excerpt": c["excerpt"], "page": c["page"], "locator": c["locator"]})
            rows.append({"source_id": src["source_id"], "citation": entry.get("citation", ""), "fetched_version": entry.get("fetched_version", ""), "identifiers": [{k: i[k] for k in ("type", "value", "role") if k in i} for i in entry["identifiers"]], "raw_id": entry["raw_key"], "setting": src["setting"], "statistic": src["statistic"], "claims": cited})
        values.append({k: value[k] for k in ("id", "proposed", "verdict", "range", "reading")} | {"sources": rows})
    return {"prereg": prereg, "utc": C.utc_now(), "status": "PR-1.3's values, ratified by the Overtoad at 2026-12-04T01:35:00Z before this check was read, checked against sources as PR-1.3 asks; anything the check contradicts goes back to the Overtoad as a logged amendment before any result is read against it. Nothing here is a SESOI, a PES value or an E5 verdict (PR-0.4); the verdicts are L1's reading for the Overtoad, corrected by part 2's result review", "verify_required": require_verified, "values": values, "derived": derived(), "verdict_scale": "SUPPORTED: the sources' range contains the value at its typical level; LOW or HIGH: the value lies below or above what the sources report for the setting PR-1.3 states; UNSOURCEABLE: no raw-fetched source reports the setting. Where the sources disagree by setting (a period, a sample window, a trade size), a verdict names the setting it holds for (part 2's result review, decision E2)"}


def render_md(doc: dict[str, Any]) -> str:
    d = doc["derived"]
    lines = [
        "# L1 part 2, part A: the pre-registration's Q6 values against raw-fetched sources",
        "",
        f"Generated by `util/ad-hoc/2026-12-04_lmu_reeval_l1_q6check.py` at {doc['utc']}. Pre-registration {doc['prereg']['version']} sha256 `{doc['prereg']['sha256']}`. The Overtoad ratified PR-1.3's values at 2026-12-04T01:35:00Z, before anyone had read this check (`preregistration_phase1_log.md`); anything it contradicts goes back to the Overtoad as a logged amendment before any result is read against it. The verdicts below are as corrected by part 2's result review (`validation/l1-review-p2/`); where the sources disagree by setting, each names the setting it holds for. These sources are not E5 or PES evidence and stay out of the effect tables; every excerpt below is a catalogue claim that the verify script checks (`verify_report.txt`). Derived numbers are L1's arithmetic, each computed by two independent paths (`q6_values_check.json`, `derived`).",
        "",
        "| Value | Proposed | Verdict | Range the sources give |",
        "| --- | --- | --- | --- |",
    ]
    for v in doc["values"]:
        lines.append(f"| {v['id']} | {v['proposed']} | **{v['verdict']}** | {v['range']} |")
    for v in doc["values"]:
        lines += ["", f"## {v['id']}: {v['verdict']}", "", f"Proposed: {v['proposed']}.", "", v["reading"], "", "| Source (key) | Setting | Statistic | Excerpt (verbatim) | Locator |", "| --- | --- | --- | --- | --- |"]
        for s in v["sources"]:
            for i, c in enumerate(s["claims"]):
                left = (f"`{s['source_id']}` ({s['fetched_version']})", s["setting"], s["statistic"]) if i == 0 else ("", "", "")
                lines.append(f"| {left[0]} | {left[1]} | {left[2]} | \"{c['excerpt']}\" | p. {c['page']}, {c['locator']} ({c['claim']}) |")
    v4 = d["v4"]
    lines += [
        "",
        "## Derived numbers (L1's arithmetic, two paths each)",
        "",
        f"- Value c: round trips {d['v1']['hagstromer_round_trip_microprice_bp']:.2f} to {d['v1']['hagstromer_round_trip_midpoint_bp']:.2f} bp (S&P 500, 2015), {d['v1']['becker_round_trip_recent_bp']:.0f} to {d['v1']['becker_round_trip_2004_bp']:.0f} bp (DJIA, recent years and 2004), {d['v1']['chen_velikov_round_trip_nyse_mode_bp']:.0f} bp (NYSE mode, 2014), {d['v1']['fim_round_trip_nyse_amex_is_median_bp']:.2f} to {d['v1']['fim_round_trip_nyse_amex_is_mean_bp']:.2f} bp (NYSE-AMEX institutional, 1998-2011); 10 bp is {d['v1']['proposed_over_hagstromer_midpoint']:.2f} times the first and {d['v1']['proposed_over_fim_nyse_amex_mean']:.2f} times the last.",
        "- Short-borrow fee over 63 sessions: " + ", ".join(f"{k.split('bp_', 1)[1]} {val:.2f} bp" for k, val in d["v2"].items()) + ".",
        f"- Sharpe ratio: Campbell and Thompson's 0.108 a month annualizes to {d['v3']['ct_annualized_from_monthly_0_108']:.4f}; a +0.10 rise is Delta(S^2) {d['v3']['delta_s2_for_rise_0_10_from_0_50']:.3f} from 0.50, {d['v3']['delta_s2_for_rise_0_10_from_0_42']:.3f} from 0.42 and {d['v3']['delta_s2_for_rise_0_10_from_0_374']:.3f} from 0.374.",
        f"- Increment: monthly R2 0.25% gives Delta(S^2) {v4['ct_ep_r2_0_25pct_from_0_374']['delta_s2_annual']:.4f} a year, a rise of {v4['ct_ep_r2_0_25pct_from_0_374']['rise']:.4f} from 0.374 ({v4['ct_ep_r2_0_25pct_from_0_50']['rise']:.4f} from 0.50), and {v4['ct_ep_average_return_rise_gamma3_pct_a_year']:.2f}% a year more average return at risk aversion 3 (Campbell and Thompson's 'about 1%': the reading checks); 0.5% gives {v4['nrtz_r2_0_5pct_from_0_374']['delta_s2_annual']:.4f}, a rise of {v4['nrtz_r2_0_5pct_from_0_374']['rise']:.4f} from 0.374 ({v4['nrtz_r2_0_5pct_from_0_50']['rise']:.4f} from 0.50). The proposal's 0.11 is {v4['proposal_over_nrtz_delta_s2']:.2f} to {v4['proposal_over_ct_ep_delta_s2']:.2f} times these; in certainty equivalent {v4['proposal_delta_cer_pct_a_year_gamma3']:.2f}% a year at risk aversion 3 and {v4['proposal_delta_cer_pct_a_year_gamma5']:.2f}% at 5. Monthly to annual by x 12 assumes independent months.",
        "- delta_3: BEK's one-day QL ratios to GARCH(1,1), r2 proxy against rv proxy: " + "; ".join(f"{m} {d['v5']['bek_ratio_to_garch_1d']['r2'][m]:.4f} against {d['v5']['bek_ratio_to_garch_1d']['rv'][m]:.4f}" for m in ("TGARCH", "EGARCH", "APARCH", "NGARCH", "HIS")) + "; the r2 difference is " + ", ".join(f"{m} {100 * val:.1f}%" for m, val in d["v5"]["bek_r2_difference_as_share_of_rv_difference"].items()) + " of the rv difference, so 2% on r2 corresponds to " + f"{100 * d['v5']['margin_0_02_on_r2_as_rv_difference_range'][0]:.1f}% to {100 * d['v5']['margin_0_02_on_r2_as_rv_difference_range'][1]:.1f}% on rv; QL(r2) minus QL(rv): " + ", ".join(f"{m} {val:.3f}" for m, val in d["v5"]["bek_ql_r2_minus_ql_rv_1d"].items()) + ".",
        "- delta_3, Kourtis, Markellos and Symeonidis: one-day mean QLIKE (log form, on realized volatility), GJR-GARCH(1,1) minus HAR, by market: " + ", ".join(f"{m} {val:.3f}" for m, val in d["v5"]["kms_gjr_minus_har_qlike_1d"].items()) + f" (minimum {d['v5']['kms_gjr_minus_har_qlike_1d_min_median_max'][0]:.3f}, median {d['v5']['kms_gjr_minus_har_qlike_1d_min_median_max'][1]:.3f}, maximum {d['v5']['kms_gjr_minus_har_qlike_1d_min_median_max'][2]:.3f}); differences, not ratios.",
        f"- delta_3, zhang2023: HAR-D Augmented over Single, one-day mean QLIKE, {d['v5']['zhang_har_d_augmented_over_single_qlike_1d']:.4f}.",
        "",
        "Not used: Dyhrberg, Shkilko and Werner (2025, Journal of Financial Economics; the Macquarie University copy OpenAlex lists, raw key dsw2025) and Schwarz, Barber, Huang, Jorion and Odean (2025, Journal of Finance; the publisher's copy, raw key schwarz2025arp), named by the part-2 result review for c, refused this client (HTTP 403), and SSRN is not used; Kandel and Stambaugh (NBER w4997, raw key ks1995) has no text layer (a scan; no OCR on the host); Bollerslev, Patton and Quaedvlieg (CREATES RP 2015-14, raw key bpq2015wp) was fetched, but its loss-ratio tables extract with interleaved columns, so no ratio can be quoted with a verifiable excerpt; the 2018 'Trading Costs' revision (AQR's link served a three-page summary, raw key fim2018); Brownlees, Engle and Kelly's main article (only its appendix was retrievable); Andersen, Bollerslev and Meddahi (2005), which corrects volatility-forecast evaluation for proxy noise (its repository copy refused the connection, its accepted-version page redirects to a homepage: raw keys abm2005, abm2005_landing); Andersen and Bollerslev (1998), Andersen, Bollerslev and Meddahi (2004) and Hansen and Lunde (2006), kept by snowballing round 2 and closed at their publishers, were not sought.",
        "",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 2)[1])
    parser.add_argument("--require-verified", action="store_true", help="stop unless every cited claim is PASS in verify_results.json")
    args = parser.parse_args(argv)
    doc = build(args.require_verified)
    env = {"python": sys.version.split()[0], "executable": Path(sys.executable).name, "platform": platform.platform(), "flags": {"isolated": sys.flags.isolated, "dont_write_bytecode": sys.dont_write_bytecode}}
    doc["environment"] = env
    doc["seeds"] = "none: nothing is random"
    C.OUT.mkdir(parents=True, exist_ok=True)
    md_path = C.OUT / "q6_values_check.md"
    md_path.write_text(render_md(doc), encoding="utf-8")
    doc["outputs_sha256"] = {"q6_values_check.md": C.sha256_file(md_path)}
    digest = C.write_json(C.OUT / "q6_values_check.json", doc)
    print(json.dumps({v["id"]: v["verdict"] for v in doc["values"]}), "json", digest[:16], "md", doc["outputs_sha256"]["q6_values_check.md"][:16])
    return 0


if __name__ == "__main__":
    sys.exit(main())

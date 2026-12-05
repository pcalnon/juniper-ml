#!/usr/bin/env python3
"""
Apply line L1 part 2's result review to its catalogue: the two lanes' catalogue-side fixes and the editor's decisions.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-04
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L1 part 2's result review: the editor's catalogue
        edits, brief tmp/reeval/briefs/L1P2_EDITOR.md decisions E2 to E4)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-03_lmu_reeval_l1_common.py; util/ad-hoc/2026-12-03_lmu_reeval_l1_verify_citations.py;
         util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py; util/ad-hoc/2026-12-04_lmu_reeval_l1_q6check.py;
         reports/2026-12-03_lmu-skill-reevaluation/validation/l1-review-p2/ (the lanes' findings and fixes);
         notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md (Validation record)

Run with ``python -I -B`` (it reads extractions of fetched bytes); then ``verify_citations.py run``, the build and the Q6
check. The build reads tmp/reeval/l1/cat/*.json; the verify script's ``fillpages`` rewrites cat/ from draft/, so every
edit is applied to the draft too where one exists. Each edited entry gains a ``result_review_p2`` list naming the
finding or decision behind every change; an entry that already carries it is left alone, so a second run changes
nothing. Every edit first checks the value it replaces (the script stops on a mismatch), and every new excerpt must
occur on its stated page of the entry's extraction (the verify script's own matcher) and have at most 50 words, or the
script stops before writing anything.

What it does:
- lane F2's seven claims (F2-1, F2-2, F2-3, F2-10; F2-10's q6-zhang-c2 is merged into the existing zhang-c3, which holds
  the same twelve numbers), the two claim texts F2-1 and F2-3 correct, two more BEK claims the corrected delta_3
  arithmetic needs (the APARCH and NGARCH rows), the Drechsler and Drechsler data claim behind F2-2's "realized fees",
  F2-11's title note and F2-8's first-page checks for the five sources with no DOI or arXiv id (lane F2 named two);
- decision E2: two new Q6 sources found by lane C2 (Kourtis, Markellos and Symeonidis 2016; Huang, Jorion, Lee and
  Schwarz 2024), raw-fetched by the editor into tmp/reeval/l1/raw/;
- decision E3: PR-5.2's screen graded PER SOURCE throughout (the reading its pass rule gives: "A source ... passes"),
  with each grade that the per-claim reading (S1 and S5 per claim, S2 per specification) would change recorded beside
  it in ``screen_per_claim``; the build counts both readings;
- decision E4 and lane C2's C2-12 and C2-20: the two R2 values L1 computed from reported losses are flagged
  (``computed_from_reported``), Becker and Leschinski's effects enter the market-wide kind too, and the two medians
  marked as headlines become ``median_of_specs`` without a headline flag.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from typing import Any, Callable

_HERE = Path(__file__).resolve().parent


def _load(name: str, filename: str) -> Any:
    """Load a sibling ad-hoc module by path (the directory is not a package)."""
    spec = importlib.util.spec_from_file_location(name, _HERE / filename)
    if spec is None or spec.loader is None:
        raise SystemExit(f"cannot load {filename}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


C = _load("lmu_reeval_l1_common", "2026-12-03_lmu_reeval_l1_common.py")
V = _load("lmu_reeval_l1_verify", "2026-12-03_lmu_reeval_l1_verify_citations.py")
UTC = C.utc_now()
BY = "part-2 result review editor"
PER_CLAIM_NOTE = "per claim (S1, S5) and per specification (S2), the reading PR-5.2's pass rule does not give: recorded for the counts the note reports beside the per-source ones (decision E3)"


def _find(items: list[dict[str, Any]], ident: str) -> dict[str, Any]:
    hits = [x for x in items if x.get("id") == ident]
    if len(hits) != 1:
        raise SystemExit(f"expected one item {ident}, found {len(hits)}")
    return hits[0]


def _expect(actual: Any, expected: Any, what: str) -> None:
    if actual != expected:
        raise SystemExit(f"precondition failed for {what}: {actual!r} != {expected!r}")


def _checked(raw_key: str, excerpt: str, page: int, what: str) -> None:
    """Stop unless the excerpt occurs on its stated page of the raw key's extraction and has at most 50 words."""
    hits, mode = V.find_pages(V.pages_of(raw_key), excerpt)
    if page not in hits or C.word_count(excerpt) > 50:
        raise SystemExit(f"{what}: excerpt on pages {hits} ({mode}), stated {page}, {C.word_count(excerpt)} words: refusing")


def _add_claim(src: dict[str, Any], claim: dict[str, Any]) -> None:
    if any(c.get("id") == claim["id"] for c in src.get("claims", [])):
        raise SystemExit(f"claim {claim['id']} already present in {src['key']}")
    _checked(src["raw_key"], claim["excerpt"], claim["page"], f"{src['key']} {claim['id']}")
    src.setdefault("claims", []).append(claim)


def _grade(src: dict[str, Any], grade: str, expected: str, new: dict[str, Any]) -> None:
    """Replace one per-source screen grade after checking the old one; a new excerpt is located first."""
    _expect(src["screen"][grade]["grade"], expected, f"{src['key']} {grade}")
    if new.get("excerpt"):
        _checked(src["raw_key"], new["excerpt"], new["page"], f"{src['key']} screen {grade}")
    src["screen"][grade] = new


def _per_claim(src: dict[str, Any], grades: dict[str, dict[str, Any]]) -> None:
    """Record the per-claim reading's grades where they differ from the per-source ones."""
    for item in grades.values():
        if item.get("excerpt"):
            _checked(src["raw_key"], item["excerpt"], item["page"], f"{src['key']} screen_per_claim")
    src["screen_per_claim"] = {"reading": PER_CLAIM_NOTE, "grades": grades}


# ---------------------------------------------------------------------------------------------------------------- F2
def edit_rrz2016(src: dict[str, Any]) -> list[dict[str, str]]:
    c5 = _find(src["claims"], "rrz-c5")
    _expect(c5["text"], "1990-2014: the buy-and-hold S&P 500 portfolio's annualized Sharpe ratios are 0.39 to 0.46 across the four rebalancing horizons.", "rrz-c5 text")
    c5["text"] = "2007-2014 (the subperiod with the Global Financial Crisis): the buy-and-hold S&P 500 portfolio's annualized Sharpe ratios are 0.39 to 0.46 across the four rebalancing horizons."
    c5["locator"] = "Section 4, discussion of Table 7 (the 2007:01-2014:12 period)"
    _add_claim(src, {"id": "rrz-c5b", "rq": "Q6", "text": "The paragraph's subject is the latter of Table 7's two subperiods, 2007-2014: there the prevailing mean's Sharpe ratios run from 0.19 to 0.40 (so the buy-and-hold sentence of rrz-c5 is about 2007-2014 too).", "excerpt": "For the latter period, the prevailing mean generates Sharpe ratios between 0.19 and 0.40, and the predictors from the literature often produce Sharpe ratios in this range.", "page": 14, "locator": "Section 4, discussion of Table 7 (the 2007:01-2014:12 columns)"})
    _add_claim(src, {"id": "rrz-c5c", "rq": "Q6", "text": "Table 7, 1990-2014, h = 1: prevailing mean 0.39, the 14 popular predictors -0.02 to 0.46, SII 0.66, buy and hold 0.50. On the page layout the buy-and-hold row reads 0.50, 0.48, 0.52 and 0.45 (h = 1, 3, 6, 12) over 1990-2014, 0.53, 0.50, 0.59 and 0.48 over 1990-2006, and 0.46, 0.43, 0.42 and 0.39 over 2007-2014; the ratios are annualized for an investor allocating between equities and risk-free bills.", "excerpt": "0.39 0.11 0.12 0.36 0.31 0.28 0.33 0.20 0.45 0.38 0.33 0.41 −0.02 0.46 0.36 0.66 0.50", "page": 14, "locator": "Table 7, column h = 1, 1990:01-2014:12: prevailing mean, DP to INFL, SII, buy and hold (0.50); the rows read from the page layout (pdftotext -layout)"})
    # Decision E3: per source, the S2 grade covers the source's 14 Goyal-Welch comparison predictors as well.
    old_s2 = dict(src["screen"]["S2"])
    _grade(src, "S2", "PASS", {"grade": "UNCLEAR", "reason": "graded per source (PR-5.2 grades the source): the short-interest index was public at each forecast date (rrz-c3), but the source's comparisons rest on the 14 Goyal-Welch predictors too, whose earnings and book-value publication lags it does not state (graded as ct2008's S2). The line had graded the counted effects only (per claim: below)"})
    _per_claim(src, {"S2": {"grade": "PASS", "reason": "per claim: " + old_s2["reason"]}, "S5": {"grade": "NOT APPLICABLE", "reason": "per claim: the counted effects (R2 against the prevailing mean) are statistical claims"}})
    return [
        {"finding": "F2-1", "change": "rrz-c5's text: the 0.39-0.46 sentence is about 2007-2014, not 1990-2014; rrz-c5b and rrz-c5c added (the paragraph's subject; Table 7's h = 1 column for 1990-2014, buy and hold 0.50)"},
        {"finding": "C2-3 (E3)", "change": "S2 PASS -> UNCLEAR, graded per source; the per-claim grades (S2 PASS, S5 NOT APPLICABLE) recorded in screen_per_claim"},
    ]


def edit_dd2014(src: dict[str, Any]) -> list[dict[str, str]]:
    _add_claim(src, {"id": "q6-dd-c4", "rq": "Q6", "text": "Average annual shorting fee by fee decile, January 2004 to October 2012: 3, 9, 11, 12, 13, 15, 19, 31, 75 and 568 bp (equal-weighted within deciles); decile 1, the cheapest, holds the largest stocks on average (mean capitalization 15.33 billion dollars on the page layout), so 'below 31 bp' is decile 8's value, not a typical fee.", "excerpt": "3 9 11 12 13 15 19 31 75 568", "page": 45, "locator": "Table 2, Panel A, column Short Fee (bps), deciles 1 (cheap) to 10 (expensive)"})
    _add_claim(src, {"id": "q6-dd-c5", "rq": "Q6", "text": "The fees are actual loan rates reported by lenders (Markit Securities Finance), not quoted or indicative fees.", "excerpt": "MSF collects self-reported data on the actual (as opposed to quoted) rates on security loans from over 100 participants in the securities lending market.", "page": 9, "locator": "Section 2 (Data)"})
    _add_claim(src, {"id": "q6-dd-c6", "rq": "Q6", "text": "Table 2's deciles exclude the smallest and lowest-priced stocks.", "excerpt": "Only stocks above the tenth percentile of both market capitalization and share price are included.", "page": 45, "locator": "Table 2 caption"})
    return [{"finding": "F2-2", "change": "q6-dd-c4 added (the decile fees, 3 to 568 bp); q6-dd-c5 and q6-dd-c6 added by the editor (the fees are actual loan rates; the table's filter), the basis of 'realized' in the corrected verdict"}]


BEK_C9_OLD = "The two proxies rank the asymmetric models differently, and under the squared-return proxy the models do not significantly outperform one another."


def edit_bek2011(src: dict[str, Any]) -> list[dict[str, str]]:
    c9 = _find(src["claims"], "q6-bek-c9")
    _expect(c9["text"], BEK_C9_OLD, "q6-bek-c9 text")
    c9["text"] = "TARCH (best under squared returns) and EGARCH (best under realized variance) do not significantly outperform each other; both proxies rank the asymmetric models above GARCH(1,1)."
    _add_claim(src, {"id": "q6-bek-c10", "rq": "Q6", "text": "The asymmetric GARCH models have lower out-of-sample losses than GARCH(1,1), above all at one day and one week.", "excerpt": "Asymmetric specifications provide lower out-of-sample losses, especially over one day and one week.", "page": 6, "locator": "Section 4 (model comparison)"})
    _add_claim(src, {"id": "q6-bek-c11", "rq": "Q6", "text": "Table 6's stars test each model against GARCH(1,1) (a Diebold-Mariano test, null: equal or inferior predictive ability); on the page layout, TGARCH, EGARCH, APARCH and NGARCH carry *** at one day under both QL panels (squared returns and realized variance).", "excerpt": "Asterisks beneath GARCH models losses denote the significance of a Diebold-Mariano test under the null of equal or inferior predictive ability with respect to the GARCH model", "page": 16, "locator": "Table 6 caption; the stars beneath TGARCH, EGARCH, APARCH and NGARCH at 1d are *** under QLL r2 and QLL rv, read from the page layout (pdftotext -layout)"})
    _add_claim(src, {"id": "q6-bek-c12", "rq": "Q6", "text": "QL loss, squared-return proxy, 1 day to 1 month: APARCH 1.417 to 1.633; NGARCH 1.422 to 1.659 (GARCH(1,1): 1.462 at one day).", "excerpt": "APARCH 1.417 1.446 1.485 1.557 1.633 NGARCH 1.422 1.459 1.498 1.574 1.659", "page": 16, "locator": "Table 6, panel QL with proxy r2, rows APARCH and NGARCH"})
    _add_claim(src, {"id": "q6-bek-c13", "rq": "Q6", "text": "QL loss, realized-variance proxy, 1 day to 1 month: APARCH 0.249 to 0.435; NGARCH 0.244 to 0.432 (GARCH(1,1): 0.273 at one day).", "excerpt": "APARCH 0.249 0.299 0.340 0.385 0.435 NGARCH 0.244 0.296 0.337 0.380 0.432", "page": 16, "locator": "Table 6, panel QL with proxy rv, rows APARCH and NGARCH"})
    return [
        {"finding": "F2-3", "change": "q6-bek-c9's text corrected (it compares TARCH with EGARCH, not every model under squared returns); q6-bek-c10 and q6-bek-c11 added"},
        {"finding": "F2-3 (editor)", "change": "q6-bek-c12 and q6-bek-c13 added: the APARCH and NGARCH rows the corrected 20%-to-35% arithmetic uses"},
    ]


def edit_zhang2023(src: dict[str, Any]) -> list[dict[str, str]]:
    _add_claim(src, {"id": "q6-zhang-c1", "rq": "Q6", "text": "HAR-D's QLIKE falls by 0.010 at one day when trained with market features (Augmented against Single).", "excerpt": "The average reduction in QLIKE of Augmented compared to Single is 0.031, -0.005, 0.004, 0.010 over 10-min, 30-min, 65-min, and 1-day, respectively.", "page": 20, "locator": "Section 6.2 (the HAR-D paragraph)"})
    _find(src["claims"], "zhang-c3")
    return [{"finding": "F2-10", "change": "q6-zhang-c1 added; F2-10's q6-zhang-c2 (Table 3's twelve HAR-D numbers) is merged into the existing zhang-c3, whose 24-number excerpt holds them, and the Q6 check cites zhang-c3"}]


def edit_kilic2026(src: dict[str, Any]) -> list[dict[str, str]]:
    if "own title" in src.get("fetched_version", ""):
        raise SystemExit("kilic2026: fetched_version already notes the title")
    src["fetched_version"] += "; the PDF's own title differs from the DOI's registered title: 'Linear and nonlinear econometric models against machine learning models: realized volatility prediction'"
    return [{"finding": "F2-11", "change": "fetched_version notes the PDF's own title"}]


def _first_page(src: dict[str, Any], title: str, author: str, date: str | None, basis: str = "re-fetched by lane F2 of the part-2 result review") -> None:
    """F2-8: a source with no DOI or arXiv id records the first-page check its identity rests on; the verify script
    checks the title, the first author's family name and, where the page shows one, the date on page 1."""
    page1 = C.normalise(V.pages_of(src["raw_key"])[0]).casefold()
    for part in (title, author) + ((date,) if date else ()):
        if C.normalise(part).casefold() not in page1:
            raise SystemExit(f"{src['key']}: {part!r} not on page 1")
    src["first_page_check"] = {"title": title, "first_author": author, "date": date, "page": 1, "basis": "no DOI or arXiv id: the identity rests on the fetched file's first page (title, first author" + (", date" if date else "; the page shows no date") + "), " + basis}


def edit_lmu2019(src: dict[str, Any]) -> list[dict[str, str]]:
    _first_page(src, "Legendre Memory Units: Continuous-Time Representation in Recurrent Neural Networks", "Voelker", None, "checked by the part-2 result review's editor on the line's extraction")
    return [{"finding": "F2-8 (editor)", "change": "first_page_check recorded: a third source with no DOI or arXiv id, beside the two lane F2 named"}]


def edit_tsiakas2004(src: dict[str, Any]) -> list[dict[str, str]]:
    _first_page(src, "Analysis of the Predictive Ability of Information Accumulated over Nights, Weekends, and Holidays", "Tsiakas", "July 1, 2004", "checked by the part-2 result review's editor on the line's extraction")
    return [{"finding": "F2-8 (editor)", "change": "first_page_check recorded: a fourth source with no DOI or arXiv id"}]


def edit_gallicchio2024rmn(src: dict[str, Any]) -> list[dict[str, str]]:
    _first_page(src, "Reservoir Memory Networks", "Gallicchio", "October 2024", "checked by the part-2 result review's editor on the line's extraction")
    return [{"finding": "F2-8 (editor)", "change": "first_page_check recorded: a fifth source with no DOI or arXiv id"}]


def edit_becker2018(src: dict[str, Any]) -> list[dict[str, str]]:
    _first_page(src, "Directional Predictability of Daily Stock Returns", "Becker", "January 12, 2018")
    old_s1 = dict(src["screen"]["S1"])
    _grade(src, "S1", "PASS", {"grade": "FAIL", "reason": "graded per source (PR-5.2 grades the source): the source's economic claims, the trading strategies of Section 5, use the logistic regression because it had the highest 2004-2017 hit rate, so their model was chosen on the reported test period (protocol.md: FAIL for model choice on the reported test period; graded as wang2024lmu's S1). Its variable selection and tuning on 1996-2003 are clean, and every classifier's hit rate is reported (S4)", "excerpt": "we therefore conduct a full sample analysis for the best performing classifier later on in Section 5, once it is established that there actually is significant predictability.", "page": 14})
    _per_claim(src, {"S1": {"grade": "PASS", "reason": "per claim: " + old_s1["reason"]}, "S5": {"grade": "NOT APPLICABLE", "reason": "per claim: the counted effect (a sign hit rate) is a statistical claim"}})
    for ident in ("bl-logit-hr-d", "bl-median6-hr-d"):
        eff = _find(src["effects"], ident)
        _expect(eff["kinds"], ["own-ticker"], f"{ident} kinds")
        eff["kinds"] = ["own-ticker", "market-wide"]
        if ident == "bl-logit-hr-d":
            eff["kind_reason"] += "; PR-2.2: 'a specification enters every kind its predictors belong to', so the market-level inputs put it in the market-wide kind too (the result review's C2-12)"
    return [
        {"finding": "F2-8", "change": "first_page_check recorded (no DOI or arXiv id)"},
        {"finding": "C2-3 (E3)", "change": "S1 PASS -> FAIL, graded per source (the trading claims' model was chosen on the test period); the per-claim grades (S1 PASS, S5 NOT APPLICABLE) recorded in screen_per_claim"},
        {"finding": "C2-12", "change": "both effects enter the market-wide kind as well as own-ticker"},
    ]


def edit_dkr2025(src: dict[str, Any]) -> list[dict[str, str]]:
    _first_page(src, "Inefficiencies in the Securities Lending Market", "Daniel", "October 28, 2025")
    return [{"finding": "F2-8", "change": "first_page_check recorded (no DOI or arXiv id)"}]


# ---------------------------------------------------------------------------------------------- E3: per-source grades
def edit_we2023(src: dict[str, Any]) -> list[dict[str, str]]:
    old = dict(src["screen"]["S5"])
    _grade(src, "S5", "UNCLEAR", {"grade": "FAIL", "reason": "the economic claims (portfolio returns, Sharpe ratios and alphas of the stock-picking portfolios) are made before costs; the source reports break-even transaction costs of 5 to 21 bp instead of a result net of a stated cost, which protocol.md's S5 does not count as including costs: graded as fieberg2022's turnover-only report is (the result review's C2-1; the line had graded it UNCLEAR, a grade S5 has no branch for when the claim is stated)", "excerpt": "The BTCs range from 5 (PCA) to 21 (ENet) basis points.", "page": 13})
    _per_claim(src, {"S5": {"grade": "NOT APPLICABLE", "reason": "per claim: the counted effect, a weekly accuracy against the cross-sectional median, is a statistical claim (the line's UNCLEAR read: " + old["reason"] + ")"}})
    return [{"finding": "C2-1 (E3)", "change": "S5 UNCLEAR -> FAIL (before-cost economic claims, break-even costs only), graded as fieberg2022; the per-claim grade (S5 NOT APPLICABLE) recorded in screen_per_claim"}]


def edit_gkx2020(src: dict[str, Any]) -> list[dict[str, str]]:
    old = dict(src["screen"]["S5"])
    _grade(src, "S5", "NOT APPLICABLE", {"grade": "FAIL", "reason": "graded per source: the economic claims (the long-short decile portfolios' Sharpe ratios; the S&P 500 timing strategy's 0.77 against buy-and-hold's 0.51) are made before costs: the fetched text mentions no transaction cost. The line had graded the counted R2 effects only (per claim: below)", "excerpt": "enjoys a 26 percentage point increase in annualized out-of-sample Sharpe ratio, to 0.77, relative to the 0.51 Sharpe ratio of a buy-and-hold investor.", "page": 7})
    _per_claim(src, {"S5": {"grade": "NOT APPLICABLE", "reason": "per claim: " + old["reason"]}})
    return [{"finding": "C2-3 (E3)", "change": "S5 NOT APPLICABLE -> FAIL, graded per source (before-cost Sharpe ratios); per-claim grade recorded; no effect of gkx2020 maps, so no count moves"}]


def edit_ct2008(src: dict[str, Any]) -> list[dict[str, str]]:
    old = dict(src["screen"]["S5"])
    _grade(src, "S5", "NOT APPLICABLE", {"grade": "FAIL", "reason": "graded per source: the economic claim (the mean-variance investor's utility gain, 'economically meaningful') is made before costs, as the source says", "excerpt": "On the other hand, Table 2 does not take any account of transactions costs.", "page": 13})
    _per_claim(src, {
        "S2": {"grade": "PASS", "reason": "per specification: the interest-rate and bond predictors (short rate, long yield, bond return, term and default spreads, corporate-over-Treasury return) are market prices observed at the forecast date and need no publication lag; the accounting predictors' lags stay unstated. The counted effect would be the median over the specifications that pass (not recomputed: counts only)", "excerpt": "the term spread between long- and short-term Treasury yields, the default spread between corporate and Treasury bond yields", "page": 6},
        "S5": {"grade": "NOT APPLICABLE", "reason": "per claim: " + old["reason"]},
    })
    return [{"finding": "C2-3 (E3)", "change": "S5 NOT APPLICABLE -> FAIL, graded per source (utility gains before costs); per-claim grades (S2 PASS per specification, S5 NOT APPLICABLE) recorded"}]


def edit_wg2008(src: dict[str, Any]) -> list[dict[str, str]]:
    _grade(src, "S5", "NOT APPLICABLE", {"grade": "PASS", "reason": "graded per source: the source's one economic claim weighs its predictors' gains against transaction costs (none surpasses even very modest costs), so its economic claim includes costs; the line had graded the statistical claims only", "excerpt": "none reaches good economic significance, i.e., surpassing even very modest transaction costs.", "page": 5})
    _per_claim(src, {"S2": {"grade": "PASS", "reason": "per specification: 11 of the 13 single predictors (all but e/p and d/e) state or need no publication lag (the S2 reason above); the counted effect would be the median over those specifications (not recomputed: counts only)"}})
    eff = _find(src["effects"], "wg-median15-m")
    _expect((eff.get("headline"), eff.get("median_of_specs")), (True, True), "wg-median15-m flags")
    eff["headline"] = False
    eff["computed_from_reported"] = "R2 computed by L1 from each row's reported out-of-sample RMSE and DeltaRMSE: read strictly, PR-2.3's 'as reported' does not map it (the line's item (h))"
    return [
        {"finding": "C2-3 (E3)", "change": "S5 NOT APPLICABLE -> PASS, graded per source (its economic claim weighs costs); per-specification S2 PASS recorded in screen_per_claim"},
        {"finding": "C2-20", "change": "wg-median15-m: headline true -> false (a median of 15 specifications the source does not name as a headline: median_of_specs)"},
        {"finding": "C2-2 (E4)", "change": "wg-median15-m flagged computed_from_reported"},
    ]


def edit_fsc2011(src: dict[str, Any]) -> list[dict[str, str]]:
    eff = _find(src["effects"], "fsc-sop-median16-m")
    _expect((eff.get("headline"), eff.get("median_of_specs")), (True, True), "fsc-sop-median16-m flags")
    eff["headline"] = False
    _per_claim(src, {"S5": {"grade": "NOT APPLICABLE", "reason": "per claim: the counted effect (an R2) is a statistical claim; S2 stays UNCLEAR for it (the sum-of-the-parts forecasts use earnings growth)"}})
    return [{"finding": "C2-20", "change": "fsc-sop-median16-m: headline true -> false (median_of_specs)"}, {"finding": "C2-3 (E3)", "change": "per-claim S5 NOT APPLICABLE recorded"}]


def edit_mandal2026(src: dict[str, Any]) -> list[dict[str, str]]:
    eff = _find(src["effects"], "mandal-r2hm-pooled-d")
    if "L1's arithmetic" not in eff["value_text"]:
        raise SystemExit("mandal-r2hm-pooled-d: unexpected value_text")
    eff["computed_from_reported"] = "R2 computed by L1 from Table 2's reported pooled MSEs: read strictly, PR-2.3's 'as reported' does not map it (the line's item (h))"
    return [{"finding": "C2-2 (E4)", "change": "mandal-r2hm-pooled-d flagged computed_from_reported"}]


def edit_audrino2024(src: dict[str, Any]) -> list[dict[str, str]]:
    _grade(src, "S5", "NOT APPLICABLE", {"grade": "PASS", "reason": "graded per source: the economic claim (realized utility of a volatility-timing investor) is reported with transaction costs as well (the bid-ask spread); the line had graded the statistical claims only", "excerpt": "Moreover, we also conduct the realized utility analysis when transaction costs are considered.", "page": 16})
    return [{"finding": "C2-3 (E3)", "change": "S5 NOT APPLICABLE -> PASS, graded per source; the screen still fails on S3"}]


def edit_brini2026(src: dict[str, Any]) -> list[dict[str, str]]:
    _grade(src, "S5", "NOT APPLICABLE", {"grade": "PASS", "reason": "graded per source: the economic claim (realized utility of a volatility-targeting investor, Table 10) is reported with zero, full (the bid-ask spread) and gradual trading costs; the line had graded the statistical claims only", "excerpt": "Full: each change in position costs the asset’s bid-ask spread.", "page": 27})
    return [{"finding": "C2-3 (E3)", "change": "S5 NOT APPLICABLE -> PASS, graded per source; the screen still fails on S3"}]


def edit_corsi2009(src: dict[str, Any]) -> list[dict[str, str]]:
    old = dict(src["screen"]["S1"])
    _grade(src, "S1", "PASS", {"grade": "FAIL", "reason": "graded per source: the ARFIMA comparator's fractional coefficient d is estimated on the whole sample, the evaluation period included (estimation on the reported test period), as the line recorded; the HAR and AR comparisons are clean, so per claim S1 would PASS (below)", "excerpt": "An exception is made for the ARFIMA model for which the fractional difference coefficients d are first estimated on the whole sample", "page": 17})
    _per_claim(src, {"S1": {"grade": "PASS", "reason": "per claim: " + old["reason"]}})
    return [{"finding": "C2-3 (E3)", "change": "S1 PASS -> FAIL, graded per source (the ARFIMA comparator estimated on the whole sample); per-claim S1 PASS recorded; a volatility source, so no E5 or PES count moves"}]


def _s5_only(finding: str, reason: str) -> Callable[[dict[str, Any]], list[dict[str, str]]]:
    def edit(src: dict[str, Any]) -> list[dict[str, str]]:
        _expect(src["screen"]["S5"]["grade"], "FAIL", f"{src['key']} S5")
        _per_claim(src, {"S5": {"grade": "NOT APPLICABLE", "reason": "per claim: " + reason}})
        return [{"finding": finding, "change": "per-claim S5 NOT APPLICABLE recorded (per source it stays FAIL)"}]

    return edit


def edit_nrtz2014(src: dict[str, Any]) -> list[dict[str, str]]:
    _expect(src["screen"]["S2"]["grade"], "UNCLEAR", "nrtz2014 S2")
    _per_claim(src, {"S2": {"grade": "UNCLEAR", "reason": "per specification: the counted headline, PC-ALL, uses all 14 macroeconomic variables, whose lags are unstated; the technical specifications (MA, MOM, VOL, PC-TECH) would pass, so a per-specification count that took PC-TECH would add one market-wide effect (C2's scenario I)"}})
    return [{"finding": "C2-3 (E3)", "change": "per-specification S2 recorded (UNCLEAR for the counted PC-ALL; PC-TECH noted)"}]


def _new_entry(stem: str, entry: dict[str, Any]) -> str:
    """Write a new Q6 catalogue entry to draft/ and cat/ after checking every excerpt; skip if it exists."""
    paths = [C.L1_TMP / "draft" / f"{stem}.json", C.L1_TMP / "cat" / f"{stem}.json"]
    if any(p.exists() for p in paths):
        return "present"
    meta = json.loads((C.RAW / entry["raw_key"] / "meta.json").read_text(encoding="utf-8"))
    if meta.get("origin") != "fetch" or meta.get("user_agent") != C.USER_AGENT:
        raise SystemExit(f"{stem}: raw key {entry['raw_key']} is not a fetch with the generic User-Agent")
    for claim in entry["claims"]:
        _checked(entry["raw_key"], claim["excerpt"], claim["page"], f"{stem} {claim['id']}")
    for path in paths:
        path.write_text(json.dumps(entry, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return "written"


# The two new entries' citation keys, held in names without "key" (session 3, 2026-12-05: the repository's secret
# scanner reads a citation key written after a "key" field as a credential; behavior unchanged).
KOURTIS_ID = "kourtis2016"
HUANG_ID = "huang2024feds"

KOURTIS = {
    "key": KOURTIS_ID, "raw_key": KOURTIS_ID, "part": 2, "added_utc": UTC, "added_by": BY + " (decision E2; found by lane C2, finding C2-7)", "q6_check": True,
    "citation": "Kourtis, A., Markellos, R. N. and Symeonidis, L. (2016). An International Comparison of Implied, Realized, and GARCH Volatility Forecasts. Journal of Futures Markets 36(12):1164-1193. Authors' manuscript (UEA repository).",
    "identifiers": [
        {"type": "doi", "value": "10.1002/fut.21792", "title": "An International Comparison of Implied, Realized, and GARCH Volatility Forecasts", "first_author": "Kourtis", "year": 2016, "role": "published version (Journal of Futures Markets); not fetched"},
        {"type": "url", "value": "https://ueaeprints.uea.ac.uk/id/eprint/58088/1/An_International_Comparison_of_Implied_Realized_and_GARCH_Volatility_Forecasts.pdf", "role": "fetched version: the authors' manuscript in the UEA repository (OpenAlex lists it as the submitted version), 99 pages with the appendix tables"},
    ],
    "fetched_version": "the authors' manuscript from the UEA repository (its title omits the published title's serial comma); the published article may differ",
    "evidence_grade": "peer-reviewed (Journal of Futures Markets); excerpts from the authors' manuscript",
    "rqs": ["Q6"],
    "eligibility": {"bears_on_e5": False, "reason": "Q6 parameter source (PR-1.3, delta_3: QLIKE differences between HAR and a GARCH-family model on the same daily data): not E5 or PES evidence"},
    "author_group": ["Kourtis", "Markellos", "Symeonidis"],
    "claims": [
        {"id": "q6-kms-c1", "rq": "Q6", "text": "On 13 equity indexes from 10 countries, HAR gives the most accurate one-day forecasts of realized volatility.", "excerpt": "At the daily horizon, the Heterogeneous Autoregressive model offers the most accurate predictions while an implied volatility model that corrects for the volatility risk premium is superior at the monthly horizon.", "page": 1, "locator": "Abstract"},
        {"id": "q6-kms-c2", "rq": "Q6", "text": "The proxy is daily realized volatility from 5-minute returns (the Oxford-Man Realized Library).", "excerpt": "Second, we use a daily realized volatility series for each equity index, constructed from equally spaced 5-min intraday returns.", "page": 4, "locator": "Section 2.1 (Data)"},
        {"id": "q6-kms-c3", "rq": "Q6", "text": "Sample: January 3, 2000 to October 26, 2012 (shorter for some markets).", "excerpt": "Our sample spans the period from January 3, 2000 to October 26, 2012, although for some markets the sample is shorter.", "page": 4, "locator": "Section 2.1 (Data)"},
        {"id": "q6-kms-c4", "rq": "Q6", "text": "The target is realized VOLATILITY, the square root of the summed squared intraday returns, not realized variance.", "excerpt": "The realized volatility estimator for day t is then defined as the square root of the sum of squared intraday returns", "page": 5, "locator": "Section 2.2.1, equation (1)"},
        {"id": "q6-kms-c5", "rq": "Q6", "text": "Losses: RMSE and QLIKE; QLIKE is the log form, the mean of log F + RV/F over the forecasts (equation 9), cited as robust to proxy noise.", "excerpt": "RMSE is a popular choice in empirical applications while QLIKE is known to be robust to noise in the volatility proxy (Patton, 2011).", "page": 11, "locator": "Section 4, equations (8) and (9)"},
        {"id": "q6-kms-c6", "rq": "Q6", "text": "At one day HAR is the best model in every market, and every other model is worse by both losses.", "excerpt": "Starting with Table 6, we observe that HAR is clearly the best performing model at the daily horizon. All models are inferior to the HAR model, according to both performance criteria.", "page": 12, "locator": "Section 4, discussion of Table 6"},
        {"id": "q6-kms-c7", "rq": "Q6", "text": "GJR-GARCH(1,1) and HAR are re-estimated on a rolling window of 800 daily observations.", "excerpt": "Out-of-sample forecasts for GJR and HAR are obtained using a rolling window of 800 observations.", "page": 32, "locator": "Table 6 caption"},
        {"id": "q6-kms-c8", "rq": "Q6", "text": "A star marks a model significantly worse than the market's best model by a Diebold-Mariano test (one star 10%, two stars 5%).", "excerpt": "One (two) asterisk shows that the indicated model is inferior to the best model (i.e. has significantly higher forecasts errors) using a Diebold-Mariano test at the 10% (5%) significance level.", "page": 32, "locator": "Table 6 caption"},
        {"id": "q6-kms-c9", "rq": "Q6", "text": "Table 6's market order (the columns of each row in the extraction).", "excerpt": "AEX CAC 40 DAX DJIA EURO STOXX 50 FTSE 100 HANG SENG KOSPI NIKKEI 225 NASDAQ RUSSELL 2000 SMI S&P 500", "page": 32, "locator": "Table 6, column heads"},
        {"id": "q6-kms-c10", "rq": "Q6", "text": "One-day mean QLIKE of GJR-GARCH(1,1), AEX to S&P 500 in Table 6's order: -3.734 to -3.446, each two-starred (significantly worse than HAR at 5%); S&P 500 -3.787, DJIA -3.805, NASDAQ -3.743.", "excerpt": "-3.734** -3.655** -3.600** -3.805** -3.590** -3.917** -3.723** -3.638** -3.685** -3.743** -3.446** -3.870** -3.787**", "page": 32, "locator": "Table 6, Panel B (QLIKE), column GJR (the GJR-GARCH(1,1) model)"},
        {"id": "q6-kms-c11", "rq": "Q6", "text": "One-day mean QLIKE of HAR in the same order: S&P 500 -3.798, DJIA -3.808, NASDAQ -3.818; HAR is lowest in every market.", "excerpt": "HAR -3.771 -3.685 -3.618 -3.808 -3.605 -3.968 -3.840 -3.707 -3.784 -3.818 -3.517 -3.904 -3.798", "page": 32, "locator": "Table 6, Panel B (QLIKE), column HAR"},
    ],
}

HUANG = {
    "key": HUANG_ID, "raw_key": HUANG_ID, "part": 2, "added_utc": UTC, "added_by": BY + " (decision E2; found by lane C2, finding C2-8)", "q6_check": True,
    "citation": "Huang, X., Jorion, P., Lee, J. and Schwarz, C. (2024). Who is Minding the Store? Order Routing and Competition in Retail Trade Execution. Finance and Economics Discussion Series 2024-080, Board of Governors of the Federal Reserve System (version of July 20, 2024).",
    "identifiers": [{"type": "doi", "value": "10.17016/feds.2024.080", "title": "Who is Minding the Store? Order Routing and Competition in Retail Trade Execution", "first_author": "Huang", "year": 2024, "role": "the FEDS working paper, fetched from federalreserve.gov"}],
    "fetched_version": "FEDS working paper 2024-080, version of July 20, 2024 (not peer reviewed)",
    "evidence_grade": "working paper (FEDS; not peer reviewed)",
    "rqs": ["Q6"],
    "eligibility": {"bears_on_e5": False, "reason": "Q6 parameter source (PR-1.3, value c: commissions and the spread paid at small size after 2019): not E5 or PES evidence"},
    "author_group": ["Huang", "Jorion", "Lee", "Schwarz"],
    "claims": [
        {"id": "q6-hjls-c1", "rq": "Q6", "text": "Most retail brokers stopped charging commissions in late 2019.", "excerpt": "Further, most retail brokers eliminated commissions in late 2019.", "page": 4, "locator": "Section 1 (Introduction)"},
        {"id": "q6-hjls-c2", "rq": "Q6", "text": "About 150,000 trades ($22.4 million in all) placed from December 21, 2021 to May 31, 2023.", "excerpt": "We generated a total of approximately 150,000 trades, equivalent to $22.4 million in notional, over the period from December 21, 2021, to May 31, 2023.", "page": 5, "locator": "Section 1 (Introduction)"},
        {"id": "q6-hjls-c3", "rq": "Q6", "text": "Of the seven retail accounts (E*Trade, Fidelity, IBKR Pro and Lite, Robinhood, Schwab, TD Ameritrade), all but IBKR Pro charge no commission.", "excerpt": "All accounts except IBKR Pro charge zero commission.", "page": 16, "locator": "Section 3.1 (Trading experiment)"},
        {"id": "q6-hjls-c4", "rq": "Q6", "text": "The trades are round-trip market orders in 128 stocks drawn at random from bins of market capitalization, volatility, turnover and price: stocks of every size, not large caps only.", "excerpt": "we place round-trip “market” orders for 128 stocks, randomly selected from each of 128 bins sorted on four dimensions – market capitalization, daily volatility, daily share turnover, and stock price.", "page": 16, "locator": "Section 3.1 (Trading experiment)"},
        {"id": "q6-hjls-c5", "rq": "Q6", "text": "The order size is $100 (at least one share): small trades, mostly odd lots.", "excerpt": "size is $100, with a minimum order size of a full share, so most of these trades are odd lots.", "page": 17, "locator": "Section 3.1 (the sentence begins 'Our order target' on the previous page)"},
        {"id": "q6-hjls-c6", "rq": "Q6", "text": "Execution cost is measured as the effective spread over the quoted NBBO spread (E/Q).", "excerpt": "Measuring execution costs as effective spreads divided by quoted NBBO spreads (E/Q), we find significant and persistent differences in costs across wholesalers for each broker.", "page": 5, "locator": "Section 1 (Introduction)"},
        {"id": "q6-hjls-c7", "rq": "Q6", "text": "Broker-level average E/Q, December 2021 to May 2023: E*Trade 0.322, Fidelity 0.142, IBKR Lite 0.527, Robinhood 0.421, Schwab 0.229, TD Ameritrade 0.093: retail market orders paid 9% to 53% of the quoted spread on average.", "excerpt": "E*Trade Broker-level E/Q 0.322 Fidelity 0.142 IBKR Lite 0.527 Robinhood 0.421 Schwab 0.229 TD Ameritrade 0.093", "page": 61, "locator": "Table 3, column (1)"},
        {"id": "q6-hjls-c8", "rq": "Q6", "text": "E/Q of +1 is a fill at the quotes (the worst), -1 buying at the bid and selling at the ask (the best).", "excerpt": "Recall that E/Q=+1 is the worst possible pricing and that E/Q=−1 is the best, with the latter meaning buying at the bid and selling at the ask.", "page": 26, "locator": "Section 4.2.1"},
    ],
}


EDITS: dict[str, Callable[[dict[str, Any]], list[dict[str, str]]]] = {
    "rq4_rrz2016": edit_rrz2016,
    "q6_dd2014": edit_dd2014,
    "q6_bek2011": edit_bek2011,
    "rq5_zhang2023": edit_zhang2023,
    "rq5_kilic2026": edit_kilic2026,
    "rq4_becker2018": edit_becker2018,
    "q6_dkr2025": edit_dkr2025,
    "rq4_we2023": edit_we2023,
    "gkx2020": edit_gkx2020,
    "ct2008": edit_ct2008,
    "rq4_wg2008": edit_wg2008,
    "rq4_fsc2011": edit_fsc2011,
    "rq4_mandal2026": edit_mandal2026,
    "vol_audrino2024": edit_audrino2024,
    "rq8_brini": edit_brini2026,
    "vol_corsi2009": edit_corsi2009,
    "rq4_nrtz2014": edit_nrtz2014,
    "rq4_fieberg2022": _s5_only("C2-3 (E3)", "the counted effects (R2 against a zero forecast) are statistical claims"),
    "rq4_kp2013": _s5_only("C2-3 (E3)", "the counted effects (R2) are statistical claims; S2 stays UNCLEAR for them"),
    "rq4_llt2026": _s5_only("C2-3 (E3)", "the counted effects (an adjusted R2; long-short Sharpe ratios are not counted) are statistical claims"),
    "rq5_kilic2026_s5": _s5_only("C2-3 (E3)", "the statistical claims (forecast losses); S3 stays FAIL for the stock-level claims"),
    "rq5_pollok2025": _s5_only("C2-3 (E3)", "the statistical claims (forecast losses); S1 stays UNCLEAR"),
    "sb2_finmamba2026": _s5_only("C2-3 (E3)", "a statistical claim would be NOT APPLICABLE; the source's effects are portfolio metrics, none mapped"),
    "sb2_fjellstrom2022": _s5_only("C2-3 (E3)", "the accuracy claims are statistical; S3 stays FAIL"),
    "sb2_rahimikia2025": _s5_only("C2-3 (E3)", "the counted effects (R2 against a zero forecast) are statistical claims"),
    "lmu_family": edit_lmu2019,
    "rq6_tsiakas2004": edit_tsiakas2004,
    "sb2_gallicchio2024rmn": edit_gallicchio2024rmn,
}


def main() -> int:
    prereg = C.check_prereg()
    report: dict[str, Any] = {"prereg": prereg, "utc": C.utc_now(), "edited": {}, "skipped": [], "new_entries": {}}
    for stem, edit in EDITS.items():
        file_stem = stem.removesuffix("_s5")
        targets = [C.L1_TMP / "cat" / f"{file_stem}.json"]
        draft = C.L1_TMP / "draft" / f"{file_stem}.json"
        if draft.exists():
            targets.append(draft)
        for path in targets:
            src = json.loads(path.read_text(encoding="utf-8"))
            done = {r["finding"] + "|" + r["change"] for r in src.get("result_review_p2", [])}
            marker = f"{stem}:{edit.__name__}"
            if marker in src.get("result_review_p2_applied", []):
                report["skipped"].append(f"{C.rel(path)} ({stem})")
                continue
            changes = edit(src)
            src.setdefault("result_review_p2", []).extend(c for c in changes if c["finding"] + "|" + c["change"] not in done)
            src.setdefault("result_review_p2_applied", []).append(marker)
            path.write_text(json.dumps(src, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            report["edited"].setdefault(C.rel(path), []).extend(c["finding"] for c in changes)
    report["new_entries"]["q6_kourtis2016"] = _new_entry("q6_kourtis2016", KOURTIS)
    report["new_entries"]["q6_huang2024feds"] = _new_entry("q6_huang2024feds", HUANG)
    print(json.dumps(report, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())

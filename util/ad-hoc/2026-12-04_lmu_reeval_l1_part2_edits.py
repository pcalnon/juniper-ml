#!/usr/bin/env python3
"""
Line L1, part 2: the line agent's own edits to EXISTING catalogue entries (the Q6 check's claims, part A).

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-04
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L1 part 2: the Q6 parameter check, PR-1.3)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-03_lmu_reeval_l1_common.py; util/ad-hoc/2026-12-03_lmu_reeval_l1_verify_citations.py;
         util/ad-hoc/2026-12-04_lmu_reeval_l1_q6check.py (reads the claims added here);
         tmp/reeval/briefs/L1_PART2.md (part A); tmp/reeval/l1/part2/CONVENTIONS.txt (ownership)

Run with ``python -I -B`` (it reads extractions of fetched bytes). Each edit adds one claim with an id beginning
"q6-" to an existing entry, in its draft (tmp/reeval/l1/draft/STEM.json, where one exists: ``fillpages`` rewrites
cat/ from draft/) and in its catalogue file (tmp/reeval/l1/cat/STEM.json), and appends a ``part2_edits`` record.
Before writing, the excerpt must be found on its stated page of the entry's extraction (the verify script's own
matcher) and be at most 50 words, or the script stops. A claim whose id is already present is left alone, so a second
run changes nothing. ``--only STEM ...`` applies the edits of some entries: an entry another part-2 process owns
(CONVENTIONS.txt) is edited only after that process has finished.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path
from typing import Any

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
BY = "A (part 2 line agent)"

# (catalogue file stem, claim). Every excerpt was located with ``verify_citations.py locate`` before it was written here.
EDITS: tuple[tuple[str, dict[str, Any]], ...] = (
    ("ct2008", {"id": "q6-ct-c1", "rq": "Q6", "text": "US stocks, monthly data since 1871 (CRSP from 1927): monthly Sharpe ratio 0.108, annualized 0.374.", "excerpt": "In our monthly data since 1871, the monthly Sharpe ratio for stocks is 0.108, corresponding to an annual Sharpe ratio of 0.374.", "page": 11, "locator": "Section 3 (economic significance)"}),
    ("ct2008", {"id": "q6-ct-c2", "rq": "Q6", "text": "The earnings-price ratio's monthly out-of-sample R2 of 0.25% (Panel D), which the paper calls economically meaningful, raises a mean-variance investor's average portfolio return by about 1% a year at a relative risk aversion of three.", "excerpt": "The absolute increase in portfolio return depends on risk aversion, but is about 25 basis points per month or 3% per year for an investor with unit risk aversion, and about 1% per year for an investor with a risk aversion coefficient of three.", "page": 12, "locator": "Section 3 (economic significance)"}),
    ("gkx2020", {"id": "q6-gkx-c1", "rq": "Q6", "text": "The S&P 500's buy-and-hold annualized Sharpe ratio is 0.51 over the 30-year out-of-sample period (1987-2016); through Campbell and Thompson's formula NN3's forecasts raise it to 0.71.", "excerpt": "For example, the buy-and-hold Sharpe ratio of the S&P 500, which is 0.51 in our 30-year out-of-sample period, can be improved to 0.71 by a market-timer exploiting forecasts from the NN3 model.", "page": 41, "locator": "Section 2.4 (portfolio forecasts)"}),
    ("gkx2020", {"id": "q6-gkx-c2", "rq": "Q6", "text": "Timing the S&P 500 with NN3 forecasts lifts the out-of-sample Sharpe ratio by 0.26, to 0.77, which the paper calls a large economic gain.", "excerpt": "enjoys a 26 percentage point increase in annualized out-of-sample Sharpe ratio, to 0.77, relative to the 0.51 Sharpe ratio of a buy-and-hold investor.", "page": 7, "locator": "Section 1 (Introduction)"}),
    ("vol_patton2011", {"id": "q6-patton-c6", "rq": "Q6", "text": "The empirical application forecasts IBM's daily conditional variance, January 1993 to December 2003 (TAQ data).", "excerpt": "using data from the TAQ database over the period from January 1993 to December 2003.", "page": 18, "locator": "Section 4"}),
    ("vol_patton2011", {"id": "q6-patton-c7", "rq": "Q6", "text": "Table 4, the daily-squared-return proxy row: Diebold-Mariano-West t statistics of the rolling-window against the RiskMetrics forecasts for b = 1, 0 (MSE), -1, -2 (QLIKE) and -5: the QLIKE t is 1.94.", "excerpt": "Daily squared return -1.58 -0.59 1.30 1.94 -0.17", "page": 34, "locator": "Table 4, row 'Daily squared return'"}),
    ("vol_patton2011", {"id": "q6-patton-c8", "rq": "Q6", "text": "The same QLIKE comparison is significant at 5% with intraday realized-variance proxies and only at 10% with daily squared returns: the noisier proxy weakens the comparison.", "excerpt": "the difference is significant at the 0.05 level using 65-minute, 15-minute and 5-minute realised variances as the volatility proxy, and significant at the 0.10 level using daily squared returns as the proxy.", "page": 19, "locator": "Section 4, discussion of Table 4"}),
    ("nmv2016", {"id": "q6-nmv-c2", "rq": "Q6", "text": "An effective spread prices a small liquidity demander's trade, not the price impact of a large one.", "excerpt": "The effective bid/ask spread has limitations. It does not account for the price impact of large trades, and should thus be interpreted as the costs faced by a small liquidity demander.", "page": 7, "locator": "Section 2 (transaction cost estimates)"}),
    ("rq8_brini", {"id": "q6-brini-c3", "rq": "Q6", "text": "Against the regression HAR on 50 assets (5-minute realized variance), HAR-J and HAR-RS stay within 3% in mean QLIKE ratio at every horizon; HARQ falls about 7% behind at one day, less at longer horizons.", "excerpt": "Relative to this HAR, HAR-J and HAR-RS are within three percent at every horizon, while HARQ falls behind it at every horizon, by about seven percent at the daily horizon and less at the longer ones.", "page": 17, "locator": "Section 5 (Table 6 discussion)"}),
    ("rq8_brini", {"id": "q6-brini-c4", "rq": "Q6", "text": "A HAR fitted by linear regression on realized variance has mean QLIKE ratios to the Log-HAR of 1.187, 1.137 and 1.049 at h 1, 5 and 22.", "excerpt": "has loss ratios to Log-HAR of 1.187, 1.137, and 1.049 at h = 1, 5, and 22.", "page": 17, "locator": "footnote 10"}),
    ("rq8_brini", {"id": "q6-brini-c5", "rq": "Q6", "text": "The proxy is daily realized variance measured from 5-minute returns.", "excerpt": "Table 1: Descriptive statistics for daily realized variance measured at the 5-minute frequency.", "page": 7, "locator": "Table 1 caption"}),
    ("rq4_nrtz2014", {"id": "q6-nrtz-c1", "rq": "Q6", "text": "Following Campbell and Thompson, a monthly out-of-sample R2 near 0.5% is called economically significant.", "excerpt": "statistic near 0.5% is economically significant (Campbell and Thompson 2008).", "page": 22, "locator": "Section 4 (out-of-sample results)"}),
    ("rq4_nrtz2014", {"id": "q6-nrtz-c2", "rq": "Q6", "text": "The annualized certainty-equivalent gain is read as the management fee an investor would pay for the forecast.", "excerpt": "so that it can be interpreted as the annual percentage portfolio management fee that an investor would be willing to pay to have access to the predictive regression forecast instead of the historical average forecast.", "page": 27, "locator": "Section 5 (asset allocation)"}),
)


def _apply(path: Path, claim: dict[str, Any], utc: str) -> str:
    entry = json.loads(path.read_text(encoding="utf-8"))
    if any(c.get("id") == claim["id"] for c in entry.get("claims", [])):
        return "present"
    pages = V.pages_of(entry["raw_key"])
    hits, mode = V.find_pages(pages, claim["excerpt"])
    if claim["page"] not in hits or C.word_count(claim["excerpt"]) > 50:
        raise SystemExit(f"{path.name} {claim['id']}: excerpt on pages {hits} ({mode}), stated {claim['page']}, {C.word_count(claim['excerpt'])} words: refusing")
    entry.setdefault("claims", []).append(claim)
    entry.setdefault("part2_edits", []).append({"by": BY, "utc": utc, "change": f"claim {claim['id']} added (Q6 parameter check, part A)"})
    path.write_text(json.dumps(entry, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return "added"


def main(argv: list[str] | None = None) -> int:
    C.check_prereg()
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 2)[1])
    parser.add_argument("--only", nargs="*", default=None, help="catalogue file stems to edit (default: all)")
    args = parser.parse_args(argv)
    utc = C.utc_now()
    for stem, claim in EDITS:
        if args.only is not None and stem not in args.only:
            continue
        for folder in ("draft", "cat"):
            path = C.L1_TMP / folder / f"{stem}.json"
            if path.exists():
                print(f"{folder}/{stem}.json {claim['id']}: {_apply(path, claim, utc)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

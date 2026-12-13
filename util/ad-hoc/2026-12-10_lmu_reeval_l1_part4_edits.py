#!/usr/bin/env python3
"""
Line L1, part 4: P4-A's edits of existing catalog entries (item 6: the two entries no screen had graded).

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-10
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L1 part 4: plan Part 6; pre-registration v1.2,
        PR-5.2; reports/2026-12-03_lmu-skill-reevaluation/l1/protocol_part4.md P4-4 with protocol_part3.md P3-1)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-03_lmu_reeval_l1_verify_citations.py (its page finder is reused);
         util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py; tmp/reeval/l1/part4/CONVENTIONS_P4.txt;
         notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md

Run with ``python -I -B`` (the extractions are untrusted data). Idempotent: each changed catalog file is backed up once
to tmp/reeval/l1/part4/backup_cat/, the v1.2 screen (``screen_v11``, its grades read under v1.2) is written with each
grade's reason and verbatim excerpt (its page found in the entry's own extraction), and the entry's ``part4_edits``
list records {by, utc, change, ruling, rule}. An entry already carrying the edit is left as it is. Item 6 of the L1
note's Part 9: tsiakas2004 and patton2011 report volatility skill (or a null) and had never been screened; volatility
effects never enter PES or E5 (P3-9), so neither grade moves a count. It makes no network request.
"""

from __future__ import annotations

import importlib.util
import json
import shutil
import sys
from pathlib import Path
from typing import Any

_HERE = Path(__file__).resolve()


def _load(name: str, filename: str) -> Any:
    """Load a sibling ad-hoc module by path (the ad-hoc directory is not a package)."""
    spec = importlib.util.spec_from_file_location(name, _HERE.with_name(filename))
    if spec is None or spec.loader is None:
        raise SystemExit(f"cannot load {filename}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


V = _load("lmu_reeval_l1_verify_citations", "2026-12-03_lmu_reeval_l1_verify_citations.py")
C = V.C
BACKUP = C.L1_TMP / "part4" / "backup_cat"
RULE = "protocol_part4.md P4-4 with protocol_part3.md P3-1 (v1.2 PR-5.2)"

# Item 6: the v1.2 screens of the two entries, one unit each (P3-1: a source with no effect record has one unit, the
# claim the synthesis cites for its skill or null). Excerpts verbatim from each entry's own extraction.
SCREENS = {
    "rq6_tsiakas2004": {
        "rule": "P3-1 (protocol_part3.md) as protocol_part4.md P4-4 reads it under v1.2: S1, S2, S5 per unit; S3, S4 once per source",
        "S3": {"grade": "PASS", "reason": "third-party equity indexes (the DJIA, the S&P/TSX Composite, the FTSE 100, the DAX 30, the Nikkei 225 and others): an index built by a third party (protocol.md section 2)", "excerpt": "USA's Dow Jones Industrial Average (DJIA) and Canada's S&P/TSX Composite"},
        "S4": {"grade": "UNCLEAR", "reason": "the stochastic-volatility specifications compared are reported, but the text read states no count or bound of the specifications tried"},
        "units": [{"id": "u1", "effects": [], "claims": ["tsiakas-c1"], "what": "the volatility skill claim: information accumulated over weekends and holidays predicts the next day's volatility",
                   "S1": {"grade": "FAIL", "reason": "the claim rests on the specification chosen by Bayes factors on the same sample its in-sample and out-of-sample density diagnostics assess: model choice on the reported evaluation data (protocol.md section 2)", "excerpt": "using Bayes factors as the criterion for model selection"},
                   "S2": {"grade": "PASS", "reason": "the model conditions the open-to-close volatility on the lagged close-to-open return, known before the forecast period", "excerpt": "depends on lagged close-to-open returns"},
                   "S5": {"grade": "NOT APPLICABLE", "reason": "a statistical claim (volatility predictability), not an economic one"}}],
    },
    "vol_patton2011": {
        "rule": "P3-1 (protocol_part3.md) as protocol_part4.md P4-4 reads it under v1.2: S1, S2, S5 per unit; S3, S4 once per source",
        "S3": {"grade": "FAIL", "reason": "one named stock (IBM), listed at the writing and evaluated over an earlier period with no stated ex-ante selection rule: a survivor used back in time (v1.2 PR-5.2, ruling R8)", "excerpt": "on IBM, using data from the TAQ database over the period from January 1993 to December 2003."},
        "S4": {"grade": "PASS", "reason": "two forecasts, both reported with every loss function and proxy (Table 4)", "excerpt": "We consider two simple volatility models that are widely-used in industry"},
        "units": [{"id": "u1", "effects": [], "claims": ["q6-patton-c7", "q6-patton-c8"], "what": "the empirical application's comparison of a 60-day rolling-window and a RiskMetrics variance forecast of IBM by Diebold-Mariano-West tests under four proxies",
                   "S1": {"grade": "PASS", "reason": "two standard models fixed in advance (a 60-day window; RiskMetrics' standard decay), each forecast from data before its day", "excerpt": "a 60-day rolling window"},
                   "S2": {"grade": "PASS", "reason": "both forecasts are built from daily returns before the forecast day", "excerpt": "the RiskMetrics volatility model based on daily returns"},
                   "S5": {"grade": "NOT APPLICABLE", "reason": "a statistical comparison (average losses), not an economic claim"}}],
    },
}


def _with_pages(entry: dict[str, Any], screen: dict[str, Any]) -> dict[str, Any]:
    pages = V.pages_of(entry["raw_key"])
    items = [screen["S3"], screen["S4"]] + [unit[g] for unit in screen["units"] for g in ("S1", "S2", "S5")]
    for item in items:
        if not item.get("excerpt"):
            continue
        hits, mode = V.find_pages(pages, item["excerpt"])
        if not hits:
            raise SystemExit(f"{entry['key']}: excerpt not found in its extraction: {item['excerpt'][:80]}")
        if C.word_count(item["excerpt"]) > 50:
            raise SystemExit(f"{entry['key']}: excerpt over 50 words")
        item["page"] = hits[0]
        if mode != "plain":
            item["match_mode"] = mode
    return screen


def main() -> int:
    C.check_prereg()
    BACKUP.mkdir(parents=True, exist_ok=True)
    for stem, screen in SCREENS.items():
        path = C.L1_TMP / "cat" / f"{stem}.json"
        with open(path, encoding="utf-8") as handle:
            entry = json.load(handle)
        if any(e.get("change", "").startswith("screen_v11 written") for e in entry.get("part4_edits", [])):
            print(f"{stem}: already edited")
            continue
        if not (BACKUP / path.name).exists():
            shutil.copy2(path, BACKUP / path.name)
        entry["screen_v11"] = _with_pages(entry, json.loads(json.dumps(screen)))
        entry.setdefault("part4_edits", []).append({"by": "P4-A", "utc": C.utc_now(), "change": "screen_v11 written: the source had never been screened (the L1 note's Part 9, item 3; part 4's item 6); its one unit fails (" + ("S1 FAIL" if stem == "rq6_tsiakas2004" else "S3 FAIL") + "); a volatility claim, so no PES or E5 count moves (P3-9)",
                                                    "ruling": "v1.2 PR-5.2 (k2), with ruling R8 for S3", "rule": RULE})
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(json.dumps(entry, indent=2, ensure_ascii=False) + "\n")
        print(f"{stem}: screen_v11 written")
    return 0


if __name__ == "__main__":
    sys.exit(main())

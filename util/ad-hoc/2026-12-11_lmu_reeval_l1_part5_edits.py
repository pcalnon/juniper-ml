#!/usr/bin/env python3
"""
Line L1, part 5: P5-A's step-1 edits of existing catalog entries (v1.3's rulings S2 and Q6).

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-11
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L1 part 5: plan Part 6; pre-registration v1.3,
        PR-2.2 and PR-5.6; reports/2026-12-03_lmu-skill-reevaluation/l1/protocol_part5.md P5-1 to P5-3)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-10_lmu_reeval_l1_part4_edits.py (the same pattern); util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py;
         tmp/reeval/l1/part5/CONVENTIONS_P5.txt;
         notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md

Run with ``python -I -B``. Idempotent: each changed catalog file is backed up once to tmp/reeval/l1/part5/backup_cat/,
and each edited entry's ``part5_edits`` list records {by, utc, change, ruling, rule}; an entry already carrying an edit
is left as it is. It makes no network request and writes the Q6 record tmp/reeval/l1/part5/P5-A/q6_us_all_stocks.json,
which the build carries into additions_part5.json.

- S2 (v1.3 PR-5.6, ruling S2 of 2026-12-10T22:53:54Z; the result review of part 4, C4-7): yan2025hstmamba's own
  ``oos_equity_return`` reads its never-stated horizon as none, so the ONE bearing function no longer marks it (the
  entry's record takes precedence over part 4's annotation, P4-5 (a) 4).
- Q6 (v1.3 PR-2.2, ruling Q6 of 2026-12-10T22:53:54Z; P5-1, P5-3 item 3): every effect coded ``us_all_stocks`` is
  listed with its class under Q6, one line each; an effect whose universe is a chosen subset (a size, price, liquidity,
  history, survival, news or analyst-coverage screen, a vendor's or a fixed list, or a set whose rule the source does
  not state) is re-coded ``other_stocks``, and one whose cross-section mixes stocks with funds is re-coded
  ``portfolio`` (Q1). CRSP's universe with its share-code, exchange and point-in-time CRSP or Compustat
  data-availability filters, all listed stocks of the exchanges, and a broad index's point-in-time membership keep
  ``us_all_stocks``. The reading of each line was fixed when this script was written (2026-12-11, about 12:32Z), before step 1's rebuild was run.
- Integration (``--integration``; post hoc, PR-0.5: found at P5-A's integration, about 15:01Z, after trial builds had
  been read): 43 effects in 22 entries one fork cataloged carry kind labels outside PR-2.2's three return kinds
  (own-ticker, cross-sectional, market-wide; or volatility), so the build left them out of every PES cell and of the
  bearing test. Each is mapped to PR-2.2's kinds by its predictors and target: "own-index" (an index's own past) to
  own-ticker and market-wide; every other label on a market, index or portfolio return to market-wide (predictors of
  the market's or an index's return); "fundamental" (firm ratios) on individual stocks to cross-sectional; a label beside a
  return kind on individual stocks is dropped. The labels are
  kept in ``kinds_as_cataloged``.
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


C = _load("lmu_reeval_l1_common", "2026-12-03_lmu_reeval_l1_common.py")
BACKUP = C.L1_TMP / "part5" / "backup_cat"
Q6_RECORD = C.L1_TMP / "part5" / "P5-A" / "q6_us_all_stocks.json"
RULING_S2 = "v1.3 PR-5.6, ruling S2 of 2026-12-10T22:53:54Z (post hoc, PR-0.5)"
RULING_Q6 = "v1.3 PR-2.2, ruling Q6 of 2026-12-10T22:53:54Z (post hoc, PR-0.5)"
KEEP = "us_all_stocks"
SUBSET = "other_stocks"
MIXED = "portfolio"
# Q6, one line per effect coded us_all_stocks in the catalog as part 4's result review left it: (stem, effect id, class
# under Q6, why). Classes: KEEP (class 1 within a factor 2), SUBSET (individual stocks of any universe: class 2 within a
# factor 4), MIXED (Q1: class 2 within a factor 2, class 3 within a factor 4).
Q6_LINES = (
    ("gkx2020", "gkx-nn3-all-m", KEEP, "all CRSP NYSE, AMEX and NASDAQ stocks: CRSP's universe"),
    ("p3u_oaw3015751288", "wong-oes-ic-all-m", KEEP, "all NYSE, AMEX and NASDAQ stocks of Gu, Kelly and Xiu's data set: CRSP's universe"),
    ("p3u_oaw3015751288", "wong-oes-ic-inv-m", SUBSET, "the investable set above the NYSE fifth size percentile: a size screen"),
    ("p3u_oaw4310147724", "messmer-all-median8-m", KEEP, "all CRSP common stocks with market capitalization and book value: CRSP's universe with Compustat data availability"),
    ("p3u_oaw4399268403", "wang-excess-firmchar-m", SUBSET, "stocks with Chen and Zimmermann's characteristics merged with CRSP, the constituent rule not stated: not shown to be the broad universe"),
    ("p3u_oaw7225260409", "song-crsp-median9-d", SUBSET, "Zhang et al.'s daily CRSP panel as cited, its constituent rule not stated: not shown to be the broad universe"),
    ("p4f_oaw3087587740", "cong-lstm-r2-21d", KEEP, "CRSP common stocks on the NYSE, Amex and Nasdaq: CRSP's universe"),
    ("p4f_oaw3112391668", "schnaubelt-rf-earnings-sharpe-5d", KEEP, "every stock that was an S&P 1500 constituent, used while a constituent: a broad index's point-in-time membership"),
    ("p4f_oaw3136444076", "leung-loHi-spread-21d", KEEP, "CRSP stocks with the standard (share-code and exchange) filters: CRSP's universe"),
    ("p4f_oaw3211645172", "zhang-e2e-lstm-sharpe-1d", SUBSET, "735 of the Russell 3000's stocks: a chosen subset"),
    ("p4f_oaw4293555976", "azevedo-top-lsret-21d", KEEP, "US stocks with CRSP and Compustat anomaly data, about 5,573 a month: CRSP's universe with data availability"),
    ("p4f_oaw4367628225", "kang-us-ret-30d", SUBSET, "NYSE, NASDAQ and AMEX tickers from a vendor (Stooq), delistings not stated: a vendor's list"),
    ("p4f_oaw4415315931", "koval-psc-auc-7d", SUBSET, "US companies with stock-specific news: a news-coverage screen"),
    ("p4f_oaw7133227832", "bendatu-scr-pooled-sharpe-1d", MIXED, "FinRL universes of ten to twenty stocks and one of sector ETFs pooled: a mixed cross-section (Q1) of chosen subsets (Q6)"),
    ("p4f_oaw7223062057", "wang2026-rankic-1d", KEEP, "every Form 10-Q filing event with CRSP returns: the broad universe's filers"),
    ("p4f_oaw7235033351", "fu-capt-sharpe-21d", SUBSET, "167 stocks with complete returns 1965 to 2020: chosen on later data (S3 graded)"),
    ("p4k_chen2024chatgptextrap", "cgz-gpt4-fm-w", SUBSET, "200 stocks offered in Forcerank contests: a vendor's list"),
    ("p4k_chen2026rhyme", "chr-ftdino-sr-w", KEEP, "CRSP common stocks on NYSE, AMEX and Nasdaq: CRSP's universe"),
    ("p4k_cpz2024", "cpz-gan-sdfsr-m", KEEP, "all CRSP stocks with the 46 characteristics available in a month: CRSP's universe with data availability"),
    ("p4k_ding2026", "dst-vbs-m-ew", KEEP, "US common stocks, CRSP share codes 10 and 11: CRSP's universe"),
    ("p4k_ding2026", "dst-vbs-w-ew", KEEP, "US common stocks, CRSP share codes 10 and 11: CRSP's universe"),
    ("p4k_fieberg2024rdc", "flp-rdcfm-mspe-m", KEEP, "the 11,452 US stocks of Kelly et al.'s CRSP and Compustat panel: CRSP's universe with data availability"),
    ("p4k_fpx2023dlfactor", "fpx-dlff5-predr2-m", SUBSET, "the largest 3,000 US common stocks by lagged market equity: a size screen"),
    ("p4k_gupta2023investar", "gup-investar-12m-y", SUBSET, "the current S&P 500, 400 and 600 members followed back to 2002: chosen on later data (S3 graded)"),
    ("p4k_huang2026factor", "hf-agentic-ls-sr-d", SUBSET, "US common shares screened for a 5 USD price and 252 days of history: price and history screens"),
    ("p4k_kottas2026", "kot-xgb-ndcg-d", SUBSET, "a collected list of Nasdaq securities screened for history, price and liquidity: a chosen subset"),
    ("p4k_lee2019dqn", "lee-mn-ret-d", SUBSET, "up to 3,000 of the most liquid Russell 3000 companies of a 2018 list: a liquidity screen on a later list"),
    ("p4k_li2022cluster", "li-lwdtw-lstm-r2price-d", SUBSET, "322 stocks that survived 2005 to 2017: chosen on later data (S3 graded)"),
    ("p4k_mz2016", "mz-tree-ls-ret-m", SUBSET, "CRSP stocks matched to Compustat and IBES: an analyst-coverage screen"),
    ("p4k_spears2023", "spe-ukf-sr-d", SUBSET, "the 2,000 largest US common stocks each day: a size screen"),
    ("p4s_oaw7164042215", "zhang-median15-lssr-d", SUBSET, "CRSP common stocks after price and liquidity filters: price and liquidity screens"),
    ("p4s_oaw7164341103", "chenj-lstmmlp-ew-m", KEEP, "CRSP common stocks, share codes 10 and 11, NYSE, AMEX and NASDAQ: CRSP's universe"),
    ("p4s_oaw7239728990", "he-cat8-rankic-d", SUBSET, "CRSP stocks with single-company news above the NYSE fifth size percentile: news-coverage and size screens"),
    ("p4x_oaw2893230400", "trr-rsr-irr-1d", SUBSET, "stocks traded on more than 98% of days and never below five dollars over 2013 to 2017: chosen on later data (S3 graded)"),
    ("p4x_oaw7203641698", "hnn-marg-pic-21d", KEEP, "the US stocks of Gu, Kelly and Xiu's panel: CRSP's universe"),
    ("p4x_oaw7203641698", "hnn-marg-ric-21d", KEEP, "the US stocks of Gu, Kelly and Xiu's panel: CRSP's universe"),
    ("rq4_lehmann1990", "leh-pA-1wk-w", KEEP, "all NYSE and AMEX securities on the CRSP daily file: all listed stocks of the exchanges"),
    ("rq4_llt2026", "llt-gpt4-ls-d", SUBSET, "CRSP firms with news headlines: a news-coverage screen"),
    ("stockgpt2024", "stockgpt-fm-d", KEEP, "CRSP common stocks on NYSE, AMEX and NASDAQ: CRSP's universe"),
    ("stockgpt2024", "stockgpt-fm-20d", KEEP, "CRSP common stocks on NYSE, AMEX and NASDAQ: CRSP's universe"),
)
YAN_OOS = {"value": True, "horizons_sessions": [],
           "basis": "S2 (v1.3 PR-5.6, ruling S2 of 2026-12-10T22:53:54Z): the target's horizon is never stated (daily data), so no horizon is shown within a factor 4 of a grid horizon; part 4's annotation read it as h 1 (the result review of part 4, C4-7)"}


def _stem_path(stem: str) -> Path:
    return C.L1_TMP / "cat" / f"{stem}.json"


def _backup(path: Path) -> None:
    BACKUP.mkdir(parents=True, exist_ok=True)
    target = BACKUP / path.name
    if not target.exists():
        shutil.copy2(path, target)


def _record(entry: dict[str, Any], change: str, ruling: str, rule: str, utc: str) -> None:
    edits = entry.setdefault("part5_edits", [])
    edits.append({"by": "P5-A", "utc": utc, "change": change, "ruling": ruling, "rule": rule})


def edit_yan(utc: str) -> str:
    path = _stem_path("p3s1_yan2025hstmamba")
    with open(path, encoding="utf-8") as handle:
        entry = json.load(handle)
    if entry["key"] != "yan2025hstmamba":
        raise SystemExit(f"{path.name} carries {entry['key']}")
    if any(e.get("ruling") == RULING_S2 for e in entry.get("part5_edits", [])):
        return "yan2025hstmamba: already edited"
    _backup(path)
    entry["oos_equity_return"] = YAN_OOS
    _record(entry, "oos_equity_return set: horizons none (it no longer bears on E5 or PES)", RULING_S2, "protocol_part5.md P5-2 (S2), P5-3 item 2", utc)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(json.dumps(entry, indent=2, ensure_ascii=False) + "\n")
    return "yan2025hstmamba: oos_equity_return horizons none (S2)"


def apply_q6(utc: str) -> list[dict[str, Any]]:
    lines = []
    by_stem: dict[str, list[tuple[str, str, str]]] = {}
    for stem, effect_id, cls, why in Q6_LINES:
        by_stem.setdefault(stem, []).append((effect_id, cls, why))
    for stem, items in by_stem.items():
        path = _stem_path(stem)
        with open(path, encoding="utf-8") as handle:
            entry = json.load(handle)
        changed = False
        for effect_id, cls, why in items:
            effect = next((e for e in entry.get("effects", []) if e.get("id") == effect_id), None)
            if effect is None:
                raise SystemExit(f"{stem}: no effect {effect_id}")
            before = effect.get("universe_type_before_q6", effect["universe_type"])
            if before != KEEP:
                raise SystemExit(f"{stem} {effect_id}: coded {before}, not {KEEP}")
            if cls != KEEP and effect["universe_type"] == KEEP:
                if not changed:
                    _backup(path)
                effect["universe_type_before_q6"] = KEEP
                effect["universe_type"] = cls
                note = "Q6: " + why + (" (Q1: a mixed cross-section)" if cls == MIXED else "")
                effect["universe_note"] = (effect.get("universe_note", "") + "; " if effect.get("universe_note") else "") + note
                _record(entry, f"{effect_id}: universe_type {KEEP} -> {cls} ({why})", RULING_Q6, "protocol_part5.md P5-1 (Q6), P5-3 item 3", utc)
                changed = True
            lines.append({"source_id": entry["key"], "stem": stem, "effect": effect_id, "part": entry.get("part"), "class_under_q6": cls, "why": why,
                          "recoded": cls != KEEP, "universe_type_now": effect["universe_type"]})
        if changed:
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(json.dumps(entry, indent=2, ensure_ascii=False) + "\n")
    return lines


RETURN_KINDS = ("own-ticker", "cross-sectional", "market-wide")
VALID_KINDS = RETURN_KINDS + ("volatility",)
INDEX_UNIVERSES = ("us_index", "index", "portfolio")
RULE_KINDS = "PR-2.2's kinds (own-ticker, cross-sectional, market-wide); CONVENTIONS_P4.txt's schema; a correction at P5-A's integration, post hoc (PR-0.5)"


def fix_kinds(utc: str) -> list[dict[str, Any]]:
    """Integration: map kind labels outside PR-2.2's kinds to PR-2.2's kinds (the module docstring's last bullet)."""
    changes = []
    for path in sorted((C.L1_TMP / "cat").glob("*.json")):
        with open(path, encoding="utf-8") as handle:
            entry = json.load(handle)
        changed = False
        for effect in entry.get("effects", []):
            kinds = list(effect.get("kinds") or [])
            odd = [k for k in kinds if k not in VALID_KINDS]
            if not odd:
                continue
            keep = [k for k in kinds if k in VALID_KINDS]
            new = list(keep)
            if "own-index" in odd:
                new += [k for k in ("own-ticker", "market-wide") if k not in new]
            if effect.get("universe_type") in INDEX_UNIVERSES and [k for k in odd if k != "own-index"] and "market-wide" not in new:
                new.append("market-wide")
            if "fundamental" in odd and effect.get("universe_type") not in INDEX_UNIVERSES and "cross-sectional" not in new:
                new.append("cross-sectional")
            if not [k for k in new if k in RETURN_KINDS]:
                raise SystemExit(f"{path.stem} {effect.get('id')}: kinds {kinds} on {effect.get('universe_type')} left unresolved")
            if not changed:
                _backup(path)
            effect["kinds_as_cataloged"] = kinds
            effect["kinds"] = new
            _record(entry, f"{effect.get('id')}: kinds {kinds} -> {new}", "schema correction", RULE_KINDS, utc)
            changes.append({"source_id": entry["key"], "stem": path.stem, "effect": effect.get("id"), "kinds_as_cataloged": kinds, "kinds": new, "universe_type": effect.get("universe_type")})
            changed = True
        if changed:
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(json.dumps(entry, indent=2, ensure_ascii=False) + "\n")
    return changes


def main() -> int:
    prereg = C.check_prereg()
    utc = C.utc_now()
    if "--integration" in sys.argv[1:]:
        changes = fix_kinds(utc)
        record = {"prereg": prereg, "utc": utc, "rule": RULE_KINDS, "effects": len(changes), "sources": len({c["stem"] for c in changes}), "changes": changes}
        out = C.L1_TMP / "part5" / "P5-A" / "kinds_fix.json"
        with open(out, "w", encoding="utf-8") as handle:
            handle.write(json.dumps(record, indent=2, ensure_ascii=False) + "\n")
        print(f"kinds: {record['effects']} effects in {record['sources']} entries corrected -> {C.rel(out)}")
        return 0
    print(edit_yan(utc))
    lines = apply_q6(utc)
    record = {"prereg": prereg, "utc": utc, "rule": RULING_Q6 + "; protocol_part5.md P5-1 (Q6), P5-3 item 3", "reading": __doc__.split("- Q6", 1)[1].strip(),
              "effects": len(lines), "sources": len({x["stem"] for x in lines}), "kept_us_all_stocks": sum(1 for x in lines if not x["recoded"]),
              "recoded_other_stocks": sum(1 for x in lines if x["class_under_q6"] == SUBSET), "recoded_portfolio_q1": sum(1 for x in lines if x["class_under_q6"] == MIXED), "lines": lines}
    Q6_RECORD.parent.mkdir(parents=True, exist_ok=True)
    with open(Q6_RECORD, "w", encoding="utf-8") as handle:
        handle.write(json.dumps(record, indent=2, ensure_ascii=False) + "\n")
    print(f"Q6: {record['effects']} effects in {record['sources']} sources; kept {record['kept_us_all_stocks']}, other_stocks {record['recoded_other_stocks']}, portfolio {record['recoded_portfolio_q1']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

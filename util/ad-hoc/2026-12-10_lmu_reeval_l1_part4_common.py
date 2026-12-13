#!/usr/bin/env python3
"""
Line L1, part 4: the rules part 4 adds under pre-registration v1.2, shared by the build and part 4's tools.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-10
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L1 part 4: plan Part 6; pre-registration v1.2,
        PR-2.2, PR-2.3 and PR-5.6; reports/2026-12-03_lmu-skill-reevaluation/l1/protocol_part4.md, P4-1 to P4-5)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-03_lmu_reeval_l1_common.py (paths, the pre-registration check; not edited by part 4);
         util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py; util/ad-hoc/2026-12-10_lmu_reeval_l1_part4_tools.py;
         notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md

A library (no command line): imported by path. It makes no network request and writes nothing.

- ``bears_on_e5_or_pes``: PR-5.6's "bearing on E5 or PES" as v1.2 defines it (the Overtoad's ruling of
  2026-12-08T04:30:09Z), the ONE function every cataloged source is decided by (P4-5 (a)).
- ``r4_ratio``: PR-2.2's tie-break distance max(H/h, h/H) (ruling R4; P4-1).
- ``r3_computed_r2``: an R2 against the historical mean from the model's and the historical mean's R2 values against a
  common benchmark, by two algebraic forms (ruling R3; P4-3).
- ``r5_median``: a median over specifications taken over their mapped, signed R2 values (ruling R5; P4-2).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Callable

REPO = Path(__file__).resolve().parents[2]
L1_TMP = REPO / "tmp" / "reeval" / "l1"
PART4 = L1_TMP / "part4"
# P4-5 (a): P4-A's record of every entry cataloged before part 4 that has no equity return effect record.
OOS_ANNOTATIONS = PART4 / "oos_equity_return.json"
PROTOCOL_PART4 = "reports/2026-12-03_lmu-skill-reevaluation/l1/protocol_part4.md"
GRID = (1, 2, 3, 5, 10, 21, 42, 63)
RETURN_KINDS = ("own-ticker", "cross-sectional", "market-wide")
EQUITY_UNIVERSES = ("us_large_cap_stocks", "us_all_stocks", "dev_large_cap_stocks", "other_stocks", "us_index", "index", "portfolio")
# Within a factor 4 of a grid horizon (PR-2.2): from a quarter of h 1 to four times h 63, in sessions.
H_MIN, H_MAX = min(GRID) / 4.0, max(GRID) * 4.0
TOL = 1e-12
# P4-2: the statistics PR-2.3 maps other than an R2 (each mapping increases with its statistic), over which ruling R5's
# order (map each specification, then take the median) can differ from the median of the statistic, then mapped.
R5_METRICS = ("pearson_ic", "mean_cs_pearson_ic", "rank_ic", "mean_cs_rank_ic", "hit_rate_zero_mean", "hit_rate_with_p0", "sharpe_increment", "cer_gain")


def load_oos_annotations() -> dict[str, Any]:
    """P4-A's ``oos_equity_return`` records for entries cataloged before part 4 (source key -> record); empty if absent."""
    if not OOS_ANNOTATIONS.exists():
        return {}
    with open(OOS_ANNOTATIONS, encoding="utf-8") as handle:
        data = json.load(handle)
    return data.get("records", {})


def equity_return_effects(src: dict[str, Any]) -> list[dict[str, Any]]:
    """The source's effect records on an equity return target within a factor 4 of a grid horizon (P4-5 (a) 3)."""
    out = []
    for effect in src.get("effects", []):
        kinds = set(effect.get("kinds", []))
        horizon = effect.get("horizon_sessions")
        if kinds & set(RETURN_KINDS) and effect.get("universe_type") in EQUITY_UNIVERSES and isinstance(horizon, (int, float)) and H_MIN <= horizon <= H_MAX:
            out.append(effect)
    return out


def bears_on_e5_or_pes(src: dict[str, Any], annotations: dict[str, Any] | None = None) -> tuple[bool | None, str]:
    """PR-5.6 (v1.2): whether an eligible source bears on E5 or PES, and why (protocol_part4.md P4-5 (a)). Returns
    (None, reason) for a Q6 parameter source (outside the review). Raises SystemExit when nothing decides."""
    if src.get("q6_check"):
        return None, "a Q6 parameter source: outside the review's counts"
    if src.get("discovery_only"):
        return False, "a review or survey, discovery only: never counts toward the rule (PR-5.1, PR-5.6)"
    effects = equity_return_effects(src)
    if effects:
        ids = ", ".join(e["id"] for e in effects)
        return True, f"its own out-of-sample effect records on an equity return target within a factor 4 of a grid horizon ({ids})"
    record = src.get("oos_equity_return") or (annotations or {}).get(src["key"])
    if not isinstance(record, dict) or "value" not in record:
        raise SystemExit(f"{src['key']}: no equity return effect record and no oos_equity_return record (protocol_part4.md P4-5 (a) 5)")
    horizons = [h for h in record.get("horizons_sessions") or [] if isinstance(h, (int, float))]
    if record["value"] is True and any(H_MIN <= h <= H_MAX for h in horizons):
        return True, "oos_equity_return: " + str(record.get("basis", ""))[:300]
    if record["value"] is True:
        return False, f"oos_equity_return: an equity return target, but every horizon ({horizons}) lies outside [{H_MIN}, {H_MAX}] sessions"
    return False, "oos_equity_return: " + str(record.get("basis", ""))[:300]


def r4_ratio(effect: dict[str, Any], h: int) -> float:
    """PR-2.2's tie-break distance (ruling R4): max(H/h, h/H), H the effect's own horizon in sessions."""
    big_h = float(effect["horizon_sessions"])
    return max(big_h / h, h / big_h)


def r3_computed_r2(effect: dict[str, Any]) -> tuple[float, float]:
    """Ruling R3 (P4-3): from the R2 values a (model) and b (historical mean) against one common benchmark on the same
    rows, the R2 against the historical mean by two forms: 1 - (1 - a)/(1 - b) and (a - b)/(1 - b)."""
    arith = effect["r3_arithmetic"]
    a, b = float(arith["model_r2"]), float(arith["mean_r2"])
    if b >= 1.0:
        raise SystemExit(f"{effect['id']}: R3 needs the historical mean's R2 below 1, not {b}")
    one, two = 1.0 - (1.0 - a) / (1.0 - b), (a - b) / (1.0 - b)
    if abs(one - two) > TOL:
        raise SystemExit(f"{effect['id']}: R3's two forms disagree: {one} vs {two}")
    return one, two


def _median(values: list[float]) -> float:
    ordered = sorted(values)
    mid = len(ordered) // 2
    return ordered[mid] if len(ordered) % 2 else 0.5 * (ordered[mid - 1] + ordered[mid])


def r5_specifications(effect: dict[str, Any]) -> list[float] | None:
    """The per-specification statistics of a median effect, where recorded (part 3's review's ``median_order_review3``
    or a part-4 entry's ``r5_specifications``); None otherwise."""
    if isinstance(effect.get("r5_specifications"), list):
        return [float(row["value"]) for row in effect["r5_specifications"]]
    order = effect.get("median_order_review3")
    if isinstance(order, dict) and isinstance(order.get("specifications"), list):
        return [float(v) for v in order["specifications"]]
    return None


def r5_median(effect: dict[str, Any], map_one: Callable[[dict[str, Any]], dict[str, Any]]) -> dict[str, Any] | None:
    """Ruling R5 (P4-2): a median over an EVEN number of specifications of a statistic PR-2.3 maps other than an R2,
    taken over the specifications' mapped, signed R2 values. ``map_one`` is the build's ``map_effect`` (a copy of the
    effect with one specification's value is mapped by it). Returns None where R5 changes nothing (not a median; an R2
    as reported; an odd count), else the per-specification values and their median (two paths: the median of the
    closed forms and of the bisection checks). Raises SystemExit for an even-count median whose specifications are not
    recorded."""
    if not effect.get("median_of_specs"):
        return None
    if effect.get("metric") not in R5_METRICS or effect.get("h_arithmetic") or effect.get("r3_arithmetic"):
        # An R2 maps to itself, a computed R2 is computed per specification already, and a statistic PR-2.3 does not
        # map gives no value either way (P4-2).
        return None
    specs = r5_specifications(effect)
    n = effect.get("n_specs") if isinstance(effect.get("n_specs"), int) else (len(specs) if specs else None)
    if specs is None:
        if isinstance(n, int) and n % 2 == 1:
            return None
        raise SystemExit(f"{effect['id']}: a median over specifications of {effect.get('metric')} whose count is even or not recorded, and whose per-specification values are not recorded (protocol_part4.md P4-2)")
    if len(specs) % 2 == 1:
        return None
    mapped, checks = [], []
    field = {"sharpe_increment": "delta_s2", "cer_gain": "delta_cer"}.get(effect.get("metric"), "value")
    for value in specs:
        one = map_one(dict(effect, **{field: value}, median_of_specs=False))
        if not one.get("mapped"):
            return {"mapped": False, "reason": "a specification of the median does not map (P4-2)", "specifications": specs}
        mapped.append(one["r2"])
        checks.append(one["r2_check"])
    first, second = _median(mapped), _median(checks)
    if abs(first - second) > TOL:
        raise SystemExit(f"{effect['id']}: R5's two paths disagree: {first} vs {second}")
    return {"mapped": True, "specifications": specs, "mapped_per_specification": mapped, "r2": first, "r2_check": second}

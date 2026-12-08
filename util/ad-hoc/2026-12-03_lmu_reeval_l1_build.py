#!/usr/bin/env python3
"""
Build line L1's committed outputs: catalogue, search log, PRISMA counts, the PR-2.3 mappings and the effect tables.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-03
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L1: plan Part 6; PR-2.2, PR-2.3, PR-5.1 to PR-5.4)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-03_lmu_reeval_l1_common.py; util/ad-hoc/2026-12-03_lmu_reeval_l1_fetch.py;
         util/ad-hoc/2026-12-03_lmu_reeval_l1_verify_citations.py;
         notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md

Run with ``python -I -B``. Inputs (under tmp/reeval/l1/, never committed): cat/*.json (one catalogue entry per
source, its excerpts' pages filled by the verify script's ``fillpages``), raw/*/meta.json, raw/attempts.jsonl,
search/queries.jsonl and search/screen_*.json. Outputs (reports/2026-12-03_lmu-skill-reevaluation/l1/):
catalogue.json, search_log.jsonl, prisma.json, effects_tables.md and outputs_manifest.json.

PR-2.3's mappings are computed by two independent paths -- the closed form, and bisection on the forward relation
(Sheppard's p = 1/2 + arcsin(rho)/pi; rho_s = (6/pi) arcsin(rho/2); S*^2 = (S^2 + R2)/(1 - R2)) -- and must agree to
1e-12, or the build stops. Setting classes (PR-2.2) are computed per grid horizon h; L1 computes no E5 verdict and no
binding PES (pre-registration PR-0.4: the SESOI values are not ratified).

Revised by the line's result review (2026-12-03; findings in
reports/2026-12-03_lmu-skill-reevaluation/validation/l1-review/): a refusal gives its PR-2.3 reason before any value is
sought (L1F-17); the effect tables mark the one effect per source per (h, kind) that counts (L1C-11); duplicates are
removed before screening (L1F-19, L1C-13); prisma.json lists the plan's roots and the retrieved but uncatalogued
reports (L1C-8, L1C-13); identity_check.json records the Monte Carlo's standard errors and the ratio's R2 -> 0 limit
(L1F-8, L1F-1). The catalogue edits themselves are util/ad-hoc/2026-12-03_lmu_reeval_l1_review_edits.py's.

Extended by part 2 (2026-12-04; tmp/reeval/briefs/L1_PART2.md): PR-2.3's utility branch (metric ``cer_gain``, with the
source's gamma) and a stated refusal for any other form (``other_unmapped``); the Q6 parameter sources (``q6_check``)
are catalogued and verified but enter no effect table and no PRISMA count of the review; PRISMA gains the part-2
queries, the full-text decisions (tmp/reeval/l1/part2/fulltext_decisions.jsonl) and the reports not retrieved
(part2/not_retrieved.jsonl); and determinability.json counts, per (h, kind), whether some class holds PR-2.2's three
eligible effects from two independent author groups and, per (u, h), what PR-5.4 would see -- under the v1.0 text and
under each amendment candidate (the note's Part 7 item 1): (a) a signed mapping, (b) one-sided bounds, (c) an
information ratio mapped as DeltaS^2 = IR^2. Counts only: no median, no PES value, no E5 verdict (PR-0.4).

Revised by part 2's result review (2026-12-04; findings and fixes in
reports/2026-12-03_lmu-skill-reevaluation/validation/l1-review-p2/; brief tmp/reeval/briefs/L1P2_EDITOR.md): the
Overtoad's rulings of 2026-12-04T01:35:00Z adopted (a) to (c), so the counts are labelled "as ruled" ((a) and (b) for
PR-5.4's bounds; (c) maps no information ratio, as v1.0) beside the v1.0 text's; the screen is graded per source (the
catalogue's ``screen``, the reading PR-5.2's pass rule gives) and per claim (``screen_per_claim``, recorded where a grade
differs), and determinability.json counts both readings, each with and without the R2 values L1 computed from reported
losses (``computed_from_reported``: PR-2.3's "as reported" read strictly), and Becker and Leschinski's median of six
beside its best of six (decisions E3 and E4); the effect tables' PR-5.4 column says what it counts (C2-13); a fetched
landing page of a thesis is not the report (C2-9); the Q6 stream's two refused fetches are kept out of the review's
counts.

Extended by part 3 (2026-12-07; tmp/reeval/briefs/L1_PART3.md; reports/2026-12-03_lmu-skill-reevaluation/l1/
protocol_part3.md, P3-1 to P3-8): pre-registration v1.1's reading is THE reading. PR-5.2 is read per unit
(``screen_v11``: S1, S2 and S5 per counted specification and claim, S3 and S4 per source; ruling (k2)); PR-2.2's counted
effect is chosen before its unit's screen is read and never replaced by another effect of the source; an R2 against a
zero forecast that ruling (O1) covers is a lower bound, counted apart and never in PES; an R2 computed from reported
losses (ruling (h)) is recomputed by two algebraic forms; PR-5.3's groups identify authors by ORCID or full name
(ruling (l)); a review or survey is discovery only (ruling (m)); PR-2.2's widening applies only to a headline chosen after
the evaluation results (ruling (g)). Part 2's per-source and per-claim readings, with and without the computed R2 values,
are kept beside as records. PRISMA applies part 3's re-screening overlay (tmp/reeval/l1/part3/rescreen.jsonl), counts
D-REVIEW records apart (a record any screen codes D-REVIEW is discovery only) and budget codes apart (by the part whose
query first gave them), maps title-level key aliases before counting kept records never sought, and reads part 3's
full-text, not-retrieved and route-key files (a ``not_assessed`` decision, or a not-retrieved line for a fetched but
unreadable file, is listed with its reason; a version note needs excerpts from another version; part 3's fetch under
one of the Q6 check's raw keys counts for the review); the snowballing rounds gain part 3's. identity_check.json is no longer rewritten (part
3's brief); regrade_part3.json records every changed grade, mapping and cell. ``--out DIR`` writes a trial build
elsewhere.

Revised by part 3's result review (2026-12-08; finding F3-2, archived in
reports/2026-12-03_lmu-skill-reevaluation/validation/l1-review-p3/): PR-2.3's squared correlation keeps its sign
(v1.1 PR-2.3, ruling (a) of 2026-12-04T01:35:00Z) in map_effect's three branches that square one (an IC, a rank IC, a
hit rate through Sheppard's identity), on both paths. No count moves: eligibility never read the sign.
"""

from __future__ import annotations

import importlib.util
import json
import math
import platform
import sys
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
GRID = (1, 2, 3, 5, 10, 21, 42, 63)
IDIO_SHARE = 0.56  # PR-2.3: the target's idiosyncratic share at the pooled design's mean pairwise correlation 0.44
TOL = 1e-12
KINDS = ("own-ticker", "cross-sectional", "market-wide")


def _bisect(func, target: float, lo: float, hi: float) -> float:
    """Root of func(x) = target on [lo, hi] for an increasing func, to machine precision."""
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if func(mid) < target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


# Statistics with none of PR-2.3's forms, and why (checked before the value, so that a refusal gives its PR-2.3 reason
# even where no single number is recorded: the result review's L1F-17).
REFUSALS = {
    "oos_r2_vs_zero": "an R2 against a zero forecast: PR-2.3 maps only an R2 against the historical mean",
    "mean_cs_r2": "a mean of per-date cross-sectional R2 (the mean of IC^2): PR-2.3 maps (mean IC)^2, never the mean of IC^2",
    "hit_rate_selected": "a hit rate on the k extreme selections only, not on all forecasts: Sheppard's identity presumes every forecast",
    "portfolio_return_after_costs": "a portfolio return after costs: none of PR-2.3's forms (an R2 against the historical mean, an IC, a hit rate on every forecast, a single asset's Sharpe-ratio increment over its baseline S)",
    "mse_ratio_vs_har": "a volatility loss ratio: not a return statistic",
    "information_ratio_vs_market": "an information ratio from a time-series regression on the market: not one of PR-2.3's forms as reported; reading it as a Sharpe-ratio increment (DeltaS^2 = IR^2 for the market plus the timing strategy) is put to the orchestrator (the result review's L1F-10), so it is not mapped",
}


def _median(values: list[float]) -> float:
    ordered = sorted(values)
    mid = len(ordered) // 2
    return ordered[mid] if len(ordered) % 2 else 0.5 * (ordered[mid - 1] + ordered[mid])


def h_computed_r2(effect: dict[str, Any]) -> tuple[float, float, dict[str, Any]]:
    """Part 3 (ruling (h); P3-3): the R2 against the historical mean computed from the reported losses, by two algebraic
    forms -- for MSEs 1 - m/b and (b - m)/b; for RMSEs 1 - (r/r0)^2 and 2d/r0 - (d/r0)^2 with d = r0 - r -- and, for a
    median effect, the median over the specifications. Returns (form 1, form 2, the per-specification values)."""
    arith = effect["h_arithmetic"]
    first, second, per_spec = [], [], {}
    if arith.get("loss") == "MSE" and isinstance(arith.get("models"), dict):
        base = float(arith["mean"])
        for name, mse in arith["models"].items():
            one, two = 1.0 - float(mse) / base, (base - float(mse)) / base
            first.append(one)
            second.append(two)
            per_spec[name] = one
    elif arith.get("loss") in ("MSE", "SSE", "RMSE") and isinstance(arith.get("model"), (int, float)) and isinstance(arith.get("mean"), (int, float)):
        # One specification (part 3's conventions): the model's and the historical mean's losses on the same rows.
        m, b = float(arith["model"]), float(arith["mean"])
        if arith["loss"] == "RMSE":
            one, two = 1.0 - (m / b) ** 2, (b * b - m * m) / (b * b)
        else:
            one, two = 1.0 - m / b, (b - m) / b
        return one, two, {"per_specification": {"single": one}, "n": 1, "statistic": "single"}
    elif arith.get("loss") == "RMSE":
        for row in effect.get("per_specification", []):
            r, d = float(row["oos_rmse"]), float(row["delta_rmse"])
            r0 = r + d
            one, two = 1.0 - (r / r0) ** 2, 2.0 * d / r0 - (d / r0) ** 2
            first.append(one)
            second.append(two)
            per_spec[row["spec"]] = one
    else:
        raise SystemExit(f"(h) arithmetic of {effect['id']} has no form the build reads")
    if not first:
        raise SystemExit(f"(h) arithmetic of {effect['id']} has no specification")
    if arith.get("statistic", "median") == "median":
        return _median(first), _median(second), {"per_specification": per_spec, "n": len(first), "statistic": "median"}
    return first[0], second[0], {"per_specification": per_spec, "n": len(first), "statistic": "single"}


def map_effect(effect: dict[str, Any]) -> dict[str, Any]:
    """PR-2.3: the R2 of a return target a reported statistic maps to, by two paths, or the reason it does not map."""
    metric, value = effect.get("metric"), effect.get("value")
    out: dict[str, Any] = {"mapped": False, "kind": None}
    # Part 3 (v1.1's PR-2.3, ruling (O1); protocol_part3.md P3-4): an R2 against a zero forecast, where the source
    # reports the historical mean as the worse benchmark on the same rows, is a LOWER BOUND, never a value.
    if metric == "oos_r2_vs_zero" and effect.get("o1_lower_bound") is True and value is not None:
        out.update(bound="lower", lower_bound_r2=value, kind="FITTED", assumption="(O1): an R2 against a zero forecast where the source reports the historical mean as the worse benchmark on the same rows: a lower bound on the R2 against the historical mean, never a value (v1.1 PR-2.3; P3-4)", reason="a lower bound (O1), not a value: never in PES's median or an upper-bound condition")
        return out
    if metric == "oos_r2_vs_zero" and effect.get("o1_lower_bound") is False:
        out["reason"] = "an R2 against a zero forecast without the source's report that the historical mean is the worse benchmark on the same rows: not mapped (v1.1 PR-2.3, ruling (O1); P3-4: " + str(effect.get("o1_basis", ""))[:200] + ")"
        return out
    if metric in REFUSALS:
        out["reason"] = REFUSALS[metric]
        return out
    if metric == "other_unmapped":
        out["reason"] = effect.get("unmapped_reason") or "a statistic with none of PR-2.3's forms (reason not recorded)"
        return out
    if metric == "cer_gain":
        if None in (effect.get("gamma"), effect.get("delta_cer"), effect.get("baseline_sharpe")):
            out["reason"] = "a certainty-equivalent gain maps only with the source's gamma and a baseline Sharpe ratio at the effect's horizon (PR-2.3)"
            return out
        s, ds2 = effect["baseline_sharpe"], 2.0 * effect["gamma"] * effect["delta_cer"]
        # The identity DeltaS2 = R2 (1 + S^2)/(1 - R2) solved for R2 holds for a negative DeltaS2 too (R2 < 0); the
        # second path bisects the forward relation over R2 in (-1, 1).
        r2 = ds2 / (1.0 + s**2 + ds2)
        out.update(mapped=True, r2=r2, r2_check=_bisect(lambda x: (s**2 + x) / (1.0 - x) - s**2, ds2, -1.0 + 1e-12, 1.0 - 1e-15), kind="FITTED", assumption=f"PR-2.3 utility branch: Delta(S^2) = 2 gamma Delta(CER) with gamma {effect['gamma']}, then the PR-2.1 identity")
        if abs(out["r2"] - out["r2_check"]) > TOL:
            raise SystemExit(f"mapping paths disagree for {effect['id']}: {out['r2']} vs {out['r2_check']}")
        return out
    if value is None:
        out["reason"] = "no numeric value"
        return out
    if metric == "oos_r2_vs_hist_mean" and effect.get("h_arithmetic"):
        # Part 3 (v1.1's PR-2.3, ruling (h); P3-3): an R2 computed exactly from the reported losses, recomputed here by
        # two forms and checked against the recorded value (to the recorded value's own rounding).
        r2, r2_check, detail = h_computed_r2(effect)
        if abs(r2 - value) > 5e-6:
            raise SystemExit(f"(h) recomputation disagrees with the recorded value for {effect['id']}: {r2} vs {value}")
        out.update(mapped=True, r2=r2, r2_check=r2_check, value_recorded=value, kind="FITTED", assumption="(h): computed exactly from the MSEs (or RMSEs) the source reports for the model and the historical mean on the same rows (v1.1 PR-2.3; P3-3)", h_recomputed=detail)
    elif metric == "oos_r2_vs_hist_mean":
        out.update(mapped=True, r2=value, r2_check=value, kind="FITTED", assumption="out-of-sample R2 against the historical mean, as reported")
    elif metric in ("pearson_ic", "mean_cs_pearson_ic"):
        # v1.1 PR-2.3, ruling (a) of 2026-12-04T01:35:00Z: the square takes the correlation's sign (result review, lane F3).
        r2 = math.copysign(value**2, value)
        out.update(mapped=True, r2=r2, r2_check=math.copysign(_bisect(math.sqrt, abs(value), 0.0, 1.0), value), kind="FITTED", assumption="rho |rho| (rho^2 with rho's sign)" + ("; (mean IC)^2 is the R2 of the cross-sectionally demeaned target" if metric.startswith("mean_cs") else ""))
    elif metric in ("rank_ic", "mean_cs_rank_ic"):
        rho = 2.0 * math.sin(math.pi * value / 6.0)
        rho_check = _bisect(lambda r: (6.0 / math.pi) * math.asin(r / 2.0), value, -1.0, 1.0)
        out.update(mapped=True, r2=math.copysign(rho**2, rho), r2_check=math.copysign(rho_check**2, rho_check), rho=rho, kind="FITTED", assumption="bivariate normal: rho = 2 sin(pi rho_s / 6), squared with its sign")
    elif metric in ("hit_rate_zero_mean", "hit_rate_with_p0"):
        p = value - effect["p0"] + 0.5 if metric == "hit_rate_with_p0" else value
        rho = math.sin(math.pi * (p - 0.5))
        rho_check = _bisect(lambda r: 0.5 + math.asin(r) / math.pi, p, -1.0, 1.0)
        out.update(mapped=True, r2=math.copysign(rho**2, rho), r2_check=math.copysign(rho_check**2, rho_check), rho=rho, kind="FITTED", assumption="Sheppard (bivariate normal): rho = sin(pi (p - 1/2)), squared with its sign" + (f"; p - p0 + 1/2 with p0 = {effect['p0']}" if metric == "hit_rate_with_p0" else ""))
    elif metric == "sharpe_increment":
        s, ds2 = effect["baseline_sharpe"], effect["delta_s2"]
        r2 = ds2 / (1.0 + s**2 + ds2)
        out.update(mapped=True, r2=r2, r2_check=_bisect(lambda x: (s**2 + x) / (1.0 - x) - s**2, ds2, 0.0, 1.0 - 1e-15), kind="FITTED", assumption="Campbell-Thompson: DeltaS2 = R2 (1 + S^2)/(1 - R2)")
    else:
        out["reason"] = f"metric {metric!r} has no PR-2.3 form"
        return out
    if abs(out["r2"] - out["r2_check"]) > TOL:
        raise SystemExit(f"mapping paths disagree for {effect['id']}: {out['r2']} vs {out['r2_check']}")
    if metric.startswith("mean_cs") or "cross-sectional" in effect.get("kinds", []) and metric.startswith("hit_rate"):
        out["r2_raw_return_equivalent"] = out["r2"] * IDIO_SHARE
    return out


def class_at(effect: dict[str, Any], h: int) -> int | None:
    """PR-2.2's setting class of an effect at grid horizon h (None: beyond factor 4, catalogued but not used)."""
    big_h = effect["horizon_sessions"]
    r = max(big_h / h, h / big_h)
    universe = effect["universe_type"]
    start, end = effect["period"]
    overlaps = end >= 2005 and start <= 2026
    individual = universe in ("us_large_cap_stocks", "us_all_stocks", "dev_large_cap_stocks", "other_stocks")
    if universe == "us_large_cap_stocks" and r <= 2 and overlaps:
        return 0
    if universe in ("us_all_stocks", "dev_large_cap_stocks") and r <= 2:
        return 1
    if (universe in ("us_index", "index", "portfolio") and r <= 2) or (individual and r <= 4):
        return 2
    if r <= 4:
        return 3
    return None


def screen_result(screen: dict[str, Any] | None) -> str:
    """PR-5.2: PASS when S1 and S2 are PASS, no grade is FAIL and at most one is UNCLEAR."""
    if not screen:
        return "NOT SCREENED"
    grades = {k: v.get("grade") for k, v in screen.items()}
    if any(g == "FAIL" for g in grades.values()):
        return "FAIL"
    if grades.get("S1") != "PASS" or grades.get("S2") != "PASS":
        return "FAIL (S1 or S2 not PASS)"
    if sum(1 for g in grades.values() if g == "UNCLEAR") > 1:
        return "FAIL (more than one UNCLEAR)"
    return "PASS"


def screen_v11_results(src: dict[str, Any]) -> None:
    """Part 3: v1.1's PR-5.2 per unit (protocol_part3.md P3-1): each unit's S1, S2 and S5 with the source's S3 and S4,
    the pass rule applied to those five. Sets each effect's ``screen_v11_result`` (its unit's) and the source's
    ``screen_v11_units`` and ``screen_result`` (a summary). A review or survey is discovery only (P3-7)."""
    screen = src.get("screen_v11")
    if src.get("discovery_only"):
        src["screen_v11_units"], src["screen_result"] = {}, "DISCOVERY ONLY"
        for effect in src.get("effects", []):
            effect["screen_v11_result"] = "DISCOVERY ONLY"
        return
    if not screen:
        src["screen_v11_units"], src["screen_result"] = {}, "NOT SCREENED"
        for effect in src.get("effects", []):
            effect["screen_v11_result"] = "NOT SCREENED"
        return
    results = {}
    for unit in screen.get("units", []):
        grades = {"S1": unit["S1"], "S2": unit["S2"], "S3": screen["S3"], "S4": screen["S4"], "S5": unit["S5"]}
        results[unit["id"]] = screen_result(grades)
    src["screen_v11_units"] = results
    by_effect = {e: results[u["id"]] for u in screen.get("units", []) for e in u.get("effects", [])}
    for effect in src.get("effects", []):
        effect["screen_v11_result"] = by_effect.get(effect["id"], "NOT SCREENED (in no unit)")
    passing = sorted(u for u, r in results.items() if r == "PASS")
    if passing and len(passing) == len(results):
        src["screen_result"] = "PASS"
    elif not passing:
        src["screen_result"] = "FAIL"
    else:
        src["screen_result"] = "MIXED: " + "; ".join(f"{u} {r}" for u, r in sorted(results.items()))


def _fold(text: str) -> str:
    import unicodedata

    return "".join(ch for ch in unicodedata.normalize("NFKD", text or "") if not unicodedata.combining(ch)).lower().strip()


def identity_records(src: dict[str, Any]) -> list[dict[str, Any]]:
    """Part 3 (ruling (l); P3-6): a source's authors as identities -- ORCID where recorded, else family and first given
    name; a source without recorded authors falls back to its family names (the conservative reading: a shared family
    name links)."""
    out = []
    for a in src.get("authors") or []:
        name = (a.get("name") or "").split()
        family = a.get("family") or (name[-1] if name else "")
        given = (a.get("given") or " ".join(name[:-1])).replace(".", " ").split()
        out.append({"family": _fold(family), "given": _fold(given[0]) if given else "", "orcid": a.get("orcid") or None})
    if out:
        return out
    for x in src.get("author_group", []):
        family, given = x, ""
        if "(" in x:
            family, given = x.split("(", 1)[0], x.split("(", 1)[1].rstrip(")")
        elif "," in x:
            family, given = x.split(",", 1)
        out.append({"family": _fold(family), "given": _fold(given.replace(".", " ").split()[0]) if given.strip() else "", "orcid": None})
    return out


def same_person(a: dict[str, Any], b: dict[str, Any]) -> bool:
    """P3-6: equal ORCIDs are one person, two different ORCIDs two; otherwise the full names (family and first given
    name; a middle name ignored) decide, and a missing or initial-only given name is resolved conservatively (the same
    person as any author with that family name and a compatible initial)."""
    if a["orcid"] and b["orcid"]:
        return a["orcid"] == b["orcid"]
    if a["family"] != b["family"]:
        return False
    if not a["given"] or not b["given"]:
        return True
    if len(a["given"]) == 1 or len(b["given"]) == 1:
        return a["given"][0] == b["given"][0]
    return a["given"] == b["given"]


def independent_groups_v11(sources: list[dict[str, Any]]) -> int:
    """PR-5.3 under ruling (l): connected components of 'shares an author', authors identified by P3-6."""
    parent = list(range(len(sources)))
    people = [identity_records(s) for s in sources]

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i in range(len(sources)):
        for j in range(i + 1, len(sources)):
            if any(same_person(a, b) for a in people[i] for b in people[j]):
                parent[find(i)] = find(j)
    return len({find(i) for i in range(len(sources))})


def independent_groups(sources: list[dict[str, Any]]) -> int:
    """Connected components of 'shares an author' (PR-5.3): the number of independent author groups."""
    parent = list(range(len(sources)))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i, a in enumerate(sources):
        for j in range(i + 1, len(sources)):
            if set(C.norm_name(x) for x in a["author_group"]) & set(C.norm_name(x) for x in sources[j]["author_group"]):
                parent[find(i)] = find(j)
    return len({find(i) for i in range(len(sources))})


def build_catalogue(prereg: dict[str, str]) -> dict[str, Any]:
    sources = []
    for path in sorted((C.L1_TMP / "cat").glob("*.json")):
        src = json.loads(path.read_text(encoding="utf-8"))
        meta = json.loads((C.RAW / src["raw_key"] / "meta.json").read_text(encoding="utf-8"))
        src["raw_sha256"] = meta["sha256"]
        src["raw_source_url"] = meta.get("url")
        src["raw_fetched_utc"] = meta.get("utc")
        src["text_sha256"] = meta.get("text_sha256")
        # Part 2's two readings, kept as records (part 3 moved the per-source grades to screen_part2_per_source):
        # Decision E3 (part 2's result review): the per-claim reading's grades, where they differ, override the
        # per-source ones; a source without screen_per_claim has the same result under both readings.
        part2 = src.get("screen_part2_per_source") or src.get("screen")
        absent = "NOT IN PART 2'S CATALOG" if src.get("part") == 3 else "NOT SCREENED"
        src["screen_result_part2_per_source"] = screen_result(part2) if part2 else absent
        if part2:
            merged = dict(part2) | (src.get("screen_per_claim") or {}).get("grades", {})
            src["screen_result_part2_per_claim"] = screen_result(merged)
        else:
            src["screen_result_part2_per_claim"] = absent
        # Part 3: v1.1's PR-5.2, per unit (protocol_part3.md P3-1): THE reading. screen_result is its summary.
        screen_v11_results(src)
        src["screen_result_per_claim"] = src["screen_result_part2_per_claim"]
        for effect in src.get("effects", []):
            effect["mapping"] = map_effect(effect)
            if "volatility" in effect.get("kinds", []):
                effect["classes"] = {}
                continue
            effect["classes"] = {str(h): class_at(effect, h) for h in GRID}
        sources.append(src)
    return {"prereg": prereg, "utc": C.utc_now(), "grid": list(GRID), "idiosyncratic_share": IDIO_SHARE, "n_sources": len(sources), "sources": sources}


def counted_effect(src: dict[str, Any], h: int, kind: str, override: dict[str, str] | None = None) -> tuple[list[dict[str, Any]], str | None]:
    """PR-2.2's "one effect per source per (h, k)": a source's effects defined at (h, kind), and the id of the one that
    counts -- a mapped effect before an unmapped one, then the headline, then the nearest class, then catalogue order
    (the result review's L1C-11). ``override`` (source key -> effect id) counts another effect of a source instead: the
    part-2 review's alternative reading of a source's headline (decision E4)."""
    cands = [e for e in src.get("effects", []) if e.get("classes", {}).get(str(h)) is not None and kind in e.get("kinds", [])]
    if not cands:
        return [], None
    wanted = (override or {}).get(src["key"])
    if wanted is not None and any(e["id"] == wanted for e in cands):
        return cands, wanted
    # Part 3 (P3-1, P3-4): a value mapped by PR-2.3, then a (O1) lower bound, then the headline, then the nearest class.
    order = sorted(range(len(cands)), key=lambda i: (not cands[i]["mapping"]["mapped"], cands[i]["mapping"].get("bound") != "lower", not cands[i].get("headline", False), cands[i]["classes"][str(h)], i))
    return cands, cands[order[0]]["id"]


def effects_tables(cat: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    """The mapped return effects by (h, kind, class), and the PR-5.4 evidence per (u, h); markdown and JSON."""
    rows, e5 = [], {}
    lines = [
        "# L1 effect tables (generated by util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py)",
        "",
        f"Pre-registration {cat['prereg']['version']} sha256 `{cat['prereg']['sha256']}`.",
        "",
        "## Return effects by grid horizon, signal kind and setting class (PR-2.2 inputs)",
        "",
        "PR-2.2 admits one effect per source per (h, kind): where a source has several, the one marked \"yes\" counts (a value mapped by PR-2.3 first, then an (O1) lower bound, then the headline, then the nearest class), chosen before its screen is read (protocol_part3.md P3-1); the others are listed, not counted. The screen column gives the effect's v1.1 result (its unit), part 2's two readings beside as records.",
        "",
        "| h | kind | class | effect | source | screen (v1.1; part 2's readings as records) | metric | reported | mapped R2 (kind) | raw-return equivalent | counts |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    counted: dict[tuple[int, str, str], str] = {}
    for h in GRID:
        for kind in KINDS:
            for src in cat["sources"]:
                cands, chosen = counted_effect(src, h, kind)
                if chosen is not None:
                    counted[(h, kind, src["key"])] = chosen
                for eff in cands:
                    cls = eff["classes"][str(h)]
                    m = eff["mapping"]
                    mapped = f"{m['r2']:.6f} ({m['kind']})" if m["mapped"] else (f"lower bound {m['lower_bound_r2']:.6f} ({m['kind']}; O1: never a value)" if m.get("bound") == "lower" else f"not mapped: {m['reason']}")
                    raw_eq = f"{m['r2_raw_return_equivalent']:.6f}" if m.get("r2_raw_return_equivalent") is not None else "-"
                    counts = "yes" if eff["id"] == chosen else f"no ({chosen} counts)"
                    # Part 3: the effect's v1.1 unit result (THE reading), part 2's two readings beside as records.
                    screen = f"{eff.get('screen_v11_result')} (part 2, records: per source {src['screen_result_part2_per_source']}; per claim {src['screen_result_part2_per_claim']})"
                    rows.append({"h": h, "kind": kind, "class": cls, "effect": eff["id"], "source": src["key"], "screen_v11": eff.get("screen_v11_result"), "screen_part2_per_source": src["screen_result_part2_per_source"], "screen_part2_per_claim": src["screen_result_part2_per_claim"], "mapped": m, "counts": eff["id"] == chosen, "computed_from_reported": bool(eff.get("computed_from_reported"))})
                    lines.append(f"| {h} | {kind} | {cls} | {eff['id']} | {src['key']} | {screen} | {eff['metric']} | {eff['value_text']} | {mapped} | {raw_eq} | {counts} |")
    lines += [
        "",
        "## Evidence PR-5.4 needs per use case and horizon (E5 concerns return targets; the same evidence serves U1 and U2)",
        "",
        "Eligible = passes RQ9's screen as v1.1's PR-5.2 grades it (the effect's own unit: S1, S2 and S5 per unit, S3 and S4 per source; protocol_part3.md P3-1), maps to a VALUE by PR-2.3 (an (O1) lower bound is listed apart), setting class 0 or 1 at h, and is the effect PR-2.2's one effect per source per (h, kind) counts. Independent author groups follow ruling (l) (P3-6). No verdict is computed here: the counts only (PR-0.4); the bounds and their widening are in the Determinability section.",
        "",
        "| h | eligible effects (class 0 or 1, values) | independent author groups | (O1) lower bounds (class 0 or 1), apart | note |",
        "| --- | --- | --- | --- | --- |",
    ]
    for h in GRID:
        eligible, bounds, seen_ids = [], [], set()
        for src in cat["sources"]:
            if src.get("q6_check") or src.get("discovery_only"):
                continue
            for eff in src.get("effects", []):
                cls = eff.get("classes", {}).get(str(h))
                is_counted = any(counted.get((h, kind, src["key"])) == eff["id"] for kind in eff.get("kinds", []))
                if cls in (0, 1) and eff.get("screen_v11_result") == "PASS" and is_counted and eff["id"] not in seen_ids:
                    seen_ids.add(eff["id"])
                    if eff["mapping"]["mapped"]:
                        eligible.append((src, eff))
                    elif eff["mapping"].get("bound") == "lower":
                        bounds.append((src, eff))
        groups = independent_groups_v11(list({s["key"]: s for s, _ in eligible}.values())) if eligible else 0
        names = ", ".join(f"{e['id']} (R2 {e['mapping']['r2']:.5f}, class {e['classes'][str(h)]})" for _, e in eligible) or "none"
        bound_names = ", ".join(f"{e['id']} (lower bound {e['mapping']['lower_bound_r2']:.5f}, class {e['classes'][str(h)]})" for _, e in bounds) or "none"
        note = "no eligible value on this catalog (a count)" if not eligible else ("fewer than two independent author groups (PR-5.4's two-group precondition unmet: a count, not a verdict)" if groups < 2 else "two or more independent author groups (a count; no verdict: PR-0.4)")
        e5[str(h)] = {"eligible": [e["id"] for _, e in eligible], "independent_groups": groups, "o1_bounds_apart": [e["id"] for _, e in bounds], "note": note}
        lines.append(f"| {h} | {names} | {groups} | {bound_names} | {note} |")
    return "\n".join(lines) + "\n", {"rows": rows, "e5_evidence": e5}


Z_TWO, Z_ONE = 1.959963984540054, 1.6448536269514722
# PR-2.3's branches that square a correlation (an IC, or a hit rate through Sheppard's identity).
SQUARED_METRICS = ("pearson_ic", "mean_cs_pearson_ic", "rank_ic", "mean_cs_rank_ic", "hit_rate_zero_mean", "hit_rate_with_p0")
# A reported test of another null never yields PR-5.4's bound (PR-5.4: "never a nested-model test's t").
OTHER_NULL_MARKERS = ("nested", "clark", "msfe", "mspe", "one model against another", "model against model")
# PR-2.2: "A headline chosen among several specifications enters PR-5.4's REFUTED condition only with its bounds
# widened by Bonferroni over the number of specifications". Per mapped class-0 or class-1 headline effect, the k used and
# why (decided from each entry's headline_reason before the counts were read; an effect not listed is widened by its
# numeric n_specs when it is a headline).
BONFERRONI = {
    "bl-logit-hr-d": (6, "the best of six classifiers by the out-of-sample hit rate (headline_reason): widened over 6"),
    "dk-layafin-ic-id": (1, "the pre-registered primary instrument, fixed on validation data before the blinded test: not chosen among the test's results, so not widened"),
}


def _z(two_sided: bool, k: int) -> float:
    from statistics import NormalDist

    return NormalDist().inv_cdf(1.0 - (0.025 if two_sided else 0.05) / max(k, 1))


def same_statistic_t(effect: dict[str, Any]) -> tuple[float | None, str]:
    """The t (or a lower bound on it) of the effect's own statistic against its null, as the source reports it; None
    with the reason where none is reported or the test is of another null."""
    u = effect.get("uncertainty") or {}
    tested = str(u.get("statistic_tested", "")).lower()
    if any(m in tested for m in OTHER_NULL_MARKERS):
        return None, "the reported test is of another null (nested-model or model-against-model)"
    if isinstance(u.get("t"), (int, float)):
        return float(u["t"]), "t of the same statistic, as reported"
    if isinstance(u.get("p_upper"), (int, float)) and str(u.get("sidedness", "")).startswith("one"):
        from statistics import NormalDist

        return NormalDist().inv_cdf(1.0 - float(u["p_upper"])), f"a one-sided p below {u['p_upper']}: t at least this"
    return None, "no standard error, t or interval of the same statistic reported"


def _direction(effect: dict[str, Any]) -> float:
    """The sign the effect's statistic has before PR-2.3 squares it (candidate (a) keeps it)."""
    value = effect.get("value") or 0.0
    if effect.get("metric") == "hit_rate_with_p0":
        return value - effect["p0"]
    if str(effect.get("metric", "")).startswith("hit_rate"):
        return value - 0.5
    if effect.get("metric") == "cer_gain":
        return effect.get("delta_cer") or 0.0
    if effect.get("metric") == "sharpe_increment":
        return effect.get("delta_s2") or 0.0
    return value


def _mapped_under(effect: dict[str, Any], convention: str) -> bool:
    """Whether PR-2.3 maps the effect under the v1.0 text (which ruling (c) of 2026-12-04 keeps: information ratios are
    not mapped), or under (c)'s unadopted alternative (an information ratio against the market read as
    DeltaS^2 = IR^2), kept only to show that it would add no eligible effect."""
    if effect["mapping"]["mapped"]:
        return True
    return convention == "c" and effect.get("metric") == "information_ratio_vs_market" and effect.get("value") is not None


# Decisions E3 and E4 (part 2's result review): the screen's two readings, and whether an R2 L1 computed from reported
# losses enters (PR-2.3's "as reported" read loosely, the line's item (h), or strictly).
READINGS = {
    "per_source": "PR-5.2 graded per source (the catalogue's screen): the reading its pass rule gives ('A source ... passes'); applied to every source",
    "per_claim": "S1 and S5 graded per counted claim and S2 per specification (screen_per_claim where a grade differs): the post hoc alternative put to the Overtoad",
}
SCENARIOS = (("per_source", True), ("per_source", False), ("per_claim", True), ("per_claim", False))
# Decision E4: Becker and Leschinski name the logistic regression their best performer after reading the 2004-2017 hit
# rates and carry it to their trading section; PR-2.2's text treats such a best of several as a headline chosen among
# several (Bonferroni-widened for REFUTED). The alternative reading, that the source names no headline, counts the median
# of its six classifiers instead.
HEADLINE_ALTERNATIVE = {"becker2018": "bl-median6-hr-d"}


def _eligible(src: dict[str, Any], effect: dict[str, Any], h: int, convention: str, reading: str = "per_source", computed: bool = True) -> int | None:
    """PR-2.2 eligibility at h: screened PASS under the reading, mapped (under the convention), not an R2 L1 computed
    from reported losses when those are left out, a class at h. Returns the class."""
    cls = (effect.get("classes") or {}).get(str(h))
    # Part 3: "v1.1" reads the effect's own unit (P3-1); part 2's two readings read its records.
    result = {"v1.1": effect.get("screen_v11_result"), "per_source": src["screen_result_part2_per_source"]}.get(reading, src["screen_result_part2_per_claim"])
    if cls is None or result != "PASS" or src.get("q6_check") or src.get("discovery_only") or not _mapped_under(effect, convention):
        return None
    if not computed and effect.get("computed_from_reported"):
        return None
    return cls


def _pes(cat: dict[str, Any], h: int, kind: str, reading: str, computed: bool, convention: str = "v1.0") -> dict[str, Any]:
    """PR-2.2's pooling at (h, kind): the nearest class holding three eligible effects (one per source) from two
    independent author groups, or UNDETERMINED with the counts reached at class 3."""
    per_source: dict[str, tuple[int, dict[str, Any]]] = {}
    for src in cat["sources"]:
        cands = [(cls, e) for e in src.get("effects", []) if kind in e.get("kinds", []) for cls in [_eligible(src, e, h, convention, reading, computed)] if cls is not None]
        if cands:
            cands.sort(key=lambda ce: (not ce[1].get("headline", False), ce[0]))
            per_source[src["key"]] = (cands[0][0], src)
    found = None
    for c in range(4):
        pool = [s for cls, s in per_source.values() if cls <= c]
        if len(pool) >= 3 and independent_groups(pool) >= 2:
            found = {"class": c, "effects": len(pool), "groups": independent_groups(pool)}
            break
    pool3 = [s for _, s in per_source.values()]
    row = found or {"class": None, "effects": len(pool3), "groups": independent_groups(pool3) if pool3 else 0, "state": "UNDETERMINED"}
    row["sources"] = sorted(per_source)
    return row


def _pr54(cat: dict[str, Any], h: int, reading: str, computed: bool, override: dict[str, str] | None = None) -> dict[str, Any]:
    """PR-5.4's evidence at h: the eligible class-0 or class-1 effects, one per source per (h, kind), their independent
    author groups, and how many have a 95% lower bound above 0 under v1.0 (two-sided, squared), (a) signed, (b)
    one-sided and (a)+(b), the last as ruled; each also Bonferroni-widened for a headline chosen among several."""
    chosen: dict[str, tuple[dict[str, Any], dict[str, Any]]] = {}
    for src in cat["sources"]:
        for kind in KINDS:
            cands, counted_id = counted_effect(src, h, kind, override)
            for e in cands:
                if e["id"] == counted_id and _eligible(src, e, h, "v1.0", reading, computed) in (0, 1):
                    chosen[e["id"]] = (src, e)
    items = list(chosen.values())
    groups = independent_groups([s for s, _ in {s["key"]: (s, e) for s, e in items}.values()]) if items else 0
    counts = {k: 0 for k in ("v1.0", "a", "b", "ab", "v1.0_bonf", "a_bonf", "b_bonf", "ab_bonf")}
    detail, bounds, negative = [], 0, 0
    for s, e in items:
        t, why = same_statistic_t(e)
        k = BONFERRONI.get(e["id"], (None, ""))[0]
        if k is None:
            k = e["n_specs"] if e.get("headline") and isinstance(e.get("n_specs"), int) else 1
        sign = _direction(e)
        negative += sign < 0
        rec = {"effect": e["id"], "source": s["key"], "class": e["classes"][str(h)], "computed_from_reported": bool(e.get("computed_from_reported")), "t_same_statistic": t, "t_reason": why, "bonferroni_k": k, "bonferroni_reason": BONFERRONI.get(e["id"], (None, "headline among numeric n_specs" if k > 1 else "not a headline chosen among several"))[1], "sign_before_squaring": "negative" if sign < 0 else "positive or zero"}
        if t is not None:
            bounds += 1
            signed_t = t if sign >= 0 else -abs(t)
            squared = e["metric"] in SQUARED_METRICS
            flags = {}
            for suffix, kk in (("", 1), ("_bonf", k)):
                for two in (True, False):
                    z = _z(two, kk)
                    # v1.0 squares a correlation, so either sign clears 0 once |t| does; (a) keeps the sign.
                    name_v, name_a = ("v1.0" if two else "b") + suffix, ("a" if two else "ab") + suffix
                    flags[name_v] = bool((abs(t) > z) if squared else (signed_t > z))
                    flags[name_a] = bool(signed_t > z)
            for name, flag in flags.items():
                counts[name] += flag
            rec["lower_bound_above_0"] = flags
        detail.append(rec)
    counts["ruled"], counts["ruled_bonf"] = counts["ab"], counts["ab_bonf"]
    return {"eligible": [d["effect"] for d in detail], "independent_groups": groups, "with_bounds": bounds, "lower_bound_above_0": counts, "negative_before_squaring": negative, "effects": detail}


def _cell(r: dict[str, Any]) -> str:
    return f"class {r['class']} ({r['effects']}, {r['groups']})" if r.get("class") is not None else f"UNDETERMINED ({r['effects']}, {r['groups']})"


def determinability(cat: dict[str, Any]) -> tuple[dict[str, Any], str]:
    """Counts only. Per (h, kind): whether PR-2.2's rule finds a class holding at least three eligible effects (one per
    source) from at least two independent author groups, pooling outward, and the farthest class it needs. Per h (the
    same evidence serves U1 and U2): the eligible class-0 or class-1 effects PR-5.4 would see, their independent author
    groups, and how many have a 95% lower bound above 0, as ruled on 2026-12-04 ((a) signed, (b) one-sided) and under
    the v1.0 text; each under both readings of the screen, with and without the R2 values L1 computed (E3, E4)."""
    scenarios: dict[str, Any] = {}
    c_alternative: dict[str, list[str]] = {}
    for reading, computed in SCENARIOS:
        name = f"{reading}|{'with' if computed else 'without'}_computed"
        pes = {f"{h}|{kind}": _pes(cat, h, kind, reading, computed) for h in GRID for kind in KINDS}
        c_alternative[name] = sorted({e["id"] for src in cat["sources"] for e in src.get("effects", []) for h in GRID if _eligible(src, e, h, "c", reading, computed) is not None and _eligible(src, e, h, "v1.0", reading, computed) is None})
        scenarios[name] = {"reading": reading, "computed_from_reported_included": computed, "pes_by_h_kind": pes, "pr54_by_h": {str(h): _pr54(cat, h, reading, computed) for h in GRID}}
    for computed in (True, False):
        name = f"per_claim|{'with' if computed else 'without'}_computed|becker_median"
        scenarios[name] = {"reading": "per_claim", "computed_from_reported_included": computed, "headline_alternative": HEADLINE_ALTERNATIVE, "pr54_by_h": {str(h): _pr54(cat, h, "per_claim", computed, HEADLINE_ALTERNATIVE) for h in GRID}}
    order = [f"{r}|{'with' if c else 'without'}_computed" for r, c in SCENARIOS]
    lines = ["", "## Determinability (counts only: no median, no PES value, no E5 verdict; PR-0.4)", "", "PES_h,k: the nearest class at which PR-2.2's pooling holds three eligible effects (one per source) from two independent author groups, or UNDETERMINED with the counts reached at class 3 (each cell: the class or state, then effects and independent author groups). As ruled on 2026-12-04, (a) a signed mapping and (b) one-sided bounds change no eligibility and (c) maps no information ratio, as the v1.0 text does not, so PES's eligibility is the v1.0 text's. Columns: the screen read per source (the catalogue's grades: PR-5.2's pass rule grades a source) or per claim (S1 and S5 per counted claim, S2 per specification: screen_per_claim), each with and without the R2 values L1 computed from reported losses (PR-2.3's 'as reported' read loosely or strictly).", "", "| h | kind | per source, computed R2 in | per source, computed R2 out | per claim, computed R2 in | per claim, computed R2 out |", "| --- | --- | --- | --- | --- | --- |"]
    for h in GRID:
        for kind in KINDS:
            lines.append(f"| {h} | {kind} | " + " | ".join(_cell(scenarios[n]["pes_by_h_kind"][f"{h}|{kind}"]) for n in order) + " |")
    lines += ["", "(c)'s unadopted alternative (an information ratio mapped as DeltaS^2 = IR^2) would make eligible: " + "; ".join(f"{n}: {', '.join(v) or 'none'}" for n, v in c_alternative.items()) + ".", "", "PR-5.4 per h (U1 and U2 see the same evidence): eligible screened mapped effects in classes 0 or 1, one per source per (h, kind); independent author groups; the effects with a usable t of the same statistic ('bounds'); and how many have a 95% lower bound above 0 as ruled ((a) signed, (b) one-sided) and under the v1.0 text (two-sided; PR-2.3 squares a correlation, so a significant effect of either sign clears 0), each also with PR-2.2's Bonferroni widening of a headline chosen among several specifications. The two becker_median scenarios count Becker and Leschinski's median of six classifiers instead of its best of six (decision E4).", "", "| scenario | h | eligible (ids) | groups | bounds | LB>0 as ruled | LB>0 v1.0 | as ruled, widened | v1.0, widened | negative before squaring |", "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for name, sc in scenarios.items():
        for h in GRID:
            r = sc["pr54_by_h"][str(h)]
            c = r["lower_bound_above_0"]
            lines.append(f"| {name} | {h} | {len(r['eligible'])} ({', '.join(r['eligible']) or 'none'}) | {r['independent_groups']} | {r['with_bounds']} | {c['ruled']} | {c['v1.0']} | {c['ruled_bonf']} | {c['v1.0_bonf']} | {r['negative_before_squaring']} |")
    primary = scenarios["per_source|with_computed"]
    out = {
        "readings": READINGS,
        "rulings": "2026-12-04T01:35:00Z (reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md): (a) signed mapping, (b) one-sided 95% bounds, (c) information ratios not mapped; the v1.0 text's counts are kept beside ('v1.0' keys) as a record",
        "primary_scenario": "per_source|with_computed: the screen as PR-5.2's pass rule reads it, applied to every source, and the line's reading of 'as reported'; every other scenario is reported beside it",
        "scenarios": scenarios, "c_unadopted_alternative_adds": c_alternative,
        "pes_by_h_kind": primary["pes_by_h_kind"], "pr54_by_h": primary["pr54_by_h"], "headline_alternative": HEADLINE_ALTERNATIVE,
        "bonferroni": {k: {"k": v[0], "reason": v[1]} for k, v in BONFERRONI.items()}, "z": {"two_sided": Z_TWO, "one_sided": Z_ONE},
    }
    return out, "\n".join(lines) + "\n"


def _counted_v11(src: dict[str, Any], h: int, kind: str) -> dict[str, Any] | None:
    """Part 3 (P3-1): the effect PR-2.2 counts for a source at (h, kind), chosen BEFORE its screen is read."""
    if src.get("q6_check") or src.get("discovery_only"):
        return None
    cands, chosen = counted_effect(src, h, kind)
    return next((e for e in cands if e["id"] == chosen), None) if chosen else None


def _pes_v11(cat: dict[str, Any], h: int, kind: str) -> dict[str, Any]:
    """PR-2.2 under v1.1 at (h, kind): each source's counted effect, eligible only if it is a VALUE PR-2.3 maps (an (O1)
    bound never enters PES) and its own unit passes the screen (no other effect of the source is substituted); the
    nearest class holding three eligible effects from two independent author groups (ruling (l)), pooling outward."""
    per_source: dict[str, tuple[int, dict[str, Any], dict[str, Any]]] = {}
    left_out: dict[str, str] = {}
    for src in cat["sources"]:
        e = _counted_v11(src, h, kind)
        if e is None:
            continue
        cls = e["classes"][str(h)]
        if not e["mapping"]["mapped"]:
            left_out[src["key"]] = f"{e['id']}: " + ("an (O1) lower bound, never in PES" if e["mapping"].get("bound") == "lower" else "not mapped")
        elif e.get("screen_v11_result") != "PASS":
            left_out[src["key"]] = f"{e['id']}: screen {e.get('screen_v11_result')}"
        else:
            per_source[src["key"]] = (cls, src, e)
    found = None
    for c in range(4):
        pool = [s for cls, s, _ in per_source.values() if cls <= c]
        if len(pool) >= 3 and independent_groups_v11(pool) >= 2:
            found = {"class": c, "effects": len(pool), "groups": independent_groups_v11(pool)}
            break
    pool3 = [s for _, s, _ in per_source.values()]
    row = found or {"class": None, "effects": len(pool3), "groups": independent_groups_v11(pool3) if pool3 else 0, "state": "UNDETERMINED"}
    row["sources"] = sorted(per_source)
    row["counted_effects"] = {k: {"effect": e["id"], "class": cls} for k, (cls, _, e) in sorted(per_source.items())}
    row["counted_but_not_eligible"] = dict(sorted(left_out.items()))
    return row


def _bound_counts(items: list[tuple[dict[str, Any], dict[str, Any]]], h: int) -> dict[str, Any]:
    """PR-5.4's counts on a set of eligible effects: independent groups (ruling (l)), how many carry a t of the same
    statistic, and how many have a one-sided 95% lower bound above 0, signed (rulings (a), (b)), unwidened and widened by
    Bonferroni over k for a headline chosen after the evaluation results were seen (ruling (g); P3-2)."""
    groups = independent_groups_v11(list({s["key"]: s for s, _ in items}.values())) if items else 0
    with_bound, lb, lb_w, detail = 0, 0, 0, []
    for s, e in items:
        t, why = same_statistic_t(e)
        widened = bool(e.get("g_chosen_after_results"))
        k = e.get("bonferroni_k") if widened else 1
        rec = {"effect": e["id"], "source": s["key"], "class": e["classes"][str(h)], "t_same_statistic": t, "t_reason": why, "g_chosen_after_results": widened, "bonferroni_k": k, "g_basis": e.get("g_basis")}
        if t is not None:
            with_bound += 1
            signed_t = t if _direction(e) >= 0 else -abs(t)
            rec["lb_above_0_unwidened"] = bool(signed_t > _z(False, 1))
            rec["lb_above_0_widened"] = bool(signed_t > _z(False, k)) if isinstance(k, int) else None
            lb += rec["lb_above_0_unwidened"]
            lb_w += bool(rec["lb_above_0_widened"])
        detail.append(rec)
    return {"eligible": [d["effect"] for d in detail], "independent_groups": groups, "with_bound_of_same_statistic": with_bound, "lb_above_0_unwidened": lb, "lb_above_0_widened": lb_w, "effects": detail}


def _pr54_v11(cat: dict[str, Any], h: int) -> dict[str, Any]:
    """PR-5.4's evidence at h under v1.1 (counts only): eligible screened class-0 or class-1 VALUES, one per source per
    (h, kind); and, counted apart, the (O1) lower bounds (ruling (O1): they may meet conditions on a lower bound and a
    point estimate, never one on an upper bound)."""
    values: dict[str, tuple[dict[str, Any], dict[str, Any]]] = {}
    bounds: dict[str, tuple[dict[str, Any], dict[str, Any]]] = {}
    for src in cat["sources"]:
        for kind in KINDS:
            e = _counted_v11(src, h, kind)
            if e is None or e["classes"][str(h)] not in (0, 1) or e.get("screen_v11_result") != "PASS":
                continue
            if e["mapping"]["mapped"]:
                values[e["id"]] = (src, e)
            elif e["mapping"].get("bound") == "lower":
                bounds[e["id"]] = (src, e)
    return {"values": _bound_counts(list(values.values()), h), "o1_lower_bounds_apart": _bound_counts(list(bounds.values()), h)}


def determinability_v11(cat: dict[str, Any]) -> tuple[dict[str, Any], str]:
    """Part 3: counts only under v1.1 (THE reading): per (h, kind) PR-2.2's determinability, per h PR-5.4's evidence."""
    pes = {f"{h}|{kind}": _pes_v11(cat, h, kind) for h in GRID for kind in KINDS}
    pr54 = {str(h): _pr54_v11(cat, h) for h in GRID}
    lines = ["", "## Determinability under v1.1 (counts only: no median, no PES value, no E5 verdict; PR-0.4)", "",
             "The reading v1.1 binds: PR-5.2 per unit (S1, S2, S5 per counted specification and claim; S3, S4 per source), (h) computed R2 values in, (O1) bounds never in PES, (g) widening only of a headline chosen after the evaluation results, (l) authors by ORCID or full name (protocol_part3.md P3-1 to P3-6). Each cell: the class at which PR-2.2's pooling holds three eligible effects from two independent author groups, or UNDETERMINED with the effects and groups reached at class 3; then the sources counted.", "",
             "| h | kind | state (effects, groups) | sources counted (effect, class) | counted but not eligible |", "| --- | --- | --- | --- | --- |"]
    for h in GRID:
        for kind in KINDS:
            r = pes[f"{h}|{kind}"]
            counted_txt = "; ".join(f"{k} ({v['effect']}, {v['class']})" for k, v in r["counted_effects"].items()) or "none"
            left = "; ".join(f"{k}: {v}" for k, v in r["counted_but_not_eligible"].items()) or "-"
            lines.append(f"| {h} | {kind} | {_cell(r)} | {counted_txt} | {left} |")
    lines += ["", "PR-5.4 per h under v1.1 (U1 and U2 see the same evidence): eligible screened class-0 or class-1 values, their independent author groups, how many carry a t of the same statistic, and how many of those have a one-sided 95% lower bound above 0, unwidened and as PR-2.2 widens them (k for a headline chosen after the evaluation results); the (O1) lower bounds counted apart.", "",
              "| h | values: eligible (ids) | groups | with a bound | LB>0 unwidened | LB>0 widened | (O1) bounds apart: ids | groups | with a bound | LB>0 unwidened | LB>0 widened |", "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for h in GRID:
        v, b = pr54[str(h)]["values"], pr54[str(h)]["o1_lower_bounds_apart"]
        lines.append(f"| {h} | {len(v['eligible'])} ({', '.join(v['eligible']) or 'none'}) | {v['independent_groups']} | {v['with_bound_of_same_statistic']} | {v['lb_above_0_unwidened']} | {v['lb_above_0_widened']} | {len(b['eligible'])} ({', '.join(b['eligible']) or 'none'}) | {b['independent_groups']} | {b['with_bound_of_same_statistic']} | {b['lb_above_0_unwidened']} | {b['lb_above_0_widened']} |")
    return {"pes_by_h_kind": pes, "pr54_by_h": pr54}, "\n".join(lines) + "\n"


# Part 2 began at this UTC time (tmp/reeval/l1/LOG.md): queries logged from it on are part 2's.
PART2_START = "2026-12-04T00:15:00Z"
# Part 3 began at this UTC time (T0 in tmp/reeval/l1/LOG.md): queries logged from it on are part 3's.
PART3_START = "2026-12-07T22:59:01Z"
# PR-5.6's stopping rule as part 2 left it (the round table is tmp/reeval/l1/part2/C/rounds.json, copied into prisma.json).
STOPPING_RULE_STATE = "NOT MET: the rounds run are in snowballing_rounds; PR-5.6 asks for two consecutive rounds adding no eligible source"
# PR-5.6's stopping rule as part 3 leaves it (protocol_part3.md P3-8; written at integration from the rounds records).
STOPPING_RULE_STATE_P3 = "NOT MET (part 3): see snowballing_rounds.part3 and the L1 note's Part 1.3; PR-5.6 asks for two consecutive complete rounds adding no eligible source"
# Raw keys of part 2's Q6 parameter check that no catalogue entry carries (failed attempts, a summary page, a scan
# without a text layer, a fetched report not used): outside the review's PRISMA counts, listed in q6_values_check.md.
Q6_EXTRA_RAW_KEYS = frozenset({"cz2022", "hagstromer2021", "davolio2002", "bpq2016", "bek2011_landing", "bek2011", "fim2018", "ks1995", "cochrane1999", "bpq2015wp", "abm2005", "abm2005_landing",
                               # part 2's result review (decision E2): two retail-cost sources lane C2 named, both refused (HTTP 403)
                               "dsw2025", "schwarz2025arp"})


# The finance and LMU roots the plan's Part 6 names, with the REPORT key each is counted under (part 2: report keys,
# not raw keys; a route key maps to its report through ROUTE_KEYS, a cataloged raw key to its catalog key).
PLAN_ROOTS = (
    ("Voelker, Kajic and Eliasmith 2019 (the LMU paper)", "lmu2019"), ("Chilkuri and Eliasmith 2021 (the parallel LMU)", "plmu2021"),
    ("Welch and Goyal 2008", "wg2008"), ("Goyal, Welch and Zafirov (the update)", "gwz2024"), ("Campbell and Thompson 2008", "ct2008"),
    ("Rapach, Strauss and Zhou 2010", "rsz2010"), ("Gu, Kelly and Xiu 2020", "gkx2020"), ("Kelly, Malamud and Zhou 2024", "kmz2024"),
    ("Nagel 2025", "nagel2025"), ("McLean and Pontiff 2016", "mp2016"), ("Harvey, Liu and Zhu 2016", "hlz2016"),
    ("Hansen and Lunde 2005", "hl2005"), ("Corsi 2009", "corsi2009"), ("Patton 2011", "patton2011"), ("Clark and West", "cw2005"),
    ("French and Roll 1986", "fr1986"), ("Jegadeesh 1990", "jegadeesh1990"), ("Lehmann 1990", "lehmann1990"), ("the M6 competition", "m6_2023"),
    ("Zeng et al. 2023", "zeng2023"), ("Chronos", "chronos2024"), ("TimesFM", "timesfm2024"),
)
# Part 2's route keys: a second attempt at one report under another raw key (a landing page, another host).
# Part 3 (P3-S2's SUMMARY.txt, item 6c): title-level keys a screen gave a report the catalog or another kept record
# holds under another key; the kept-never-sought count maps them first, so one report is not counted twice.
KEPT_KEY_ALIASES = {"hxz2017": "hxz2020", "fk2017": "fk2018", "cpz2019": "cpz2024"}
ROUTE_KEYS = {
    "acm2023sm": "acm2023", "daul2022_html": "daul2022", "dh2012_orbilu": "dh2012", "gwz2024_oup": "gwz2024",
    "han2021_landing": "han2021", "jegadeesh1990_wiley": "jegadeesh1990", "jkl1994_landing": "jkl1994",
    "jkl1994_sd": "jkl1994", "nrtz2014_smu": "nrtz2014", "rsz_core_13243655": "rsz2010", "tobek2019_landing": "tobek2019",
    "caltech_fr_landing": "fr1986",
    # One record under two keys: part 1 kept the cataloged 2004 paper's OpenAlex record as tsiakas2008 (FT-DUP), and
    # round 2 kept Dangl and Halling (2012) as dangl2012 while B1 sought it as dh2012.
    "tsiakas2008": "tsiakas2004", "dangl2012": "dh2012",
    "gwz2021_sfi_wp_landing": "gwz2024", "gwz2024_serval_landing": "gwz2024", "gwz2024_sfi_landing": "gwz2024",
}
# Fetched files that are not the report they were fetched for (a landing page, a third-party slide summary): they do
# not retrieve it, and its full-text decision records the file, not an assessment of the report.
NOT_THE_REPORT = frozenset({"acm2023", "caltech_fr_landing", "gwz2021_sfi_wp_landing", "gwz2024_serval_landing", "gwz2024_sfi_landing",
                            # part 2's result review (C2-9): a repository landing page, from which the record was judged a PhD thesis
                            "tobek2019_landing"})
# Reports retrieved raw and not catalogued: what is known of each (the result review's L1C-7 and L1C-8); the rest were
# not assessed. None was excluded on merit.
NOT_CATALOGUED_NOTES = {
    "caltech_fr_landing": "a landing page for French and Roll (1986), not the report",
    "llt2026": "an RQ4 setting (daily US stocks) whose statistics do not map as reported (an adjusted R2 with firm and date fixed effects; long-short Sharpe ratios): to be catalogued, not mapped (L1C-8)",
    "gpz2025": "an RQ4 setting (daily US large-cap statistical arbitrage) whose statistic, a portfolio Sharpe ratio, does not map: to be catalogued, not mapped (L1C-8)",
    "zhang2023": "an RQ5 study (neural networks against HAR-type baselines on pooled US stocks), never catalogued (L1C-7)",
    "kilic2026": "an RQ5 study (econometric against ML forecasts of realized volatility), never catalogued (L1C-7)",
    "pollok2025": "an RQ5 study (firm-level daily realized variance against its benchmark), never catalogued (L1C-7)",
    "chronos2024": "a root the plan names (RQ8), retrieved and not catalogued",
    "timesfm2024": "a root the plan names (RQ8), retrieved and not catalogued",
}


def _records(decisions: list[dict[str, Any]]) -> list[int]:
    """Each screening decision's record (the index of the record's first decision): decisions are one record when they
    share identifiers, a normalised title, or the key a kept decision gave them (the result review's L1F-19, L1C-13;
    the line's own identity, identifiers else title, missed five duplicates and joined two keys)."""
    parent = list(range(len(decisions)))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    seen: dict[tuple[str, str], int] = {}
    for i, d in enumerate(decisions):
        labels = [("ids", json.dumps(d["ids"], sort_keys=True) if d["ids"] else "title:" + C.norm_title(d.get("title") or ""))]
        if d.get("title"):
            labels.append(("title", C.norm_title(d["title"])))
        if d["decision"] == "kept" and d.get("key"):
            labels.append(("key", d["key"]))
        for label in labels:
            if label in seen:
                a, b = find(i), find(seen[label])
                parent[max(a, b)] = min(a, b)
            else:
                seen[label] = i
    return [find(i) for i in range(len(decisions))]


def search_log(cat: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """The per-query log, and PRISMA counts with duplicates removed BEFORE screening (the result review's L1F-19,
    L1C-13): a record counts once; it is kept if any of its decisions kept it, otherwise excluded under its first
    decision's reason. The per-query entries keep every decision as made, each repeat of an earlier record flagged."""
    all_queries = [json.loads(x) for x in (C.SEARCH / "queries.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    # Part 2's Q6 parameter searches (tags q6_*) are not the review's searches: they are listed apart, never counted.
    # A tag logged more than once (a query re-run after a rate-limit or HTTP error) counts once: its last logging, the
    # earlier ones kept as attempts. Order is the tag's first appearance.
    by_tag: dict[str, dict[str, Any]] = {}
    for q in all_queries:
        if q["tag"].startswith("q6_"):
            continue
        earlier = by_tag.get(q["tag"])
        by_tag[q["tag"]] = dict(q, earlier_attempts=(earlier.get("earlier_attempts", []) + [{"utc": earlier["utc"], "status": earlier["status"], "n_returned": earlier["n_returned"]}]) if earlier else [])
    queries = list(by_tag.values())
    q6_queries = [{"tag": q["tag"], "engine": q["engine"], "query": q["query"], "utc": q["utc"], "hits_returned": q["n_returned"]} for q in all_queries if q["tag"].startswith("q6_")]
    screens: dict[str, dict[str, Any]] = {}
    decisions: list[dict[str, Any]] = []
    # Part 3: the re-screening overlay (tmp/reeval/l1/part3/rescreen.jsonl; protocol_part3.md P3-7, P3-8): part 2's
    # E-PRIORITY decisions re-screened under the proper codes and its review codes re-coded D-REVIEW. The screen files
    # keep the original decisions; the overlay's last line per (query, hit) replaces the decision here.
    overlay: dict[tuple[str, int], dict[str, Any]] = {}
    for line in _jsonl(C.L1_TMP / "part3" / "rescreen.jsonl"):
        overlay[(line["tag"], int(line["i"]))] = line
    rescreened: dict[str, int] = {}
    for q in queries:
        screen_path = C.SEARCH / f"screen_{q['tag']}.json"
        if screen_path.exists():
            screens[q["tag"]] = json.loads(screen_path.read_text(encoding="utf-8"))
            for d in screens[q["tag"]]["decisions"]:
                over = overlay.get((q["tag"], int(d["i"])))
                if over is None:
                    continue
                d.pop("reason", None)
                d.pop("key", None)
                d.update(over["new"])
                d["rescreened"] = {"by": over["by"], "rule": over["rule"], "old": over["old"]}
                label = f"{over['old'].get('reason') or over['old'].get('decision')} -> {over['new'].get('reason') or 'kept'}"
                rescreened[label] = rescreened.get(label, 0) + 1
            decisions += [dict(d, _tag=q["tag"]) for d in screens[q["tag"]]["decisions"]]
    n_screened_total = sum(s["n_screened"] for s in screens.values())
    if len(decisions) != n_screened_total:
        raise SystemExit(f"screen files: {len(decisions)} decisions against n_screened {n_screened_total}")
    record = _records(decisions)
    log: list[dict[str, Any]] = []
    position = 0
    for q in queries:
        entry = {"tag": q["tag"], "engine": q["engine"], "query": q["query"], "filter": q.get("filter", ""), "utc": q["utc"], "status": q["status"], "hits_returned": q["n_returned"], "total_reported": q.get("total_reported"), "raw_file_sha256": q["raw_sha256"], "earlier_attempts": q.get("earlier_attempts", [])}
        screen = screens.get(q["tag"])
        if screen is None:
            entry.update(screened=False, note="not screened")
        else:
            reasons: dict[str, int] = {}
            exclusions = []
            repeats = 0
            for d in screen["decisions"]:
                repeat = record[position] != position
                repeats += repeat
                position += 1
                if d["decision"] == "excluded":
                    reasons[d["reason"]] = reasons.get(d["reason"], 0) + 1
                    exclusions.append(dict({"title": d.get("title"), "reason": d["reason"]}, **({"repeat_of_an_earlier_record": True} if repeat else {})))
            entry.update(screened=True, hits_screened=screen["n_screened"], repeats_of_earlier_records=repeats, kept=[d.get("key") for d in screen["decisions"] if d["decision"] == "kept"], exclusions=exclusions, exclusion_counts=reasons, screen_note=screen.get("note", ""))
        log.append(entry)
    groups: dict[int, list[dict[str, Any]]] = {}
    for i, d in enumerate(decisions):
        groups.setdefault(record[i], []).append({"tag": d["_tag"], "decision": d["decision"], "reason": d.get("reason"), "key": d.get("key")})
    kept_records, excluded_reasons, conflicts, discovery_only_records = 0, {}, [], 0
    not_reached_budget: dict[str, int] = {}
    for recs in groups.values():
        kept = [x for x in recs if x["decision"] == "kept"]
        if kept:
            kept_records += 1
            if len(kept) < len(recs) or len({x["key"] for x in kept}) > 1:
                conflicts.append({"keys": sorted({x["key"] for x in kept}), "decisions": recs})
        elif any(x["reason"] == "D-REVIEW" for x in recs):
            # Part 3 (ruling (m), P3-7): a review or survey is admitted and coded discovery only, not excluded -- by any
            # screen that recognized it as one (P3-S1's SUMMARY.txt, 6g: an earlier screen's E-TYPE or E-DUP on the
            # same record does not make it an exclusion).
            discovery_only_records += 1
        elif recs[0]["reason"] in ("E-PRIORITY", "E-BUDGET"):
            # Part 3 (P3-8): a budget code, never a merit exclusion: the record was not reached.
            not_reached_budget[recs[0]["reason"]] = not_reached_budget.get(recs[0]["reason"], 0) + 1
        else:
            reason = recs[0]["reason"]
            excluded_reasons[reason] = excluded_reasons.get(reason, 0) + 1
    # Part 2's increment: records whose first decision came from a part-2 query (logged from PART2_START on, before
    # PART3_START); part 3's likewise from PART3_START on (a re-run tag counts at its last logging).
    part2_tags = {q["tag"] for q in queries if PART2_START <= q["utc"] < PART3_START}
    part3_tags = {q["tag"] for q in queries if q["utc"] >= PART3_START}
    # Part 3: which part's query first gave each record its budget code (the record never kept).
    budget_by_part: dict[str, int] = {}
    for recs in groups.values():
        if not any(x["decision"] == "kept" or x["reason"] == "D-REVIEW" for x in recs) and recs[0]["reason"] in ("E-PRIORITY", "E-BUDGET"):
            part = "part 3" if recs[0]["tag"] in part3_tags else ("part 2" if recs[0]["tag"] in part2_tags else "part 1")
            budget_by_part[part] = budget_by_part.get(part, 0) + 1
    first_tag = {}
    for i, d in enumerate(decisions):
        first_tag.setdefault(record[i], d["_tag"])
    part2_groups = [r for r, tag in first_tag.items() if tag in part2_tags]
    part2_kept = sum(1 for r in part2_groups if any(x["decision"] == "kept" for x in groups[r]))
    part3_groups = [r for r, tag in first_tag.items() if tag in part3_tags]
    part3_kept = sum(1 for r in part3_groups if any(x["decision"] == "kept" for x in groups[r]))
    attempts = [json.loads(x) for x in (C.RAW / "attempts.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    q6_raw = {s["raw_key"] for s in cat["sources"] if s.get("q6_check")} | Q6_EXTRA_RAW_KEYS
    # Part 3: an attempt under one of part A's extra raw keys made from PART3_START on is the review's, not the Q6
    # check's (P3-K fetched NBER w11188 under raw key abm2005 seeking the review report: another paper, not the report).
    review_attempts = [a for a in attempts if a["key"] not in q6_raw or (a["key"] in Q6_EXTRA_RAW_KEYS and a.get("utc", "") >= PART3_START)]
    # PRISMA counts REPORTS, not fetch attempts: a raw key is mapped to its report (the catalog key whose raw_key it
    # is, a route key's report, or itself); a fetched file that is not the report does not retrieve it. Part 3's route
    # keys (tmp/reeval/l1/part3/route_keys.jsonl) join part 2's.
    part3_routes = _jsonl(C.L1_TMP / "part3" / "route_keys.jsonl")
    route_keys = dict(ROUTE_KEYS) | {r["raw_key"]: r["report"] for r in part3_routes}
    not_the_report = NOT_THE_REPORT | {r["raw_key"] for r in part3_routes if r.get("not_the_report")}
    raw_to_report = {s["raw_key"]: s["key"] for s in cat["sources"]} | route_keys
    catalog_keys = {s["key"] for s in cat["sources"]}

    def report_of(raw_key: str) -> str:
        return raw_to_report.get(raw_key, raw_key)

    ok_keys = {a["key"] for a in review_attempts if a.get("ok")}
    ok_reports = {report_of(k) for k in ok_keys - not_the_report}
    no_route = _jsonl(C.L1_TMP / "part2" / "not_retrieved.jsonl") + _jsonl(C.L1_TMP / "part3" / "not_retrieved.jsonl")
    # A record whose key is a catalog key notes that the PUBLISHED version was not retrievable while a working paper
    # was retrieved and cataloged: a version note, not a report not retrieved. Part 3: only where the entry's excerpts
    # come from another version ("excerpts from" in its evidence grade); a report part 2 could not retrieve and part 3
    # retrieved in its published form (gwz2024, cgs2020, voelker2018) is no version note.
    grades = {s["key"]: str(s.get("evidence_grade", "")) for s in cat["sources"]}
    version_notes = sorted({r.get("key") for r in no_route if r.get("key") in catalog_keys and "excerpts from" in grades.get(r.get("key"), "")})
    no_route_keys = {report_of(r.get("key") or r.get("record")) for r in no_route} - ok_reports - catalog_keys
    failed_reports = ({report_of(a["key"]) for a in review_attempts if not a.get("ok")} | {report_of(k) for k in ok_keys & not_the_report} | no_route_keys) - ok_reports
    failed = sorted(failed_reports)
    catalogued_raw = {s["raw_key"] for s in cat["sources"] if not s.get("q6_check")}
    ft = {}
    # Part 3's full-text decisions (tmp/reeval/l1/part3/fulltext_decisions.jsonl) follow part 2's; a later line for the
    # same report replaces an earlier one (part 3 re-codes part 2's four reviews FT-REVIEW, discovery only: P3-7).
    for d in _jsonl(C.L1_TMP / "part2" / "fulltext_decisions.jsonl") + _jsonl(C.L1_TMP / "part3" / "fulltext_decisions.jsonl"):
        ft[d.get("raw_key") or d.get("key")] = d
    ft_excluded = {k: d for k, d in ft.items() if d.get("decision") == "excluded" and k in ok_keys and k not in catalogued_raw and k not in not_the_report}
    ft_discovery = {k: d for k, d in ft.items() if d.get("decision") == "discovery_only" and k in ok_keys and k not in catalogued_raw and k not in not_the_report}
    assessed_reports = {report_of(k) for k in catalogued_raw} | {report_of(k) for k in ft_excluded} | {report_of(k) for k in ft_discovery}
    # Part 3: a full-text decision "not_assessed" (a retrieved file that could not be read) gives its reason here.
    unread = {report_of(k): f"retrieved, not assessed in full text: {d.get('reason')}" for k, d in ft.items() if d.get("decision") == "not_assessed"}
    # A part-3 not-retrieved line for a report whose file was fetched (a scan without a usable text layer: ab2007)
    # gives the same reason; the report counts as retrieved and not assessed, as ab1998 does.
    for r in _jsonl(C.L1_TMP / "part3" / "not_retrieved.jsonl"):
        if report_of(r.get("key") or "") in ok_reports and r.get("key") not in catalog_keys and not r.get("superseded"):
            unread.setdefault(report_of(r["key"]), f"retrieved, not assessed in full text: {r.get('why')}")
    not_assessed = {r: NOT_CATALOGUED_NOTES.get(r, unread.get(r, "retrieved, not assessed in full text; no exclusion reason")) for r in sorted(ok_reports - assessed_reports - catalog_keys)}
    ft_codes: dict[str, int] = {}
    for d in ft_excluded.values():
        ft_codes[d.get("code", "?")] = ft_codes.get(d.get("code", "?"), 0) + 1
    roots = [{"root": name, "report": key, "status": "retrieved raw" if key in ok_reports else ("sought, not retrieved" if key in failed_reports else "not sought")} for name, key in PLAN_ROOTS]
    # Records kept at screening whose report was never sought: not reached (budget), never excluded on merit.
    kept_keys = {KEPT_KEY_ALIASES.get(x["key"], x["key"]) for recs in groups.values() for x in recs if x["decision"] == "kept" and x.get("key")}
    never_sought = sorted(k for k in kept_keys if report_of(k) not in ok_reports | failed_reports | catalog_keys)
    stats = {
        "queries": len(queries), "queries_part2": len(part2_tags), "records_identified_by_search": sum(q["n_returned"] for q in queries),
        "records_identified_part2": sum(q["n_returned"] for q in queries if q["tag"] in part2_tags), "records_returned_and_screened_by_the_line": n_screened_total,
        "duplicates_removed_before_screening": n_screened_total - len(groups), "records_screened": len(groups), "kept_at_screening": kept_records,
        "records_first_screened_in_part2": len(part2_groups), "kept_at_screening_part2": part2_kept,
        "queries_part3": len(part3_tags), "records_identified_part3": sum(q["n_returned"] for q in queries if q["tag"] in part3_tags),
        "records_first_screened_in_part3": len(part3_groups), "kept_at_screening_part3": part3_kept,
        "decisions_rescreened_in_part3": dict(sorted(rescreened.items())), "discovery_only_at_screening": discovery_only_records,
        "not_reached_budget_codes": dict(sorted(not_reached_budget.items())), "not_reached_budget_by_part": dict(sorted(budget_by_part.items())),
        "unscreened_queries": sorted(q["tag"] for q in queries if q["tag"] not in screens),
        "excluded_at_screening": dict(sorted(excluded_reasons.items(), key=lambda kv: -kv[1])), "records_with_several_decisions_or_keys": conflicts,
        "reports_sought": len(ok_reports | failed_reports), "reports_not_retrieved": failed, "reports_retrieved": len(ok_reports),
        "fetched_files_that_are_not_the_report": sorted(ok_keys & not_the_report),
        "reports_discovery_only_at_full_text": {k: {"code": d.get("code"), "reason": d.get("reason"), "by": d.get("by")} for k, d in sorted(ft_discovery.items())},
        "kept_at_screening_never_sought": never_sought,
        "reports_not_retrieved_no_open_route": sorted(no_route_keys),
        "published_versions_not_retrieved_working_paper_cataloged": version_notes,
        "reports_excluded_at_full_text": {k: {"code": d.get("code"), "reason": d.get("reason"), "by": d.get("by")} for k, d in sorted(ft_excluded.items())},
        "reports_excluded_at_full_text_by_code": dict(sorted(ft_codes.items())),
        "reports_retrieved_not_assessed": not_assessed, "plan_roots": roots, "q6_queries": q6_queries,
        "q6_raw_keys_outside_the_review": sorted(q6_raw),
    }
    return log, stats


def _jsonl(path: Path) -> list[dict[str, Any]]:
    """The records of a JSON-lines file (none if it does not exist)."""
    if not path.exists():
        return []
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def sharpe_identity_check(seed: int = 20261203, n: int = 4_000_000) -> dict[str, Any]:
    """L1's own check of how Campbell and Thompson's equation (8) reads (not a source's claim): for a Gaussian
    predictor, the realised squared Sharpe ratio of the mean-variance timing strategy against (S^2 + R2)/(1 - R2),
    the average conditional one, at the pre-registration's illustrative PR-1.3 values (S_h = 0.50 sqrt(h/252)).
    Two paths: the closed-form moments, and a seeded Monte Carlo (numpy imported here only)."""
    import numpy as np  # local import: the rest of the build needs no third-party package

    def realised(s: float, r2: float) -> float:
        v = r2 / (1.0 - r2)
        m2 = s * s * (v + 1.0)
        return (m2 + v) ** 2 / (4.0 * m2 * v + 2.0 * v * v + (m2 + v)) - s * s

    def ct_increment(s: float, r2: float) -> float:
        return (s * s + r2) / (1.0 - r2) - s * s

    rng = np.random.default_rng(seed)
    rows = []
    for h, r2 in ((1, 0.00044), (5, 0.0022), (21, 0.0089), (63, 0.025)):
        s = 0.5 * math.sqrt(h / 252.0)
        v = r2 / (1.0 - r2)
        m2 = s * s * (v + 1.0)
        ct = ct_increment(s, r2)
        real = realised(s, r2)
        x = rng.normal(0.0, math.sqrt(v), n)
        r = math.sqrt(m2) + x + rng.normal(0.0, 1.0, n)
        p = (math.sqrt(m2) + x) * r
        mc = float((p.mean() / p.std()) ** 2) - s * s
        # The Monte Carlo's standard error by the delta method on (mean p, mean p^2), g = m1^2 / (m2 - m1^2)
        # (the result review's L1F-8); the same draws, so the estimate itself is unchanged.
        p2 = p * p
        mom1, mom2 = float(p.mean()), float(p2.mean())
        var = mom2 - mom1 * mom1
        grad = (2.0 * mom1 * mom2 / var**2, -(mom1 * mom1) / var**2)
        cov = (float(p.var()), float(((p - mom1) * (p2 - mom2)).mean()), float(p2.var()))
        se = math.sqrt((grad[0] ** 2 * cov[0] + 2.0 * grad[0] * grad[1] * cov[1] + grad[1] ** 2 * cov[2]) / n)
        # The ratio's limit as R2 -> 0 (the result review's L1F-1): closed form, and the ratio at R2 = 1e-6 as a check.
        limit = (1.0 - 3.0 * s * s) / (1.0 + s * s)
        limit_check = realised(s, 1e-6) / ct_increment(s, 1e-6)
        if abs(limit - limit_check) > 1e-4:
            raise SystemExit(f"h {h}: the R2 -> 0 limit {limit} disagrees with the ratio at R2 = 1e-6, {limit_check}")
        rows.append({"h": h, "S_h": s, "R2": r2, "ct_increment": ct, "realised_increment_closed_form": real, "realised_increment_monte_carlo": mc, "monte_carlo_se_delta_method": se, "monte_carlo_z_against_closed_form": (mc - real) / se, "ratio_realised_to_ct": real / ct, "ratio_monte_carlo_to_ct": mc / ct, "ratio_limit_as_r2_to_0": limit, "ratio_at_r2_1e-6": limit_check})
    return {"seed": seed, "n": n, "assumption": "x ~ N(0, v), eps ~ N(0, 1), R2 = v/(v+1), S^2 = mu^2/(v+1); weights (mu + x)/(gamma sigma_eps^2), gamma cancels in the Sharpe ratio", "limit_note": "as R2 -> 0 the realised increment's ratio to the identity's tends to (1 - 3 S_h^2)/(1 + S_h^2): the gap is set by the horizon's baseline Sharpe ratio, not by R2 (checked against the ratio at R2 = 1e-6 to 1e-4)", "rows": rows}


def rounds_accounting(cat: dict[str, Any], log: list[dict[str, Any]], stats: dict[str, Any], rounds_p2: dict[str, Any] | None, rounds_p3: dict[str, Any]) -> dict[str, Any]:
    """Part 3 (protocol_part3.md P3-8): per snowballing round, its queries, how many of its kept records were assessed
    (cataloged, excluded in full text, coded discovery only, or logged not retrievable) and how many were never
    sought, its budget-coded records, its keyword-filtered forward sets, its eligible additions (cataloged under PR-5.1,
    any RQ; reviews apart) by RQ and by E5 or PES bearing, and whether it is complete. Counts only."""
    round_of: dict[str, int | None] = {}
    for entry in log:
        if entry["tag"].startswith("sb1_"):
            round_of[entry["tag"]] = 1
        elif entry["tag"].startswith("sb2_"):
            round_of[entry["tag"]] = 2
    for record in rounds_p3.values():
        for q in record.get("queries", []):
            if q.get("tag") and q.get("round") is not None:
                round_of[q["tag"]] = int(q["round"])
    never = set(stats["kept_at_screening_never_sought"])
    sources = {s["key"]: s for s in cat["sources"]}
    added_p12 = {}
    for r in (rounds_p2 or {}).get("rounds", []):
        for k in r.get("eligible_sources_added", []):
            added_p12[k] = r["round"]
    out = []
    for n in sorted({r for r in round_of.values() if r is not None}):
        tags = [e for e in log if round_of.get(e["tag"]) == n]
        kept = sorted({k for e in tags for k in (e.get("kept") or []) if k})
        budget = sum((e.get("exclusion_counts") or {}).get(code, 0) for e in tags for code in ("E-PRIORITY", "E-BUDGET"))
        filtered = [{"tag": e["tag"], "query": e["query"], "screened": e.get("hits_screened"), "matching_filter": e.get("total_reported")} for e in tags if "matching '" in e["query"]]
        additions = sorted(k for k, s in sources.items() if (s.get("round") == n and s.get("part") == 3) or added_p12.get(k) == n)
        rqs: dict[str, int] = {}
        for k in additions:
            for rq in sources[k].get("rqs", []):
                rqs[rq] = rqs.get(rq, 0) + 1
        unassessed = sorted(k for k in kept if k in never)
        complete = "no" if unassessed or budget else ("within its filters" if filtered else "yes")
        out.append({"round": n, "queries": len(tags), "unscreened_queries": [e["tag"] for e in tags if not e.get("screened")], "kept_records": len(kept), "kept_never_sought": len(unassessed), "budget_coded_records": budget,
                    "keyword_filtered_forward_sets": filtered, "eligible_additions": additions, "eligible_additions_without_reviews": [k for k in additions if not sources[k].get("discovery_only")],
                    "additions_bearing_on_e5_or_pes": [k for k in additions if sources[k].get("eligibility", {}).get("bears_on_e5")], "additions_by_rq": dict(sorted(rqs.items())),
                    "complete": complete + ("" if complete != "no" else f" ({len(unassessed)} kept records never sought, {budget} budget-coded)")})
    met = False
    for a, b in zip(out, out[1:]):
        if a["complete"] == "yes" and b["complete"] == "yes" and not a["eligible_additions"] and not b["eligible_additions"]:
            met = True
    return {"state": "MET" if met else "NOT MET", "rule": "PR-5.6: two consecutive complete rounds adding no eligible source (protocol_part3.md P3-8; a round with a kept record never sought or a budget code is incomplete)", "rounds": out}


def rename_key_fields(obj: Any) -> Any:
    """Part 3: the pinned secret scanner reads a line '"key": "<citation key>"' as a generic API key (COMMON_RULES_S3.md;
    the forks' records and the screen decisions carry such fields), so prisma.json writes every nested "key" field as
    "source_id", the catalog's own output name."""
    if isinstance(obj, dict):
        return {("source_id" if k == "key" else k): rename_key_fields(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [rename_key_fields(v) for v in obj]
    return obj


def stopping_rule_record(acc: dict[str, Any]) -> dict[str, Any]:
    """Part 3: the stopping rule's state in words, from the per-round accounting (never a hand-typed count)."""
    parts = []
    for r in acc["rounds"]:
        filtered = " (its keyword-filtered forward sets complete at most within their filters)" if r["keyword_filtered_forward_sets"] else ""
        parts.append(f"round {r['round']}: complete {r['complete']}{filtered}; {len(r['eligible_additions'])} eligible additions ({len(r['eligible_additions_without_reviews'])} without reviews)")
    last = max((r["round"] for r in acc["rounds"]), default=0)
    text = f"{acc['state']} (part 3): " + "; ".join(parts) + f"; round {last + 1} not started. {STOPPING_RULE_STATE_P3.split('; ', 1)[1]} (protocol_part3.md P3-8; per round: rounds)"
    return dict(acc, summary=text)


def regrade_record(cat: dict[str, Any], det_v11: dict[str, Any], det_part2: dict[str, Any]) -> dict[str, Any]:
    """Part 3: every grade, mapping and group that changed under v1.1, with the ruling and the protocol rule
    (protocol_part3.md) that changed it; part 2's values beside. The catalog edits are the regrade script's
    (tmp/reeval/l1/part3/regrade_edits.json); the effect results and the cells are recomputed here."""
    edits_path = C.L1_TMP / "part3" / "regrade_edits.json"
    edits = json.loads(edits_path.read_text(encoding="utf-8")) if edits_path.exists() else {}
    effects = []
    for src in cat["sources"]:
        if src.get("part") == 3 or src.get("q6_check"):
            continue
        for e in src.get("effects", []):
            m = e["mapping"]
            v11_eligible = e.get("screen_v11_result") == "PASS" and m["mapped"]
            p2_source = src["screen_result_part2_per_source"] == "PASS" and m["mapped"]
            p2_claim = src["screen_result_part2_per_claim"] == "PASS" and m["mapped"]
            effects.append({"source": src["key"], "effect": e["id"], "screen_v11": e.get("screen_v11_result"), "screen_part2_per_source": src["screen_result_part2_per_source"], "screen_part2_per_claim": src["screen_result_part2_per_claim"],
                            "mapping_v11": "value" if m["mapped"] else ("lower bound (O1)" if m.get("bound") == "lower" else "not mapped"), "computed_from_reported_h": bool(e.get("h_arithmetic")),
                            "eligible_v11": v11_eligible, "eligible_part2_per_source": p2_source, "eligible_part2_per_claim": p2_claim, "changed_from_part2_per_claim": v11_eligible != p2_claim})
    cells = []
    part2_claim = det_part2["scenarios"]["per_claim|with_computed"]["pes_by_h_kind"]
    for cell, row in det_v11["pes_by_h_kind"].items():
        old = part2_claim.get(cell, {})
        if (row.get("class"), row["effects"], row["groups"]) != (old.get("class"), old.get("effects"), old.get("groups")):
            cells.append({"cell": cell, "v1_1": {k: row.get(k) for k in ("class", "effects", "groups", "sources")}, "part2_per_claim": {k: old.get(k) for k in ("class", "effects", "groups", "sources")}})
    return {"note": "counts only: no PES value, no E5 verdict (PR-0.4); every change from part 2's per-claim reading is explained in the L1 note (v0.7, Parts 5 and 6)", "protocol": "reports/2026-12-03_lmu-skill-reevaluation/l1/protocol_part3.md", "catalog_edits": edits, "effects": effects, "pes_cells_changed_from_part2_per_claim": cells}


def main() -> int:
    prereg = C.check_prereg()
    # Part 3: ``--out DIR`` writes a trial build elsewhere (under tmp/), never the committed outputs.
    if len(sys.argv) == 3 and sys.argv[1] == "--out":
        C.OUT = Path(sys.argv[2]).resolve()
    cat = build_catalogue(prereg)
    tables_md, tables = effects_tables(cat)
    log, stats = search_log(cat)
    det, det_md = determinability(cat)
    det_v11, det_v11_md = determinability_v11(cat)
    tables_md += det_v11_md + "\n## Records: part 2's readings, superseded by v1.1\n" + det_md
    review = [s for s in cat["sources"] if not s.get("q6_check")]
    part12 = [s for s in review if s.get("part") != 3]
    units = [(s["key"], u, r) for s in review for u, r in s.get("screen_v11_units", {}).items()]
    roots = stats["plan_roots"]
    rounds_path = C.L1_TMP / "part2" / "C" / "rounds.json"
    rounds = json.loads(rounds_path.read_text(encoding="utf-8")) if rounds_path.exists() else None
    rounds_p3 = {}
    for tag in ("P3-S1", "P3-S2"):
        path = C.L1_TMP / "part3" / tag / "rounds.json"
        if path.exists():
            rounds_p3[tag] = json.loads(path.read_text(encoding="utf-8"))
    prisma = {
        "prereg": prereg, "utc": C.utc_now(), "standard": "PRISMA 2020 flow counts (the statement, refused to part 1 (HTTP 403), was retrieved by part 3 as its PLOS Medicine co-publication: catalog entry prisma2020; a report is any document that provides relevant information, its item 16a asks for the flow from records identified to studies included)",
        "review_part": "PARTS 1 TO 3 of line L1's review (the note v0.7): part 1 on 2026-12-03, part 2 from 2026-12-04T00:15Z, part 3 from 2026-12-07T22:59:01Z under pre-registration v1.1 and protocol_part3.md; the Q6 parameter check's searches and sources are outside these counts (q6_stream)",
        "identification": {"database_and_register_searches": {"queries": stats["queries"], "records": stats["records_identified_by_search"], "of_which_part2": {"queries": stats["queries_part2"], "records": stats["records_identified_part2"]}, "of_which_part3": {"queries": stats["queries_part3"], "records": stats["records_identified_part3"]}, "queries_logged_unscreened": stats["unscreened_queries"]}, "other_methods": {"seed_corpus_pdfs_in_papers": 14, "roots_named_by_the_plan": len(roots), "roots_retrieved_raw": sum(1 for r in roots if r["status"] == "retrieved raw"), "roots": roots, "named_by_the_result_review_or_kept_unsought_in_part1": "sought by identifier in part 2 (fulltext_decisions and not_retrieved records, origins named-by-review and part1-kept)", "part3": "the records kept and never sought, and the reports not retrieved, sought again by identifier (tmp/reeval/l1/part3/: fulltext_decisions, not_retrieved, route_keys)"}},
        "screening": {
            "records_returned_by_the_screened_queries": stats["records_returned_and_screened_by_the_line"],
            "duplicates_removed_before_screening": stats["duplicates_removed_before_screening"],
            "records_screened_title_level": stats["records_screened"],
            "excluded_at_screening_by_reason": stats["excluded_at_screening"],
            "discovery_only_at_screening": {"count": stats["discovery_only_at_screening"], "note": "reviews and surveys coded D-REVIEW: admitted under their type and coded discovery only (v1.1 PR-5.1, ruling (m); protocol_part3.md P3-7), neither kept as sources nor excluded on merit"},
            "not_reached_budget_codes": {"by_code": stats["not_reached_budget_codes"], "by_part_of_first_decision": stats["not_reached_budget_by_part"], "note": "E-PRIORITY and E-BUDGET are budget codes, never merit exclusions (protocol_part3.md P3-8): the records were not reached, and a round holding one is incomplete"},
            "kept_at_screening": stats["kept_at_screening"],
            "kept_at_screening_never_sought": {"count": len(stats["kept_at_screening_never_sought"]), "keys": stats["kept_at_screening_never_sought"], "note": "not reached (budget), not excluded on merit"},
            "of_which_first_screened_in_part2": {"records": stats["records_first_screened_in_part2"], "kept": stats["kept_at_screening_part2"]},
            "of_which_first_screened_in_part3": {"records": stats["records_first_screened_in_part3"], "kept": stats["kept_at_screening_part3"]},
            "decisions_rescreened_in_part3": {"by_change": stats["decisions_rescreened_in_part3"], "note": "tmp/reeval/l1/part3/rescreen.jsonl: part 2's E-PRIORITY decisions re-screened under the proper codes (P3-8) and its title-level review codes re-coded D-REVIEW (P3-7); the screen files keep the original decisions"},
            "records_kept_and_excluded_or_kept_under_two_keys": stats["records_with_several_decisions_or_keys"],
            "method": "duplicates removed before counting: decisions are one record when they share identifiers, a normalised title or a kept key; a record kept by any query counts as kept, otherwise as excluded under its first decision's reason (the result review's L1F-19, L1C-13); part 3's re-screening overlay applied first",
        },
        "retrieval": {"reports_sought": stats["reports_sought"], "reports_retrieved_raw": stats["reports_retrieved"], "reports_not_retrieved": stats["reports_not_retrieved"], "of_which_no_open_route": stats["reports_not_retrieved_no_open_route"], "published_versions_not_retrieved_working_paper_cataloged": stats["published_versions_not_retrieved_working_paper_cataloged"], "fetched_files_that_are_not_the_report": stats["fetched_files_that_are_not_the_report"]},
        "full_text_assessment": {"reports_catalogued": len(review), "reports_excluded_with_reasons": stats["reports_excluded_at_full_text"], "excluded_by_code": stats["reports_excluded_at_full_text_by_code"], "reports_discovery_only": stats["reports_discovery_only_at_full_text"], "reports_retrieved_not_assessed": stats["reports_retrieved_not_assessed"], "note": "each retrieved report is catalogued, excluded with an FT code, or coded discovery only (FT-REVIEW: a review or survey, P3-7) in tmp/reeval/l1/part2/ and part3/fulltext_decisions.jsonl; a report still listed as not assessed was not reached"},
        "q6_stream": {"note": "the Q6 parameter check (part A; q6_values_check.json): catalogued and verified like every source, never E5 or PES evidence, outside the review's counts", "sources_catalogued": sorted(s["key"] for s in cat["sources"] if s.get("q6_check")), "queries": stats["q6_queries"], "raw_keys": stats["q6_raw_keys_outside_the_review"]},
        "eligibility_and_inclusion": {
            "sources_catalogued": len(review),
            "sources_catalogued_part3": sum(1 for s in review if s.get("part") == 3),
            "discovery_only_sources": sorted(s["key"] for s in review if s.get("discovery_only")),
            "sources_bearing_on_e5": sum(1 for s in review if s["eligibility"]["bears_on_e5"]),
            "screen_v11": {"sources_screened": sum(1 for s in review if s.get("screen_v11")), "units": len(units), "units_pass": sum(1 for _, _, r in units if r == "PASS"), "sources_all_units_pass": sum(1 for s in review if s["screen_result"] == "PASS"), "sources_with_a_passing_unit": sum(1 for s in review if any(r == "PASS" for r in s.get("screen_v11_units", {}).values())), "reading": "v1.1's PR-5.2 per unit (protocol_part3.md P3-1): THE reading"},
            "records_part2": {"sources_screened": sum(1 for s in part12 if s.get("screen_part2_per_source") or s.get("screen")), "screen_pass_per_source": sum(1 for s in part12 if s["screen_result_part2_per_source"] == "PASS"), "screen_pass_per_claim": sum(1 for s in part12 if s["screen_result_part2_per_claim"] == "PASS"), "note": "part 2's two readings of the screen over part 1's and part 2's sources, superseded by v1.1: records"},
            "not_screened_bearing_on_e5": sorted(s["key"] for s in review if s["eligibility"]["bears_on_e5"] and not s.get("screen_v11") and not s.get("discovery_only")),
            "not_screened_rq5": sorted(s["key"] for s in review if "RQ5" in s.get("rqs", []) and not s.get("screen_v11")),
            "effects_catalogued": sum(len(s.get("effects", [])) for s in review),
            "effects_mapped_values": sum(1 for s in review for e in s.get("effects", []) if e["mapping"]["mapped"]),
            "effects_o1_lower_bounds": sum(1 for s in review for e in s.get("effects", []) if e["mapping"].get("bound") == "lower"),
            "effects_computed_from_reported_losses_h": sorted(e["id"] for s in review for e in s.get("effects", []) if e.get("h_arithmetic")),
        },
        "e5_evidence_by_h": tables["e5_evidence"],
        "determinability": "determinability.json (counts only; v1.1's reading primary, part 2's readings as records)",
        "snowballing_rounds": {"part1_and_part2": rounds, "part3": rounds_p3},
        "stopping_rule": stopping_rule_record(rounds_accounting(cat, log, stats, rounds, rounds_p3)),
    }
    C.OUT.mkdir(parents=True, exist_ok=True)
    outputs = {}
    outputs["catalogue.json"] = C.write_json(C.OUT / "catalogue.json", dict(cat, reading="v1.1 (protocol_part3.md): screen_v11 per unit is THE screen; screen_part2_per_source (superseded) and screen_per_claim are part 2's records", sources=[C.output_fields(s) for s in cat["sources"]]))
    data = "".join(json.dumps(e, sort_keys=True, ensure_ascii=False) + "\n" for e in log).encode("utf-8")
    (C.OUT / "search_log.jsonl").write_bytes(data)
    outputs["search_log.jsonl"] = C.sha256_bytes(data)
    outputs["prisma.json"] = C.write_json(C.OUT / "prisma.json", rename_key_fields(prisma))
    # identity_check.json is part 1's and part 2's (v1.0) and is not rewritten (tmp/reeval/briefs/L1_PART3.md): its
    # sha256 is recorded as it stands.
    if (C.OUT / "identity_check.json").exists():
        outputs["identity_check.json"] = C.sha256_file(C.OUT / "identity_check.json")
    records = {k: det[k] for k in ("readings", "rulings", "primary_scenario", "scenarios", "c_unadopted_alternative_adds", "headline_alternative", "bonferroni")}
    outputs["determinability.json"] = C.write_json(C.OUT / "determinability.json", dict(prereg=prereg, utc=C.utc_now(), note="counts only: no median, no PES value, no E5 verdict (PR-0.4); U1 and U2 see the same evidence", reading="v1.1 (protocol_part3.md P3-1 to P3-6): THE reading; pes_by_h_kind and pr54_by_h are v1.1's, the (O1) bounds counted apart", **det_v11, records_part2=dict(records, note="part 2's readings (per source; per claim and per specification), each with and without the R2 values computed from reported losses: superseded by v1.1, kept as records"), z={"one_sided": Z_ONE, "two_sided": Z_TWO}))
    outputs["regrade_part3.json"] = C.write_json(C.OUT / "regrade_part3.json", dict(regrade_record(cat, det_v11, det), prereg=prereg, utc=C.utc_now()))
    for name in ("q6_values_check.json", "q6_values_check.md", "protocol.md", "protocol_part3.md", "papers_disposition.md"):
        if (C.OUT / name).exists():
            outputs[name] = C.sha256_file(C.OUT / name)
    (C.OUT / "effects_tables.md").write_text(tables_md, encoding="utf-8")
    outputs["effects_tables.md"] = C.sha256_file(C.OUT / "effects_tables.md")
    env = {"python": sys.version.split()[0], "executable": Path(sys.executable).name, "platform": platform.platform(), "flags": {"isolated": sys.flags.isolated, "dont_write_bytecode": sys.dont_write_bytecode}}
    C.write_json(C.OUT / "outputs_manifest.json", {"prereg": prereg, "utc": C.utc_now(), "environment": env, "seeds": "nothing in part 3's build is random; identity_check.json (not rewritten) records its own Monte Carlo seed", "outputs_sha256": outputs, "mapping_check": f"closed form against bisection, tolerance {TOL}; (h) values by two algebraic forms, tolerance {TOL}"})
    print(json.dumps({"sources": cat["n_sources"], "effects_mapped": prisma["eligibility_and_inclusion"]["effects_mapped_values"], "screen_v11": prisma["eligibility_and_inclusion"]["screen_v11"], "outputs": outputs}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())

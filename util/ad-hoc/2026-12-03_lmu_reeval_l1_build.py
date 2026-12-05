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


def map_effect(effect: dict[str, Any]) -> dict[str, Any]:
    """PR-2.3: the R2 of a return target a reported statistic maps to, by two paths, or the reason it does not map."""
    metric, value = effect.get("metric"), effect.get("value")
    out: dict[str, Any] = {"mapped": False, "kind": None}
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
    if metric == "oos_r2_vs_hist_mean":
        out.update(mapped=True, r2=value, r2_check=value, kind="FITTED", assumption="out-of-sample R2 against the historical mean, as reported")
    elif metric in ("pearson_ic", "mean_cs_pearson_ic"):
        r2 = value**2
        out.update(mapped=True, r2=r2, r2_check=_bisect(math.sqrt, abs(value), 0.0, 1.0), kind="FITTED", assumption="rho^2" + ("; (mean IC)^2 is the R2 of the cross-sectionally demeaned target" if metric.startswith("mean_cs") else ""))
    elif metric in ("rank_ic", "mean_cs_rank_ic"):
        rho = 2.0 * math.sin(math.pi * value / 6.0)
        rho_check = _bisect(lambda r: (6.0 / math.pi) * math.asin(r / 2.0), value, -1.0, 1.0)
        out.update(mapped=True, r2=rho**2, r2_check=rho_check**2, rho=rho, kind="FITTED", assumption="bivariate normal: rho = 2 sin(pi rho_s / 6)")
    elif metric in ("hit_rate_zero_mean", "hit_rate_with_p0"):
        p = value - effect["p0"] + 0.5 if metric == "hit_rate_with_p0" else value
        rho = math.sin(math.pi * (p - 0.5))
        rho_check = _bisect(lambda r: 0.5 + math.asin(r) / math.pi, p, -1.0, 1.0)
        out.update(mapped=True, r2=rho**2, r2_check=rho_check**2, rho=rho, kind="FITTED", assumption="Sheppard (bivariate normal): rho = sin(pi (p - 1/2))" + (f"; p - p0 + 1/2 with p0 = {effect['p0']}" if metric == "hit_rate_with_p0" else ""))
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
        src["screen_result"] = screen_result(src.get("screen"))
        # Decision E3 (part 2's result review): the per-claim reading's grades, where they differ, override the
        # per-source ones; a source without screen_per_claim has the same result under both readings.
        if src.get("screen"):
            merged = dict(src["screen"]) | (src.get("screen_per_claim") or {}).get("grades", {})
            src["screen_result_per_claim"] = screen_result(merged)
        else:
            src["screen_result_per_claim"] = "NOT SCREENED"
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
    order = sorted(range(len(cands)), key=lambda i: (not cands[i]["mapping"]["mapped"], not cands[i].get("headline", False), cands[i]["classes"][str(h)], i))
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
        "PR-2.2 admits one effect per source per (h, kind): where a source has several, the one marked \"yes\" counts (a mapped effect first, then the headline, then the nearest class); the others are listed, not counted.",
        "",
        "| h | kind | class | effect | source | screen | metric | reported | mapped R2 (kind) | raw-return equivalent | counts |",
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
                    mapped = f"{m['r2']:.6f} ({m['kind']})" if m["mapped"] else f"not mapped: {m['reason']}"
                    raw_eq = f"{m['r2_raw_return_equivalent']:.6f}" if m.get("r2_raw_return_equivalent") is not None else "-"
                    counts = "yes" if eff["id"] == chosen else f"no ({chosen} counts)"
                    screen = src["screen_result"] + (f" (per claim: {src['screen_result_per_claim']})" if src["screen_result_per_claim"] != src["screen_result"] else "")
                    rows.append({"h": h, "kind": kind, "class": cls, "effect": eff["id"], "source": src["key"], "screen": src["screen_result"], "screen_per_claim": src["screen_result_per_claim"], "mapped": m, "counts": eff["id"] == chosen, "computed_from_reported": bool(eff.get("computed_from_reported"))})
                    lines.append(f"| {h} | {kind} | {cls} | {eff['id']} | {src['key']} | {screen} | {eff['metric']} | {eff['value_text']} | {mapped} | {raw_eq} | {counts} |")
    lines += [
        "",
        "## Evidence PR-5.4 needs per use case and horizon (E5 concerns return targets; the same evidence serves U1 and U2)",
        "",
        "Eligible = passes RQ9's screen as graded per source (the catalogue's screen: the reading PR-5.2's pass rule gives; the per-claim reading's counts are in the Determinability section), maps by PR-2.3, setting class 0 or 1 at h, and counts under PR-2.2's one effect per source per (h, kind). No verdict is computed here: PR-1.3's values and the amendment candidates were ruled on 2026-12-04, and the rulings take effect in the pre-registration's v1.1, written before any PES value or E5 verdict is computed (PR-0.4, PR-0.5).",
        "",
        "| h | eligible effects (class 0 or 1) | independent author groups | a reported lower_95 above 0 (bounds derived from a t: the Determinability section) | note |",
        "| --- | --- | --- | --- | --- |",
    ]
    for h in GRID:
        eligible, seen_ids = [], set()
        for src in cat["sources"]:
            for eff in src.get("effects", []):
                cls = eff.get("classes", {}).get(str(h))
                is_counted = any(counted.get((h, kind, src["key"])) == eff["id"] for kind in eff.get("kinds", []))
                if cls in (0, 1) and eff["mapping"]["mapped"] and src["screen_result"] == "PASS" and is_counted and eff["id"] not in seen_ids:
                    seen_ids.add(eff["id"])
                    eligible.append((src, eff))
        groups = independent_groups(list({s["key"]: s for s, _ in eligible}.values())) if eligible else 0
        lower = any((e.get("uncertainty") or {}).get("lower_95") not in (None, "") and e["uncertainty"]["lower_95"] > 0 for _, e in eligible)
        names = ", ".join(f"{e['id']} (R2 {e['mapping']['r2']:.5f}, class {e['classes'][str(h)]})" for _, e in eligible) or "none"
        note = "no eligible source on this catalog (a count)" if not eligible else ("fewer than two independent author groups on this catalog (PR-5.4's two-group precondition unmet: a count, not a verdict)" if groups < 2 else "two or more independent author groups: the verdict awaits v1.1 (PR-0.4)")
        e5[str(h)] = {"eligible": [e["id"] for _, e in eligible], "independent_groups": groups, "any_lower_bound_above_zero": lower, "note": note}
        lines.append(f"| {h} | {names} | {groups} | {'yes' if lower else 'no'} | {note} |")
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
    result = src["screen_result"] if reading == "per_source" else src["screen_result_per_claim"]
    if cls is None or result != "PASS" or src.get("q6_check") or not _mapped_under(effect, convention):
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


# Part 2 began at this UTC time (tmp/reeval/l1/LOG.md): queries logged from it on are part 2's.
PART2_START = "2026-12-04T00:15:00Z"
# PR-5.6's stopping rule as part 2 left it (the round table is tmp/reeval/l1/part2/C/rounds.json, copied into prisma.json).
STOPPING_RULE_STATE = "NOT MET: the rounds run are in snowballing_rounds; PR-5.6 asks for two consecutive rounds adding no eligible source"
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
    for q in queries:
        screen_path = C.SEARCH / f"screen_{q['tag']}.json"
        if screen_path.exists():
            screens[q["tag"]] = json.loads(screen_path.read_text(encoding="utf-8"))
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
    kept_records, excluded_reasons, conflicts = 0, {}, []
    for recs in groups.values():
        kept = [x for x in recs if x["decision"] == "kept"]
        if kept:
            kept_records += 1
            if len(kept) < len(recs) or len({x["key"] for x in kept}) > 1:
                conflicts.append({"keys": sorted({x["key"] for x in kept}), "decisions": recs})
        else:
            reason = recs[0]["reason"]
            excluded_reasons[reason] = excluded_reasons.get(reason, 0) + 1
    # Part 2's increment: records whose first decision came from a part-2 query (logged from PART2_START on).
    part2_tags = {q["tag"] for q in queries if q["utc"] >= PART2_START}
    first_tag = {}
    for i, d in enumerate(decisions):
        first_tag.setdefault(record[i], d["_tag"])
    part2_groups = [r for r, tag in first_tag.items() if tag in part2_tags]
    part2_kept = sum(1 for r in part2_groups if any(x["decision"] == "kept" for x in groups[r]))
    attempts = [json.loads(x) for x in (C.RAW / "attempts.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    q6_raw = {s["raw_key"] for s in cat["sources"] if s.get("q6_check")} | Q6_EXTRA_RAW_KEYS
    review_attempts = [a for a in attempts if a["key"] not in q6_raw]
    # PRISMA counts REPORTS, not fetch attempts: a raw key is mapped to its report (the catalog key whose raw_key it
    # is, a route key's report, or itself); a fetched file that is not the report does not retrieve it.
    raw_to_report = {s["raw_key"]: s["key"] for s in cat["sources"]} | ROUTE_KEYS
    catalog_keys = {s["key"] for s in cat["sources"]}

    def report_of(raw_key: str) -> str:
        return raw_to_report.get(raw_key, raw_key)

    ok_keys = {a["key"] for a in review_attempts if a.get("ok")}
    ok_reports = {report_of(k) for k in ok_keys - NOT_THE_REPORT}
    no_route = _jsonl(C.L1_TMP / "part2" / "not_retrieved.jsonl")
    # A record whose key is a catalog key notes that the PUBLISHED version was not retrievable while a working paper
    # was retrieved and cataloged: a version note, not a report not retrieved.
    version_notes = sorted({r.get("key") for r in no_route if r.get("key") in catalog_keys})
    no_route_keys = {report_of(r.get("key") or r.get("record")) for r in no_route} - ok_reports - catalog_keys
    failed_reports = ({report_of(a["key"]) for a in review_attempts if not a.get("ok")} | {report_of(k) for k in ok_keys & NOT_THE_REPORT} | no_route_keys) - ok_reports
    failed = sorted(failed_reports)
    catalogued_raw = {s["raw_key"] for s in cat["sources"] if not s.get("q6_check")}
    ft = {}
    for d in _jsonl(C.L1_TMP / "part2" / "fulltext_decisions.jsonl"):
        ft[d.get("raw_key") or d.get("key")] = d
    ft_excluded = {k: d for k, d in ft.items() if d.get("decision") == "excluded" and k in ok_keys and k not in catalogued_raw and k not in NOT_THE_REPORT}
    assessed_reports = {report_of(k) for k in catalogued_raw} | {report_of(k) for k in ft_excluded}
    not_assessed = {r: NOT_CATALOGUED_NOTES.get(r, "retrieved, not assessed in full text; no exclusion reason") for r in sorted(ok_reports - assessed_reports - catalog_keys)}
    ft_codes: dict[str, int] = {}
    for d in ft_excluded.values():
        ft_codes[d.get("code", "?")] = ft_codes.get(d.get("code", "?"), 0) + 1
    roots = [{"root": name, "report": key, "status": "retrieved raw" if key in ok_reports else ("sought, not retrieved" if key in failed_reports else "not sought")} for name, key in PLAN_ROOTS]
    # Records kept at screening whose report was never sought: not reached (budget), never excluded on merit.
    kept_keys = {x["key"] for recs in groups.values() for x in recs if x["decision"] == "kept" and x.get("key")}
    never_sought = sorted(k for k in kept_keys if report_of(k) not in ok_reports | failed_reports | catalog_keys)
    stats = {
        "queries": len(queries), "queries_part2": len(part2_tags), "records_identified_by_search": sum(q["n_returned"] for q in queries),
        "records_identified_part2": sum(q["n_returned"] for q in queries if q["tag"] in part2_tags), "records_returned_and_screened_by_the_line": n_screened_total,
        "duplicates_removed_before_screening": n_screened_total - len(groups), "records_screened": len(groups), "kept_at_screening": kept_records,
        "records_first_screened_in_part2": len(part2_groups), "kept_at_screening_part2": part2_kept,
        "excluded_at_screening": dict(sorted(excluded_reasons.items(), key=lambda kv: -kv[1])), "records_with_several_decisions_or_keys": conflicts,
        "reports_sought": len(ok_reports | failed_reports), "reports_not_retrieved": failed, "reports_retrieved": len(ok_reports),
        "fetched_files_that_are_not_the_report": sorted(ok_keys & NOT_THE_REPORT),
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


def main() -> int:
    prereg = C.check_prereg()
    cat = build_catalogue(prereg)
    tables_md, tables = effects_tables(cat)
    log, stats = search_log(cat)
    det, det_md = determinability(cat)
    tables_md += det_md
    review = [s for s in cat["sources"] if not s.get("q6_check")]
    n_e5 = sum(1 for s in review if s.get("screen"))
    n_pass = sum(1 for s in review if s["screen_result"] == "PASS")
    roots = stats["plan_roots"]
    rounds_path = C.L1_TMP / "part2" / "C" / "rounds.json"
    rounds = json.loads(rounds_path.read_text(encoding="utf-8")) if rounds_path.exists() else None
    prisma = {
        "prereg": prereg, "utc": C.utc_now(), "standard": "PRISMA 2020 flow counts (the statement itself was not fetchable raw: HTTP 403; see the note)",
        "review_part": "PARTS 1 AND 2 of line L1's review (the note v0.3): part 1 on 2026-12-03, part 2 from 2026-12-04T00:15Z; the Q6 parameter check's searches and sources are outside these counts (q6_stream)",
        "identification": {"database_and_register_searches": {"queries": stats["queries"], "records": stats["records_identified_by_search"], "of_which_part2": {"queries": stats["queries_part2"], "records": stats["records_identified_part2"]}}, "other_methods": {"seed_corpus_pdfs_in_papers": 14, "roots_named_by_the_plan": len(roots), "roots_retrieved_raw": sum(1 for r in roots if r["status"] == "retrieved raw"), "roots": roots, "named_by_the_result_review_or_kept_unsought_in_part1": "sought by identifier in part 2 (fulltext_decisions and not_retrieved records, origins named-by-review and part1-kept)"}},
        "screening": {
            "records_returned_by_the_screened_queries": stats["records_returned_and_screened_by_the_line"],
            "duplicates_removed_before_screening": stats["duplicates_removed_before_screening"],
            "records_screened_title_level": stats["records_screened"],
            "excluded_at_screening_by_reason": stats["excluded_at_screening"],
            "kept_at_screening": stats["kept_at_screening"],
            "kept_at_screening_never_sought": {"count": len(stats["kept_at_screening_never_sought"]), "keys": stats["kept_at_screening_never_sought"], "note": "not reached (budget), not excluded on merit"},
            "of_which_first_screened_in_part2": {"records": stats["records_first_screened_in_part2"], "kept": stats["kept_at_screening_part2"]},
            "records_kept_and_excluded_or_kept_under_two_keys": stats["records_with_several_decisions_or_keys"],
            "method": "duplicates removed before counting: decisions are one record when they share identifiers, a normalised title or a kept key; a record kept by any query counts as kept, otherwise as excluded under its first decision's reason (the result review's L1F-19, L1C-13)",
        },
        "retrieval": {"reports_sought": stats["reports_sought"], "reports_retrieved_raw": stats["reports_retrieved"], "reports_not_retrieved": stats["reports_not_retrieved"], "of_which_no_open_route": stats["reports_not_retrieved_no_open_route"], "published_versions_not_retrieved_working_paper_cataloged": stats["published_versions_not_retrieved_working_paper_cataloged"]},
        "full_text_assessment": {"reports_catalogued": len(review), "reports_excluded_with_reasons": stats["reports_excluded_at_full_text"], "excluded_by_code": stats["reports_excluded_at_full_text_by_code"], "reports_retrieved_not_assessed": stats["reports_retrieved_not_assessed"], "note": "part 2 classified the reports part 1 retrieved and left uncatalogued (the result review's L1C-8): each is catalogued or excluded with an FT code (tmp/reeval/l1/part2/fulltext_decisions.jsonl); a report still listed as not assessed was not reached"},
        "q6_stream": {"note": "the Q6 parameter check (part A; q6_values_check.json): catalogued and verified like every source, never E5 or PES evidence, outside the review's counts", "sources_catalogued": sorted(s["key"] for s in cat["sources"] if s.get("q6_check")), "queries": stats["q6_queries"], "raw_keys": stats["q6_raw_keys_outside_the_review"]},
        "eligibility_and_inclusion": {
            "sources_catalogued": len(review),
            "sources_screened_by_rq9": n_e5,
            "sources_bearing_on_e5": sum(1 for s in cat["sources"] if s["eligibility"]["bears_on_e5"]),
            "screen_pass": n_pass,
            "screen_pass_per_claim": sum(1 for s in review if s.get("screen_result_per_claim") == "PASS"),
            "screen_reading": "screen_pass grades per source (the catalogue's screen; PR-5.2's pass rule); screen_pass_per_claim reads S1 and S5 per counted claim and S2 per specification (screen_per_claim): the part-2 result review's decision E3",
            "not_screened_bearing_on_e5": sorted(s["key"] for s in cat["sources"] if s["eligibility"]["bears_on_e5"] and not s.get("screen")),
            "not_screened_rq5": sorted(s["key"] for s in cat["sources"] if "RQ5" in s.get("rqs", []) and not s.get("screen")),
            "effects_catalogued": sum(len(s.get("effects", [])) for s in cat["sources"]),
            "effects_mapped": sum(1 for s in cat["sources"] for e in s.get("effects", []) if e["mapping"]["mapped"]),
        },
        "e5_evidence_by_h": tables["e5_evidence"],
        "determinability": "determinability.json (counts only)",
        "snowballing_rounds": rounds,
        "stopping_rule": STOPPING_RULE_STATE,
    }
    C.OUT.mkdir(parents=True, exist_ok=True)
    outputs = {}
    outputs["catalogue.json"] = C.write_json(C.OUT / "catalogue.json", dict(cat, sources=[C.output_fields(s) for s in cat["sources"]]))
    data = "".join(json.dumps(e, sort_keys=True, ensure_ascii=False) + "\n" for e in log).encode("utf-8")
    (C.OUT / "search_log.jsonl").write_bytes(data)
    outputs["search_log.jsonl"] = C.sha256_bytes(data)
    outputs["prisma.json"] = C.write_json(C.OUT / "prisma.json", prisma)
    outputs["identity_check.json"] = C.write_json(C.OUT / "identity_check.json", dict(prereg=prereg, **sharpe_identity_check()))
    outputs["determinability.json"] = C.write_json(C.OUT / "determinability.json", dict(prereg=prereg, utc=C.utc_now(), note="counts only: no median, no PES value, no E5 verdict (PR-0.4); U1 and U2 see the same evidence", **det))
    for name in ("q6_values_check.json", "q6_values_check.md"):
        if (C.OUT / name).exists():
            outputs[name] = C.sha256_file(C.OUT / name)
    (C.OUT / "effects_tables.md").write_text(tables_md, encoding="utf-8")
    outputs["effects_tables.md"] = C.sha256_file(C.OUT / "effects_tables.md")
    env = {"python": sys.version.split()[0], "executable": Path(sys.executable).name, "platform": platform.platform(), "flags": {"isolated": sys.flags.isolated, "dont_write_bytecode": sys.dont_write_bytecode}}
    C.write_json(C.OUT / "outputs_manifest.json", {"prereg": prereg, "utc": C.utc_now(), "environment": env, "seeds": "identity_check.json's Monte Carlo: numpy default_rng(20261203), n 4,000,000 per row; nothing else is random", "outputs_sha256": outputs, "mapping_check": f"closed form against bisection, tolerance {TOL}"})
    print(json.dumps({"sources": cat["n_sources"], "effects_mapped": prisma["eligibility_and_inclusion"]["effects_mapped"], "screen_pass": n_pass, "outputs": outputs}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())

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
    if value is None:
        out["reason"] = "no numeric value"
        return out
    if metric == "oos_r2_vs_hist_mean":
        out.update(mapped=True, r2=value, r2_check=value, kind="FITTED", assumption="out-of-sample R2 against the historical mean, as reported")
    elif metric in ("pearson_ic", "mean_cs_pearson_ic"):
        r2 = value**2
        out.update(mapped=True, r2=r2, r2_check=_bisect(lambda x: math.sqrt(x), abs(value), 0.0, 1.0), kind="FITTED", assumption="rho^2" + ("; (mean IC)^2 is the R2 of the cross-sectionally demeaned target" if metric.startswith("mean_cs") else ""))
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
        for effect in src.get("effects", []):
            effect["mapping"] = map_effect(effect)
            if "volatility" in effect.get("kinds", []):
                effect["classes"] = {}
                continue
            effect["classes"] = {str(h): class_at(effect, h) for h in GRID}
        sources.append(src)
    return {"prereg": prereg, "utc": C.utc_now(), "grid": list(GRID), "idiosyncratic_share": IDIO_SHARE, "n_sources": len(sources), "sources": sources}


def counted_effect(src: dict[str, Any], h: int, kind: str) -> tuple[list[dict[str, Any]], str | None]:
    """PR-2.2's "one effect per source per (h, k)": a source's effects defined at (h, kind), and the id of the one that
    counts -- a mapped effect before an unmapped one, then the headline, then the nearest class, then catalogue order
    (the result review's L1C-11)."""
    cands = [e for e in src.get("effects", []) if e.get("classes", {}).get(str(h)) is not None and kind in e.get("kinds", [])]
    if not cands:
        return [], None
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
                    rows.append({"h": h, "kind": kind, "class": cls, "effect": eff["id"], "source": src["key"], "screen": src["screen_result"], "mapped": m, "counts": eff["id"] == chosen})
                    lines.append(f"| {h} | {kind} | {cls} | {eff['id']} | {src['key']} | {src['screen_result']} | {eff['metric']} | {eff['value_text']} | {mapped} | {raw_eq} | {counts} |")
    lines += [
        "",
        "## Evidence PR-5.4 needs per use case and horizon (E5 concerns return targets; the same evidence serves U1 and U2)",
        "",
        "Eligible = passes RQ9's screen, maps by PR-2.3, setting class 0 or 1 at h, and counts under PR-2.2's one effect per source per (h, kind). The verdict needs SESOI_u,h (not ratified: PR-0.4) and is computed once it exists.",
        "",
        "| h | eligible effects (class 0 or 1) | independent author groups | any 95% lower bound > 0 reported | note |",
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
        note = "UNDETERMINED by PR-5.4 (no eligible source)" if not eligible else ("fewer than two independent groups: neither SUPPORTED nor REFUTED can hold" if groups < 2 else "verdict awaits SESOI_u,h")
        e5[str(h)] = {"eligible": [e["id"] for _, e in eligible], "independent_groups": groups, "any_lower_bound_above_zero": lower, "note": note}
        lines.append(f"| {h} | {names} | {groups} | {'yes' if lower else 'no'} | {note} |")
    return "\n".join(lines) + "\n", {"rows": rows, "e5_evidence": e5}


# The finance and LMU roots the plan's Part 6 names, with the raw key each was fetched under (None: never fetched).
PLAN_ROOTS = (
    ("Voelker, Kajic and Eliasmith 2019 (the LMU paper)", "lmu2019"), ("Chilkuri and Eliasmith 2021 (the parallel LMU)", "plmu2021"),
    ("Welch and Goyal 2008", "wg2004"), ("Goyal, Welch and Zafirov (the update)", None), ("Campbell and Thompson 2008", "ct2005"),
    ("Rapach, Strauss and Zhou 2010", None), ("Gu, Kelly and Xiu 2020", "gkx2018"), ("Kelly, Malamud and Zhou 2024", "kmz2022"),
    ("Nagel 2025", "nagel2025"), ("McLean and Pontiff 2016", "mp2016"), ("Harvey, Liu and Zhu 2016", "hlz2014"),
    ("Hansen and Lunde 2005", "hl2001"), ("Corsi 2009", "corsi2009"), ("Patton 2011", "patton2011"), ("Clark and West", "cw2005"),
    ("French and Roll 1986", "fr1986"), ("Jegadeesh 1990", None), ("Lehmann 1990", None), ("the M6 competition", "m6_2023"),
    ("Zeng et al. 2023", "zeng2023"), ("Chronos", "chronos2024"), ("TimesFM", "timesfm2024"),
)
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
    queries = [json.loads(x) for x in (C.SEARCH / "queries.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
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
        entry = {"tag": q["tag"], "engine": q["engine"], "query": q["query"], "filter": q.get("filter", ""), "utc": q["utc"], "status": q["status"], "hits_returned": q["n_returned"], "total_reported": q.get("total_reported"), "raw_file_sha256": q["raw_sha256"]}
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
    attempts = [json.loads(x) for x in (C.RAW / "attempts.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    ok_keys = {a["key"] for a in attempts if a.get("ok")}
    failed = sorted({a["key"] for a in attempts if not a.get("ok")} - ok_keys)
    catalogued_raw = {s["raw_key"] for s in cat["sources"]}
    not_catalogued = {k: NOT_CATALOGUED_NOTES.get(k, "retrieved, not assessed (budget); no exclusion reason: to be classified in part 2") for k in sorted(ok_keys - catalogued_raw)}
    roots = [{"root": name, "raw_key": key, "status": "retrieved raw" if key in ok_keys else ("sought, not retrieved" if key in failed else "not sought")} for name, key in PLAN_ROOTS]
    stats = {
        "queries": len(queries), "records_identified_by_search": sum(q["n_returned"] for q in queries), "records_returned_and_screened_by_the_line": n_screened_total,
        "duplicates_removed_before_screening": n_screened_total - len(groups), "records_screened": len(groups), "kept_at_screening": kept_records,
        "excluded_at_screening": dict(sorted(excluded_reasons.items(), key=lambda kv: -kv[1])), "records_with_several_decisions_or_keys": conflicts,
        "reports_sought": len(ok_keys | set(failed)), "reports_not_retrieved": failed, "reports_retrieved": len(ok_keys),
        "reports_retrieved_not_catalogued": not_catalogued, "plan_roots": roots,
    }
    return log, stats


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
    n_e5 = sum(1 for s in cat["sources"] if s.get("screen"))
    n_pass = sum(1 for s in cat["sources"] if s["screen_result"] == "PASS")
    roots = stats["plan_roots"]
    prisma = {
        "prereg": prereg, "utc": C.utc_now(), "standard": "PRISMA 2020 flow counts (the statement itself was not fetchable raw: HTTP 403; see the note)",
        "review_part": "PART 1 of line L1's review (the note's status line and its Part 9): part 2 must extend the catalogue before any E5 verdict or PES value is computed",
        "identification": {"database_and_register_searches": {"queries": stats["queries"], "records": stats["records_identified_by_search"]}, "other_methods": {"seed_corpus_pdfs_in_papers": 14, "roots_named_by_the_plan": len(roots), "roots_retrieved_raw": sum(1 for r in roots if r["status"] == "retrieved raw"), "roots": roots}},
        "screening": {
            "records_returned_by_the_screened_queries": stats["records_returned_and_screened_by_the_line"],
            "duplicates_removed_before_screening": stats["duplicates_removed_before_screening"],
            "records_screened_title_level": stats["records_screened"],
            "excluded_at_screening_by_reason": stats["excluded_at_screening"],
            "kept_at_screening": stats["kept_at_screening"],
            "records_kept_and_excluded_or_kept_under_two_keys": stats["records_with_several_decisions_or_keys"],
            "method": "duplicates removed before counting: decisions are one record when they share identifiers, a normalised title or a kept key; a record kept by any query counts as kept, otherwise as excluded under its first decision's reason (the result review's L1F-19, L1C-13)",
        },
        "retrieval": {"reports_sought": stats["reports_sought"], "reports_retrieved_raw": stats["reports_retrieved"], "reports_not_retrieved": stats["reports_not_retrieved"]},
        "full_text_assessment": {"reports_catalogued": cat["n_sources"], "reports_retrieved_not_catalogued": stats["reports_retrieved_not_catalogued"], "note": "none of the retrieved reports left out of the catalogue was excluded on merit; part 2 classifies them (the result review's L1C-8)"},
        "eligibility_and_inclusion": {
            "sources_catalogued": cat["n_sources"],
            "sources_screened_by_rq9": n_e5,
            "sources_bearing_on_e5": sum(1 for s in cat["sources"] if s["eligibility"]["bears_on_e5"]),
            "screen_pass": n_pass,
            "not_screened_bearing_on_e5": sorted(s["key"] for s in cat["sources"] if s["eligibility"]["bears_on_e5"] and not s.get("screen")),
            "not_screened_rq5": sorted(s["key"] for s in cat["sources"] if "RQ5" in s.get("rqs", []) and not s.get("screen")),
            "effects_catalogued": sum(len(s.get("effects", [])) for s in cat["sources"]),
            "effects_mapped": sum(1 for s in cat["sources"] for e in s.get("effects", []) if e["mapping"]["mapped"]),
        },
        "e5_evidence_by_h": tables["e5_evidence"],
        "stopping_rule": "NOT MET: snowballing was run for a bounded number of rounds under the budget (see the note's search section); the PR-5.6 rule (two rounds adding no eligible source) was not reached",
    }
    C.OUT.mkdir(parents=True, exist_ok=True)
    outputs = {}
    outputs["catalogue.json"] = C.write_json(C.OUT / "catalogue.json", cat)
    data = "".join(json.dumps(e, sort_keys=True, ensure_ascii=False) + "\n" for e in log).encode("utf-8")
    (C.OUT / "search_log.jsonl").write_bytes(data)
    outputs["search_log.jsonl"] = C.sha256_bytes(data)
    outputs["prisma.json"] = C.write_json(C.OUT / "prisma.json", prisma)
    outputs["identity_check.json"] = C.write_json(C.OUT / "identity_check.json", dict(prereg=prereg, **sharpe_identity_check()))
    (C.OUT / "effects_tables.md").write_text(tables_md, encoding="utf-8")
    outputs["effects_tables.md"] = C.sha256_file(C.OUT / "effects_tables.md")
    env = {"python": sys.version.split()[0], "executable": Path(sys.executable).name, "platform": platform.platform(), "flags": {"isolated": sys.flags.isolated, "dont_write_bytecode": sys.dont_write_bytecode}}
    C.write_json(C.OUT / "outputs_manifest.json", {"prereg": prereg, "utc": C.utc_now(), "environment": env, "seeds": "identity_check.json's Monte Carlo: numpy default_rng(20261203), n 4,000,000 per row; nothing else is random", "outputs_sha256": outputs, "mapping_check": f"closed form against bisection, tolerance {TOL}"})
    print(json.dumps({"sources": cat["n_sources"], "effects_mapped": prisma["eligibility_and_inclusion"]["effects_mapped"], "screen_pass": n_pass, "outputs": outputs}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())

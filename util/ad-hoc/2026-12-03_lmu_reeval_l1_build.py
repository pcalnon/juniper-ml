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

Extended by part 4 (2026-12-10; tmp/reeval/briefs/L1_PART4.md; reports/2026-12-03_lmu-skill-reevaluation/l1/
protocol_part4.md, P4-1 to P4-8): pre-registration v1.2's reading is THE reading. ``counted_effect_v12`` chooses PR-2.2's
effect per source per (h, kind) by standing, class, the nearest own horizon (ruling R4) and catalog order;
``map_effect_v12`` maps R3's computed R2 and takes a median over an even number of specifications over the mapped,
signed R2 values (R5; part 3's value kept beside as ``mapping_part3_reading``); ``determinability_v12`` counts under
them and lists the values a median WOULD take, never the median; ``r4_r5_against_part3`` re-runs part 3's reading on
part 3's catalog, checks that it reproduces part 3's committed as-edited determinability.json (P4-A's copy of HEAD's,
tmp/reeval/l1/part4/P4-A/part3_outputs/) and compares v1.2's cell by cell; ``part4_moves`` says what part 4's additions
move. Every source's bearing on E5 or PES is decided by ONE function (util/ad-hoc/2026-12-10_lmu_reeval_l1_part4_common.py,
``bears_on_e5_or_pes``; P4-5 (a)), and ``rounds_accounting_v12`` counts PR-5.6's rule as v1.2 scopes it: each record in
the round of the earliest round query that returned it, each forward set's in-filter citers never screened (distinct
OpenAlex ids), backward sets checked under P4-7, seeds not run, additions bearing on E5 or PES, completeness, and the
never-sought keys reconciled with the deduplicated global count (C3-12). PRISMA reads part 4's re-screening overlay,
full-text, not-retrieved and route-key files and counts part 4's queries apart; additions_part4.json is new. Part 3's
determinability (as edited, as delivered) and part 2's readings are carried verbatim as records, and regrade_part3.json
is no longer rewritten (part 3's record); the post-build step of util/ad-hoc/2026-12-08_lmu_reeval_l1_review3_scenarios.py
is retired (its result is the carried record). No function or module-level constant was removed or renamed. After
part 4's first trial build had been read (2026-12-10, about 15:18Z), two implementation corrections were made so that
the accounting matches protocol_part4.md's text, which did not change (post hoc as to implementation, PR-0.5): a
forward set's screened citers are counted as distinct OpenAlex ids over its pages (P4-5 (h)), not as merged records;
and a logged query that returned no hit is not an unscreened query. After the forks had reported (about 17:52Z), two
more, each raised by P4-K's SUMMARY: a part-4 addition is placed in its round by P4-5 (g), as a never-sought key is,
its stem's round used only where no kept decision carries its key (10 of 240 differ, each listed in prisma.json's
stopping_rule.additions_round_check); and twelve pairs of keys under which one report was kept twice join
KEPT_KEY_ALIASES (a duplicate correction).

Revised by part 4's result review (2026-12-10; lanes F4 and C4, archived in
reports/2026-12-03_lmu-skill-reevaluation/validation/l1-review-p4/; every change post hoc, PR-0.5): a kept record that a
full-text decision resolves as the same report as a cataloged source (FT-DUP or FT-SUPERSEDED, no raw file of its own;
DUPLICATE_FT_CODES) is assessed, so it is no longer counted kept and never sought (C4-5; prisma.json lists them apart);
each round lists its keyword-filtered forward sets that logged no count of all citers, so its outside-filter count is
marked a lower bound (C4-6); map_effect_v12 notes, under R5, that the recorded rho is the median-then-map reading's
(F4-8); the catalog's reading says prisma.json's P4-5 (g) placement governs an addition's round (C4-8); and
additions_part4.json gains result_review_p4_changes, each entry's review4_edits (written by
util/ad-hoc/2026-12-10_lmu_reeval_l1_review4_edits.py). No function or module-level constant was removed or renamed.

Revised by part 5's result review (2026-12-11; lanes F5 and C5, archived in
reports/2026-12-03_lmu-skill-reevaluation/validation/l1-review-p5/; every change post hoc, PR-0.5): P5-S's title-level
decisions made by a keyword rule without the title being read are re-coded "not_screened" by an overlay read after part
5's (tmp/reeval/l1/editor_p5/rescreen_review5.jsonl, C5-2), counted apart in PRISMA's screening counts and per round, and
a round holding one is incomplete; each round's citers outside the keyword filters count a seed work with several
filtered sets once, all its citers less the union of the sets' screened ids (C5-4; the per-set sum kept beside), and a
count resting on part 5's late all-citer queries is labeled as taken at two times, not exact (C5-3); each round lists
its kept records retrieved and not assessed, which leave it incomplete, and the reports sought and not retrieved (C5-5);
a full-text line of the review (tmp/reeval/l1/editor_p5/fulltext_decisions_review5.jsonl, F5-11) is read after part 5's;
the bearing flag's and the stopping rule's labels name the version they are computed under (C5-8); additions_part5.json
gains result_review_p5_changes (each entry's review5_edits, written by util/ad-hoc/2026-12-11_lmu_reeval_l1_review5_edits.py).
No function or module-level constant was removed or renamed.

Revised by session 8's catalog re-edit to the Overtoad's rulings of 2026-12-11T22:32:51Z (2026-12-12, lane E8, under
pre-registration v1.4; every change post hoc, PR-0.5): additions_part5.json gains rulings_s8_changes, each entry's
rulings_s8_edits in any part with the editor's report (written by util/ad-hoc/2026-12-12_lmu_reeval_l1_rulings_edits.py,
run after util/ad-hoc/2026-12-11_lmu_reeval_l1_review5_edits.py), and the catalog's reading names that field; the label
of a keyword-filtered set's outside-filter count taken from part 5's late all-citer queries, and the stopping rule's
rule label, read PR-5.6 as v1.4 words it (ruling A1 of 2026-12-11T22:32:51Z); part5_moves' docstring names the version
it is computed under. No count's computation changed. No function or module-level constant was removed or renamed.
"""

from __future__ import annotations

import importlib.util
import json
import math
import platform
import re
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
# Part 4 (2026-12-10; reports/2026-12-03_lmu-skill-reevaluation/l1/protocol_part4.md): the rules pre-registration v1.2
# adds (R3, R4, R5 and PR-5.6's scoped "bearing on E5 or PES"), from part 4's shared module.
_PART4_COMMON = Path(__file__).resolve().with_name("2026-12-10_lmu_reeval_l1_part4_common.py")


def load_part4_common() -> Any:
    """Load part 4's shared rules by path (the ad-hoc directory is not a package)."""
    spec = importlib.util.spec_from_file_location("lmu_reeval_l1_part4_common", _PART4_COMMON)
    if spec is None or spec.loader is None:
        raise SystemExit(f"cannot load {_PART4_COMMON}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


P4C = load_part4_common()
# P4-A's oos_equity_return records of the entries cataloged before part 4 that have no equity return effect record.
OOS_ANNOTATIONS = P4C.load_oos_annotations()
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


def map_effect_v12(effect: dict[str, Any]) -> dict[str, Any]:
    """Part 4 (pre-registration v1.2; protocol_part4.md P4-2, P4-3): ``map_effect``'s mapping, with ruling R3 (an R2
    against the historical mean computed exactly from the model's and the historical mean's R2 values against a common
    benchmark, labeled computed) and ruling R5 (a median over an even number of specifications of a statistic other than
    an R2, taken over the specifications' mapped, signed R2 values; an odd count selects the same specification either
    way). Both computed by two paths and compared to 1e-12."""
    if effect.get("metric") == "oos_r2_vs_hist_mean" and effect.get("r3_arithmetic"):
        one, two = P4C.r3_computed_r2(effect)
        if effect.get("value") is not None and abs(one - float(effect["value"])) > 5e-6:
            raise SystemExit(f"R3 recomputation disagrees with the recorded value for {effect['id']}: {one} vs {effect['value']}")
        return {"mapped": True, "r2": one, "r2_check": two, "value_recorded": effect.get("value"), "kind": "FITTED", "computed_rule": "R3",
                "assumption": "R3: computed exactly from the R2 values the source reports for the model and the historical mean against a common benchmark on the same rows, 1 - (1 - a)/(1 - b) (v1.2 PR-2.3; protocol_part4.md P4-3)"}
    base = map_effect(effect)
    r5 = P4C.r5_median(effect, map_effect)
    if r5 is None:
        return base
    if not r5.get("mapped"):
        return {"mapped": False, "kind": None, "reason": r5["reason"]}
    out = dict(base, r2=r5["r2"], r2_check=r5["r2_check"], r5={"specifications": r5["specifications"], "mapped_per_specification": r5["mapped_per_specification"], "rule": "R5 (v1.2 PR-2.2; protocol_part4.md P4-2)"},
               assumption=str(base.get("assumption", "")) + "; R5: the median of the specifications' mapped, signed R2 values (v1.2 PR-2.2)")
    if base.get("r2_raw_return_equivalent") is not None:
        out["r2_raw_return_equivalent"] = r5["r2"] * IDIO_SHARE
    if "rho" in out:
        # Result review of part 4 (lane F4, F4-8): under R5 no single rho lies behind r2; base's rho is the median-then-map reading's.
        out["rho_note"] = "rho is the median-then-map reading's (mapping_part3_reading); R5's r2 is the median of the per-specification signed squares"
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
            # Part 4 (v1.2: R3 and R5; protocol_part4.md P4-2, P4-3): THE mapping; part 3's reading kept beside where
            # it differs (a record).
            mapping_v12 = map_effect_v12(effect)
            if mapping_v12 != effect["mapping"]:
                effect["mapping_part3_reading"] = effect["mapping"]
                effect["mapping"] = mapping_v12
            if "volatility" in effect.get("kinds", []):
                effect["classes"] = {}
                continue
            effect["classes"] = {str(h): class_at(effect, h) for h in GRID}
        # Part 4 (v1.2 PR-5.6, the Overtoad's ruling of 2026-12-08T04:30:09Z; protocol_part4.md P4-5 (a)): whether the
        # source bears on E5 or PES, decided by ONE function for every source (part 3's eligibility flag kept beside).
        bears, basis = P4C.bears_on_e5_or_pes(src, OOS_ANNOTATIONS)
        # Result review of part 5 (lane C5, C5-8): the label names the version the flag is computed under.
        src["bears_on_e5_or_pes_v12"] = {"value": bears, "basis": basis, "rule": C.PREREG_VERSION + " PR-5.6; protocol_part4.md P4-5 (a); protocol_part5.md P5-2", "part3_flag_bears_on_e5": (src.get("eligibility") or {}).get("bears_on_e5")}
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


def counted_effect_v12(src: dict[str, Any], h: int, kind: str) -> tuple[list[dict[str, Any]], str | None]:
    """Part 4 (v1.2 PR-2.2, ruling R4; protocol_part4.md P4-1): ``counted_effect``'s order -- a value PR-2.3 maps, then
    an (O1) lower bound, then a headline, then the nearest class -- with the effect whose own horizon H is nearest h
    (the smallest max(H/h, h/H)) before catalog order among effects of the same standing and class."""
    cands = [e for e in src.get("effects", []) if e.get("classes", {}).get(str(h)) is not None and kind in e.get("kinds", [])]
    if not cands:
        return [], None
    order = sorted(range(len(cands)), key=lambda i: (not cands[i]["mapping"]["mapped"], cands[i]["mapping"].get("bound") != "lower", not cands[i].get("headline", False), cands[i]["classes"][str(h)], P4C.r4_ratio(cands[i], h), i))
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
        "PR-2.2 admits one effect per source per (h, kind): where a source has several, the one marked \"yes\" counts under " + C.PREREG_VERSION + " (a value mapped by PR-2.3 first, then an (O1) lower bound, then the headline, then the nearest class, then the nearest own horizon, ruling R4, then catalog order: protocol_part4.md P4-1), chosen before its screen is read (protocol_part3.md P3-1); the others are listed, not counted. The last column gives the effect part 3's reading counted (catalog order), a record. The mapped R2 is " + C.PREREG_VERSION + "'s (ruling R5 for a median over an even number of specifications: P4-2), part 3's value beside where it differs. The screen column gives the effect's unit result (P3-1 as " + C.PREREG_VERSION + " reads it), part 2's two readings beside as records.",
        "",
        "| h | kind | class | effect | source | screen (" + C.PREREG_VERSION + "; part 2's readings as records) | metric | reported | mapped R2 (kind) | raw-return equivalent | counts | part 3's reading (record) |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    counted: dict[tuple[int, str, str], str] = {}
    for h in GRID:
        for kind in KINDS:
            for src in cat["sources"]:
                # Part 4: v1.2's counted effect (R4); part 3's (catalog order) kept as a record column.
                cands, chosen = counted_effect_v12(src, h, kind)
                _, chosen_part3 = counted_effect(src, h, kind)
                if chosen is not None:
                    counted[(h, kind, src["key"])] = chosen
                for eff in cands:
                    cls = eff["classes"][str(h)]
                    m = eff["mapping"]
                    mapped = f"{m['r2']:.6f} ({m['kind']})" if m["mapped"] else (f"lower bound {m['lower_bound_r2']:.6f} ({m['kind']}; O1: never a value)" if m.get("bound") == "lower" else f"not mapped: {m['reason']}")
                    if eff.get("mapping_part3_reading", {}).get("mapped"):
                        mapped += f"; part 3's reading {eff['mapping_part3_reading']['r2']:.6f} (record)"
                    raw_eq = f"{m['r2_raw_return_equivalent']:.6f}" if m.get("r2_raw_return_equivalent") is not None else "-"
                    counts = "yes" if eff["id"] == chosen else f"no ({chosen} counts)"
                    counts_part3 = "yes" if eff["id"] == chosen_part3 else "no"
                    screen = f"{eff.get('screen_v11_result')} (part 2, records: per source {src['screen_result_part2_per_source']}; per claim {src['screen_result_part2_per_claim']})"
                    rows.append({"h": h, "kind": kind, "class": cls, "effect": eff["id"], "source": src["key"], "screen_v11": eff.get("screen_v11_result"), "screen_part2_per_source": src["screen_result_part2_per_source"], "screen_part2_per_claim": src["screen_result_part2_per_claim"], "mapped": m, "counts": eff["id"] == chosen, "counts_part3_reading": eff["id"] == chosen_part3, "computed_from_reported": bool(eff.get("computed_from_reported"))})
                    lines.append(f"| {h} | {kind} | {cls} | {eff['id']} | {src['key']} | {screen} | {eff['metric']} | {eff.get('value_text') or eff.get('value')} | {mapped} | {raw_eq} | {counts} | {counts_part3} |")
    lines += [
        "",
        "## Evidence PR-5.4 needs per use case and horizon (E5 concerns return targets; the same evidence serves U1 and U2)",
        "",
        "Eligible = passes RQ9's screen as " + C.PREREG_VERSION + "'s PR-5.2 grades it (the effect's own unit: S1, S2 and S5 per unit, S3 and S4 per source; protocol_part3.md P3-1 with protocol_part4.md P4-4), maps to a VALUE by PR-2.3 (an (O1) lower bound is listed apart), setting class 0 or 1 at h, and is the effect PR-2.2's one effect per source per (h, kind) counts under " + C.PREREG_VERSION + " (ruling R4). Independent author groups follow ruling (l) (P3-6). No verdict is computed here: the counts only (PR-0.4); the bounds and their widening are in the Determinability section.",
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


# Part 4 (2026-12-10): part 3's committed outputs as its result review edited them (a copy of the files at HEAD, made by
# P4-A before any part-4 build; their sha256 equal HEAD's), against which R4 and R5 are compared cell by cell.
PART3_AS_EDITED_DIR = C.L1_TMP / "part4" / "P4-A" / "part3_outputs"
# Part 5 (2026-12-11): part 4's committed outputs as its result review edited them (a copy of the files at HEAD, made by
# P5-A before any part-5 build), carried as records; step 1's moves, from the trial builds on the T0 snapshot.
PART4_AS_EDITED_DIR = C.L1_TMP / "part5" / "P5-A" / "part4_outputs"
STEP1_MOVES = C.L1_TMP / "part5" / "P5-A" / "step1_moves.json"
Q6_RECORD = C.L1_TMP / "part5" / "P5-A" / "q6_us_all_stocks.json"
# Part 5: the record of the integration correction of kind labels outside PR-2.2's kinds (post hoc, PR-0.5).
KINDS_FIX_RECORD = C.L1_TMP / "part5" / "P5-A" / "kinds_fix.json"


def _counted_v12(src: dict[str, Any], h: int, kind: str) -> dict[str, Any] | None:
    """Part 4 (v1.2; P4-1): the effect PR-2.2 counts for a source at (h, kind), chosen BEFORE its screen is read."""
    if src.get("q6_check") or src.get("discovery_only"):
        return None
    cands, chosen = counted_effect_v12(src, h, kind)
    return next((e for e in cands if e["id"] == chosen), None) if chosen else None


def _value_of(effect: dict[str, Any], reading: str) -> float | None:
    """The mapped R2 a reading gives an effect: v1.2's (the effect's mapping) or part 3's (its record, where it
    differs). A value is listed, never combined into a median (PR-0.4)."""
    m = effect.get("mapping_part3_reading") if reading == "part3" and effect.get("mapping_part3_reading") else effect["mapping"]
    return m.get("r2") if m.get("mapped") else None


def _pes_by(cat: dict[str, Any], h: int, kind: str, chooser, reading: str = "v1.2") -> dict[str, Any]:
    """PR-2.2's determinability at (h, kind) with a given counted-effect rule (``_counted_v12``: v1.2's; ``_counted_v11``:
    part 3's catalog order), as ``_pes_v11`` counts it, and the counted values listed per source (never a median)."""
    per_source: dict[str, tuple[int, dict[str, Any], dict[str, Any]]] = {}
    left_out: dict[str, str] = {}
    for src in cat["sources"]:
        e = chooser(src, h, kind)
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
    limit = row["class"] if row.get("class") is not None else 3
    row["counted_values_listed_never_a_median"] = {k: {"effect": e["id"], "class": cls, "r2": _value_of(e, reading), "kind": e["mapping"].get("kind")} for k, (cls, _, e) in sorted(per_source.items()) if cls <= limit}
    return row


def _pr54_by(cat: dict[str, Any], h: int, chooser, reading: str = "v1.2") -> dict[str, Any]:
    """PR-5.4's evidence at h (counts only) with a given counted-effect rule, as ``_pr54_v11`` counts it, the eligible
    values listed (never a median or a comparison with any SESOI)."""
    values: dict[str, tuple[dict[str, Any], dict[str, Any]]] = {}
    bounds: dict[str, tuple[dict[str, Any], dict[str, Any]]] = {}
    for src in cat["sources"]:
        for kind in KINDS:
            e = chooser(src, h, kind)
            if e is None or e["classes"][str(h)] not in (0, 1) or e.get("screen_v11_result") != "PASS":
                continue
            if e["mapping"]["mapped"]:
                values[e["id"]] = (src, e)
            elif e["mapping"].get("bound") == "lower":
                bounds[e["id"]] = (src, e)
    out = {"values": _bound_counts(list(values.values()), h), "o1_lower_bounds_apart": _bound_counts(list(bounds.values()), h)}
    out["values"]["values_listed_never_a_median"] = {eid: _value_of(e, reading) for eid, (_, e) in sorted(values.items())}
    return out


def determinability_v12(cat: dict[str, Any]) -> tuple[dict[str, Any], str]:
    """Part 4: counts only under v1.2 (THE reading): per (h, kind) PR-2.2's determinability with R4's counted effect and
    R5's values (listed, never a median), per h PR-5.4's evidence."""
    pes = {f"{h}|{kind}": _pes_by(cat, h, kind, _counted_v12) for h in GRID for kind in KINDS}
    pr54 = {str(h): _pr54_by(cat, h, _counted_v12) for h in GRID}
    lines = ["", "## Determinability under " + C.PREREG_VERSION + " (counts only: no median, no PES value, no E5 verdict; PR-0.4)", "",
             "The reading " + C.PREREG_VERSION + " binds (protocol_part4.md with protocol_part3.md): PR-5.2 per unit, (h) and R3 computed R2 values in, (O1) bounds never in PES, PR-2.2's counted effect by standing, class, nearest own horizon (R4) and catalog order, a median over an even number of specifications taken over the mapped, signed R2 values (R5), groups by ORCID or full name. Each cell: the class at which PR-2.2's pooling holds three eligible effects from two independent author groups, or UNDETERMINED with the effects and groups reached at class 3; then the sources counted with the values a median WOULD take there (listed, never their median).", "",
             "| h | kind | state (effects, groups) | sources counted (effect, class, R2) | counted but not eligible |", "| --- | --- | --- | --- | --- |"]
    for h in GRID:
        for kind in KINDS:
            r = pes[f"{h}|{kind}"]
            vals = r["counted_values_listed_never_a_median"]
            counted_txt = "; ".join(f"{k} ({v['effect']}, {v['class']}" + (f", {vals[k]['r2']:.6f}" if k in vals and vals[k]["r2"] is not None else "") + ")" for k, v in r["counted_effects"].items()) or "none"
            left = "; ".join(f"{k}: {v}" for k, v in r["counted_but_not_eligible"].items()) or "-"
            lines.append(f"| {h} | {kind} | {_cell(r)} | {counted_txt} | {left} |")
    lines += ["", "PR-5.4 per h under " + C.PREREG_VERSION + " (U1 and U2 see the same evidence): eligible screened class-0 or class-1 values (with their R2, listed), their independent author groups, how many carry a t of the same statistic, and how many of those have a one-sided 95% lower bound above 0, unwidened and as PR-2.2 widens them; the (O1) lower bounds counted apart.", "",
              "| h | values: eligible (id, R2) | groups | with a bound | LB>0 unwidened | LB>0 widened | (O1) bounds apart: ids | groups | with a bound | LB>0 unwidened | LB>0 widened |", "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for h in GRID:
        v, b = pr54[str(h)]["values"], pr54[str(h)]["o1_lower_bounds_apart"]
        listed = ", ".join(f"{eid} {val:.6f}" for eid, val in v["values_listed_never_a_median"].items()) or "none"
        lines.append(f"| {h} | {len(v['eligible'])} ({listed}) | {v['independent_groups']} | {v['with_bound_of_same_statistic']} | {v['lb_above_0_unwidened']} | {v['lb_above_0_widened']} | {len(b['eligible'])} ({', '.join(b['eligible']) or 'none'}) | {b['independent_groups']} | {b['with_bound_of_same_statistic']} | {b['lb_above_0_unwidened']} | {b['lb_above_0_widened']} |")
    return {"pes_by_h_kind": pes, "pr54_by_h": pr54}, "\n".join(lines) + "\n"


def _state(row: dict[str, Any]) -> tuple[Any, int, int]:
    return (row.get("class"), row["effects"], row["groups"])


def r4_r5_against_part3(cat: dict[str, Any]) -> tuple[dict[str, Any], str]:
    """Part 4 (the brief's step 2): on part 3's catalog (every source but part 4's), part 3's reading (catalog order;
    the median of a statistic, then mapped) against v1.2's (R4, R5), cell by cell; part 3's reading must reproduce the
    as-edited determinability.json part 3 committed (P4-A's copy of HEAD's). Counts and listed values only."""
    with open(PART3_AS_EDITED_DIR / "determinability.json", encoding="utf-8") as handle:
        ref = json.load(handle)
    part3_cat = dict(cat, sources=[s for s in cat["sources"] if s.get("part") not in (4, 5)])
    cells, not_reproduced, lines = [], [], []
    for h in GRID:
        for kind in KINDS:
            name = f"{h}|{kind}"
            p3 = _pes_by(part3_cat, h, kind, _counted_v11, "part3")
            v12 = _pes_by(part3_cat, h, kind, _counted_v12, "v1.2")
            old = ref["pes_by_h_kind"][name]
            if _state(p3) != _state(old) or p3["sources"] != old["sources"] or p3["counted_effects"] != old["counted_effects"]:
                not_reproduced.append(name)
            changes = []
            for src in part3_cat["sources"]:
                a, b = _counted_v11(src, h, kind), _counted_v12(src, h, kind)
                if a is None and b is None:
                    continue
                va, vb = (_value_of(a, "part3") if a else None), (_value_of(b, "v1.2") if b else None)
                if (a or {}).get("id") != (b or {}).get("id") or va != vb:
                    changes.append({"source": src["key"], "part3_effect": (a or {}).get("id"), "v12_effect": (b or {}).get("id"), "part3_r2": va, "v12_r2": vb,
                                    "eligible_part3": src["key"] in p3["sources"], "eligible_v12": src["key"] in v12["sources"], "rule": "R4" if (a or {}).get("id") != (b or {}).get("id") else "R5"})
            cells.append({"cell": name, "state_part3_as_edited": _cell(p3), "state_v12": _cell(v12), "state_unchanged": _state(p3) == _state(v12) and p3["sources"] == v12["sources"], "counted_changes": changes})
    pr54 = []
    for h in GRID:
        p3, v12, old = _pr54_by(part3_cat, h, _counted_v11, "part3"), _pr54_by(part3_cat, h, _counted_v12, "v1.2"), ref["pr54_by_h"][str(h)]
        fields = ("eligible", "independent_groups", "with_bound_of_same_statistic", "lb_above_0_unwidened", "lb_above_0_widened")
        if any(p3["values"][f] != old["values"][f] for f in fields) or any(p3["o1_lower_bounds_apart"][f] != old["o1_lower_bounds_apart"][f] for f in fields):
            not_reproduced.append(f"pr54|{h}")
        pr54.append({"h": h, "part3_as_edited": {f: p3["values"][f] for f in fields} | {"values": p3["values"]["values_listed_never_a_median"]}, "v12": {f: v12["values"][f] for f in fields} | {"values": v12["values"]["values_listed_never_a_median"]},
                     "counts_unchanged": all(p3["values"][f] == v12["values"][f] for f in fields[1:]) and len(p3["values"]["eligible"]) == len(v12["values"]["eligible"])})
    moved_states = [c["cell"] for c in cells if not c["state_unchanged"]]
    changed_cells = [c for c in cells if c["counted_changes"]]
    lines += ["", "## R4 and R5 against part 3's as-edited tables (part 3's catalog; counts and listed values only)", "",
              f"Part 3's reading (catalog order; the median of a statistic, then mapped) re-run here on part 3's catalog reproduces part 3's committed as-edited determinability.json: {'yes, every cell and PR-5.4 row' if not not_reproduced else 'NO: ' + ', '.join(not_reproduced)}. Cells whose state (class, effects, groups) or eligible sources change under v1.2's R4 and R5: {', '.join(moved_states) or 'none'}. Where a counted effect or its value changes (an effect that is not eligible is listed too, marked):", "",
              "| cell | state (part 3, as edited) | state (v1.2) | source | part 3's counted effect (R2) | v1.2's counted effect (R2) | rule | eligible (part 3 / v1.2) |", "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for c in changed_cells:
        for ch in c["counted_changes"]:
            r2a = f"{ch['part3_r2']:.6f}" if isinstance(ch["part3_r2"], float) else "-"
            r2b = f"{ch['v12_r2']:.6f}" if isinstance(ch["v12_r2"], float) else "-"
            lines.append(f"| {c['cell']} | {c['state_part3_as_edited']} | {c['state_v12']} | {ch['source']} | {ch['part3_effect']} ({r2a}) | {ch['v12_effect']} ({r2b}) | {ch['rule']} | {'yes' if ch['eligible_part3'] else 'no'} / {'yes' if ch['eligible_v12'] else 'no'} |")
    lines += ["", "PR-5.4 rows on part 3's catalog, part 3's reading against v1.2's (eligible values with their R2; counts):", "", "| h | part 3, as edited | v1.2 | counts unchanged |", "| --- | --- | --- | --- |"]

    def fmt(d: dict[str, Any]) -> str:
        listed = ", ".join(f"{k} {v:.6f}" for k, v in d["values"].items()) or "none"
        return f"{len(d['eligible'])} ({listed}), groups {d['independent_groups']}, bounds {d['with_bound_of_same_statistic']}, LB>0 {d['lb_above_0_unwidened']}/{d['lb_above_0_widened']}"

    for r in pr54:
        lines.append(f"| {r['h']} | {fmt(r['part3_as_edited'])} | {fmt(r['v12'])} | {'yes' if r['counts_unchanged'] else 'NO'} |")
    out = {"reference": "tmp/reeval/l1/part4/P4-A/part3_outputs/determinability.json (part 3's committed as-edited file, sha256 " + C.sha256_file(PART3_AS_EDITED_DIR / "determinability.json") + ")",
           "part3_reading_reproduces_reference": not not_reproduced, "not_reproduced": not_reproduced, "cells_whose_state_changes": moved_states,
           "cells": cells, "pr54": pr54, "note": "counts and listed values only: no median, no PES value, no E5 verdict (PR-0.4)"}
    return out, "\n".join(lines) + "\n"


def part4_moves(cat: dict[str, Any], det_v12: dict[str, Any]) -> tuple[dict[str, Any], str]:
    """Part 4: what part 4's additions and edits move under v1.2 -- the full catalog against part 3's catalog, both read
    under v1.2 (counts only). Part 5: both sides leave part 5's entries out, so the record keeps its meaning."""
    part3_cat = dict(cat, sources=[s for s in cat["sources"] if s.get("part") not in (4, 5)])
    part4_cat = dict(cat, sources=[s for s in cat["sources"] if s.get("part") != 5])
    cells, rows = [], []
    for h in GRID:
        for kind in KINDS:
            name = f"{h}|{kind}"
            base, full = _pes_by(part3_cat, h, kind, _counted_v12), _pes_by(part4_cat, h, kind, _counted_v12)
            if _state(base) != _state(full) or base["sources"] != full["sources"]:
                cells.append({"cell": name, "without_part4": _cell(base), "with_part4": _cell(full), "sources_added": sorted(set(full["sources"]) - set(base["sources"]))})
    for h in GRID:
        base, full = _pr54_by(part3_cat, h, _counted_v12), _pr54_by(part4_cat, h, _counted_v12)
        if base["values"]["eligible"] != full["values"]["eligible"] or base["o1_lower_bounds_apart"]["eligible"] != full["o1_lower_bounds_apart"]["eligible"]:
            rows.append({"h": h, "without_part4": base["values"]["eligible"], "with_part4": full["values"]["eligible"], "o1_without": base["o1_lower_bounds_apart"]["eligible"], "o1_with": full["o1_lower_bounds_apart"]["eligible"]})
    lines = ["", "## What part 4's additions move under " + C.PREREG_VERSION + " (counts only)", "", "Cells: " + ("; ".join(f"{c['cell']}: {c['without_part4']} -> {c['with_part4']} (added: {', '.join(c['sources_added']) or 'none'})" for c in cells) or "none moves") + ".",
             "", "PR-5.4 rows: " + ("; ".join(f"h {r['h']}: {r['without_part4']} -> {r['with_part4']}" for r in rows) or "none moves") + "."]
    return {"cells": cells, "pr54": rows, "note": C.PREREG_VERSION + "'s reading on the catalog without part 4's entries against the full catalog"}, "\n".join(lines) + "\n"


# Part 2 began at this UTC time (tmp/reeval/l1/LOG.md): queries logged from it on are part 2's.
PART2_START = "2026-12-04T00:15:00Z"
# Part 3 began at this UTC time (T0 in tmp/reeval/l1/LOG.md): queries logged from it on are part 3's.
PART3_START = "2026-12-07T22:59:01Z"
# Part 4 began at this UTC time (its T0 in tmp/reeval/l1/LOG.md): queries logged from it on are part 4's.
PART4_START = "2026-12-10T14:49:58Z"
# Part 5 began at this UTC time (its T0 in tmp/reeval/l1/LOG.md): queries logged from it on are part 5's
# (protocol_part5.md P5-6); part 4's end there.
PART5_START = "2026-12-11T12:14:50Z"
# Part 5 (v1.3 PR-5.6, ruling S10; protocol_part5.md P5-2): the count of all citers of each keyword-filtered forward set
# that logged none, from one OpenAlex metadata query per set, its UTC recorded (taken at part 5's time).
S10_COUNTS_FILE = ("part5", "P5-A", "s10_counts.jsonl")
# Result review of part 5 (2026-12-11; every change post hoc, PR-0.5): the editor's overlay re-coding P5-S's unread
# keyword-rule decisions "not_screened" (C5-2), its full-text line restoring FT-HORIZON (F5-11), and its edits report.
REVIEW5_RESCREEN = ("editor_p5", "rescreen_review5.jsonl")
REVIEW5_FULLTEXT = ("editor_p5", "fulltext_decisions_review5.jsonl")
REVIEW5_REPORT = ("editor_p5", "review5_edits_report.json")
# Session 8's catalog re-edit to the rulings of 2026-12-11T22:32:51Z (every change post hoc, PR-0.5): its edits report.
RULINGS_S8_REPORT = ("editor_s8", "rulings_edits_report.json")
# The decision value the review's overlay gives a title-level decision made without reading the title.
NOT_SCREENED = "not_screened"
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
# Part 4 (P4-K's same-title sweep of its pool, 2026-12-10; a duplicate correction made after the forks had worked, not
# a rule): one report kept under two keys by different screens, the second key of each pair read as the first. Ten pairs
# carry the same title in their kept decisions; kps2019ipca is Kelly, Pruitt and Su (2019) and leung2000 is Leung, Daouk
# and Chen (2000), the reports kps2019 and ldc2000 name.
KEPT_KEY_ALIASES.update({
    "oaw7171866153": "berkman2026", "oaw7223577626": "bhatti2026", "oaw4417144987": "chen2025crash", "oaw3006827629": "gssh2025",
    "kps2019ipca": "kps2019", "leung2000": "ldc2000", "mz2016trees": "mz2016", "rubesam2022": "oaw4226061267",
    "wang2022optcon": "oaw4310928421", "uddin2023gnn": "oaw4387267332", "wang2026fi": "oaw7160552681", "singh2026": "oaw7167210483",
})
# Result review of part 4 (lane C4, C4-5): the full-text codes that resolve a kept record as the same report as a cataloged
# source without a raw file of its own (protocol_part4.md P4-5 (c): assessed in full text, excluded with an FT code).
DUPLICATE_FT_CODES = ("FT-DUP", "FT-SUPERSEDED")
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
    # Part 4 (protocol_part4.md P4-8): part 4's overlay (tmp/reeval/l1/part4/rescreen.jsonl) is read after part 3's.
    # Part 5 (protocol_part5.md P5-6): part 5's overlay (tmp/reeval/l1/part5/rescreen.jsonl) is read after part 4's.
    # Result review of part 5 (C5-2): the editor's overlay (P5-S's unread keyword-rule decisions re-coded not_screened)
    # is read last.
    for line in _jsonl(C.L1_TMP / "part3" / "rescreen.jsonl") + _jsonl(C.L1_TMP / "part4" / "rescreen.jsonl") + _jsonl(C.L1_TMP / "part5" / "rescreen.jsonl") + _jsonl(C.L1_TMP.joinpath(*REVIEW5_RESCREEN)):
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
            # Result review of part 5 (C5-2): decisions made by a keyword rule without the title being read.
            unread_here = sum(1 for d in screen["decisions"] if d["decision"] == NOT_SCREENED)
            if unread_here:
                entry["not_screened_unread_rule_codes"] = unread_here
        log.append(entry)
    groups: dict[int, list[dict[str, Any]]] = {}
    for i, d in enumerate(decisions):
        groups.setdefault(record[i], []).append({"tag": d["_tag"], "decision": d["decision"], "reason": d.get("reason"), "key": d.get("key"), "hit": (d.get("ids") or {}).get("openalex") or f"{d['_tag']}#{d.get('i')}"})
    kept_records, excluded_reasons, conflicts, discovery_only_records = 0, {}, [], 0
    not_reached_budget: dict[str, int] = {}
    # Result review of part 5 (C5-2): a record whose every decision is not_screened was not screened at title level.
    unread_records = 0
    for recs in groups.values():
        kept = [x for x in recs if x["decision"] == "kept"]
        if kept:
            kept_records += 1
            if len(kept) < len(recs) or len({x["key"] for x in kept}) > 1:
                conflicts.append({"keys": sorted({x["key"] for x in kept}), "decisions": recs})
        elif all(x["decision"] == NOT_SCREENED for x in recs):
            unread_records += 1
        elif any(x["reason"] == "D-REVIEW" for x in recs):
            # Part 3 (ruling (m), P3-7): a review or survey is admitted and coded discovery only, not excluded -- by any
            # screen that recognized it as one (P3-S1's SUMMARY.txt, 6g: an earlier screen's E-TYPE or E-DUP on the
            # same record does not make it an exclusion).
            discovery_only_records += 1
        elif recs[0]["reason"] in ("E-PRIORITY", "E-BUDGET"):
            # Part 3 (P3-8): a budget code, never a merit exclusion: the record was not reached.
            not_reached_budget[recs[0]["reason"]] = not_reached_budget.get(recs[0]["reason"], 0) + 1
        else:
            # Result review of part 5 (C5-2): the first decision made by reading the title decides.
            reason = next((x["reason"] for x in recs if x["decision"] != NOT_SCREENED), recs[0]["reason"])
            excluded_reasons[reason] = excluded_reasons.get(reason, 0) + 1
    # Part 2's increment: records whose first decision came from a part-2 query (logged from PART2_START on, before
    # PART3_START); part 3's likewise from PART3_START on (a re-run tag counts at its last logging).
    part2_tags = {q["tag"] for q in queries if PART2_START <= q["utc"] < PART3_START}
    # Part 4: part 3's queries end where part 4's begin (PART4_START); part 4's are counted apart.
    part3_tags = {q["tag"] for q in queries if PART3_START <= q["utc"] < PART4_START}
    # Part 5: part 4's queries end where part 5's begin (PART5_START); part 5's are counted apart.
    part4_tags = {q["tag"] for q in queries if PART4_START <= q["utc"] < PART5_START}
    part5_tags = {q["tag"] for q in queries if q["utc"] >= PART5_START}
    # Part 3: which part's query first gave each record its budget code (the record never kept).
    budget_by_part: dict[str, int] = {}
    for recs in groups.values():
        if not any(x["decision"] == "kept" or x["reason"] == "D-REVIEW" for x in recs) and recs[0]["reason"] in ("E-PRIORITY", "E-BUDGET"):
            part = "part 5" if recs[0]["tag"] in part5_tags else ("part 4" if recs[0]["tag"] in part4_tags else ("part 3" if recs[0]["tag"] in part3_tags else ("part 2" if recs[0]["tag"] in part2_tags else "part 1")))
            budget_by_part[part] = budget_by_part.get(part, 0) + 1
    first_tag = {}
    for i, d in enumerate(decisions):
        first_tag.setdefault(record[i], d["_tag"])
    part2_groups = [r for r, tag in first_tag.items() if tag in part2_tags]
    part2_kept = sum(1 for r in part2_groups if any(x["decision"] == "kept" for x in groups[r]))
    part3_groups = [r for r, tag in first_tag.items() if tag in part3_tags]
    part3_kept = sum(1 for r in part3_groups if any(x["decision"] == "kept" for x in groups[r]))
    part4_groups = [r for r, tag in first_tag.items() if tag in part4_tags]
    part4_kept = sum(1 for r in part4_groups if any(x["decision"] == "kept" for x in groups[r]))
    part5_groups = [r for r, tag in first_tag.items() if tag in part5_tags]
    part5_kept = sum(1 for r in part5_groups if any(x["decision"] == "kept" for x in groups[r]))
    attempts = [json.loads(x) for x in (C.RAW / "attempts.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    q6_raw = {s["raw_key"] for s in cat["sources"] if s.get("q6_check")} | Q6_EXTRA_RAW_KEYS
    # Part 3: an attempt under one of part A's extra raw keys made from PART3_START on is the review's, not the Q6
    # check's (P3-K fetched NBER w11188 under raw key abm2005 seeking the review report: another paper, not the report).
    review_attempts = [a for a in attempts if a["key"] not in q6_raw or (a["key"] in Q6_EXTRA_RAW_KEYS and a.get("utc", "") >= PART3_START)]
    # PRISMA counts REPORTS, not fetch attempts: a raw key is mapped to its report (the catalog key whose raw_key it
    # is, a route key's report, or itself); a fetched file that is not the report does not retrieve it. Part 3's route
    # keys (tmp/reeval/l1/part3/route_keys.jsonl) join part 2's.
    part3_routes = _jsonl(C.L1_TMP / "part3" / "route_keys.jsonl") + _jsonl(C.L1_TMP / "part4" / "route_keys.jsonl") + _jsonl(C.L1_TMP / "part5" / "route_keys.jsonl")
    route_keys = dict(ROUTE_KEYS) | {r["raw_key"]: r["report"] for r in part3_routes}
    not_the_report = NOT_THE_REPORT | {r["raw_key"] for r in part3_routes if r.get("not_the_report")}
    raw_to_report = {s["raw_key"]: s["key"] for s in cat["sources"]} | route_keys
    catalog_keys = {s["key"] for s in cat["sources"]}

    def report_of(raw_key: str) -> str:
        return raw_to_report.get(raw_key, raw_key)

    ok_keys = {a["key"] for a in review_attempts if a.get("ok")}
    ok_reports = {report_of(k) for k in ok_keys - not_the_report}
    no_route = _jsonl(C.L1_TMP / "part2" / "not_retrieved.jsonl") + _jsonl(C.L1_TMP / "part3" / "not_retrieved.jsonl") + _jsonl(C.L1_TMP / "part4" / "not_retrieved.jsonl") + _jsonl(C.L1_TMP / "part5" / "not_retrieved.jsonl")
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
    # Part 5 (protocol_part5.md P5-3, P5-6): part 5's lines follow part 4's (step 1 re-codes part 4's FT-NOOOS and
    # FT-HORIZON exclusions that v1.3's rulings S1 and S2 catalog).
    # Result review of part 5 (F5-11): the editor's full-text line (restoring part 4's FT-HORIZON) is read last.
    for d in _jsonl(C.L1_TMP / "part2" / "fulltext_decisions.jsonl") + _jsonl(C.L1_TMP / "part3" / "fulltext_decisions.jsonl") + _jsonl(C.L1_TMP / "part4" / "fulltext_decisions.jsonl") + _jsonl(C.L1_TMP / "part5" / "fulltext_decisions.jsonl") + _jsonl(C.L1_TMP.joinpath(*REVIEW5_FULLTEXT)):
        ft[d.get("raw_key") or d.get("key")] = d
    ft_excluded = {k: d for k, d in ft.items() if d.get("decision") == "excluded" and k in ok_keys and k not in catalogued_raw and k not in not_the_report}
    ft_discovery = {k: d for k, d in ft.items() if d.get("decision") == "discovery_only" and k in ok_keys and k not in catalogued_raw and k not in not_the_report}
    assessed_reports = {report_of(k) for k in catalogued_raw} | {report_of(k) for k in ft_excluded} | {report_of(k) for k in ft_discovery}
    # Part 3: a full-text decision "not_assessed" (a retrieved file that could not be read) gives its reason here.
    unread = {report_of(k): f"retrieved, not assessed in full text: {d.get('reason')}" for k, d in ft.items() if d.get("decision") == "not_assessed"}
    # A part-3 not-retrieved line for a report whose file was fetched (a scan without a usable text layer: ab2007)
    # gives the same reason; the report counts as retrieved and not assessed, as ab1998 does.
    for r in _jsonl(C.L1_TMP / "part3" / "not_retrieved.jsonl") + _jsonl(C.L1_TMP / "part4" / "not_retrieved.jsonl") + _jsonl(C.L1_TMP / "part5" / "not_retrieved.jsonl"):
        if report_of(r.get("key") or "") in ok_reports and r.get("key") not in catalog_keys and not r.get("superseded"):
            unread.setdefault(report_of(r["key"]), f"retrieved, not assessed in full text: {r.get('why')}")
    not_assessed = {r: NOT_CATALOGUED_NOTES.get(r, unread.get(r, "retrieved, not assessed in full text; no exclusion reason")) for r in sorted(ok_reports - assessed_reports - catalog_keys)}
    # Result review of part 5 (C5-5): every kept record whose latest full-text decision is "not_assessed" (with or without
    # a raw file of its own) and that no other decision assessed, by its kept key, for the per-round coverage limit.
    not_assessed_records: dict[str, dict[str, Any]] = {}
    for k, d in ft.items():
        if d.get("decision") != "not_assessed" or not d.get("key"):
            continue
        rk = KEPT_KEY_ALIASES.get(d["key"], d["key"])
        if rk in catalog_keys or report_of(rk) in assessed_reports or report_of(k) in assessed_reports:
            continue
        reason = str(d.get("reason") or "")
        not_assessed_records[rk] = {"by": d.get("by"), "reason": reason[:240], "budget": "budget" in reason.casefold()}
    for r, why in not_assessed.items():
        not_assessed_records.setdefault(KEPT_KEY_ALIASES.get(r, r), {"by": None, "reason": str(why)[:240], "budget": "budget" in str(why).casefold()})
    ft_codes: dict[str, int] = {}
    for d in ft_excluded.values():
        ft_codes[d.get("code", "?")] = ft_codes.get(d.get("code", "?"), 0) + 1
    roots = [{"root": name, "report": key, "status": "retrieved raw" if key in ok_reports else ("sought, not retrieved" if key in failed_reports else "not sought")} for name, key in PLAN_ROOTS]
    # Records kept at screening whose report was never sought: not reached (budget), never excluded on merit.
    kept_keys = {KEPT_KEY_ALIASES.get(x["key"], x["key"]) for recs in groups.values() for x in recs if x["decision"] == "kept" and x.get("key")}
    never_sought = sorted(k for k in kept_keys if report_of(k) not in ok_reports | failed_reports | catalog_keys)
    # Result review of part 4 (lane C4, C4-5; protocol_part4.md P4-5 (c)): a kept record that a full-text decision resolves
    # as the same report as a cataloged source (FT-DUP or FT-SUPERSEDED, with no raw file of its own) was assessed in full
    # text, excluded with an FT code, so it is not kept and never sought; it is listed apart.
    resolved_as_duplicates = {KEPT_KEY_ALIASES.get(d["key"], d["key"]): d for d in ft.values() if d.get("decision") == "excluded" and d.get("code") in DUPLICATE_FT_CODES and not d.get("raw_key") and d.get("key")}
    resolved_never_sought = [{"record": k, "code": resolved_as_duplicates[k].get("code"), "by": resolved_as_duplicates[k].get("by"), "reason": resolved_as_duplicates[k].get("reason")} for k in never_sought if k in resolved_as_duplicates]
    never_sought = [k for k in never_sought if k not in resolved_as_duplicates]
    stats = {
        "queries": len(queries), "queries_part2": len(part2_tags), "records_identified_by_search": sum(q["n_returned"] for q in queries),
        "records_identified_part2": sum(q["n_returned"] for q in queries if q["tag"] in part2_tags), "records_returned_and_screened_by_the_line": n_screened_total,
        "duplicates_removed_before_screening": n_screened_total - len(groups), "records_screened": len(groups) - unread_records, "kept_at_screening": kept_records,
        # Result review of part 5 (C5-2): records coded at title level without being read, not screened (counted apart).
        "records_coded_unread_not_screened": unread_records,
        "records_first_screened_in_part2": len(part2_groups), "kept_at_screening_part2": part2_kept,
        "queries_part3": len(part3_tags), "records_identified_part3": sum(q["n_returned"] for q in queries if q["tag"] in part3_tags),
        "queries_part4": len(part4_tags), "records_identified_part4": sum(q["n_returned"] for q in queries if q["tag"] in part4_tags),
        "records_first_screened_in_part4": len(part4_groups), "kept_at_screening_part4": part4_kept,
        "queries_part5": len(part5_tags), "records_identified_part5": sum(q["n_returned"] for q in queries if q["tag"] in part5_tags),
        "records_first_screened_in_part5": len(part5_groups), "kept_at_screening_part5": part5_kept,
        # Part 4 (P4-5 (g)): each record's decisions (query tag, decision, code, key), for the per-round accounting.
        "_record_groups": groups,
        "records_first_screened_in_part3": len(part3_groups), "kept_at_screening_part3": part3_kept,
        "decisions_rescreened_in_part3": dict(sorted(rescreened.items())), "discovery_only_at_screening": discovery_only_records,
        "not_reached_budget_codes": dict(sorted(not_reached_budget.items())), "not_reached_budget_by_part": dict(sorted(budget_by_part.items())),
        "unscreened_queries": sorted(q["tag"] for q in queries if q["tag"] not in screens),
        "excluded_at_screening": dict(sorted(excluded_reasons.items(), key=lambda kv: -kv[1])), "records_with_several_decisions_or_keys": conflicts,
        "reports_sought": len(ok_reports | failed_reports), "reports_not_retrieved": failed, "reports_retrieved": len(ok_reports),
        "fetched_files_that_are_not_the_report": sorted(ok_keys & not_the_report),
        "reports_discovery_only_at_full_text": {k: {"code": d.get("code"), "reason": d.get("reason"), "by": d.get("by")} for k, d in sorted(ft_discovery.items())},
        "kept_at_screening_never_sought": never_sought,
        "kept_records_resolved_as_duplicates_at_full_text": resolved_never_sought,
        "reports_not_retrieved_no_open_route": sorted(no_route_keys),
        "published_versions_not_retrieved_working_paper_cataloged": version_notes,
        "reports_excluded_at_full_text": {k: {"code": d.get("code"), "reason": d.get("reason"), "by": d.get("by")} for k, d in sorted(ft_excluded.items())},
        "reports_excluded_at_full_text_by_code": dict(sorted(ft_codes.items())),
        "reports_retrieved_not_assessed": not_assessed, "plan_roots": roots, "q6_queries": q6_queries,
        # Result review of part 5 (C5-5): the kept records retrieved and not assessed, by kept key (the per-round limit).
        "_kept_records_retrieved_not_assessed": not_assessed_records,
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


# Part 4 (protocol_part4.md P4-5 (b)): seed names in part 1's and part 2's query tags that differ from catalog keys.
SEED_TAG_ALIASES = {"lmu": "lmu2019", "fk": "fk2018", "gkx": "gkx2020", "s4": "s4_2022", "m6": "m6_2023", "wg": "wg2008", "ct": "ct2008"}


def _rounds_files() -> list[dict[str, Any]]:
    """Part 3's, part 4's and part 5's per-process rounds records (tmp/reeval/l1/part3/*/rounds.json, part4/*/rounds.json,
    part5/*/rounds.json)."""
    out = []
    for path in sorted(list((C.L1_TMP / "part3").glob("*/rounds.json")) + list((C.L1_TMP / "part4").glob("*/rounds.json")) + list((C.L1_TMP / "part5").glob("*/rounds.json"))):
        with open(path, encoding="utf-8") as handle:
            out.append(dict(json.load(handle), _path=C.rel(path)))
    return out


def _seed_name(text: Any) -> str:
    match = re.match(r"[A-Za-z0-9_]+", str(text or ""))
    return match.group(0) if match else ""


def rounds_accounting_v12(cat: dict[str, Any], log: list[dict[str, Any]], stats: dict[str, Any], rounds_p2: dict[str, Any] | None) -> dict[str, Any]:
    """Part 4 (v1.2 PR-5.6 as the Overtoad's ruling of 2026-12-08T04:30:09Z scopes it; protocol_part4.md P4-5): per
    snowballing round, every record counted once in the round of the earliest round query that returned it (P4-5 (g));
    its kept records, kept and never sought, budget-coded and review-coded records; each keyword-filtered forward set's
    in-filter unscreened citers (P4-5 (h), the result review's C3-6); unfiltered forward sets not paged to their end;
    backward sets failing P4-7; seeds not run in each direction; the eligible additions and those bearing on E5 or PES by
    the ONE function (``bears_on_e5_or_pes_v12``), part 3's flag beside; completeness; and the rule's state. Counts only."""
    queries_raw = {q["tag"]: q for q in _jsonl(C.SEARCH / "queries.jsonl")}
    utc_of = {e["tag"]: e["utc"] for e in log}
    files = _rounds_files()
    s10_counts = _jsonl(C.L1_TMP.joinpath(*S10_COUNTS_FILE))
    round_of: dict[str, int] = {}
    runs: dict[str, set[str]] = {}
    no_citers: set[str] = set()
    for entry in log:
        match = re.match(r"^sb([12])_(.+?)_(bwd|fwd)", entry["tag"])
        if match:
            round_of[entry["tag"]] = int(match.group(1))
            seed = SEED_TAG_ALIASES.get(match.group(2), match.group(2))
            runs.setdefault(seed, set()).add("backward" if match.group(3) == "bwd" else "forward")
    for record in files:
        for q in record.get("queries", []):
            if q.get("tag") and isinstance(q.get("round"), (int, str)) and str(q.get("round")).isdigit():
                round_of.setdefault(q["tag"], int(q["round"]))
                if q.get("seed") and q.get("direction") in ("backward", "forward"):
                    runs.setdefault(_seed_name(q["seed"]), set()).add(q["direction"])
        for r in record.get("rounds", []):
            for s in r.get("seeds_run_backward_no_citers", []) if isinstance(r.get("seeds_run_backward_no_citers"), list) else []:
                no_citers.add(_seed_name(s))
    for seed in no_citers:
        runs.setdefault(seed, set()).add("forward")
    known = sorted(round_of, key=len, reverse=True)
    for entry in log:
        tag = entry["tag"]
        if tag.startswith("p4a_") and tag.endswith("_miss") and tag[4:-5] in round_of:
            round_of.setdefault(tag, round_of[tag[4:-5]])
        elif re.match(r"^p[45][a-z]_", tag) and tag not in round_of:
            # A part-4 query that pages or completes a logged set (p4f_<original tag>_p2, ...) is that set's round
            # (P4-5 (b)) when the fork's rounds.json does not list it.
            rest = tag[4:]
            origin = next((t for t in known if rest.startswith(t)), None)
            if origin is not None:
                round_of[tag] = round_of[origin]
    sources = {s["key"]: s for s in cat["sources"] if not s.get("q6_check")}
    added: dict[str, int] = {}
    for r in (rounds_p2 or {}).get("rounds", []):
        for k in r.get("eligible_sources_added") or []:
            added[k] = int(r["round"])
    for k, s in sources.items():
        if isinstance(s.get("round"), int) and s.get("part") in (3, 4, 5):
            added.setdefault(k, s["round"])
    groups = stats["_record_groups"]
    rec_round: dict[int, int | None] = {}
    for rid, decs in groups.items():
        tagged = sorted((utc_of.get(d["tag"], ""), round_of[d["tag"]]) for d in decs if d["tag"] in round_of)
        rec_round[rid] = tagged[0][1] if tagged else None
    never = set(stats["kept_at_screening_never_sought"])
    key_round: dict[str, int | None] = {}
    for rid, decs in groups.items():
        for d in decs:
            if d["decision"] == "kept" and d.get("key"):
                k = KEPT_KEY_ALIASES.get(d["key"], d["key"])
                if k in never:
                    prior = key_round.get(k, "unset")
                    mine = rec_round[rid]
                    if prior == "unset" or (mine is not None and (prior is None or mine < prior)):
                        key_round[k] = mine
    # Part 4 (P4-5 (g) for the additions; post hoc, raised by P4-K's SUMMARY): a part-4 addition counts in the round of
    # the earliest round query that returned a record kept under its key, as a never-sought key does; its stem's round
    # (the fork's reading of P4-5 (b)) is used only where no kept decision carries the key. Differences are listed.
    key_round_all: dict[str, Any] = {}
    for rid, decs in groups.items():
        for d in decs:
            if d["decision"] == "kept" and d.get("key"):
                k = KEPT_KEY_ALIASES.get(d["key"], d["key"])
                prior = key_round_all.get(k, "unset")
                mine = rec_round[rid]
                if prior == "unset" or (mine is not None and (prior is None or mine < prior)):
                    key_round_all[k] = mine
    round_differences = [{"source": k, "stem_round": s.get("round"), "p4_5_g_round": key_round_all.get(k, "no kept decision under this key")}
                         for k, s in sorted(sources.items()) if s.get("part") in (4, 5) and key_round_all.get(k, "no kept decision under this key") != s.get("round")]
    # Part 5 (v1.3 PR-5.6, ruling S9; protocol_part5.md P5-2): part 5's additions are placed the same way.
    for k, s in sources.items():
        if s.get("part") in (4, 5) and k in key_round_all:
            if isinstance(key_round_all[k], int):
                added[k] = key_round_all[k]
            else:
                added.pop(k, None)
    rounds = sorted({r for r in round_of.values()} | {v for v in added.values()})
    # Result review of part 5 (C5-5): the kept records retrieved and not assessed, and the reports sought and not
    # retrieved, each placed in the round of its kept key (P4-5 (g)); the rest belong to no round.
    not_assessed_all = stats.get("_kept_records_retrieved_not_assessed", {})
    # One entry per report (two reports can share a kept key through KEPT_KEY_ALIASES), each with its kept key.
    not_retrieved_all = [(r, KEPT_KEY_ALIASES.get(r, r)) for r in stats["reports_not_retrieved"]]
    roots_retrieved = [r["report"] for r in stats["plan_roots"] if r["status"] == "retrieved raw"]
    out = []
    for n in rounds:
        tags = [e for e in log if round_of.get(e["tag"]) == n]
        tagset = {e["tag"] for e in tags}
        recs_n = [rid for rid, rr in rec_round.items() if rr == n]
        kept_recs = [rid for rid in recs_n if any(d["decision"] == "kept" for d in groups[rid])]
        review_recs = [rid for rid in recs_n if rid not in kept_recs and any(d.get("reason") == "D-REVIEW" for d in groups[rid])]
        budget_recs = [rid for rid in recs_n if rid not in kept_recs and rid not in review_recs and groups[rid][0].get("reason") in ("E-PRIORITY", "E-BUDGET")]
        never_n = sorted(k for k, rr in key_round.items() if rr == n)
        # Result review of part 5 (C5-2): records whose every decision is a keyword-rule code made without reading the
        # title (re-coded not_screened): not screened at title level, so the round is incomplete.
        unread_n = [rid for rid in recs_n if rid not in kept_recs and all(d["decision"] == NOT_SCREENED for d in groups[rid])]
        # Result review of part 5 (C5-5): kept records retrieved and not assessed in full text (each leaves the round
        # incomplete, as a record never sought does), and the reports sought and not retrieved, by the round of their key.
        not_assessed_n = sorted(k for k, v in not_assessed_all.items() if key_round_all.get(k) == n and k not in never_n)
        not_retrieved_n = sorted(r for r, k in not_retrieved_all if key_round_all.get(k) == n)
        filtered: dict[tuple[str, str], dict[str, Any]] = {}
        unfiltered: dict[str, dict[str, Any]] = {}
        ids_of_group: dict[tuple[str, Any, tuple[str, ...]], set[str]] = {}
        for e in tags:
            m = re.match(r"works citing (W\d+)(?: matching '(.*)')?$", e["query"])
            if not m:
                continue
            target = filtered.setdefault((m.group(1), m.group(2)), {"work": m.group(1), "filter": m.group(2), "tags": [], "matching_filter": 0, "utc": ""}) if m.group(2) is not None else unfiltered.setdefault(m.group(1), {"work": m.group(1), "tags": [], "all_citers": 0, "utc": ""})
            target["tags"].append(e["tag"])
            count_field = "matching_filter" if m.group(2) is not None else "all_citers"
            if e["utc"] >= target["utc"] and isinstance(e.get("total_reported"), int):
                target["utc"], target[count_field] = e["utc"], e["total_reported"]
        for group in list(filtered.values()) + list(unfiltered.values()):
            tg = set(group["tags"])
            # Citers screened: distinct OpenAlex ids among the set's decisions (its pages and an earlier first page
            # overlap; the record groups also merge a citer with its duplicates elsewhere, so they are not counted).
            screened_ids = {d["hit"] for decs in groups.values() for d in decs if d["tag"] in tg}
            group["screened_records"] = len(screened_ids)
            # Result review of part 5 (C5-4): the ids, to count a seed work with several filtered sets once.
            ids_of_group[(group["work"], group.get("filter"), tuple(group["tags"]))] = screened_ids
            total = group.get("matching_filter", group.get("all_citers", 0))
            group["unscreened"] = max(0, total - group["screened_records"])
        all_citers_known = {}
        for record in files:
            for q in record.get("queries", []):
                if q.get("tag") in tagset and isinstance(q.get("all_citers"), int):
                    all_citers_known[q["tag"]] = q["all_citers"]
        for group in filtered.values():
            known = [all_citers_known[t] for t in group["tags"] if t in all_citers_known]
            group["all_citers"] = max(known) if known else None
            group["outside_filter"] = (group["all_citers"] - group["matching_filter"]) if known else None
            # Part 5 (v1.3 PR-5.6, ruling S10; protocol_part5.md P5-2): a set that logged no count of all citers takes
            # the count of part 5's metadata query for it, taken at part 5's time: both UTC times are recorded and the
            # outside-filter count is labeled as computed from counts taken at two times.
            if not known:
                late = [s for s in s10_counts if s.get("set_tag") in group["tags"] and isinstance(s.get("all_citers"), int)]
                if late:
                    s10 = late[-1]
                    group["all_citers"] = s10["all_citers"]
                    group["outside_filter"] = s10["all_citers"] - group["matching_filter"]
                    group["all_citers_logged"] = {"tag": s10["tag"], "utc": s10["utc"], "matching_filter_utc": group["utc"], "note": "the count of all citers from part 5's metadata query (v1.3 ruling S10), taken at a later time than the set's own query; outside_filter is computed from counts taken at two times"}
        # Result review of part 5 (C5-4): a seed work with several keyword-filtered sets is counted once, all its citers
        # less the union of its sets' screened ids; a work with one set keeps all citers less its matching count.
        by_work: dict[str, list[dict[str, Any]]] = {}
        for group in filtered.values():
            by_work.setdefault(group["work"], []).append(group)
        outside_once, outside_once_known = 0, True
        for work_groups in by_work.values():
            if any(g.get("all_citers") is None for g in work_groups):
                outside_once_known = False
                continue
            if len(work_groups) == 1:
                outside_once += work_groups[0]["outside_filter"]
                continue
            union: set[str] = set()
            for g in work_groups:
                union |= ids_of_group[(g["work"], g.get("filter"), tuple(g["tags"]))]
            outside_once += max(g["all_citers"] for g in work_groups) - len(union)
        late_counts = [g for g in filtered.values() if g.get("all_citers_logged")]
        backward_fail = []
        for e in tags:
            if e["engine"] != "openalex-references":
                continue
            raw = queries_raw.get(e["tag"], {})
            comp = raw.get("refs_completeness")
            if comp is not None:
                if comp.get("unresolved"):
                    backward_fail.append(f"{e['tag']}: unresolved {comp['unresolved']}")
                continue
            path = C.REPO / raw.get("raw_file", "")
            if not raw.get("raw_file") or not path.exists():
                backward_fail.append(f"{e['tag']}: no saved reference list")
                continue
            saved = json.loads(path.read_text(encoding="utf-8"))
            missing = {w for w in saved.get("referenced_works", [])} - {h.get("openalex") for h in saved.get("hits", [])}
            companion = queries_raw.get(f"p4a_{e['tag']}_miss", {})
            covered = {h.get("requested_as") for h in companion.get("hits", [])} if companion else set()
            if missing - covered:
                backward_fail.append(f"{e['tag']}: {len(missing - covered)} references never returned")
        seeds_needed: dict[str, set[str]] = {}
        prior_additions = [k for k, r in added.items() if r == n - 1]
        for k in prior_additions:
            seeds_needed[k] = {"backward"} if sources.get(k, {}).get("discovery_only") else {"backward", "forward"}
        if n == 2:
            for k in roots_retrieved:
                seeds_needed.setdefault(k, {"backward", "forward"})
        seeds_not_run = sorted(f"{k} ({', '.join(sorted(d - runs.get(k, set())))})" for k, d in seeds_needed.items() if d - runs.get(k, set()))
        unscreened_queries = [e["tag"] for e in tags if not e.get("screened") and (e.get("hits_returned") or 0) > 0]
        additions = sorted(k for k, r in added.items() if r == n)
        primary = [k for k in additions if not sources[k].get("discovery_only")] if additions else []
        bearing = [k for k in primary if sources[k].get("bears_on_e5_or_pes_v12", {}).get("value")]
        part3_flag = [k for k in additions if (sources[k].get("eligibility") or {}).get("bears_on_e5")]
        # The additions parts 1 to 3 landed, read both ways (v1.2's PR-5.6 asks rounds 1 to 3 to be flagged under its
        # definition beside part 3's landed counts), and part 4's own additions to the round.
        landed = [k for k in additions if sources[k].get("part") not in (4, 5)]
        landed_counts = {"additions": len(landed), "without_reviews": sum(1 for k in landed if not sources[k].get("discovery_only")),
                         "bearing_v12": sum(1 for k in landed if not sources[k].get("discovery_only") and sources[k].get("bears_on_e5_or_pes_v12", {}).get("value")),
                         "bearing_part3_flag": sum(1 for k in landed if (sources[k].get("eligibility") or {}).get("bears_on_e5"))}
        part4_added = [k for k in additions if sources[k].get("part") == 4]
        part5_added = [k for k in additions if sources[k].get("part") == 5]
        rqs: dict[str, int] = {}
        for k in additions:
            for rq in sources[k].get("rqs", []):
                rqs[rq] = rqs.get(rq, 0) + 1
        reasons = []
        if never_n:
            reasons.append(f"{len(never_n)} kept records never sought")
        if not_assessed_n:
            reasons.append(f"{len(not_assessed_n)} kept records retrieved and not assessed in full text")
        if unread_n:
            reasons.append(f"{len(unread_n)} records coded at title level without being read (not screened: PR-5.6; the result review of part 5, C5-2)")
        if budget_recs:
            reasons.append(f"{len(budget_recs)} budget-coded records")
        in_filter = sum(g["unscreened"] for g in filtered.values())
        if in_filter:
            reasons.append(f"{in_filter} in-filter citers never screened")
        unpaged = [g["work"] for g in unfiltered.values() if g["unscreened"]]
        if unpaged:
            reasons.append(f"{len(unpaged)} unfiltered forward sets not paged to their end")
        if backward_fail:
            reasons.append(f"{len(backward_fail)} backward sets failing P4-7")
        if seeds_not_run:
            reasons.append(f"{len(seeds_not_run)} seeds not run in every direction")
        if unscreened_queries:
            reasons.append(f"{len(unscreened_queries)} logged queries unscreened")
        complete = ("no (" + "; ".join(reasons) + ")") if reasons else ("within its filters" if filtered else "yes")
        out.append({"round": n, "queries": len(tags), "records_first_returned": len(recs_n), "kept_records": len(kept_recs), "kept_never_sought": len(never_n), "kept_never_sought_keys": never_n,
                    "budget_coded_records": len(budget_recs), "discovery_only_records_apart": len(review_recs),
                    "keyword_filtered_forward_sets": sorted(filtered.values(), key=lambda g: (g["work"], g["filter"])), "in_filter_unscreened": in_filter,
                    "outside_filters_known": outside_once,
                    # Result review of part 5 (C5-4): the line's per-set sum, which counted a work with two filtered sets twice.
                    "outside_filters_per_set_sum_record": sum(g["outside_filter"] for g in filtered.values() if isinstance(g.get("outside_filter"), int)),
                    "outside_filters_counted_how": "each seed work once: all its citers less its filtered sets' matching citers (one set: the count its query logged; several: the union of the sets' screened OpenAlex ids), the result review of part 5's C5-4" + ("; the sets of works whose count of all citers no query logged are left out" if not outside_once_known else ""),
                    # Result review of part 4 (lane C4, C4-6): outside_filters_known counts only the filtered sets whose query
                    # logged OpenAlex's count of all citers; the sets without one are listed, so the count is a lower bound.
                    "keyword_filtered_sets_without_all_citers": sorted(f"{g['work']} matching '{g['filter']}'" for g in filtered.values() if g.get("all_citers") is None),
                    "outside_filters_known_is": ("a lower bound: the sets in keyword_filtered_sets_without_all_citers logged no count of all citers (the result review of part 4, C4-6)" if not all(g.get("all_citers") is not None for g in filtered.values())
                                                 else ("computed in part from counts taken at two times: the count of all citers of " + str(len(late_counts)) + " set(s) comes from part 5's metadata query, days after the set's own query, so the difference is an approximation, not an exact count; the sets count toward completeness within their filters under S10 as v1.4 words it (ruling A1 of 2026-12-11T22:32:51Z: a metadata query before the round is called complete, both times recorded, the outside count labeled an approximation; the result review of part 5, C5-3)") if late_counts else "complete"),
                    # Result review of part 5 (C5-2, C5-5): records not screened at title level, kept records retrieved and
                    # not assessed (named, budget-caused ones flagged), and reports sought and not retrieved, per round.
                    "records_coded_unread_not_screened": len(unread_n),
                    "kept_retrieved_not_assessed": [dict(not_assessed_all[k], record=k) for k in not_assessed_n],
                    "reports_sought_not_retrieved": len(not_retrieved_n),
                    "unfiltered_forward_sets": sorted(unfiltered.values(), key=lambda g: g["work"]), "backward_sets_failing_p4_7": backward_fail,
                    "seeds_needed": len(seeds_needed), "seeds_not_run": seeds_not_run, "unscreened_queries": unscreened_queries,
                    "eligible_additions": additions, "eligible_additions_without_reviews": primary, "additions_bearing_on_e5_or_pes": bearing,
                    "additions_bearing_part3_flag_record": part3_flag, "additions_by_rq": dict(sorted(rqs.items())), "complete": complete,
                    "landed_by_parts_1_to_3": landed_counts, "added_by_part4": part4_added,
                    "added_by_part4_bearing": [k for k in part4_added if k in bearing],
                    "added_by_part5": part5_added, "added_by_part5_bearing": [k for k in part5_added if k in bearing]})
    met, met_at = False, None
    for a, b in zip(out, out[1:]):
        ok = all(r["complete"] in ("yes", "within its filters") and not r["additions_bearing_on_e5_or_pes"] for r in (a, b))
        if ok and not met:
            met, met_at = True, [a["round"], b["round"]]
    database_only = sorted(k for k, rr in key_round.items() if rr is None)
    # A never-sought key no screen decision carries (none is expected) is listed apart and makes the sums unequal.
    unassigned = sorted(never - set(key_round))
    reconciled = sum(r["kept_never_sought"] for r in out) + len(database_only)
    return {"state": "MET" if met else "NOT MET", "met_at_rounds": met_at,
            "additions_round_check": {"part4_additions": sum(1 for s in sources.values() if s.get("part") == 4), "part5_additions": sum(1 for s in sources.values() if s.get("part") == 5), "differences": round_differences,
                                      "how": "post hoc (raised by P4-K's SUMMARY after the forks had worked): each part-4 addition is placed by P4-5 (g), in the round of the earliest round query that returned a record kept under its key (computed as for the never-sought keys; a key kept only by database searches is no round's addition), and by its stem's round (the fork's reading of P4-5 (b)) only where no kept decision carries the key; every addition whose two rounds differ is listed"},
            # Result review of part 5 (C5-8): the rule as the version this accounting is computed under words it.
            "rule": C.PREREG_VERSION + " PR-5.6 (scoped by the Overtoad's ruling of 2026-12-08T04:30:09Z; S1 to S10 of 2026-12-10T22:53:54Z; A1 of 2026-12-11T22:32:51Z): two consecutive rounds, each complete or complete within its stated keyword filters, adding no eligible source bearing on E5 or PES (protocol_part4.md P4-5; protocol_part5.md P5-2)",
            # Result review of part 5 (C5-5): what belongs to no round.
            "not_in_a_round": {"kept_retrieved_not_assessed": sorted(k for k in not_assessed_all if not isinstance(key_round_all.get(k), int)), "reports_sought_not_retrieved": sum(1 for _, k in not_retrieved_all if not isinstance(key_round_all.get(k), int))},
            "rounds": out,
            "never_sought_reconciliation": {"global_deduplicated": len(never), "by_round": {str(r["round"]): r["kept_never_sought"] for r in out}, "database_searches_only": len(database_only), "database_searches_only_keys": database_only,
                                            "unassigned": unassigned, "sum": reconciled, "equal": reconciled == len(never) and not unassigned,
                                            "how": "each never-sought key is counted once, in the round of the earliest round query (by logged UTC) that returned a record kept under it, after the build's duplicate detection and key aliases; a key kept only by database searches is counted under them (protocol_part4.md P4-5 (g); the result review's C3-12)"}}


def stopping_rule_record_v12(acc: dict[str, Any]) -> dict[str, Any]:
    """Part 4: the stopping rule's state in words, from the v1.2 per-round accounting (never a hand-typed count)."""
    parts = []
    for r in acc["rounds"]:
        parts.append(f"round {r['round']}: complete {r['complete']}; {len(r['eligible_additions'])} eligible additions ({len(r['eligible_additions_without_reviews'])} without reviews), {len(r['additions_bearing_on_e5_or_pes'])} bearing on E5 or PES (part 3's flag: {len(r['additions_bearing_part3_flag_record'])}); in-filter citers never screened {r['in_filter_unscreened']}")
        # Result review of part 4 (lane C4, C4-6): the citers outside the keyword filters, counted only where a query logged all citers.
        missing = r.get("keyword_filtered_sets_without_all_citers") or []
        if r["keyword_filtered_forward_sets"] and len(missing) == len(r["keyword_filtered_forward_sets"]):
            parts[-1] += f"; citers outside the keyword filters not counted (none of its {len(missing)} filtered sets logged a count of all citers)"
        elif r["keyword_filtered_forward_sets"]:
            parts[-1] += f"; citers outside the keyword filters {'at least ' if missing else ''}{r['outside_filters_known']}" + (f" ({len(missing)} of its {len(r['keyword_filtered_forward_sets'])} filtered sets logged no count of all citers)" if missing else "")
            # Result review of part 5 (C5-3, C5-4): each seed work once; a count resting on part 5's late queries is no exact count.
            if "two times" in str(r.get("outside_filters_known_is", "")):
                parts[-1] += " (each seed work once; computed in part from counts taken at two times, an approximation)"
    rec = acc["never_sought_reconciliation"]
    last = max((r["round"] for r in acc["rounds"]), default=0)
    if any(r["round"] == last and r["eligible_additions"] for r in acc["rounds"]):
        parts.append(f"round {last + 1} not started (its seeds are round {last}'s additions)")
    text = f"{acc['state']} (part 5, {C.PREREG_VERSION}'s scoped PR-5.6): " + "; ".join(parts) + f". Kept and never sought: {rec['global_deduplicated']} records deduplicated, by round {rec['by_round']} plus {rec['database_searches_only']} kept only by database searches ({'equal' if rec['equal'] else 'NOT equal'}). PR-5.6 asks for two consecutive rounds, complete or complete within their stated keyword filters, adding no eligible source bearing on E5 or PES (protocol_part4.md P4-5)"
    return dict(acc, summary=text)


def additions_part4_record(cat: dict[str, Any], comparison: dict[str, Any], acc: dict[str, Any]) -> dict[str, Any]:
    """Part 4: every source part 4 added or edited, with the rule that decided it, and every value R4 or R5 moved on part
    3's catalog (counts and listed values only)."""
    added, edited = [], []
    for s in cat["sources"]:
        if s.get("q6_check"):
            continue
        if s.get("part") == 4:
            effects = [{"id": e["id"], "metric": e.get("metric"), "mapped": e["mapping"].get("mapped"), "bound": e["mapping"].get("bound"), "r2": e["mapping"].get("r2"), "classes": e.get("classes"), "unit_result": e.get("screen_v11_result")} for e in s.get("effects", [])]
            added.append({"source_id": s["key"], "added_by": s.get("added_by"), "added_utc": s.get("added_utc"), "origin": s.get("origin"), "round": s.get("round"), "rqs": s.get("rqs"),
                          "discovery_only": bool(s.get("discovery_only")), "bears_on_e5_or_pes": s["bears_on_e5_or_pes_v12"], "screen_result": s.get("screen_result"), "units": s.get("screen_v11_units"),
                          "effects": effects, "provenance_v12": s.get("provenance_v12"), "rule": "protocol_part4.md P4-4 (with protocol_part3.md P3-1 to P3-7) for the grades; P4-5 (a) for the bearing; P4-6 for the route"})
        elif s.get("part4_edits"):
            edited.append({"source_id": s["key"], "part4_edits": s["part4_edits"]})
    value_changes = [dict(ch, cell=c["cell"]) for c in comparison["cells"] for ch in c["counted_changes"]]
    r5_values = [{"source_id": s["key"], "effect": e["id"], "part3_r2": e["mapping_part3_reading"].get("r2"), "v12_r2": e["mapping"].get("r2"), "rule": e["mapping"].get("r5", {}).get("rule") or e["mapping"].get("computed_rule")}
                 for s in cat["sources"] for e in s.get("effects", []) if e.get("mapping_part3_reading")]
    # Result review of part 4 (2026-12-10): every entry the review's editor changed, with each change (all post hoc, PR-0.5;
    # util/ad-hoc/2026-12-10_lmu_reeval_l1_review4_edits.py).
    review4 = [{"source_id": s["key"], "part": s.get("part"), "review4_edits": s["review4_edits"]} for s in cat["sources"] if s.get("review4_edits")]
    return {"note": "counts and listed values only: no PES value, no median across sources, no E5 verdict (PR-0.4)", "protocol": "reports/2026-12-03_lmu-skill-reevaluation/l1/protocol_part4.md",
            "sources_added": added, "sources_edited": edited, "r4_r5_value_changes_on_part3_catalog": value_changes, "values_r5_or_r3_moves_counted_or_not": r5_values,
            "rounds_additions": {str(r["round"]): {"eligible_additions": r["eligible_additions"], "bearing_on_e5_or_pes": r["additions_bearing_on_e5_or_pes"]} for r in acc["rounds"]},
            "result_review_p4_changes": {"note": "every catalog change the part-4 result review's editor made (util/ad-hoc/2026-12-10_lmu_reeval_l1_review4_edits.py), all post hoc (PR-0.5: made after the counts were read); the findings are archived in reports/2026-12-03_lmu-skill-reevaluation/validation/l1-review-p4/; the counts both ways are determinability.json's review4_counts_both_ways",
                                         "entries": review4}}


def _load_json(path: Path) -> Any:
    """A JSON file's content (part 5's records of part 4's outputs and of step 1)."""
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def records_part4_as_edited() -> dict[str, Any]:
    """Part 5: part 4's counts as its result review edited them, carried verbatim from part 4's committed
    determinability.json (P5-A's copy), with review4_counts_both_ways (part 4's counts as delivered and as edited): a
    record (the post-build step util/ad-hoc/2026-12-10_lmu_reeval_l1_review4_scenarios.py is not re-run: it checks part 4's
    catalog, which part 5 extends)."""
    det = _load_json(PART4_AS_EDITED_DIR / "determinability.json")
    out = {k: det[k] for k in ("pes_by_h_kind", "pr54_by_h", "reading", "utc", "prereg", "review4_counts_both_ways") if k in det}
    out["source"] = "tmp/reeval/l1/part5/P5-A/part4_outputs/determinability.json, sha256 " + C.sha256_file(PART4_AS_EDITED_DIR / "determinability.json") + " (part 4's committed file, as its result review edited it)"
    return out


def part5_moves(cat: dict[str, Any], det: dict[str, Any]) -> tuple[dict[str, Any], str]:
    """Part 5 (protocol_part5.md P5-6): what part 5's additions and edits move under the version ``C.PREREG_VERSION`` names (v1.3 when part 5 ran) -- the full catalog against the
    catalog without part 5's entries (step 1's edits of existing entries included on both sides; step 1's own moves are
    step1_moves_part5) -- counts and listed values only, never a median, a PES value or a verdict."""
    base_cat = dict(cat, sources=[s for s in cat["sources"] if s.get("part") != 5])
    cells, rows = [], []
    for h in GRID:
        for kind in KINDS:
            name = f"{h}|{kind}"
            base, full = _pes_by(base_cat, h, kind, _counted_v12), det["pes_by_h_kind"][name]
            if _state(base) != _state(full) or base["sources"] != full["sources"]:
                cells.append({"cell": name, "without_part5": _cell(base), "with_part5": _cell(full), "sources_added": sorted(set(full["sources"]) - set(base["sources"]))})
    for h in GRID:
        base, full = _pr54_by(base_cat, h, _counted_v12), det["pr54_by_h"][str(h)]
        if base["values"]["eligible"] != full["values"]["eligible"] or base["o1_lower_bounds_apart"]["eligible"] != full["o1_lower_bounds_apart"]["eligible"]:
            rows.append({"h": h, "without_part5": base["values"]["eligible"], "with_part5": full["values"]["eligible"], "o1_without": base["o1_lower_bounds_apart"]["eligible"], "o1_with": full["o1_lower_bounds_apart"]["eligible"]})
    lines = ["", "## What part 5's additions move under " + C.PREREG_VERSION + " (counts only)", "", "Cells: " + ("; ".join(f"{c['cell']}: {c['without_part5']} -> {c['with_part5']} (added: {', '.join(c['sources_added']) or 'none'})" for c in cells) or "none moves") + ".",
             "", "PR-5.4 rows: " + ("; ".join(f"h {r['h']}: {r['without_part5']} -> {r['with_part5']}" for r in rows) or "none moves") + "."]
    return {"cells": cells, "pr54": rows, "note": C.PREREG_VERSION + "'s reading on the catalog without part 5's entries against the full catalog"}, "\n".join(lines) + "\n"


def _triage_classes() -> dict[str, str]:
    """Part 5 (protocol_part5.md P5-5): each kept record's triage class (T1a, T1, T2 or T3) from the forks' triage.tsv
    files; an order of work, never an exclusion."""
    out: dict[str, str] = {}
    for path in sorted((C.L1_TMP / "part5").glob("*/triage.tsv")):
        with open(path, encoding="utf-8") as handle:
            rows = [line.rstrip("\n").split("\t") for line in handle if line.strip()]
        # The forks' files differ in column order: read the key and class columns from the header where it names them.
        header = [c.strip().lower() for c in rows[0]] if rows else []
        key_col = header.index("key") if "key" in header else 0
        class_col = header.index("class") if "class" in header else None
        for cols in rows[1:] if class_col is not None else rows:
            if class_col is not None:
                cls = cols[class_col].strip() if len(cols) > class_col else ""
            else:
                cls = next((c.strip() for c in cols[1:4] if c.strip() in ("T1a", "T1", "T2", "T3")), "")
            if cls in ("T1a", "T1", "T2", "T3") and len(cols) > key_col:
                out.setdefault(cols[key_col].strip(), cls)
    return out


def coverage_limit_part5(acc: dict[str, Any], stats: dict[str, Any]) -> dict[str, Any]:
    """Part 5 (v1.3 PR-5.6 and PR-0.7 (22); protocol_part5.md P5-7): the coverage stated as a limit, per round, when the
    budget ends with the stopping rule not met. Counts only."""
    triage = _triage_classes()
    per_round = []
    for r in acc["rounds"]:
        keys = r.get("kept_never_sought_keys") or []
        classes: dict[str, int] = {}
        for k in keys:
            c = triage.get(k, "not triaged")
            classes[c] = classes.get(c, 0) + 1
        per_round.append({"round": r["round"], "complete": r["complete"], "kept_never_sought": r["kept_never_sought"], "kept_never_sought_by_triage_class": dict(sorted(classes.items())),
                          # Result review of part 5 (C5-2, C5-5): records not screened at title level (coded without being read),
                          # kept records retrieved and not assessed (those stopped for budget counted apart), reports not retrieved.
                          "records_coded_unread_not_screened": r.get("records_coded_unread_not_screened", 0),
                          "kept_retrieved_not_assessed": len(r.get("kept_retrieved_not_assessed", [])),
                          "kept_retrieved_not_assessed_for_budget": sum(1 for x in r.get("kept_retrieved_not_assessed", []) if x.get("budget")),
                          "reports_sought_not_retrieved": r.get("reports_sought_not_retrieved", 0),
                          "seeds_not_run": r["seeds_not_run"], "outside_filters_counted": r["outside_filters_known"], "outside_filters_counted_is": r["outside_filters_known_is"],
                          "keyword_filtered_sets_without_all_citers": r["keyword_filtered_sets_without_all_citers"], "budget_coded_records": r["budget_coded_records"],
                          "eligible_additions": len(r["eligible_additions"]), "additions_bearing_on_e5_or_pes": len(r["additions_bearing_on_e5_or_pes"])})
    db_keys = acc["never_sought_reconciliation"]["database_searches_only_keys"]
    db_classes: dict[str, int] = {}
    for k in db_keys:
        c = triage.get(k, "not triaged")
        db_classes[c] = db_classes.get(c, 0) + 1
    last = max((r["round"] for r in acc["rounds"]), default=0)
    return {"rule": "v1.3 PR-5.6 and PR-0.7 (22) (the Overtoad's ruling of 2026-12-10T22:53:54Z): one more budgeted part of line L1, then L5's pre-registration proceeds whatever the rule's state, with the coverage reported as a limit (protocol_part5.md P5-7)",
            "state": acc["state"], "rounds": per_round,
            "database_searches_only": {"kept_never_sought": len(db_keys), "by_triage_class": dict(sorted(db_classes.items()))},
            "reports_sought_not_retrieved": len(stats["reports_not_retrieved"]),
            "rounds_not_started": f"round {last + 1} and every later round" if any(r["round"] == last and r["eligible_additions"] for r in acc["rounds"]) else f"every round after {last}",
            "budget_codes": "E-BUDGET or E-PRIORITY leaves its round incomplete (P3-8, P4-5 (e)); part 5 assigned neither code: a record it did not reach stays kept and never sought, and a retrieved report it did not finish is listed per round as retrieved and not assessed (those its fork stopped for budget counted apart), each leaving its round incomplete the same way (the result review of part 5, C5-5)",
            # Result review of part 5 (C5-2): P5-S's unread keyword-rule codes, not screened at title level.
            "records_coded_unread_not_screened": sum(r.get("records_coded_unread_not_screened", 0) for r in acc["rounds"]),
            "records_coded_unread_not_screened_how": "P5-S coded titles E-TOPIC by keyword rules A and B without reading them; no protocol fixed the rules and both changed after titles were read, so the records were not screened at title level (v1.3 PR-5.6); re-coded not_screened by the result review of part 5 (C5-2; post hoc, PR-0.5) and counted here, part 5's budget being spent (v1.3 PR-0.7 (22)); P5-S's random audit of its unread rule-B decisions, as its own record states it (tmp/reeval/l1/part5/P5-S/audit_b2.txt, RESULT line: 120 read, 6 misses, 5.0%, Wilson 95% interval 2.3% to 10.5%, about 115 (53 to 241) projected among the 2,296 still unread), sampled no rule-A decision",
            "kept_retrieved_not_assessed": sum(len(r.get("kept_retrieved_not_assessed", [])) for r in acc["rounds"]) + len(acc.get("not_in_a_round", {}).get("kept_retrieved_not_assessed", [])),
            "reports_sought_not_retrieved_by_round": {str(r["round"]): r.get("reports_sought_not_retrieved", 0) for r in acc["rounds"]},
            "reports_sought_not_retrieved_in_no_round": acc.get("not_in_a_round", {}).get("reports_sought_not_retrieved", 0),
            "triage": "a kept record's triage class (T1a, T1, T2, T3: protocol_part5.md P5-5) orders the work and never excludes; 'not triaged' counts the kept records no part-5 triage file classed",
            "limit": "the stopping rule is NOT MET at part 5's budget end: it is a budget stop, never the rule met; L5's pre-registration proceeds with this coverage as its limit (v1.3 PR-0.7 (22))" if acc["state"] != "MET" else "the stopping rule is met"}


def additions_part5_record(cat: dict[str, Any], acc: dict[str, Any], moves5: dict[str, Any]) -> dict[str, Any]:
    """Part 5: every source part 5 added (step 1's re-codings and the forks' additions) or edited, with the rule that
    decided it; step 1's moves; what part 5's additions move; the Q6 record (counts and listed values only)."""
    added, edited = [], []
    for s in cat["sources"]:
        if s.get("q6_check"):
            continue
        if s.get("part") == 5:
            effects = [{"id": e["id"], "metric": e.get("metric"), "mapped": e["mapping"].get("mapped"), "bound": e["mapping"].get("bound"), "r2": e["mapping"].get("r2"), "classes": e.get("classes"), "unit_result": e.get("screen_v11_result")} for e in s.get("effects", [])]
            step1 = s.get("added_by") == "P5-A"
            added.append({"source_id": s["key"], "added_by": s.get("added_by"), "added_utc": s.get("added_utc"), "origin": s.get("origin"), "round_stem": s.get("round"), "rqs": s.get("rqs"),
                          "discovery_only": bool(s.get("discovery_only")), "bears_on_e5_or_pes": s["bears_on_e5_or_pes_v12"], "screen_result": s.get("screen_result"), "units": s.get("screen_v11_units"),
                          "effects": effects, "provenance_v12": s.get("provenance_v12"),
                          "rule": ((s.get("part5_step1") or {}).get("rule", "") + "; " if step1 else "") + "protocol_part5.md P5-1 and P5-2 with protocol_part4.md P4-4 and protocol_part3.md P3-1 to P3-7 for the grades; P4-5 (a) as v1.3's S2, S3, S4 and S8 word it for the bearing; P4-6 for the route"})
        elif s.get("part5_edits"):
            edited.append({"source_id": s["key"], "part": s.get("part"), "part5_edits": s["part5_edits"]})
    rounds = {str(r["round"]): {"eligible_additions": r["eligible_additions"], "bearing_on_e5_or_pes": r["additions_bearing_on_e5_or_pes"], "added_by_part5": r.get("added_by_part5", []), "added_by_part5_bearing": r.get("added_by_part5_bearing", [])} for r in acc["rounds"]}
    return {"note": "counts and listed values only: no PES value, no median across sources, no E5 verdict (PR-0.4)", "protocol": "reports/2026-12-03_lmu-skill-reevaluation/l1/protocol_part5.md",
            "sources_added": added, "sources_edited": edited, "q6_us_all_stocks": _load_json(Q6_RECORD) if Q6_RECORD.exists() else None,
            "step1_moves": _load_json(STEP1_MOVES) if STEP1_MOVES.exists() else None, "part5_moves": moves5, "rounds_additions": rounds,
            "additions_round_check": acc.get("additions_round_check"),
            # Result review of part 5 (2026-12-11): every catalog change its editor made, all post hoc (PR-0.5), with the
            # editor's report (util/ad-hoc/2026-12-11_lmu_reeval_l1_review5_edits.py).
            "result_review_p5_changes": {"note": "every change the part-5 result review's editor made (util/ad-hoc/2026-12-11_lmu_reeval_l1_review5_edits.py), all post hoc (PR-0.5: made after the counts were read); the findings are archived in reports/2026-12-03_lmu-skill-reevaluation/validation/l1-review-p5/; the counts both ways are determinability.json's review5_counts_both_ways; step1_moves above is part 5's record and still counts oaw4413866808, which the review restored to FT-HORIZON (F5-11: round 2's step-1 additions and round 3's seeds not run each one fewer)",
                                         "entries": [{"source_id": s["key"], "part": s.get("part"), "review5_edits": s["review5_edits"]} for s in cat["sources"] if s.get("review5_edits")],
                                         "editor_report": _load_json(C.L1_TMP.joinpath(*REVIEW5_REPORT)) if C.L1_TMP.joinpath(*REVIEW5_REPORT).exists() else None},
            # Session 8's catalog re-edit to the rulings of 2026-12-11T22:32:51Z (2026-12-12): every change it made in any part,
            # all post hoc (PR-0.5), with its report (util/ad-hoc/2026-12-12_lmu_reeval_l1_rulings_edits.py).
            "rulings_s8_changes": {"note": "every change the catalog re-edit to the Overtoad's rulings of 2026-12-11T22:32:51Z made (session 8, lane E8, under pre-registration v1.4; util/ad-hoc/2026-12-12_lmu_reeval_l1_rulings_edits.py), all post hoc (PR-0.5: the rulings were made after counts had been read), in every part the rulings reach (like entries coded alike: the orchestrator's scope decision); the counts four ways are determinability.json's rulings_s8_counts_four_ways",
                                   "entries": [{"source_id": s["key"], "part": s.get("part"), "rulings_s8_edits": s["rulings_s8_edits"]} for s in cat["sources"] if s.get("rulings_s8_edits")],
                                   "editor_report": _load_json(C.L1_TMP.joinpath(*RULINGS_S8_REPORT)) if C.L1_TMP.joinpath(*RULINGS_S8_REPORT).exists() else None},
            "integration_corrections_post_hoc": {"note": "made at P5-A's integration after builds had been read (post hoc, PR-0.5), neither a rule change: (1) kind labels outside PR-2.2's kinds mapped to them (util/ad-hoc/2026-12-11_lmu_reeval_l1_part5_edits.py --integration; each entry's part5_edits and kinds_as_cataloged); (2) the build's triage reader reads each triage file's key and class columns from its header (the coverage limit's triage counts only); (3) a seventh record S2 reaches (oaw4366732161), found after step 1's rebuild had been read (step1_moves.seventh_record)",
                                                 "kinds": _load_json(KINDS_FIX_RECORD) if KINDS_FIX_RECORD.exists() else None}}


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
    # Part 4: part 2's readings are carried verbatim from part 3's determinability.json (records_part2), not recomputed.
    det_v11_md = determinability_v11(cat)[1]
    # Part 4 (protocol_part4.md): v1.2's reading is THE reading; R4 and R5 compared cell by cell on part 3's catalog
    # against part 3's as-edited tables; what part 4's additions move; part 3's and part 2's counts carried as records.
    det_v12, det_v12_md = determinability_v12(cat)
    comparison, comparison_md = r4_r5_against_part3(cat)
    moves, moves_md = part4_moves(cat, det_v12)
    moves5, moves5_md = part5_moves(cat, det_v12)
    with open(PART3_AS_EDITED_DIR / "determinability.json", encoding="utf-8") as handle:
        det_part3 = json.load(handle)
    with open(PART3_AS_EDITED_DIR / "prisma.json", encoding="utf-8") as handle:
        prisma_part3 = json.load(handle)
    tables_md += det_v12_md + comparison_md + moves_md + moves5_md + "\n## Records\n\nPart 3's determinability under v1.1 as its result review edited it, part 3's counts as delivered and part 2's readings are carried verbatim in determinability.json (records_part3_as_edited, from part 3's committed file); part 3's v1.1 reading of THIS catalog follows, a record.\n" + det_v11_md
    review = [s for s in cat["sources"] if not s.get("q6_check")]
    part12 = [s for s in review if s.get("part") not in (3, 4)]
    units = [(s["key"], u, r) for s in review for u, r in s.get("screen_v11_units", {}).items()]
    roots = stats["plan_roots"]
    rounds_path = C.L1_TMP / "part2" / "C" / "rounds.json"
    rounds = json.loads(rounds_path.read_text(encoding="utf-8")) if rounds_path.exists() else None
    rounds_p3 = {}
    for tag in ("P3-S1", "P3-S2"):
        path = C.L1_TMP / "part3" / tag / "rounds.json"
        if path.exists():
            rounds_p3[tag] = json.loads(path.read_text(encoding="utf-8"))
    rounds_p4 = {r["_path"]: {k: v for k, v in r.items() if k != "_path"} for r in _rounds_files() if "/part4/" in r["_path"]}
    rounds_p5 = {r["_path"]: {k: v for k, v in r.items() if k != "_path"} for r in _rounds_files() if "/part5/" in r["_path"]}
    acc_v12 = rounds_accounting_v12(cat, log, stats, rounds)
    prisma = {
        "prereg": prereg, "utc": C.utc_now(), "standard": "PRISMA 2020 flow counts (the statement, refused to part 1 (HTTP 403), was retrieved by part 3 as its PLOS Medicine co-publication: catalog entry prisma2020; a report is any document that provides relevant information, its item 16a asks for the flow from records identified to studies included)",
        "review_part": "PARTS 1 TO 5 of line L1's review (the note v0.11): part 5 from 2026-12-11T12:14:50Z under v1.3 and protocol_part5.md, the one bounded part before L5's pre-registration (v1.3 PR-0.7 (22)); part 1 on 2026-12-03, part 2 from 2026-12-04T00:15Z, part 3 from 2026-12-07T22:59:01Z under pre-registration v1.1 and protocol_part3.md, part 4 from 2026-12-10T14:49:58Z under v1.2 and protocol_part4.md; the Q6 parameter check's searches and sources are outside these counts (q6_stream)",
        "identification": {"database_and_register_searches": {"queries": stats["queries"], "records": stats["records_identified_by_search"], "of_which_part2": {"queries": stats["queries_part2"], "records": stats["records_identified_part2"]}, "of_which_part3": {"queries": stats["queries_part3"], "records": stats["records_identified_part3"]}, "of_which_part4": {"queries": stats["queries_part4"], "records": stats["records_identified_part4"]}, "of_which_part5": {"queries": stats["queries_part5"], "records": stats["records_identified_part5"]}, "queries_logged_unscreened": stats["unscreened_queries"]}, "other_methods": {"seed_corpus_pdfs_in_papers": 14, "roots_named_by_the_plan": len(roots), "roots_retrieved_raw": sum(1 for r in roots if r["status"] == "retrieved raw"), "roots": roots, "named_by_the_result_review_or_kept_unsought_in_part1": "sought by identifier in part 2 (fulltext_decisions and not_retrieved records, origins named-by-review and part1-kept)", "part3": "the records kept and never sought, and the reports not retrieved, sought again by identifier (tmp/reeval/l1/part3/: fulltext_decisions, not_retrieved, route_keys)"}},
        "screening": {
            "records_returned_by_the_screened_queries": stats["records_returned_and_screened_by_the_line"],
            "duplicates_removed_before_screening": stats["duplicates_removed_before_screening"],
            "records_screened_title_level": stats["records_screened"],
            # Result review of part 5 (C5-2): not screened, so not in records_screened_title_level or the exclusions.
            "records_coded_at_title_level_without_being_read": {"count": stats["records_coded_unread_not_screened"], "note": "P5-S's titles coded E-TOPIC by its keyword rules A and B without being read (no protocol fixed the rules; both changed after titles were read), re-coded not screened by the result review of part 5 (C5-2; tmp/reeval/l1/editor_p5/rescreen_review5.jsonl; post hoc, PR-0.5): neither screened nor excluded, each leaves its round incomplete, and part 5's budget being spent (v1.3 PR-0.7 (22)) they are counted in the coverage limit (stopping_rule.coverage_limit_part5)"},
            "excluded_at_screening_by_reason": stats["excluded_at_screening"],
            "discovery_only_at_screening": {"count": stats["discovery_only_at_screening"], "note": "reviews and surveys coded D-REVIEW: admitted under their type and coded discovery only (v1.1 PR-5.1, ruling (m); protocol_part3.md P3-7), neither kept as sources nor excluded on merit"},
            "not_reached_budget_codes": {"by_code": stats["not_reached_budget_codes"], "by_part_of_first_decision": stats["not_reached_budget_by_part"], "note": "E-PRIORITY and E-BUDGET are budget codes, never merit exclusions (protocol_part3.md P3-8): the records were not reached, and a round holding one is incomplete"},
            "kept_at_screening": stats["kept_at_screening"],
            "kept_at_screening_never_sought": {"count": len(stats["kept_at_screening_never_sought"]), "keys": stats["kept_at_screening_never_sought"], "note": "not reached (budget), not excluded on merit"},
            "kept_records_resolved_as_duplicates_at_full_text": {"count": len(stats["kept_records_resolved_as_duplicates_at_full_text"]), "records": stats["kept_records_resolved_as_duplicates_at_full_text"], "note": "kept at title level and resolved in full text as the same report as a cataloged source (FT-DUP or FT-SUPERSEDED, no raw file of their own): assessed, so not kept and never sought (protocol_part4.md P4-5 (c); the result review of part 4, C4-5)"},
            "of_which_first_screened_in_part2": {"records": stats["records_first_screened_in_part2"], "kept": stats["kept_at_screening_part2"]},
            "of_which_first_screened_in_part3": {"records": stats["records_first_screened_in_part3"], "kept": stats["kept_at_screening_part3"]},
            "of_which_first_screened_in_part4": {"records": stats["records_first_screened_in_part4"], "kept": stats["kept_at_screening_part4"]},
            "of_which_first_screened_in_part5": {"records": stats["records_first_screened_in_part5"], "kept": stats["kept_at_screening_part5"]},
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
            "sources_catalogued_part4": sum(1 for s in review if s.get("part") == 4),
            "sources_catalogued_part5": sum(1 for s in review if s.get("part") == 5),
            "sources_bearing_on_e5_or_pes_v12": sum(1 for s in review if s["bears_on_e5_or_pes_v12"]["value"]),
            "bearing_rule": "v1.2 PR-5.6 (protocol_part4.md P4-5 (a)): one function for every source (bears_on_e5_or_pes_v12); sources_bearing_on_e5 is part 3's flag, a record",
            "discovery_only_sources": sorted(s["key"] for s in review if s.get("discovery_only")),
            "sources_bearing_on_e5": sum(1 for s in review if s["eligibility"]["bears_on_e5"]),
            "screen_v11": {"sources_screened": sum(1 for s in review if s.get("screen_v11")), "units": len(units), "units_pass": sum(1 for _, _, r in units if r == "PASS"), "sources_all_units_pass": sum(1 for s in review if s["screen_result"] == "PASS"), "sources_with_a_passing_unit": sum(1 for s in review if any(r == "PASS" for r in s.get("screen_v11_units", {}).values())), "reading": "PR-5.2 per unit (protocol_part3.md P3-1), its grades read under " + C.PREREG_VERSION + " (protocol_part4.md P4-4): THE reading"},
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
        "snowballing_rounds": {"part1_and_part2": rounds, "part3": rounds_p3, "part4": rounds_p4, "part5": rounds_p5},
        # Part 5 (protocol_part5.md P5-7): the stopping rule's state with the coverage stated as a limit; part 4's
        # accounting as its result review edited it is carried beside, a record.
        "stopping_rule": dict(stopping_rule_record_v12(acc_v12), coverage_limit_part5=coverage_limit_part5(acc_v12, stats)),
        "stopping_rule_part4_as_edited": dict(_load_json(PART4_AS_EDITED_DIR / "prisma.json")["stopping_rule"], note="part 4's accounting as its committed prisma.json carried it after its result review (v1.2's scoped rule): a record"),
        "stopping_rule_part3_as_landed": dict(prisma_part3["stopping_rule"], note="part 3's accounting as its committed prisma.json carried it (the flag bears_on_e5, v1.1's unscoped rule): a record"),
    }
    C.OUT.mkdir(parents=True, exist_ok=True)
    outputs = {}
    outputs["catalogue.json"] = C.write_json(C.OUT / "catalogue.json", dict(cat, reading=C.PREREG_VERSION + " (protocol_part4.md with protocol_part3.md): screen_v11 per unit is THE screen, its grades read under " + C.PREREG_VERSION + "; each effect's mapping is " + C.PREREG_VERSION + "'s (R3, R5), part 3's beside as mapping_part3_reading where it differs; bears_on_e5_or_pes_v12 is PR-5.6's bearing; screen_part2_per_source (superseded) and screen_per_claim are part 2's records; a part-4 entry's round is its cataloging fork's reading of P4-5 (b) (its file's round), while prisma.json's stopping_rule places every addition by P4-5 (g) and governs, the entries whose two rounds differ listed in stopping_rule.additions_round_check (the result review of part 4, C4-8); review4_edits lists each change the part-4 result review made, all post hoc; review5_edits each change the part-5 result review made, all post hoc; rulings_s8_edits each change the catalog re-edit to the rulings of 2026-12-11T22:32:51Z made (session 8), all post hoc", sources=[C.output_fields(s) for s in cat["sources"]]))
    data = "".join(json.dumps(e, sort_keys=True, ensure_ascii=False) + "\n" for e in log).encode("utf-8")
    (C.OUT / "search_log.jsonl").write_bytes(data)
    outputs["search_log.jsonl"] = C.sha256_bytes(data)
    outputs["prisma.json"] = C.write_json(C.OUT / "prisma.json", rename_key_fields(prisma))
    # identity_check.json is part 1's and part 2's (v1.0) and is not rewritten (tmp/reeval/briefs/L1_PART3.md): its
    # sha256 is recorded as it stands.
    if (C.OUT / "identity_check.json").exists():
        outputs["identity_check.json"] = C.sha256_file(C.OUT / "identity_check.json")
    # Part 4: v1.2's counts are THE counts; part 3's as-edited counts, its counts as delivered (review3_counts_both_ways)
    # and part 2's readings are carried verbatim from part 3's committed determinability.json, as records. The post-build
    # step util/ad-hoc/2026-12-08_lmu_reeval_l1_review3_scenarios.py is not re-run (it checks the rebuilt file against
    # part 3's catalog, which part 4 extends): its result is the carried record.
    records_part3 = {k: det_part3[k] for k in ("pes_by_h_kind", "pr54_by_h", "reading", "utc", "prereg", "review3_counts_both_ways", "records_part2") if k in det_part3}
    outputs["determinability.json"] = C.write_json(C.OUT / "determinability.json", dict(prereg=prereg, utc=C.utc_now(), note="counts only: no median, no PES value, no E5 verdict (PR-0.4); U1 and U2 see the same evidence; the values listed per cell are the values a median WOULD take, never their median", reading=C.PREREG_VERSION + " (protocol_part4.md P4-1 to P4-5 with protocol_part3.md P3-1 to P3-6): THE reading; pes_by_h_kind and pr54_by_h are " + C.PREREG_VERSION + "'s (R4's counted effect, R5's values), the (O1) bounds counted apart", **det_v12, r4_r5_against_part3_as_edited=comparison, part4_moves=moves, part5_moves=moves5, step1_moves_part5=_load_json(STEP1_MOVES) if STEP1_MOVES.exists() else None, records_part4_as_edited=records_part4_as_edited(), records_part3_as_edited=dict(records_part3, source="tmp/reeval/l1/part4/P4-A/part3_outputs/determinability.json, sha256 " + C.sha256_file(PART3_AS_EDITED_DIR / "determinability.json") + " (part 3's committed file, as its result review edited it)"), z={"one_sided": Z_ONE, "two_sided": Z_TWO}))
    # regrade_part3.json is part 3's record and is not rewritten by part 4: its sha256 is recorded as it stands.
    if (C.OUT / "regrade_part3.json").exists():
        outputs["regrade_part3.json"] = C.sha256_file(C.OUT / "regrade_part3.json")
    # Part 5: additions_part4.json is part 4's record (with its result review's changes) and is not rewritten: its sha256
    # is recorded as it stands (a fresh trial directory has none, and then it is written there as part 4 did).
    if (C.OUT / "additions_part4.json").exists():
        outputs["additions_part4.json"] = C.sha256_file(C.OUT / "additions_part4.json")
    else:
        outputs["additions_part4.json"] = C.write_json(C.OUT / "additions_part4.json", dict(additions_part4_record(cat, comparison, acc_v12), prereg=prereg, utc=C.utc_now()))
    outputs["additions_part5.json"] = C.write_json(C.OUT / "additions_part5.json", dict(additions_part5_record(cat, acc_v12, moves5), prereg=prereg, utc=C.utc_now()))
    for name in ("q6_values_check.json", "q6_values_check.md", "protocol.md", "protocol_part3.md", "protocol_part4.md", "protocol_part5.md", "papers_disposition.md"):
        if (C.OUT / name).exists():
            outputs[name] = C.sha256_file(C.OUT / name)
    (C.OUT / "effects_tables.md").write_text(tables_md, encoding="utf-8")
    outputs["effects_tables.md"] = C.sha256_file(C.OUT / "effects_tables.md")
    env = {"python": sys.version.split()[0], "executable": Path(sys.executable).name, "platform": platform.platform(), "flags": {"isolated": sys.flags.isolated, "dont_write_bytecode": sys.dont_write_bytecode}}
    C.write_json(C.OUT / "outputs_manifest.json", {"prereg": prereg, "utc": C.utc_now(), "environment": env, "seeds": "nothing in part 3's or part 4's build is random; identity_check.json (not rewritten) records its own Monte Carlo seed", "outputs_sha256": outputs, "mapping_check": f"closed form against bisection, tolerance {TOL}; (h) and R3 values by two algebraic forms, tolerance {TOL}; R5 medians over the closed forms and over the bisection checks, tolerance {TOL}"})
    print(json.dumps({"sources": cat["n_sources"], "effects_mapped": prisma["eligibility_and_inclusion"]["effects_mapped_values"], "screen_v11": prisma["eligibility_and_inclusion"]["screen_v11"], "outputs": outputs}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())

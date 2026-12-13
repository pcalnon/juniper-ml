#!/usr/bin/env python3
"""
Line L1, part 4's result review: the counts both ways -- part 4's catalog as delivered and as the review edited it -- and
what each review change and each reading put to the Overtoad moves (counts only).

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-10
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L1 part 4's result review: pre-registration v1.2,
        PR-2.2, PR-5.3, PR-5.4 and PR-5.6)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py; util/ad-hoc/2026-12-10_lmu_reeval_l1_review4_edits.py;
         util/ad-hoc/2026-12-08_lmu_reeval_l1_review3_scenarios.py (part 3's, its model);
         reports/2026-12-03_lmu-skill-reevaluation/l1/determinability.json; tmp/reeval/briefs/L1P4_EDITOR.md;
         notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md

Run with ``python -I -B`` after the build. It calls the build's own functions (build_catalogue, determinability_v12,
map_effect_v12, class_at, screen_v11_results, search_log, rounds_accounting_v12), loaded by path, on catalogs assembled
from the per-source files: the current ones (as edited by util/ad-hoc/2026-12-10_lmu_reeval_l1_review4_edits.py) with
chosen entries swapped for that script's backups (part 4's entries as delivered, before the review). Each assembled
catalog is copied under tmp/reeval/l1/editor_p4/scenario_cat/; nothing under tmp/reeval/l1/cat/ is written. Checks, the
run stopping on a failure:
- the catalog as delivered reproduces part 4's delivered determinability.json (the editor's backup) exactly;
- the catalog as edited reproduces the rebuilt determinability.json's cells and PR-5.4 rows exactly;
- the review's changes that are not listed below as moving a count (provenance, identifiers, reasons) move none.
Then it writes tmp/reeval/l1/editor_p4/scenarios.json and scenarios.txt (each scenario's cells that differ from its
reference), and with ``--write-outputs`` adds the labeled scenario ``review4_counts_both_ways`` to determinability.json
(part 4's counts as delivered beside the edited ones, the cells each review change moves, the readings put to the
Overtoad, and the stopping rule's never-sought counts both ways) and records that file's new sha256 in
outputs_manifest.json (a post-build step: re-run it after every build, before the verify run and SHA256SUMS). Counts
only: no median, no PES value, no comparison with any SESOI or m_u, no E5 verdict (PR-0.4).
"""

from __future__ import annotations

import copy
import importlib.util
import json
import shutil
import sys
from pathlib import Path
from typing import Any

_HERE = Path(__file__).resolve()


def _load(name: str, file_name: str) -> Any:
    """Load a sibling ad-hoc script by path (the ad-hoc directory is not a package)."""
    spec = importlib.util.spec_from_file_location(name, _HERE.with_name(file_name))
    if spec is None or spec.loader is None:
        raise SystemExit(f"cannot load {file_name}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


B = _load("lmu_reeval_l1_build", "2026-12-03_lmu_reeval_l1_build.py")
C = B.C
EDITOR = C.L1_TMP / "editor_p4"
BACKUP_CAT = EDITOR / "backup" / "cat"
DELIVERED_OUTPUTS = EDITOR / "backup" / "delivered" / "l1"
SCENARIO_ROOT = EDITOR / "scenario_cat"
CAT = C.L1_TMP / "cat"
# The review's catalog changes that can move a count, by the file each lives in (util/ad-hoc/2026-12-10_lmu_reeval_l1_review4_edits.py).
REVIEW_CHANGES = {
    "F4-1": "p4x_oaw7224317465",
    "F4-2": "p4k_oaw4403341513",
    "C4-4": "p4k_oaw4289521096",
    "F4-6": "p4k_oaw2107094664",
    "F4-3": "p4f_oaw7223374977",
    "F4-4": "p4k_oaw4283784718",
    "C4-1": "p4k_oaw4390897246",
    "C4-2 Fons": "p4f_oaw3096607841",
    "C4-2 Lin": "p4k_lin2025chart",
    "F4-7": "p4k_oaw3212540499",
}
CHANGE_TEXT = {
    "F4-1": "Zhang (2026)'s CSI 300 hit rate mapped against the train-mean (always-down) constant's 50.83%, not the always-up 49.17% (with C4-11)",
    "F4-2": "Liu (2024)'s S2 UNCLEAR under ruling R7 (with C4-4)",
    "C4-4": "Scholz (2022)'s S2 UNCLEAR under ruling R7 (with F4-5)",
    "F4-6": "Cakmakli and van Dijk (2010)'s S2 UNCLEAR under ruling R7 (a revised panel; a whole-sample outlier filter)",
    "F4-3": "Feng et al. (2026)'s 80 US stocks and 21 ETFs coded as portfolios (class 2 within a factor 2, class 3 within a factor 4), not class 1 (with C4-3; C4-13's t moved into its field)",
    "F4-4": "Chue and Xu's quarterly effect flagged a headline (the headline joint model at one quarter)",
    "C4-1": "Stockformer's S1 FAIL (factors screened on a test period) and S2 UNCLEAR (R7 (ii))",
    "C4-2 Fons": "Fons et al.'s LSTM own-ticker as well as cross-sectional (PR-2.2)",
    "C4-2 Lin": "Lin et al.'s chart CNN own-ticker as well as cross-sectional (PR-2.2)",
    "F4-7": "the APR entry's authors: the union of the working paper's title page and series cover (Antolín-Díaz added)",
}
# C4-2's opposite reading, applied to every like source: a cross-sectional target keeps an own-past model in one kind.
OWN_PAST_SOURCES = ("fk2018", "kdh2017", "oaw4390897246", "oaw7204746876", "li2026dee", "we2023", "oaw3096607841", "lin2025chart")
FENG_EFFECTS = ("feng-ta-rankic-5d", "feng-ta-rankic-10d", "feng-ta-rankic-20d")


def assemble(name: str, swap_to_backup: list[str]) -> dict[str, Any]:
    """The build's catalog over the current per-source files with the named stems swapped for their pre-review backups."""
    root = SCENARIO_ROOT / name
    if root.exists():
        shutil.rmtree(root)
    (root / "cat").mkdir(parents=True)
    for path in sorted(CAT.glob("*.json")):
        source = BACKUP_CAT / path.name if path.stem in swap_to_backup else path
        if path.stem in swap_to_backup and not source.exists():
            raise SystemExit(f"no backup for {path.stem}")
        shutil.copyfile(source, root / "cat" / path.name)
    saved = C.L1_TMP
    C.L1_TMP = root
    try:
        return B.build_catalogue(C.check_prereg())
    finally:
        C.L1_TMP = saved


def counts(cat: dict[str, Any]) -> dict[str, Any]:
    det, _ = B.determinability_v12(cat)
    return {"pes_by_h_kind": det["pes_by_h_kind"], "pr54_by_h": det["pr54_by_h"]}


def compact(det: dict[str, Any]) -> dict[str, str]:
    """One line per (h, kind) cell and per PR-5.4 row: the state, effects, groups and each counted source with its counted
    effect, class and the R2 a median would take (listed, never their median)."""
    out = {}
    for cell, r in det["pes_by_h_kind"].items():
        state = f"class {r['class']}" if r.get("class") is not None else "UNDETERMINED"
        vals = r.get("counted_values_listed_never_a_median", {})
        listed = []
        for k, v in r["counted_effects"].items():
            r2 = vals.get(k, {}).get("r2")
            listed.append(f"{k} ({v['effect']}, {v['class']}" + (f", {r2:.6f})" if isinstance(r2, float) else ")"))
        out[cell] = f"{state} ({r['effects']}, {r['groups']}): " + (", ".join(listed) or "none")
    for h, r in det["pr54_by_h"].items():
        v, b = r["values"], r["o1_lower_bounds_apart"]
        listed_v = ", ".join(f"{k} {x:.6f}" for k, x in v.get("values_listed_never_a_median", {}).items())
        out[f"PR-5.4 h {h}"] = f"values {len(v['eligible'])} ({listed_v or 'none'}); groups {v['independent_groups']}; with a bound {v['with_bound_of_same_statistic']}; LB above 0 unwidened {v['lb_above_0_unwidened']}, widened {v['lb_above_0_widened']}; (O1) bounds apart {len(b['eligible'])}"
    return out


def diff(ref: dict[str, str], other: dict[str, str]) -> list[dict[str, str]]:
    return [{"cell": k, "reference": ref[k], "scenario": other[k]} for k in ref if ref[k] != other[k]]


def determinable(rows: dict[str, str]) -> int:
    return sum(1 for k, v in rows.items() if "|" in k and not v.startswith("UNDETERMINED"))


def source(cat: dict[str, Any], key: str) -> dict[str, Any]:
    return next(s for s in cat["sources"] if s["key"] == key)


def set_unit(cat: dict[str, Any], key: str, uids: list[str], crit: str, grade: str) -> None:
    """A reading's grade on a source's units, the unit results recomputed by the build's own function."""
    src = source(cat, key)
    for unit in src["screen_v11"]["units"]:
        if unit["id"] in uids:
            unit[crit] = dict(unit[crit], grade=grade)
    B.screen_v11_results(src)


def set_effect(cat: dict[str, Any], key: str, eids: tuple[str, ...] | list[str], **fields: Any) -> None:
    """A reading's fields on a source's effects, the mapping and classes recomputed by the build's own functions."""
    for e in source(cat, key)["effects"]:
        if e["id"] in eids:
            e.update(fields)
            e.pop("mapping_part3_reading", None)
            e["mapping"] = B.map_effect_v12(e)
            e["classes"] = {} if "volatility" in e.get("kinds", []) else {str(h): B.class_at(e, h) for h in B.GRID}


def _stopping_summary(acc: dict[str, Any]) -> dict[str, Any]:
    rec = acc["never_sought_reconciliation"]
    return {"state": acc["state"], "kept_never_sought": rec["global_deduplicated"], "by_round": rec["by_round"], "database_searches_only": rec["database_searches_only"], "equal": rec["equal"],
            "rounds": {str(r["round"]): {"eligible_additions": len(r["eligible_additions"]), "bearing_on_e5_or_pes": len(r["additions_bearing_on_e5_or_pes"]), "complete": r["complete"]} for r in acc["rounds"]}}


def stopping_rule(cat: dict[str, Any]) -> dict[str, Any]:
    """PR-5.6's accounting (the build's search_log and rounds_accounting_v12, as the build now reads it) on a catalog: the
    never-sought counts and each round's eligible and bearing additions."""
    log, stats = B.search_log(cat)
    rounds_path = C.L1_TMP / "part2" / "C" / "rounds.json"
    with open(rounds_path, encoding="utf-8") as handle:
        rounds = json.load(handle)
    return _stopping_summary(B.rounds_accounting_v12(cat, log, stats, rounds))


def stopping_rule_of(prisma_path: Path) -> dict[str, Any]:
    """The same summary from a written prisma.json (its stopping_rule block)."""
    with open(prisma_path, encoding="utf-8") as handle:
        return _stopping_summary(json.load(handle)["stopping_rule"])


def main() -> int:
    write = "--write-outputs" in sys.argv[1:]
    stems = sorted(p.stem for p in BACKUP_CAT.glob("*.json"))
    delivered_cat = assemble("as_delivered", stems)
    delivered = counts(delivered_cat)
    with open(DELIVERED_OUTPUTS / "determinability.json", encoding="utf-8") as handle:
        saved = json.load(handle)
    if json.dumps({k: saved[k] for k in ("pes_by_h_kind", "pr54_by_h")}, sort_keys=True) != json.dumps(delivered, sort_keys=True):
        raise SystemExit("the catalog as delivered does not reproduce part 4's delivered determinability.json")
    edited_cat = assemble("as_edited", [])
    edited = counts(edited_cat)
    with open(C.OUT / "determinability.json", encoding="utf-8") as handle:
        rebuilt = json.load(handle)
    if json.dumps({k: rebuilt[k] for k in ("pes_by_h_kind", "pr54_by_h")}, sort_keys=True) != json.dumps(edited, sort_keys=True):
        raise SystemExit("the catalog as edited does not reproduce the rebuilt determinability.json: run the build first")
    d_rows, e_rows = compact(delivered), compact(edited)
    others = [s for s in stems if s not in REVIEW_CHANGES.values()]
    if compact(counts(assemble("other_changes_undone", others))) != e_rows:
        raise SystemExit("a review change outside REVIEW_CHANGES moves a count")
    scenarios: dict[str, Any] = {}

    def record(name: str, reference: str, ref_rows: dict[str, str], det: dict[str, Any], what: str) -> None:
        rows = compact(det)
        scenarios[name] = {"what": what, "reference": reference, "determinable_cells": determinable(rows), "cells_that_differ": diff(ref_rows, rows), "rows": rows}

    record("as_edited_vs_as_delivered", "as delivered by part 4", d_rows, edited, "every review change (the catalog the outputs carry) against part 4's catalog as delivered")
    for finding, stem in REVIEW_CHANGES.items():
        alone = assemble(f"only_{finding.replace(' ', '_')}", [s for s in stems if s != stem])
        record(f"only_{finding}", "as delivered by part 4", d_rows, counts(alone), f"part 4's catalog with the review's {finding} change alone: {CHANGE_TEXT[finding]}")
        without = assemble(f"without_{finding.replace(' ', '_')}", [stem])
        record(f"without_{finding}", "as edited", e_rows, counts(without), f"the edited catalog with the review's {finding} change undone: {CHANGE_TEXT[finding]}")

    # Readings put to the Overtoad, each on the edited catalog (tmp/reeval/l1/editor_p4/RULINGS_NEEDED.txt).
    cat = copy.deepcopy(edited_cat)
    set_effect(cat, "oaw7223374977", FENG_EFFECTS, universe_type="other_stocks")
    record("reading_feng_stocks_only", "as edited", e_rows, counts(cat), "Feng et al.'s scored symbols read as its 80 US stocks only, individual stocks of any universe (class 2 within a factor 4)")
    cat = copy.deepcopy(edited_cat)
    set_effect(cat, "oaw7223374977", FENG_EFFECTS, universe_type="stocks_and_funds (scenario only)")
    record("reading_feng_anything_else", "as edited", e_rows, counts(cat), "Feng et al.'s mixed cross-section read as PR-2.2's 'anything else that maps' (class 3 within a factor 4)")
    cat = copy.deepcopy(edited_cat)
    set_effect(cat, "oaw7223374977", FENG_EFFECTS, universe_type="us_all_stocks")
    record("reading_feng_class1_as_part4", "as edited", e_rows, counts(cat), "Feng et al. read as part 4 coded it, class 1 (individual stocks of a broader universe), with C4-13's t of 1.2 in its field")
    cat = copy.deepcopy(edited_cat)
    set_effect(cat, "oaw7224317465", ["zw-csi300-hitp0-1d"], p0=0.4917)
    record("reading_zw_always_up", "as edited", e_rows, counts(cat), "Zhang (2026)'s p0 taken as the always-up forecast's 49.17%, as part 4 did")
    cat = copy.deepcopy(edited_cat)
    set_effect(cat, "oaw7224317465", ["zw-csi300-hitp0-1d"], metric="other_unmapped", unmapped_reason="scenario: no constant forecast's hit rate reported (class shares only)")
    record("reading_zw_not_mapped", "as edited", e_rows, counts(cat), "Zhang (2026)'s hit rate not mapped: a printed class share is not a reported constant forecast's hit rate")
    cat = copy.deepcopy(edited_cat)
    set_unit(cat, "oaw2107094664", ["u1"], "S2", "PASS")
    record("reading_cakmakli_s2_pass", "as edited", e_rows, counts(cat), "Cakmakli and van Dijk's S2 PASS on the one-month release lag (part 4's grade): a revised panel and a whole-sample outlier screen not read against R7")
    cat = copy.deepcopy(edited_cat)
    for key in ("oaw4403341513", "oaw4289521096", "oaw2107094664"):
        set_unit(cat, key, ["u1"], "S2", "PASS")
    record("reading_r7_lag_alone_passes", "as edited", e_rows, counts(cat), "Liu's, Scholz's and Cakmakli and van Dijk's S2 PASS on a stated lag alone (part 4's grades; what v1.2's R7 says a lag alone does not show)")
    cat = copy.deepcopy(edited_cat)
    for key in OWN_PAST_SOURCES:
        src = source(cat, key)
        set_effect(cat, key, [e["id"] for e in src["effects"] if "own-ticker" in e.get("kinds", []) and "cross-sectional" in e.get("kinds", [])], kinds=["cross-sectional"])
    record("reading_own_past_cross_sectional_only", "as edited", e_rows, counts(cat), "C4-2's opposite reading applied to every like source: an own-past model scored cross-sectionally enters the cross-sectional kind only (Fischer and Krauss, Krauss, Do and Huck, Stockformer, STRATA, Li et al., Wolff and Echterling, Fons et al., Lin et al.)")

    # PR-5.6's accounting both ways (part 4's delivered prisma.json; the rebuilt one, recomputed here and checked equal),
    # and p4-j's reading of an unstated horizon (C4-7: yan2025hstmamba).
    stop = {"as_delivered": stopping_rule_of(DELIVERED_OUTPUTS / "prisma.json"), "as_edited": stopping_rule_of(C.OUT / "prisma.json")}
    if stopping_rule(edited_cat) != stop["as_edited"]:
        raise SystemExit("the stopping rule recomputed on the edited catalog differs from the rebuilt prisma.json: run the build first")
    cat = copy.deepcopy(edited_cat)
    src = source(cat, "yan2025hstmamba")
    src["bears_on_e5_or_pes_v12"] = dict(src["bears_on_e5_or_pes_v12"], value=False)
    stop["reading_p4j_unstated_horizon_not_shown"] = stopping_rule(cat)
    out = {"prereg": C.check_prereg(), "utc": C.utc_now(), "note": "counts only: no median, no PES value, no comparison with any SESOI or m_u, no E5 verdict (PR-0.4)",
           "checks": {"as_delivered_reproduces_part4_determinability": True, "as_edited_reproduces_the_rebuilt_determinability": True, "other_review_changes_move_no_count": True, "stopping_rule_recomputed_equals_the_rebuilt_prisma": True},
           "determinable_cells": {"as_delivered": determinable(d_rows), "as_edited": determinable(e_rows)}, "scenarios": scenarios, "stopping_rule": stop}
    C.write_json(EDITOR / "scenarios.json", out)
    lines = [f"determinable cells: as delivered {determinable(d_rows)}, as edited {determinable(e_rows)}"]
    for name, sc in scenarios.items():
        lines.append(f"== {name}: {sc['what']} (against {sc['reference']}): {len(sc['cells_that_differ'])} cells differ; determinable {sc['determinable_cells']}")
        lines += [f"   {d['cell']}: {d['reference']}  ->  {d['scenario']}" for d in sc["cells_that_differ"]]
    lines.append("== PR-5.6's accounting")
    lines += [f"   {name}: {json.dumps(v, sort_keys=True)}" for name, v in stop.items()]
    (EDITOR / "scenarios.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"scenarios: {len(scenarios)}; checks passed; determinable as delivered {determinable(d_rows)}, as edited {determinable(e_rows)}; {C.rel(EDITOR / 'scenarios.txt')}")
    if write:
        moved_by = {finding: [d["cell"] for d in scenarios[f"only_{finding}"]["cells_that_differ"]] for finding in REVIEW_CHANGES}
        readings = {name: {"what": sc["what"], "determinable_cells": sc["determinable_cells"], "cells_that_differ": sc["cells_that_differ"]} for name, sc in scenarios.items() if name.startswith("reading_")}
        rebuilt["review4_counts_both_ways"] = {
            "label": "the counts both ways (the part-4 result review, 2026-12-10): pes_by_h_kind and pr54_by_h above are the catalog as the review edited it, the one every output carries; as_delivered_by_part4 is part 4's catalog before the review, kept as a record",
            "as_delivered_by_part4": delivered,
            "determinable_cells": {"as_delivered": determinable(d_rows), "as_edited": determinable(e_rows)},
            "cells_that_differ": scenarios["as_edited_vs_as_delivered"]["cells_that_differ"],
            "cells_each_review_change_moves_alone": moved_by,
            "review_changes": CHANGE_TEXT,
            "readings_for_the_overtoad": readings,
            "stopping_rule_both_ways": stop,
            "computed_by": "util/ad-hoc/2026-12-10_lmu_reeval_l1_review4_scenarios.py: the build's own functions on part 4's catalog as delivered (the edits script's backups), checked equal to part 4's delivered determinability.json; every change is post hoc (PR-0.5)",
            "note": "counts only: no median, no PES value, no comparison with any SESOI or m_u, no E5 verdict (PR-0.4)",
        }
        digest = C.write_json(C.OUT / "determinability.json", rebuilt)
        with open(C.OUT / "outputs_manifest.json", encoding="utf-8") as handle:
            manifest = json.load(handle)
        manifest["outputs_sha256"]["determinability.json"] = digest
        manifest["post_build_step"] = "util/ad-hoc/2026-12-10_lmu_reeval_l1_review4_scenarios.py --write-outputs added review4_counts_both_ways to determinability.json after the build; the sha256 above is the file's after that step"
        C.write_json(C.OUT / "outputs_manifest.json", manifest)
        print(f"determinability.json: review4_counts_both_ways written ({digest[:16]}); outputs_manifest.json updated")
    return 0


if __name__ == "__main__":
    sys.exit(main())

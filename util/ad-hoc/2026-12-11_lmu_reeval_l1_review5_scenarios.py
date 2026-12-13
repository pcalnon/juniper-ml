#!/usr/bin/env python3
"""
Line L1, part 5's result review: the counts both ways -- part 5's catalog as delivered and as the review edited it -- and
what each review change and each reading put to the Overtoad moves (counts only).

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-11
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L1 part 5's result review: pre-registration v1.3,
        PR-2.2, PR-5.3, PR-5.4 and PR-5.6)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py; util/ad-hoc/2026-12-11_lmu_reeval_l1_review5_edits.py;
         util/ad-hoc/2026-12-10_lmu_reeval_l1_review4_scenarios.py (part 4's, its model);
         reports/2026-12-03_lmu-skill-reevaluation/l1/determinability.json; tmp/reeval/briefs/L1P5_EDITOR.md;
         notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md

Run with ``python -I -B`` after the build. It calls the build's own functions (build_catalogue, determinability_v12,
map_effect_v12, class_at, screen_v11_results, search_log, rounds_accounting_v12), loaded by path, on catalogs assembled
from the per-source files: the current ones (as edited by util/ad-hoc/2026-12-11_lmu_reeval_l1_review5_edits.py) with
chosen entries swapped for that script's backups (part 5's entries as delivered; the catalog file the review removed,
F5-11, restored). Each assembled catalog is copied under tmp/reeval/l1/editor_p5/scenario_cat/; nothing under
tmp/reeval/l1/cat/ is written. Checks, the run stopping on a failure:
- the catalog as delivered reproduces part 5's delivered determinability.json (the editor's backup) exactly;
- the catalog as edited reproduces the rebuilt determinability.json's cells and PR-5.4 rows exactly;
- the review's changes that are not listed below as moving a count move none.
Then it writes tmp/reeval/l1/editor_p5/scenarios.json and scenarios.txt, and with ``--write-outputs`` adds the labeled
scenario ``review5_counts_both_ways`` to determinability.json (part 5's counts as delivered beside the edited ones, the
cells each review change moves, the readings put to the Overtoad, and the stopping rule's counts both ways) and records
that file's new sha256 in outputs_manifest.json (a post-build step: re-run it after every build, before the verify run
and SHA256SUMS). Counts only: no median, no PES value, no comparison with any SESOI or m_u, no E5 verdict (PR-0.4).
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
EDITOR = C.L1_TMP / "editor_p5"
BACKUP_CAT = EDITOR / "backup" / "cat"
DELIVERED_OUTPUTS = EDITOR / "backup" / "delivered" / "l1"
SCENARIO_ROOT = EDITOR / "scenario_cat"
CAT = C.L1_TMP / "cat"
REPORT = EDITOR / "review5_edits_report.json"
# The review's catalog changes that can move a count, each with the stems it lives in.
CHANGE_TEXT = {
    "C5-1": "an index's own past is market-wide only (protocol.md section 1), not own-ticker as well: 56 part-5 effects (two sets mixing stocks with indexes keep own-ticker)",
    "F5-1 and C5-6 (Ito)": "Ito et al.: S3 UNCLEAR (R8) and its hit rate not mapped (Q2: the always-up p0 not shown to be the training constant)",
    "C5-6 (the other eight)": "eight more hit rates against an always-up p0 not mapped (Q2)",
    "F5-3": "Lee and Chun's S2 UNCLEAR (Q5: a revised series; R7)",
    "F5-5 (Babiak)": "Babiak et al.'s S2 UNCLEAR (R7 (ii), Q5: the cross-section not shown point in time)",
    "F5-5 (Almeida)": "Almeida et al.'s S2 UNCLEAR in both units (R7 (ii), Q5: the panel's selection rule not stated)",
    "F5-6": "Iyke and Ho's S2 UNCLEAR (R7: Eq. (1)'s same-period term)",
    "F5-7 and F5-8": "CoSTER own-ticker and cross-sectional, its value the ten-seed mean",
    "F5-9": "Hidaka et al.'s counted value the UK row's median (-0.003), not the 105-pair median (-0.006)",
}
FIXED_STEMS = {
    "F5-1 and C5-6 (Ito)": ["p5j_oaw3175739105"],
    "C5-6 (the other eight)": ["p5k_oaw3194570300", "p5k_oaw4287589027", "p5k_oaw7204606549", "p5k_oaw7241577656", "p5s_oaw3145838940"],
    "F5-3": ["p5j_oaw7144361936"],
    "F5-5 (Babiak)": ["p5j_oaw7153289834"],
    "F5-5 (Almeida)": ["p5s_oaw4297910699"],
    "F5-6": ["p5j_oaw3046587362"],
    "F5-7 and F5-8": ["p5k_oaw7242007994"],
    "F5-9": ["p5j_oaw7113755027"],
}
F5_11_STEM = "p5a_oaw4413866808"
GRID_STEM = "p5a_oaw7164999578"


def review_changes() -> dict[str, list[str]]:
    """Each count-moving change with its stems: C5-1's from the editor's report, the rest fixed above."""
    with open(REPORT, encoding="utf-8") as handle:
        report = json.load(handle)
    c51 = sorted({c["file_stem"] for c in report["changes"] if c["finding"] == "C5-1"})
    return {"C5-1": c51} | FIXED_STEMS


def assemble(name: str, swap_to_backup: list[str]) -> dict[str, Any]:
    """The build's catalog over the current per-source files with the named stems swapped for their pre-review backups
    (a stem the review removed from cat/ is restored from its backup when named)."""
    root = SCENARIO_ROOT / name
    if root.exists():
        shutil.rmtree(root)
    (root / "cat").mkdir(parents=True)
    stems = {p.stem for p in CAT.glob("*.json")} | set(swap_to_backup)
    for stem in sorted(stems):
        source = BACKUP_CAT / f"{stem}.json" if stem in swap_to_backup else CAT / f"{stem}.json"
        if not source.exists():
            raise SystemExit(f"no file for {stem} ({source})")
        shutil.copyfile(source, root / "cat" / f"{stem}.json")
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
    """A reading's grade on a source's units (or S3 and S4 with uids empty), the unit results recomputed by the build."""
    src = source(cat, key)
    if crit in ("S3", "S4"):
        src["screen_v11"][crit] = dict(src["screen_v11"][crit], grade=grade)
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
            "rounds": {str(r["round"]): {"eligible_additions": len(r["eligible_additions"]), "bearing_on_e5_or_pes": len(r["additions_bearing_on_e5_or_pes"]), "seeds_not_run": len(r["seeds_not_run"]),
                                         "outside_filters_known": r.get("outside_filters_known"), "records_coded_unread_not_screened": r.get("records_coded_unread_not_screened"),
                                         "kept_retrieved_not_assessed": len(r.get("kept_retrieved_not_assessed", [])), "reports_sought_not_retrieved": r.get("reports_sought_not_retrieved"), "complete": r["complete"]} for r in acc["rounds"]}}


def stopping_rule(cat: dict[str, Any]) -> dict[str, Any]:
    """PR-5.6's accounting (the build's search_log and rounds_accounting_v12, as the build now reads it) on a catalog."""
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
    changes = review_changes()
    backups = sorted(p.stem for p in BACKUP_CAT.glob("*.json"))
    delivered_cat = assemble("as_delivered", backups)
    delivered = counts(delivered_cat)
    with open(DELIVERED_OUTPUTS / "determinability.json", encoding="utf-8") as handle:
        saved = json.load(handle)
    if json.dumps({k: saved[k] for k in ("pes_by_h_kind", "pr54_by_h")}, sort_keys=True) != json.dumps(delivered, sort_keys=True):
        raise SystemExit("the catalog as delivered does not reproduce part 5's delivered determinability.json")
    edited_cat = assemble("as_edited", [])
    edited = counts(edited_cat)
    with open(C.OUT / "determinability.json", encoding="utf-8") as handle:
        rebuilt = json.load(handle)
    if json.dumps({k: rebuilt[k] for k in ("pes_by_h_kind", "pr54_by_h")}, sort_keys=True) != json.dumps(edited, sort_keys=True):
        raise SystemExit("the catalog as edited does not reproduce the rebuilt determinability.json: run the build first")
    d_rows, e_rows = compact(delivered), compact(edited)
    moving = {stem for stems in changes.values() for stem in stems}
    others = [s for s in backups if s not in moving]
    if compact(counts(assemble("other_changes_undone", others))) != e_rows:
        raise SystemExit("a review change outside the listed ones moves a count")
    scenarios: dict[str, Any] = {}

    def record(name: str, reference: str, ref_rows: dict[str, str], det: dict[str, Any], what: str) -> None:
        rows = compact(det)
        scenarios[name] = {"what": what, "reference": reference, "determinable_cells": determinable(rows), "cells_that_differ": diff(ref_rows, rows), "rows": rows}

    record("as_edited_vs_as_delivered", "as delivered by part 5", d_rows, edited, "every review change (the catalog the outputs carry) against part 5's catalog as delivered")
    for finding, stems in changes.items():
        tag = finding.replace(" ", "_").replace("(", "").replace(")", "")
        alone = assemble(f"only_{tag}", [s for s in backups if s not in stems])
        record(f"only_{finding}", "as delivered by part 5", d_rows, counts(alone), f"part 5's catalog with the review's {finding} change alone: {CHANGE_TEXT[finding]}")
        without = assemble(f"without_{tag}", stems)
        record(f"without_{finding}", "as edited", e_rows, counts(without), f"the edited catalog with the review's {finding} change undone: {CHANGE_TEXT[finding]}")

    # Readings put to the Overtoad, each on the edited catalog (tmp/reeval/l1/editor_p5/RULINGS_NEEDED.txt).
    cat = copy.deepcopy(edited_cat)
    set_effect(cat, "oaw4416078683", ["kc-median8-rankic-1d"], universe_type="other_stocks")
    set_effect(cat, "oaw3175739105", ["ito21-tc-hit-1d"], universe_type="other_stocks")
    record("reading_p51_large_cap_subsets_other_stocks", "as edited", e_rows, counts(cat), "protocol_part5.md P5-1's large-cap sentence: a chosen subset of US large caps (Kwiatkowski and Chudziak's 110, Ito et al.'s 500) is other_stocks, class 2 within a factor 4 (the catalog's other class-0 values, Fons et al., Wolff and Echterling, Martin and Wagner, are point-in-time memberships and stay)")
    cat = copy.deepcopy(edited_cat)
    set_effect(cat, "oaw3175739105", ["ito21-tc-hit-1d"], metric="hit_rate_with_p0")
    record("reading_ito_always_up_p0_mapped", "as edited", e_rows, counts(cat), "Ito et al.'s hit rate mapped against the always-up forecast's hit rate (p0 0.5509), as part 5 mapped it, with the review's S3 UNCLEAR (F5-1): the always-up constant read as the training data's no-skill constant")
    set_effect(cat, "oaw4416078683", ["kc-median8-rankic-1d"], universe_type="other_stocks")
    set_effect(cat, "oaw3175739105", ["ito21-tc-hit-1d"], universe_type="other_stocks")
    record("reading_ito_mapped_and_p51", "as edited", e_rows, counts(cat), "both readings above: Ito et al. mapped against the always-up p0 and P5-1's large-cap sentence (Ito et al. and Kwiatkowski and Chudziak class 2)")
    cat = copy.deepcopy(edited_cat)
    set_unit(cat, "oaw7153289834", ["u1"], "S2", "PASS")
    set_unit(cat, "oaw4297910699", ["u1", "u2"], "S2", "PASS")
    record("reading_cross_section_membership_not_an_estimate", "as edited", e_rows, counts(cat), "F5-5's opposite: a predictor's cross-section membership is not an estimate the input depends on (Babiak et al.'s and Almeida et al.'s S2 PASS, as part 5 graded them)")

    # PR-5.6's accounting both ways (part 5's delivered prisma.json; the rebuilt one, recomputed here and checked equal),
    # and the readings of C5-7 (the grid bears) and F5-11 (oaw4413866808 cataloged under S2).
    stop = {"as_delivered": stopping_rule_of(DELIVERED_OUTPUTS / "prisma.json"), "as_edited": stopping_rule_of(C.OUT / "prisma.json")}
    if stopping_rule(edited_cat) != stop["as_edited"]:
        raise SystemExit("the stopping rule recomputed on the edited catalog differs from the rebuilt prisma.json: run the build first")
    cat = copy.deepcopy(edited_cat)
    src = source(cat, "oaw7164999578")
    src["bears_on_e5_or_pes_v12"] = dict(src["bears_on_e5_or_pes_v12"], value=True)
    stop["reading_c5_7_grid_bears"] = stopping_rule(cat)
    stop["reading_f5_11_cataloged_under_s2"] = stopping_rule(assemble("f5_11_cataloged", [F5_11_STEM]))
    out = {"prereg": C.check_prereg(), "utc": C.utc_now(), "note": "counts only: no median, no PES value, no comparison with any SESOI or m_u, no E5 verdict (PR-0.4)",
           "checks": {"as_delivered_reproduces_part5_determinability": True, "as_edited_reproduces_the_rebuilt_determinability": True, "other_review_changes_move_no_count": True, "stopping_rule_recomputed_equals_the_rebuilt_prisma": True},
           "determinable_cells": {"as_delivered": determinable(d_rows), "as_edited": determinable(e_rows)}, "review_changes": {k: {"what": CHANGE_TEXT[k], "stems": v} for k, v in changes.items()},
           "scenarios": scenarios, "stopping_rule": stop}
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
        moved_by = {finding: [d["cell"] for d in scenarios[f"only_{finding}"]["cells_that_differ"]] for finding in changes}
        readings = {name: {"what": sc["what"], "determinable_cells": sc["determinable_cells"], "cells_that_differ": sc["cells_that_differ"]} for name, sc in scenarios.items() if name.startswith("reading_")}
        rebuilt["review5_counts_both_ways"] = {
            "label": "the counts both ways (the part-5 result review, 2026-12-11): pes_by_h_kind and pr54_by_h above are the catalog as the review edited it, the one every output carries; as_delivered_by_part5 is part 5's catalog before the review, kept as a record",
            "as_delivered_by_part5": delivered,
            "determinable_cells": {"as_delivered": determinable(d_rows), "as_edited": determinable(e_rows)},
            "cells_that_differ": scenarios["as_edited_vs_as_delivered"]["cells_that_differ"],
            "cells_each_review_change_moves_alone": moved_by,
            "review_changes": CHANGE_TEXT,
            "readings_for_the_overtoad": readings,
            "stopping_rule_both_ways": stop,
            "computed_by": "util/ad-hoc/2026-12-11_lmu_reeval_l1_review5_scenarios.py: the build's own functions on part 5's catalog as delivered (the edits script's backups), checked equal to part 5's delivered determinability.json; every change is post hoc (PR-0.5)",
            "note": "counts only: no median, no PES value, no comparison with any SESOI or m_u, no E5 verdict (PR-0.4)",
        }
        digest = C.write_json(C.OUT / "determinability.json", rebuilt)
        with open(C.OUT / "outputs_manifest.json", encoding="utf-8") as handle:
            manifest = json.load(handle)
        manifest["outputs_sha256"]["determinability.json"] = digest
        manifest["post_build_step"] = "util/ad-hoc/2026-12-11_lmu_reeval_l1_review5_scenarios.py --write-outputs added review5_counts_both_ways to determinability.json after the build; the sha256 above is the file's after that step"
        C.write_json(C.OUT / "outputs_manifest.json", manifest)
        print(f"determinability.json: review5_counts_both_ways written ({digest[:16]}); outputs_manifest.json updated")
    return 0


if __name__ == "__main__":
    sys.exit(main())

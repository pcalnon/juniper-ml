#!/usr/bin/env python3
"""
Line L1, part 3's result review: the counts both ways -- part 3's catalog as delivered and as the review edited it -- and
what each review change and each reading put to the Overtoad moves (counts only).

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-08
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L1 part 3's result review: PR-2.2, PR-5.3, PR-5.4)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py; util/ad-hoc/2026-12-08_lmu_reeval_l1_review3_edits.py;
         reports/2026-12-03_lmu-skill-reevaluation/l1/determinability.json; tmp/reeval/briefs/L1P3_EDITOR.md;
         notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md

Run with ``python -I -B`` after the build. It calls the build's own functions (build_catalogue, determinability_v11,
counted_effect), loaded by path, on catalogs assembled from the per-source files: the current ones (as edited by
util/ad-hoc/2026-12-08_lmu_reeval_l1_review3_edits.py) with chosen entries swapped for that script's backups (part 3's
entries as delivered, before the review). Each assembled catalog is copied under tmp/reeval/l1/editor_p3/scenario_cat/;
nothing under tmp/reeval/l1/cat/ is written. Checks, the run stopping on a failure:
- the catalog as delivered reproduces part 3's delivered determinability.json (the editor's backup) exactly;
- the catalog as edited reproduces the rebuilt determinability.json's cells and PR-5.4 rows exactly;
- the post-hoc labels' "moved" statements (C3-5) and the 5-day row's "no state changing" (F3-1).
Then it writes tmp/reeval/l1/editor_p3/scenarios.json and scenarios.txt (each scenario's cells that differ from its
reference), and with ``--write-outputs`` adds the labeled scenario ``review3_counts_both_ways`` to determinability.json
(part 3's counts as delivered beside the edited ones, and the cells each review change moves) and records that file's
new sha256 in outputs_manifest.json (a post-build step: re-run it after every build, before the verify run and
SHA256SUMS). Counts only: no median, no PES value, no comparison with any SESOI or m_u, no E5 verdict (PR-0.4).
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
EDITOR = C.L1_TMP / "editor_p3"
BACKUP_CAT = EDITOR / "backup" / "cat"
DELIVERED_OUTPUTS = EDITOR / "backup" / "outputs_as_delivered"
SCENARIO_ROOT = EDITOR / "scenario_cat"
CAT = C.L1_TMP / "cat"
# The review's catalog changes that move a count, by the file each lives in (util/ad-hoc/2026-12-08_lmu_reeval_l1_review3_edits.py).
REVIEW_CHANGES = {
    "F3-1": "p3s1_wang2026sector",
    "C3-1": "rq4_becker2018",
    "C3-2": "rq4_mandal2026",
    "C3-3": "p3k_jlmz2019",
}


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
    det, _ = B.determinability_v11(cat)
    return {"pes_by_h_kind": det["pes_by_h_kind"], "pr54_by_h": det["pr54_by_h"]}


def compact(det: dict[str, Any]) -> dict[str, str]:
    """One line per (h, kind) cell and per PR-5.4 row: the state, effects, groups and each counted source with its counted
    effect and class (so a change of which effect counts shows, as the tie-break reading's does)."""
    out = {}
    for cell, r in det["pes_by_h_kind"].items():
        state = f"class {r['class']}" if r.get("class") is not None else "UNDETERMINED"
        out[cell] = f"{state} ({r['effects']} effects, {r['groups']} groups): " + (", ".join(f"{k} ({v['effect']}, {v['class']})" for k, v in r["counted_effects"].items()) or "none")
    for h, r in det["pr54_by_h"].items():
        v, b = r["values"], r["o1_lower_bounds_apart"]
        out[f"PR-5.4 h {h}"] = f"values {', '.join(v['eligible']) or 'none'}; groups {v['independent_groups']}; with a bound {v['with_bound_of_same_statistic']}; LB above 0 unwidened {v['lb_above_0_unwidened']}, widened {v['lb_above_0_widened']}; (O1) bounds apart {', '.join(b['eligible']) or 'none'}"
    return out


def diff(ref: dict[str, str], other: dict[str, str]) -> list[dict[str, str]]:
    return [{"cell": k, "reference": ref[k], "scenario": other[k]} for k in ref if ref[k] != other[k]]


def source(cat: dict[str, Any], key: str) -> dict[str, Any]:
    return next(s for s in cat["sources"] if s["key"] == key)


def set_unit(cat: dict[str, Any], key: str, uids: list[str], crit: str, grade: str) -> None:
    """A reading's grade on a source's units, the unit results recomputed by the build's own function."""
    src = source(cat, key)
    for unit in src["screen_v11"]["units"]:
        if unit["id"] in uids:
            unit[crit] = dict(unit[crit], grade=grade)
    B.screen_v11_results(src)


def set_source_grade(cat: dict[str, Any], key: str, crit: str, grade: str) -> None:
    """A reading's S3 or S4 grade on a source, the unit results recomputed by the build's own function."""
    src = source(cat, key)
    src["screen_v11"][crit] = dict(src["screen_v11"][crit], grade=grade)
    B.screen_v11_results(src)


def set_kinds(cat: dict[str, Any], key: str, eids: list[str], kinds: list[str]) -> None:
    for e in source(cat, key)["effects"]:
        if e["id"] in eids:
            e["kinds"] = kinds


def add_effect(cat: dict[str, Any], key: str, template_id: str, new: dict[str, Any], unit_id: str) -> None:
    """A scenario effect (never written to the catalog): a copy of a cataloged effect with the fields given, in a unit
    whose grades are the template unit's or the given unit's."""
    src = source(cat, key)
    e = copy.deepcopy(next(x for x in src["effects"] if x["id"] == template_id))
    e.update(new)
    for name in ("h_arithmetic", "computed_from_reported", "table_cells", "o1_lower_bound", "o1_basis"):
        if name not in new:
            e.pop(name, None)
    e["mapping"] = B.map_effect(e)
    e["classes"] = {str(h): B.class_at(e, h) for h in B.GRID}
    src["effects"].append(e)
    unit = next(u for u in src["screen_v11"]["units"] if u["id"] == unit_id)
    unit.setdefault("effects", []).append(e["id"])
    B.screen_v11_results(src)


def drop_source(cat: dict[str, Any], key: str) -> None:
    cat["sources"] = [s for s in cat["sources"] if s["key"] != key]


def nearest_horizon_counted_effect(src: dict[str, Any], h: int, kind: str, override: dict[str, str] | None = None) -> tuple[list[dict[str, Any]], str | None]:
    """C3-8's tie-break reading: as the build's counted_effect, but within a class the effect whose own horizon is
    nearest h counts (catalog order only after that)."""
    cands = [e for e in src.get("effects", []) if e.get("classes", {}).get(str(h)) is not None and kind in e.get("kinds", [])]
    if not cands:
        return [], None
    wanted = (override or {}).get(src["key"])
    if wanted is not None and any(e["id"] == wanted for e in cands):
        return cands, wanted

    def ratio(e: dict[str, Any]) -> float:
        return max(e["horizon_sessions"] / h, h / e["horizon_sessions"])

    order = sorted(range(len(cands)), key=lambda i: (not cands[i]["mapping"]["mapped"], cands[i]["mapping"].get("bound") != "lower", not cands[i].get("headline", False), cands[i]["classes"][str(h)], ratio(cands[i]), i))
    return cands, cands[order[0]]["id"]


def with_tie_break(cat: dict[str, Any]) -> dict[str, Any]:
    saved = B.counted_effect
    B.counted_effect = nearest_horizon_counted_effect
    try:
        return counts(cat)
    finally:
        B.counted_effect = saved


def widened_class01(det: dict[str, Any]) -> list[str]:
    """p3-b's reach on a catalog: the eligible class-0 or class-1 values that are headlines widened by ruling (g)."""
    return sorted({d["effect"] for r in det["pr54_by_h"].values() for d in r["values"]["effects"] if d["g_chosen_after_results"]})


def main() -> int:
    write = "--write-outputs" in sys.argv[1:]
    stems = sorted(p.stem for p in BACKUP_CAT.glob("*.json"))
    delivered_cat = assemble("as_delivered", stems)
    delivered = counts(delivered_cat)
    with open(DELIVERED_OUTPUTS / "determinability.json", encoding="utf-8") as handle:
        saved = json.load(handle)
    if json.dumps({k: saved[k] for k in ("pes_by_h_kind", "pr54_by_h")}, sort_keys=True) != json.dumps(delivered, sort_keys=True):
        raise SystemExit("the catalog as delivered does not reproduce part 3's delivered determinability.json")
    edited_cat = assemble("as_edited", [])
    edited = counts(edited_cat)
    with open(C.OUT / "determinability.json", encoding="utf-8") as handle:
        rebuilt = json.load(handle)
    if json.dumps({k: rebuilt[k] for k in ("pes_by_h_kind", "pr54_by_h")}, sort_keys=True) != json.dumps(edited, sort_keys=True):
        raise SystemExit("the catalog as edited does not reproduce the rebuilt determinability.json: run the build first")
    d_rows, e_rows = compact(delivered), compact(edited)
    scenarios: dict[str, Any] = {}

    def record(name: str, reference: str, ref_rows: dict[str, str], det: dict[str, Any], what: str) -> None:
        rows = compact(det)
        scenarios[name] = {"what": what, "reference": reference, "cells_that_differ": diff(ref_rows, rows), "rows": rows}

    record("as_edited_vs_as_delivered", "as delivered by part 3", d_rows, edited, "every review change (the catalog the outputs carry) against part 3's catalog as delivered")
    for finding, stem in REVIEW_CHANGES.items():
        alone = assemble(f"only_{finding}", [s for s in stems if s != stem])
        record(f"only_{finding}", "as delivered by part 3", d_rows, counts(alone), f"part 3's catalog with the review's {finding} change alone")
        without = assemble(f"without_{finding}", [stem])
        record(f"without_{finding}", "as edited", e_rows, counts(without), f"the edited catalog with the review's {finding} change undone (part 3's grade or mapping restored)")
    without_both = assemble("without_C3-1_C3-2", [REVIEW_CHANGES["C3-1"], REVIEW_CHANGES["C3-2"]])
    record("without_C3-1_and_C3-2", "as edited", e_rows, counts(without_both), "the edited catalog with Becker and Leschinski's S2 and Mandal's S3 as part 3 graded them")

    # Readings put to the Overtoad, each on the edited catalog (RULINGS_NEEDED.txt).
    cat = copy.deepcopy(edited_cat)
    set_unit(cat, "ct2008", ["u1"], "S2", "PASS")
    set_unit(cat, "wg2008", ["u1"], "S2", "PASS")
    record("reading_p3a_medians_on_price_specs", "as edited", e_rows, counts(cat), "p3-a's alternative: Campbell and Thompson's and Welch and Goyal's medians graded on their price-based specifications (part 2's per-claim column)")
    cat = copy.deepcopy(edited_cat)
    set_unit(cat, "chen2026lookahead", ["u1", "u2"], "S2", "FAIL")
    for key in ("kelly2026pit", "yan2026datedgpt"):
        set_unit(cat, key, ["u1"], "S2", "FAIL")
    record("reading_p3f_whole_period", "as edited", e_rows, counts(cat), "p3-f's alternative: rolling pretrained states read whole-period (Chen et al.'s, Kelly et al.'s and Yan et al.'s S2 FAIL); the same counts follow if Chen et al.'s S1 is UNCLEAR for an architecture that postdates the forecast dates (C3-4)")
    record("reading_tie_break_nearest_horizon", "as edited", e_rows, with_tie_break(copy.deepcopy(edited_cat)), "the tie-break among a source's effects in one class: the nearest horizon before catalog order (C3-8)")
    cat = copy.deepcopy(edited_cat)
    set_unit(cat, "jlmz2019", ["u1"], "S2", "PASS")
    record("reading_lexicon_not_a_pretrained_model", "as edited", e_rows, counts(cat), "a sentiment lexicon read as a published method, not a pretrained model under ruling (i): Jiang, Lee, Martin and Zhou's S2 PASS (Mandal's S2 stays PASS)")
    cat = copy.deepcopy(edited_cat)
    add_effect(cat, "upadhyay2026", "upa-median2-ic-d", {"id": "upa-h9-blind-ic-d (scenario)", "value": 0.116, "headline": True, "value_text": "H9 on NQ Blind, rank IC +0.116 (scenario only)"}, "u3")
    record("reading_upadhyay_h9_headline", "as edited", e_rows, counts(cat), "Upadhyay's registered H9 read as the source's headline (C3-9): rank IC +0.116 on NQ Blind in a passing unit (S2 on Kronos-small's June 2024 cut-off), counted instead of the median of H9 and H11")
    cat = copy.deepcopy(edited_cat)
    set_unit(cat, "becker2018", ["u1", "u2"], "S2", "PASS")
    set_unit(cat, "kharitonov2026news", ["u1"], "S2", "PASS")
    record("reading_c3_1_one_day_lag_suffices", "as edited", e_rows, counts(cat), "C3-1's alternative applied to every like case: a stated one-period lag passes S2 whatever the intraday cut-off or estimation window (Becker and Leschinski's and Kharitonov and Algazinov's S2 PASS)")
    cat = copy.deepcopy(edited_cat)
    for key in ("mandal2026", "markovic2026aapl", "park2026joint"):
        set_source_grade(cat, key, "S3", "UNCLEAR")
    record("reading_c3_2_hand_named_unclear", "as edited", e_rows, counts(cat), "C3-2's alternative applied to every like case: hand-named current large caps without a stated rule are UNCLEAR on S3 (Mandal's, Park's and Markovic and Dukic's)")
    set_unit(cat, "becker2018", ["u1", "u2"], "S2", "PASS")
    set_unit(cat, "kharitonov2026news", ["u1"], "S2", "PASS")
    record("reading_c3_1_and_c3_2_both_alternatives", "as edited", e_rows, counts(cat), "both alternatives above together")
    cat = copy.deepcopy(edited_cat)
    drop_source(cat, "rrz2016")
    drop_source(cat, "hjtz2015")
    drop_source(cat, "jlmz2019")
    drop_source(cat, "cgs2020")
    record("reading_provenance_reposts_out", "as edited", e_rows, counts(cat), "F3-3 and F3-4's provenance question: the three third-party reposts (down.aefweb.net) and the licensed download on an author's site left out")
    for name, stem_list in (("five_day_row_on_edited", []), ("five_day_row_on_delivered_plus_F3-1", [s for s in stems if s != REVIEW_CHANGES["F3-1"]])):
        cat = assemble(f"five_{len(stem_list)}", stem_list)
        ref_rows = compact(counts(cat))
        add_effect(cat, "wang2026sector", "wang-lasso-r2zero-1d", {"id": "wang-lasso-r2hm-5d (scenario)", "horizon_sessions": 5, "value": -0.000659, "headline": True}, "u1")
        record(name, "the same catalog without the 5-day row", ref_rows, counts(cat), "F3-1's 5-day row added as an effect (LASSO, R2 -0.000659 under P3-3)")
        states = [d for d in scenarios[name]["cells_that_differ"] if not d["cell"].startswith("PR-5.4") and d["reference"].split(" (")[0] != d["scenario"].split(" (")[0]]
        if states:
            raise SystemExit(f"{name}: the 5-day row changes a cell's state: {states}")

    # C3-5: what part 3's post-hoc changes moved in its catalog as delivered.
    checks = {}
    cat = copy.deepcopy(delivered_cat)
    set_unit(cat, "gkx2020", ["u1"], "S2", "PASS")
    checks["gkx2020 S2 PASS"] = diff(d_rows, compact(counts(cat)))
    cat = copy.deepcopy(delivered_cat)
    set_unit(cat, "yae2023r2hack", ["u1"], "S2", "PASS")
    checks["yae2023r2hack u1 S2 PASS"] = diff(d_rows, compact(counts(cat)))
    cat = copy.deepcopy(delivered_cat)
    set_unit(cat, "laguerre2026", ["u1", "u2"], "S2", "PASS")
    set_unit(cat, "np2016", ["u1"], "S2", "PASS")
    checks["laguerre2026 and np2016 S2 PASS"] = diff(d_rows, compact(counts(cat)))
    cat = copy.deepcopy(delivered_cat)
    set_kinds(cat, "fang2026csihf", ["fang-xgb-ic-1d"], ["own-ticker", "market-wide"])
    checks["fang2026csihf own-ticker kept"] = diff(d_rows, compact(counts(cat)))
    cat = copy.deepcopy(delivered_cat)
    set_kinds(cat, "qin2026csi300", ["qin-lstm-r2ar-1d"], ["own-ticker", "market-wide"])
    set_kinds(cat, "wang2026sector", ["wang-lasso-r2zero-1d", "wang-lasso-r2zero-22d"], ["own-ticker", "market-wide"])
    set_kinds(cat, "manahov2026tcn", ["man-tcnlstm-r2hm-m"], ["own-ticker", "market-wide"])
    set_kinds(cat, "upadhyay2026", ["upa-median2-ic-d", "upa-h9-holdout-ic-d"], ["own-ticker", "market-wide"])
    checks["qin, wang, manahov and upadhyay own-ticker kept"] = diff(d_rows, compact(counts(cat)))
    cat = copy.deepcopy(delivered_cat)
    set_unit(cat, "chen2026lookahead", ["u1", "u2"], "S2", "FAIL")
    checks["chen2026lookahead whole-period"] = diff(d_rows, compact(counts(cat)))
    if not checks["laguerre2026 and np2016 S2 PASS"] == checks["qin, wang, manahov and upadhyay own-ticker kept"] == []:
        raise SystemExit("C3-5: a change labeled 'no count' moves a count")
    if not any(d["cell"].startswith("PR-5.4 h 21") for d in checks["gkx2020 S2 PASS"]):
        raise SystemExit("C3-5: gkx2020's S2 does not move PR-5.4's (O1) row at h 21")
    if not any(d["cell"] == "1|own-ticker" for d in checks["fang2026csihf own-ticker kept"]):
        raise SystemExit("C3-5: fang2026csihf's kind does not move the own-ticker cell at h 1")
    widened = {"as_delivered": widened_class01(delivered), "as_edited": widened_class01(edited)}
    out = {"prereg": C.check_prereg(), "utc": C.utc_now(), "note": "counts only: no median, no PES value, no comparison with any SESOI or m_u, no E5 verdict (PR-0.4)",
           "checks": {"as_delivered_reproduces_part3_determinability": True, "as_edited_reproduces_the_rebuilt_determinability": True, "c3_5_moved": checks},
           "widened_class0_or_1_values": widened, "scenarios": scenarios}
    C.write_json(EDITOR / "scenarios.json", out)
    lines = []
    for name, sc in scenarios.items():
        lines.append(f"== {name}: {sc['what']} (against {sc['reference']}): {len(sc['cells_that_differ'])} cells differ")
        lines += [f"   {d['cell']}: {d['reference']}  ->  {d['scenario']}" for d in sc["cells_that_differ"]]
    lines.append("== C3-5 checks (part 3's catalog as delivered, one post-hoc change reverted at a time)")
    for name, moved in checks.items():
        lines.append(f"   {name}: {len(moved)} cells differ")
        lines += [f"      {d['cell']}: {d['reference']}  ->  {d['scenario']}" for d in moved]
    lines.append(f"== widened class-0 or class-1 values (p3-b's reach): {widened}")
    (EDITOR / "scenarios.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"scenarios: {len(scenarios)}; checks passed; {C.rel(EDITOR / 'scenarios.txt')}")
    if write:
        moved_by = {finding: [d["cell"] for d in scenarios[f"only_{finding}"]["cells_that_differ"]] for finding in REVIEW_CHANGES}
        rebuilt["review3_counts_both_ways"] = {
            "label": "the counts both ways (the part-3 result review, 2026-12-08): pes_by_h_kind and pr54_by_h above are the catalog as the review edited it, the one every output carries; as_delivered_by_part3 is part 3's catalog before the review, kept as a record",
            "as_delivered_by_part3": delivered,
            "cells_that_differ": scenarios["as_edited_vs_as_delivered"]["cells_that_differ"],
            "cells_each_review_change_moves_alone": moved_by,
            "review_changes": {"F3-1": "Wang (2026)'s two effects mapped under P3-3 from Table 2's RMSEs", "C3-1": "Becker and Leschinski's S2 UNCLEAR (P3-1)", "C3-2": "Mandal's S3 FAIL (protocol.md)", "C3-3": "Jiang, Lee, Martin and Zhou's S2 UNCLEAR (P3-5)"},
            "computed_by": "util/ad-hoc/2026-12-08_lmu_reeval_l1_review3_scenarios.py: the build's own functions on part 3's catalog as delivered (the edits script's backups), checked equal to part 3's delivered determinability.json; every change is post hoc (PR-0.5)",
            "note": "counts only: no median, no PES value, no comparison with any SESOI or m_u, no E5 verdict (PR-0.4)",
        }
        digest = C.write_json(C.OUT / "determinability.json", rebuilt)
        with open(C.OUT / "outputs_manifest.json", encoding="utf-8") as handle:
            manifest = json.load(handle)
        manifest["outputs_sha256"]["determinability.json"] = digest
        manifest["post_build_step"] = "util/ad-hoc/2026-12-08_lmu_reeval_l1_review3_scenarios.py --write-outputs added review3_counts_both_ways to determinability.json after the build; the sha256 above is the file's after that step"
        C.write_json(C.OUT / "outputs_manifest.json", manifest)
        print(f"determinability.json: review3_counts_both_ways written ({digest[:16]}); outputs_manifest.json updated")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""
Line L1's counts four ways after the catalog re-edit to the Overtoad's rulings of 2026-12-11T22:32:51Z (counts only):
(i) as part 5 delivered the catalog, (ii) as part 5's result review edited it, (iii) the rulings at part 5's scope, and
(iv) the rulings with like entries in every part (the catalog the outputs carry).

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-12
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L1: pre-registration v1.4, PR-2.2, PR-5.3, PR-5.4
        and PR-5.6; session 8's lane E8)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py; util/ad-hoc/2026-12-12_lmu_reeval_l1_rulings_edits.py;
         util/ad-hoc/2026-12-11_lmu_reeval_l1_review5_scenarios.py (part 5's review's, its model; its compact and
         stopping-rule helpers are reused); tmp/reeval/s8/r1_scope_probe.json (session 8's probe, which (iii) must
         reproduce); reports/2026-12-03_lmu-skill-reevaluation/l1/determinability.json; tmp/reeval/briefs/L1_REEDIT_S8.md;
         notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md

Run with ``python -I -B`` after the edits and the build. It calls the build's own functions (build_catalogue,
determinability_v12, search_log, rounds_accounting_v12, through util/ad-hoc/2026-12-11_lmu_reeval_l1_review5_scenarios.py's
helpers), loaded by path, on catalogs assembled under tmp/reeval/l1/editor_s8/scenario_cat/ from the per-source files:
(ii) the edits script's backups (each file as part 5's result review left it) with every other current file; (i) those
with part 5's review's own backups swapped in (part 5's entries as delivered, F5-11's removed file restored); (iii) (ii)
with the edits script's groups R1-part5, R2-part5 and R4-part5 applied in memory; (iv) (ii) with every group applied.
Nothing under tmp/reeval/l1/cat/ is written. Checks, the run stopping on a failure: (i) reproduces part 5's delivered
determinability.json (the part-5 editor's backup) exactly; (ii) reproduces the committed determinability.json (this
lane's backup of it, juniper-ml#2936's) exactly, and so the review's recorded review5_counts_both_ways; (iii) reproduces
session 8's probe (tmp/reeval/s8/r1_scope_probe.json, scenario "a") cell by cell and row by row; (iv) reproduces the
rebuilt determinability.json; the stopping rule recomputed on (iv) equals the rebuilt prisma.json's. It lists which
like-entry group moves which cell or PR-5.4 row ((iv) against (iv) without that group), writes
tmp/reeval/l1/editor_s8/scenarios.json and scenarios.txt, and with ``--write-outputs`` adds the labeled scenario
``rulings_s8_counts_four_ways`` to determinability.json, carries ``review5_counts_both_ways`` verbatim from the committed
file (its "as edited" is (ii)), and records the file's new sha256 in outputs_manifest.json (a post-build step: re-run it
after every build, before the verify run and SHA256SUMS). Counts only: no median, no PES value, no comparison with any
SESOI or m_u, no E5 verdict (PR-0.4).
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
E = _load("lmu_reeval_l1_rulings_edits", "2026-12-12_lmu_reeval_l1_rulings_edits.py")
R5S = _load("lmu_reeval_l1_review5_scenarios", "2026-12-11_lmu_reeval_l1_review5_scenarios.py")
CAT = C.L1_TMP / "cat"
EDITOR = C.L1_TMP / "editor_s8"
MY_BACKUP = EDITOR / "backup" / "cat"
COMMITTED = EDITOR / "backup" / "outputs"
R5_BACKUP = C.L1_TMP / "editor_p5" / "backup" / "cat"
DELIVERED_OUTPUTS = C.L1_TMP / "editor_p5" / "backup" / "delivered" / "l1"
SCENARIO_ROOT = EDITOR / "scenario_cat"
PROBE = C.REPO / "tmp" / "reeval" / "s8" / "r1_scope_probe.json"
PART5_SCOPE = ("R1-part5", "R2-part5", "R4-part5")
LIKE_GROUPS = ("R1-like", "R2-like", "R3-like", "R4-like")
WAYS = {
    "i": "as part 5 delivered the catalog (part 5's review's backups)",
    "ii": "as part 5's result review edited it (juniper-ml#2936's committed counts)",
    "iii": "the rulings of 2026-12-11T22:32:51Z at part 5's scope: C5-1 and F5-5 undone (R1's and R2's candidate B), R4's candidate B on part 5's like entries (Kwiatkowski and Chudziak, pgc-sp-ic-1d and part 5's other chosen subsets)",
    "iv": "the rulings with like entries in every part (the catalog every output carries)",
}


def _read(path: Path) -> dict[str, Any]:
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def reviewed_entries() -> dict[str, dict[str, Any]]:
    """(ii): each file as part 5's result review left it (the edits script's backup where it made one)."""
    stems = {p.stem for p in CAT.glob("*.json")} | {p.stem for p in MY_BACKUP.glob("*.json")}
    return {stem: _read(MY_BACKUP / f"{stem}.json" if (MY_BACKUP / f"{stem}.json").exists() else CAT / f"{stem}.json") for stem in sorted(stems)}


def delivered_entries() -> dict[str, dict[str, Any]]:
    """(i): (ii) with part 5's review's backups swapped in (F5-11's removed file restored)."""
    out = reviewed_entries()
    for path in sorted(R5_BACKUP.glob("*.json")):
        out[path.stem] = _read(path)
    return out


def ruled_entries(groups: tuple[str, ...]) -> dict[str, dict[str, Any]]:
    """(ii) with the edits script's chosen groups applied in memory."""
    out = reviewed_entries()
    for stem, fns in E.plan(groups).items():
        entry = copy.deepcopy(out[stem])
        E.apply(entry, fns, "scenario")
        out[stem] = entry
    return out


def assemble(name: str, entries: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """The build's catalog over the given per-source entries, written under the scenario root."""
    root = SCENARIO_ROOT / name
    if root.exists():
        shutil.rmtree(root)
    (root / "cat").mkdir(parents=True)
    for stem, entry in entries.items():
        (root / "cat" / f"{stem}.json").write_text(json.dumps(entry, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    saved = C.L1_TMP
    C.L1_TMP = root
    try:
        return B.build_catalogue(C.check_prereg())
    finally:
        C.L1_TMP = saved


def _same(a: dict[str, Any], b: dict[str, Any]) -> bool:
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def main() -> int:
    write = "--write-outputs" in sys.argv[1:]
    report = _read(E.REPORT)
    cats = {"i": assemble("i_as_delivered", delivered_entries()), "ii": assemble("ii_as_edited", reviewed_entries()),
            "iii": assemble("iii_part5_scope", ruled_entries(PART5_SCOPE)), "iv": assemble("iv_like_entries", ruled_entries(E.GROUPS))}
    counts = {way: R5S.counts(cat) for way, cat in cats.items()}
    rows = {way: R5S.compact(c) for way, c in counts.items()}
    delivered = _read(DELIVERED_OUTPUTS / "determinability.json")
    committed = _read(COMMITTED / "determinability.json")
    rebuilt = _read(C.OUT / "determinability.json")
    probe = _read(PROBE)
    checks = {
        "i_reproduces_part5_delivered_determinability": _same({k: delivered[k] for k in ("pes_by_h_kind", "pr54_by_h")}, counts["i"]),
        "ii_reproduces_the_committed_determinability": _same({k: committed[k] for k in ("pes_by_h_kind", "pr54_by_h")}, counts["ii"]),
        "i_reproduces_review5_counts_both_ways_as_delivered": _same(committed["review5_counts_both_ways"]["as_delivered_by_part5"], counts["i"]),
        "iii_reproduces_session8_probe": rows["iii"] == probe["a"],
        "iv_reproduces_the_rebuilt_determinability": _same({k: rebuilt[k] for k in ("pes_by_h_kind", "pr54_by_h")}, counts["iv"]),
    }
    stop_iv = R5S.stopping_rule(cats["iv"])
    stop = {"ii_committed_prisma": R5S.stopping_rule_of(COMMITTED / "prisma.json"), "iv_rebuilt_prisma": R5S.stopping_rule_of(C.OUT / "prisma.json"), "iv_recomputed": stop_iv}
    checks["stopping_rule_recomputed_on_iv_equals_the_rebuilt_prisma"] = stop_iv == stop["iv_rebuilt_prisma"]
    # Reported, not a stopping check: whether the rulings move any round's eligible or bearing additions or other count.
    stop["unchanged_by_the_rulings"] = stop["ii_committed_prisma"] == stop["iv_rebuilt_prisma"]
    failed = [k for k, ok in checks.items() if not ok]
    if failed:
        print("checks failed: " + ", ".join(failed))
        for d in R5S.diff(probe["a"], rows["iii"]):
            print(f"  (iii) against the probe: {d['cell']}: {d['reference'][:160]} -> {d['scenario'][:160]}")
        raise SystemExit(1)
    differ = {"ii_vs_i": R5S.diff(rows["i"], rows["ii"]), "iii_vs_ii": R5S.diff(rows["ii"], rows["iii"]), "iv_vs_iii": R5S.diff(rows["iii"], rows["iv"]),
              "iv_vs_ii": R5S.diff(rows["ii"], rows["iv"]), "iv_vs_i": R5S.diff(rows["i"], rows["iv"])}
    moved: dict[str, Any] = {}
    for group in LIKE_GROUPS:
        without = R5S.compact(R5S.counts(assemble(f"iv_without_{group}", ruled_entries(tuple(g for g in E.GROUPS if g != group)))))
        moved[group] = {"cells_and_rows_it_moves": R5S.diff(without, rows["iv"]), "determinable_cells_without_it": R5S.determinable(without)}
    determinable = {way: R5S.determinable(r) for way, r in rows.items()}
    out = {"prereg": C.check_prereg(), "utc": C.utc_now(), "scope": E.SCOPE, "ways": WAYS, "checks": checks, "determinable_cells": determinable,
           "rows": rows, "cells_and_rows_that_differ": differ, "moved_by_each_like_group": moved, "stopping_rule": stop,
           "changes_by_group": report["changes_by_group"], "entries_by_group": report["entries_by_group"], "items_by_group": report["items_by_group"],
           "note": "counts only: no median, no PES value, no comparison with any SESOI or m_u, no E5 verdict (PR-0.4)"}
    C.write_json(EDITOR / "scenarios.json", out)
    lines = ["determinable cells: " + ", ".join(f"({w}) {n}" for w, n in determinable.items()), "checks: " + ", ".join(f"{k} {v}" for k, v in checks.items())]
    for name, rows_differ in differ.items():
        lines.append(f"== {name}: {len(rows_differ)} cells or rows differ")
        lines += [f"   {d['cell']}: {d['reference']}  ->  {d['scenario']}" for d in rows_differ]
    for group, m in moved.items():
        lines.append(f"== {group} moves {len(m['cells_and_rows_it_moves'])} cells or rows (determinable without it: {m['determinable_cells_without_it']})")
        lines += [f"   {d['cell']}: {d['reference']}  ->  {d['scenario']}" for d in m["cells_and_rows_it_moves"]]
    lines.append("== PR-5.6's accounting")
    lines += [f"   {name}: {json.dumps(v, sort_keys=True)}" for name, v in stop.items()]
    (EDITOR / "scenarios.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"scenarios: checks passed; determinable {determinable}; {C.rel(EDITOR / 'scenarios.txt')}")
    if write:
        review5 = dict(committed["review5_counts_both_ways"],
                       label_since_session8=("carried verbatim from juniper-ml#2936's determinability.json: its 'as edited' counts are way (ii) of "
                                             "rulings_s8_counts_four_ways; since the catalog re-edit to the rulings of 2026-12-11T22:32:51Z, pes_by_h_kind and "
                                             "pr54_by_h above are way (iv)"))
        rebuilt["review5_counts_both_ways"] = review5
        rebuilt["rulings_s8_counts_four_ways"] = {
            "label": ("the counts four ways (session 8's catalog re-edit to the Overtoad's rulings of 2026-12-11T22:32:51Z, under pre-registration v1.4): "
                      "pes_by_h_kind and pr54_by_h above are way (iv), the catalog every output carries; ways (i) to (iii) are kept as records, each cell "
                      "and PR-5.4 row as one line (its state, effects, groups and each counted source with its counted effect, class and the R2 a median "
                      "would take: listed, never their median)"),
            "scope": E.SCOPE, "ways": WAYS, "determinable_cells": determinable, "rows": rows, "cells_and_rows_that_differ": differ,
            "moved_by_each_like_group": moved, "checks": checks, "stopping_rule": stop,
            "changes_by_group": report["changes_by_group"], "entries_by_group": report["entries_by_group"], "items_by_group": report["items_by_group"],
            "computed_by": ("util/ad-hoc/2026-12-12_lmu_reeval_l1_rulings_scenarios.py: the build's own functions on catalogs assembled from the edits "
                            "script's backups and part 5's review's backups, each checked as stated in checks; every ruling is post hoc (PR-0.5)"),
            "note": "counts only: no median, no PES value, no comparison with any SESOI or m_u, no E5 verdict (PR-0.4)",
        }
        digest = C.write_json(C.OUT / "determinability.json", rebuilt)
        manifest = _read(C.OUT / "outputs_manifest.json")
        manifest["outputs_sha256"]["determinability.json"] = digest
        manifest["post_build_step"] = ("util/ad-hoc/2026-12-12_lmu_reeval_l1_rulings_scenarios.py --write-outputs added rulings_s8_counts_four_ways to "
                                       "determinability.json after the build and carried review5_counts_both_ways from the committed file; the sha256 above "
                                       "is the file's after that step")
        C.write_json(C.OUT / "outputs_manifest.json", manifest)
        print(f"determinability.json: rulings_s8_counts_four_ways written ({digest[:16]}); outputs_manifest.json updated")
    return 0


if __name__ == "__main__":
    sys.exit(main())

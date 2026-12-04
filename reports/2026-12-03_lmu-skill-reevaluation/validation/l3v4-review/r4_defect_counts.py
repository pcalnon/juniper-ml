"""Lane R (V4 result review): N7's rows and DEFECT counts per operating point against cell_grades.json, row by row
(not only counts), N7's stored grades against PR-6.3's gates, a third path for the cell -> point mapping (L0-N's
n7_graded.json window sets, scratch), and every per-point count V4's JSON states. Pure JSON; no model import.
Writes r4_defect_counts.json beside this script."""

from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
L0 = REPO / "reports" / "2026-12-03_lmu-skill-reevaluation" / "l0"
N7_PATH, N7_SHA = L0 / "n7_operating_points.json", "a1c9775396787747184aed6d1ac3e5b7091896e3975511e25d7c90bde6de16b6"
CG_PATH, CG_SHA = L0 / "cell_grades.json", "1317b7fc8eff209c341dd409f3a5d410c54b7f5c79c4f351f86f0d1f4d54f4c4"
V4_PATH, V4_SHA = REPO / "reports" / "2026-12-03_lmu-skill-reevaluation" / "l3" / "v4_dead_mode_map.json", "5147f8d0ba49918f7e6ac6b04875a58ea6f28c93e712fb7442a77e98821c8e5c"
GRADED = REPO / "tmp" / "reeval" / "l0n" / "n7_graded.json"
RANK = {"FAITHFUL": 0, "ADEQUATE": 1, "DEFECT": 2}


def load(path: Path, want: str):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != want:
        raise SystemExit(f"{path}: sha256 mismatch")
    return json.loads(data)


def gate(x):
    if x is None:
        return None
    return "FAITHFUL" if x <= 1e-12 else ("ADEQUATE" if x <= 1e-6 else "DEFECT")


def ident(rec) -> tuple:
    iset = rec["input_set"]
    return (rec["dataset"], rec["kind"], json.dumps(iset, sort_keys=True))


def main() -> int:
    n7 = load(N7_PATH, N7_SHA)["result"]
    cg = load(CG_PATH, CG_SHA)["result"]
    v4 = load(V4_PATH, V4_SHA)
    tables = n7["tables"]
    # path 2: cell_grades.json -> points; key (d, theta_eff, lookback)
    by_point = defaultdict(list)
    for c in cg["cells"]:
        mults = c["input_set"]["theta_multipliers"]
        effs = set()
        for th in c["thetas_per_fold"]:
            if mults is None:
                effs.add(th)
            else:
                for m in mults:
                    effs.add(th * m)
        for e in effs:
            by_point[(c["d"], e, c["lookback"])].append(c)
    # path 3: L0-N's graded cells' window sets (the source N7 keyed its tables by)
    graded = json.loads(GRADED.read_text(encoding="utf-8"))
    by_point_ws = defaultdict(set)
    graded_cells = [c for g in graded["groups"] for c in g["cells"]]
    cg_lookback = {(c["dataset"], c["kind"]): c["lookback"] for c in cg["cells"]}
    for c in graded_cells:
        lb = cg_lookback[(c["dataset"], c["kind"])]
        for ws in c["window_sets"]:
            by_point_ws[(c["d"], ws["theta_eff"], lb)].add(ident(c) + (str(c["theta_cfg"]),))
    keys_n7 = [(t["d"], t["theta"], t["lookback"]) for t in tables]
    problems = []
    grade_problems = []
    row_grade_mismatch = []
    merged = []
    per_point = {}
    for t, key in zip(tables, keys_n7):
        rows = t["rows"]
        ids_n7 = Counter(ident(r) for r in rows)
        cells = by_point.get(key, [])
        ids_cg = Counter(ident(c) for c in cells)
        if set(ids_n7) != set(ids_cg) or any(v > 1 for v in ids_n7.values()):
            problems.append({"point": key, "only_n7": sorted(set(ids_n7) - set(ids_cg)), "only_cg": sorted(set(ids_cg) - set(ids_n7))})
        if any(v > 1 for v in ids_cg.values()):
            merged.append({"point": key, "identities_with_several_cells": [k for k, v in ids_cg.items() if v > 1]})
        ws_ids = {i[:3] for i in by_point_ws.get(key, set())}
        if ws_ids != set(ids_n7):
            problems.append({"point": key, "path3_mismatch": True, "n_ws": len(ws_ids), "n_n7": len(ids_n7)})
        # row by row: the row's cell_grade equals the (unique) cell's grade
        cell_grade_of = defaultdict(set)
        for c in cells:
            cell_grade_of[ident(c)].add(c["grade"])
        for r in rows:
            gs = cell_grade_of.get(ident(r), set())
            if gs != {r["cell_grade"]}:
                row_grade_mismatch.append({"point": key, "row": ident(r), "n7": r["cell_grade"], "cell_grades": sorted(gs)})
            if gate(r["normwise_max"]) != r["normwise_grade"] or gate(r["per_column_worst"]) != r["per_column_grade"]:
                grade_problems.append({"point": key, "row": ident(r)})
        here = [max((g for g in (r["normwise_grade"], r["per_column_grade"]) if g is not None), key=RANK.__getitem__, default=None) for r in rows]
        per_point[key] = {"n_rows": len(rows), "n_defect_here": here.count("DEFECT"), "n_defect_cell": sum(r["cell_grade"] == "DEFECT" for r in rows), "n_defect_cell_cg": sum(c["grade"] == "DEFECT" for c in cells)}
    extra_cg = sorted(set(by_point) - set(keys_n7))
    # V4 JSON's per-point numbers against these
    v4_mismatch = []
    for p in v4["operating_points"]:
        key = (p["d"], p["theta"], p["lookback"])
        mine = per_point[key]
        theirs = {"n_rows": p["n_rows"], "n_defect_here": p["n_defect_here"], "n_defect_cell": p["n_defect_cell"], "n_defect_cell_cg": p["n_defect_cell_from_cell_grades"]}
        if mine != theirs:
            v4_mismatch.append({"point": key, "mine": mine, "v4": theirs})
    # aggregates the note and the figure state
    by_d = defaultdict(lambda: {"points": 0, "rows": 0, "defect_here_rows": 0, "defect_here_points": 0, "defect_cell_rows": 0})
    for key, v in per_point.items():
        s = by_d[key[0]]
        s["points"] += 1
        s["rows"] += v["n_rows"]
        s["defect_here_rows"] += v["n_defect_here"]
        s["defect_here_points"] += int(v["n_defect_here"] > 0)
        s["defect_cell_rows"] += v["n_defect_cell"]
    cg_by_d = defaultdict(Counter)
    for c in cg["cells"]:
        cg_by_d[c["d"]][c["grade"]] += 1
    dead_point = per_point.get((16, 2.2, 32))
    report = {
        "n_tables": len(tables),
        "n_rows_total": sum(v["n_rows"] for v in per_point.values()),
        "membership_or_duplicate_problems": problems,
        "points_only_in_cell_grades": [list(k) for k in extra_cg],
        "cells_sharing_one_row": merged,
        "row_cell_grade_mismatches": row_grade_mismatch,
        "pr63_regrade_failures": grade_problems,
        "defect_cell_count_mismatch_points": [list(k) for k, v in per_point.items() if v["n_defect_cell"] != v["n_defect_cell_cg"]],
        "v4_json_per_point_mismatches": v4_mismatch,
        "by_d": {str(k): v for k, v in sorted(by_d.items())},
        "cell_grades_by_d": {str(k): dict(v) for k, v in sorted(cg_by_d.items())},
        "totals": {"defect_here_rows": sum(v["n_defect_here"] for v in per_point.values()), "defect_here_points": sum(v["n_defect_here"] > 0 for v in per_point.values())},
        "dead_point_d16_theta2.2_lb32": dead_point,
        "graded_cells_path3": len(graded_cells),
    }
    (HERE / "r4_defect_counts.json").write_text(json.dumps(report, indent=1, sort_keys=True, default=str) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in report if k not in ("by_d",)}, indent=1, default=str)[:4000])
    print(json.dumps(report["by_d"], indent=0))
    return 0


if __name__ == "__main__":
    sys.exit(main())

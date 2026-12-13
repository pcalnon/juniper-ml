#!/usr/bin/env python3
"""
Line L1, part 5: run line L1's build on a snapshot of its inputs, writing a trial build under tmp/ (step 1's rebuild).

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-11
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L1 part 5: plan Part 6; pre-registration v1.3;
        reports/2026-12-03_lmu-skill-reevaluation/l1/protocol_part5.md P5-3 item 5)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py (run unchanged, in process, with its scratch paths pointed at the
         snapshot); util/ad-hoc/2026-12-11_lmu_reeval_l1_part5_edits.py; tmp/reeval/l1/part5/CONVENTIONS_P5.txt;
         notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md

Run with ``python -I -B``:

  SNAPSHOT_DIR OUT_DIR       build from SNAPSHOT_DIR (a copy of tmp/reeval/l1/'s cat/, draft/, search/, part2/ to
                             part5/, raw/attempts.jsonl and raw/*/meta.json) into OUT_DIR, both under tmp/
  --compare A_DIR B_DIR      print what moves between two builds: the 24 PES cells, the eight PR-5.4 rows, and each
                             round's additions, bearing additions and kept-never-sought counts (counts only)

Part 5's step 1 (protocol_part5.md P5-3) shows by a rebuild what v1.3's catalog changes move against part 4's counts as
edited, before any part-5 record is screened: the snapshot taken at 2026-12-11T12:18:44Z (before part 5 wrote anything)
plus step 1's own files is built here, never the committed outputs. It makes no network request; no PES value, median
or E5 verdict is computed (the build computes none).
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from typing import Any

_HERE = Path(__file__).resolve()
_REPO = _HERE.parents[2]
_TMP = _REPO / "tmp"


def _inside_tmp(path: Path) -> Path:
    resolved = path.resolve()
    if _TMP not in resolved.parents:
        raise SystemExit(f"{path} is not under {_TMP}: trial builds are written under tmp/ only")
    return resolved


def run(snapshot: Path, out: Path) -> int:
    spec = importlib.util.spec_from_file_location("lmu_reeval_l1_build", _HERE.with_name("2026-12-03_lmu_reeval_l1_build.py"))
    if spec is None or spec.loader is None:
        raise SystemExit("cannot load the build")
    build = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(build)
    build.C.L1_TMP = snapshot
    build.C.RAW = snapshot / "raw"
    build.C.SEARCH = snapshot / "search"
    sys.argv = [sys.argv[0], "--out", str(out)]
    return int(build.main())


def _load(path: Path) -> Any:
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def _cells(det: dict[str, Any]) -> dict[str, str]:
    out = {}
    for name, row in sorted(det["pes_by_h_kind"].items()):
        out[name] = f"class {row.get('class')} effects {row.get('effects')} groups {row.get('groups')} sources {len(row.get('sources') or [])}"
    return out


def compare(a_dir: Path, b_dir: Path) -> int:
    a_det, b_det = _load(a_dir / "determinability.json"), _load(b_dir / "determinability.json")
    a_pr, b_pr = _load(a_dir / "prisma.json"), _load(b_dir / "prisma.json")
    a_cells, b_cells = _cells(a_det), _cells(b_det)
    moved = [f"{k}: {a_cells.get(k)} -> {b_cells.get(k)}" for k in sorted(set(a_cells) | set(b_cells)) if a_cells.get(k) != b_cells.get(k)]
    print("cells moved: " + ("; ".join(moved) if moved else "none"))
    for h in sorted(set(a_det["pr54_by_h"]) | set(b_det["pr54_by_h"]), key=int):
        ra, rb = a_det["pr54_by_h"].get(h), b_det["pr54_by_h"].get(h)
        if json.dumps(ra, sort_keys=True) != json.dumps(rb, sort_keys=True):
            print(f"PR-5.4 h {h}: moved")
    print("PR-5.4 rows compared")
    rounds_a = {r["round"]: r for r in a_pr["stopping_rule"]["rounds"]}
    rounds_b = {r["round"]: r for r in b_pr["stopping_rule"]["rounds"]}
    for n in sorted(set(rounds_a) | set(rounds_b)):
        ra, rb = rounds_a.get(n, {}), rounds_b.get(n, {})
        fields = ("eligible_additions", "additions_bearing_on_e5_or_pes", "kept_never_sought", "seeds_not_run", "outside_filters_known", "keyword_filtered_sets_without_all_citers")
        diffs = []
        for f in fields:
            va, vb = ra.get(f), rb.get(f)
            if va != vb:
                la = len(va) if isinstance(va, list) else va
                lb = len(vb) if isinstance(vb, list) else vb
                diffs.append(f"{f} {la} -> {lb}")
        print(f"round {n}: " + ("; ".join(diffs) if diffs else "no change"))
    return 0


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) == 3 and args[0] == "--compare":
        return compare(Path(args[1]), Path(args[2]))
    if len(args) != 2:
        raise SystemExit(__doc__)
    return run(_inside_tmp(Path(args[0])), _inside_tmp(Path(args[1])))


if __name__ == "__main__":
    sys.exit(main())

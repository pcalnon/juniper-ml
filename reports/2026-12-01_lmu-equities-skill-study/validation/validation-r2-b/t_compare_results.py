#!/usr/bin/env python3
"""Round-2 lane b: util/ad-hoc/2026-12-02_lmu_equities_compare_results.py on small fixtures cut from the committed
g10 dev results: (1) identical copy; (2) a committed file holding one task twice with different results (the fresh
file matches the LAST copy); (3) the fresh file holding an error record for a task; (4) a fresh file with an extra
task the committed file lacks. Writes only under tmp/validation-r2-b/fx_compare/. Run from the worktree root."""
from __future__ import annotations

import copy
import gzip
import json
import os
import shutil
import subprocess

W = os.getcwd()
FX = os.path.join(W, "tmp", "validation-r2-b", "fx_compare")
C = os.path.join(W, "util", "ad-hoc", "2026-12-02_lmu_equities_compare_results.py")
SRC = os.path.join(W, "reports", "2026-12-01_lmu-equities-skill-study", "results", "g10_posthoc_dev.jsonl.gz")


def write(name: str, recs: list[dict]) -> str:
    p = os.path.join(FX, name)
    with open(p, "w") as fh:
        for r in recs:
            fh.write(json.dumps(r) + "\n")
    return p


def run(a: str, b: str, label: str) -> None:
    r = subprocess.run(["python3", C, a, b], capture_output=True, text=True)
    print(f"--- {label}: exit {r.returncode}")
    for line in (r.stdout + r.stderr).strip().splitlines()[-3:]:
        print(f"    {line[:220]}")


def main() -> int:
    shutil.rmtree(FX, ignore_errors=True)
    os.makedirs(FX)
    recs = [json.loads(line) for line in gzip.open(SRC, "rt")][:3]
    fresh = write("fresh.jsonl", recs)
    run(fresh, write("committed_same.jsonl", recs), "(1) identical")
    bad = copy.deepcopy(recs[0])
    bad["result"]["cv_r2"] = 999.0
    run(fresh, write("committed_dup.jsonl", [bad] + recs), "(2) committed holds task 0 twice: a WRONG copy, then the right one")
    err = {k: recs[1][k] for k in ("task_id", "dataset", "checksum", "cfg", "tags", "fingerprint")}
    err.update({"ok": False, "error": "ValueError: forged", "traceback": "", "wall": 0.0})
    run(write("fresh_err.jsonl", [recs[0], err, recs[2]]), write("committed_ok.jsonl", recs), "(3) fresh holds an ERROR record for task 1")
    extra = copy.deepcopy(recs[2])
    extra["task_id"] = "0123456789abcdef"
    run(write("fresh_extra.jsonl", recs + [extra]), write("committed_3.jsonl", recs), "(4) fresh holds an extra task")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

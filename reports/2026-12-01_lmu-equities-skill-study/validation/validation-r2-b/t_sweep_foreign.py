#!/usr/bin/env python3
"""Round-2 lane b: exercise the harness ``sweep`` foreign-resume refusal (round-1 lane C #2) on a one-configuration,
one-dataset grid, and see what the downstream tools read from a file that mixes harness versions.

Runs the COMMITTED harness through pyharness.bash (git disabled). Writes only under tmp/validation-r2-b/fx_sweep/.
Run from the worktree root.
"""
from __future__ import annotations

import copy
import json
import os
import shutil
import subprocess
import sys

W = os.getcwd()
B = os.path.join(W, "tmp", "validation-r2-b")
FX = os.path.join(B, "fx_sweep")
H = os.path.join(W, "util", "ad-hoc", "2026-12-01_lmu_equities_harness.py")
A = os.path.join(W, "util", "ad-hoc", "2026-12-01_lmu_equities_analyze.py")
S = os.path.join(W, "util", "ad-hoc", "2026-12-01_lmu_equities_select.py")
C = os.path.join(W, "util", "ad-hoc", "2026-12-02_lmu_equities_compare_results.py")
REG = os.path.join(W, "reports", "2026-12-01_lmu-equities-skill-study", "datasets.json")
DS = "aapl_2015-2022_lb8"


def run(argv: list[str], label: str) -> subprocess.CompletedProcess:
    r = subprocess.run(argv, capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip().splitlines()
    print(f"--- {label}: exit {r.returncode}")
    for line in out[-6:]:
        print(f"    {line[:220]}")
    return r


def harness(*args: str, label: str) -> subprocess.CompletedProcess:
    return run(["bash", os.path.join(B, "pyharness.bash"), H, *args], label)


def records(path: str) -> list[dict]:
    with open(path) as fh:
        return [json.loads(line) for line in fh if line.strip()]


def write(path: str, recs: list[dict], tail: str = "") -> None:
    with open(path, "w") as fh:
        for rec in recs:
            fh.write(json.dumps(rec) + "\n")
        fh.write(tail)


def main() -> int:
    shutil.rmtree(FX, ignore_errors=True)
    os.makedirs(FX)
    grid = {"datasets": [DS], "blocks": [{"name": "t", "base": {"readout": "linear", "ridge": 1000.0, "d": 2, "theta": None}}]}
    gpath = os.path.join(FX, "grid.json")
    with open(gpath, "w") as fh:
        json.dump(grid, fh)
    own = os.path.join(FX, "own.jsonl")
    harness("sweep", "--registry", REG, "--grid", gpath, "--out", own, "--workers", "1", label="T1 fresh sweep (1 task)")
    base = records(own)
    print(f"    own.jsonl: {len(base)} record(s), harness_sha256 {base[0]['fingerprint']['harness_sha256'][:12]}, cv_r2 {base[0]['result']['cv_r2']!r}")
    harness("sweep", "--registry", REG, "--grid", gpath, "--out", own, "--workers", "1", label="T2 resume into own records")

    foreign = copy.deepcopy(base[0])
    foreign["fingerprint"]["harness_sha256"] = "f" * 64
    foreign["result"]["cv_r2"] = 123.0  # a marker: which record does each downstream tool read?
    foreign["result"]["fold_r2"] = [123.0] * len(foreign["result"]["fold_r2"])

    f3 = os.path.join(FX, "foreign.jsonl")
    write(f3, [foreign])
    harness("sweep", "--registry", REG, "--grid", gpath, "--out", f3, "--workers", "1", label="T3 resume into a foreign record (expect refusal, exit 2)")
    harness("sweep", "--registry", REG, "--grid", gpath, "--out", f3, "--workers", "1", "--dry-run", label="T3b same with --dry-run")

    f4 = os.path.join(FX, "foreign_allow.jsonl")
    write(f4, [foreign])
    harness("sweep", "--registry", REG, "--grid", gpath, "--out", f4, "--workers", "1", "--allow-foreign-resume", label="T4 --allow-foreign-resume")
    print(f"    foreign_allow.jsonl now {len(records(f4))} record(s); the foreign one kept unmeasured")

    f5 = os.path.join(FX, "foreign_repeat.jsonl")
    write(f5, [foreign])
    harness("sweep", "--registry", REG, "--grid", gpath, "--out", f5, "--workers", "1", "--repeat", label="T5 --repeat into a foreign file (no flag)")
    mixed = records(f5)
    print(f"    foreign_repeat.jsonl now {len(mixed)} record(s), shas {[r['fingerprint']['harness_sha256'][:8] for r in mixed]}, task ids equal: {len({r['task_id'] for r in mixed}) == 1}")

    f6 = os.path.join(FX, "nofp.jsonl")
    nofp = copy.deepcopy(base[0])
    nofp.pop("fingerprint")
    write(f6, [nofp])
    harness("sweep", "--registry", REG, "--grid", gpath, "--out", f6, "--workers", "1", label="T6 resume into a record with no fingerprint (expect refusal)")

    f7 = os.path.join(FX, "foreign_error.jsonl")
    err = {k: foreign[k] for k in ("task_id", "dataset", "checksum", "cfg", "tags", "fingerprint")}
    err.update({"ok": False, "error": "RuntimeError: forged", "traceback": "", "wall": 0.0})
    write(f7, [err])
    harness("sweep", "--registry", REG, "--grid", gpath, "--out", f7, "--workers", "1", label="T7 a foreign ERROR record (not counted; the task re-runs)")
    print(f"    foreign_error.jsonl now {len(records(f7))} record(s) (shas {[r['fingerprint']['harness_sha256'][:8] for r in records(f7)]})")

    f8 = os.path.join(FX, "truncated.jsonl")
    write(f8, [base[0]], tail=json.dumps(base[0])[:40])
    harness("sweep", "--registry", REG, "--grid", gpath, "--out", f8, "--workers", "1", label="T8 a truncated last line (a sweep killed mid-write)")

    # What the downstream tools read from the mixed file of T5 (foreign marker record first, fresh record last).
    print("=== downstream readers on the mixed file (record 1 = foreign marker cv_r2 123.0, record 2 = this harness)")
    r = run(["python3", A, f5, "--grid", gpath, "--registry", REG], "analyze --grid (resolve_by_grid)")
    r = run(["python3", S, f5, "--registry", REG, "--datasets", DS, "--out", os.path.join(FX, "sel.json")], "select")
    with open(os.path.join(FX, "sel.json")) as fh:
        sel = json.load(fh)
    print(f"    select: best mean_cv_r2 {sel['best_overall']['mean_cv_r2']!r}, duplicate_conflicts {len(sel['duplicate_conflicts'])}")
    fresh = os.path.join(FX, "fresh_only.jsonl")
    write(fresh, [mixed[-1]])
    run(["python3", C, fresh, f5], "compare_results fresh vs mixed (committed = mixed)")
    run(["python3", C, f5, fresh], "compare_results mixed vs fresh (fresh = mixed)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

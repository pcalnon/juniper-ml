#!/usr/bin/env python3
"""Session 23: reproduce #2878's prune abort on a symlinked run id against S's util/experiments/list_runs.py (main).

Project: juniper-ml
Sub-Project: ad-hoc tooling (the Cursor flood of 2026-12-04/05, flood-4 arc session 23)
Author: Paul Calnon
Created: 2026-12-12
Status: ad-hoc -- written and run by session 23 from tmp/flood4/session23/tools/ (its logs and outputs stay there)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: tmp/flood4/session23/STATE_S23.txt; prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-12_flood4-session23-local-main-and-d11-landed-rulings-s23-builders-next.md
"""
import json, os, shutil, subprocess, sys
from pathlib import Path
here = Path(__file__).resolve().parent
root = here / "runroot"; outside = here / "outside"
for p in (root, outside):
    shutil.rmtree(p, ignore_errors=True); p.mkdir()
def run_dir(base, rid, state="down"):
    d = base / rid; d.mkdir()
    if state == "down": (d / "teardown.json").write_text(json.dumps({"not_stopped": []}))
    return d
run_dir(root, "20260101T000000Z-aaaa")
target = run_dir(outside, "20260101T000001Z-bbbb")          # a real run dir living outside the root
os.symlink(target, root / "20260101T000001Z-bbbb")          # ...linked into the root
run_dir(root, "20260101T000002Z-cccc")
(root / "20260101T000003Z-dddd").mkdir()                    # stale (no record, no pid) -> also a candidate
tool = Path(sys.argv[1])
for extra in ([], ["--json"]):
    cmd = [sys.executable, str(tool), "--run-root", str(root), "--prune", "--yes", *extra]
    r = subprocess.run(cmd, capture_output=True, text=True)
    print("ARGS", extra, "rc", r.returncode)
    print(" stdout:", r.stdout.strip().replace("\n", " | ")[:400])
    print(" stderr last:", (r.stderr.strip().splitlines() or [""])[-1][:200])
    print(" left in root:", sorted(p.name for p in root.iterdir()), "target exists:", target.exists())
    # rebuild for the second pass
    for p in (root, outside): shutil.rmtree(p, ignore_errors=True); p.mkdir()
    run_dir(root, "20260101T000000Z-aaaa"); target = run_dir(outside, "20260101T000001Z-bbbb")
    os.symlink(target, root / "20260101T000001Z-bbbb"); run_dir(root, "20260101T000002Z-cccc"); (root / "20260101T000003Z-dddd").mkdir()

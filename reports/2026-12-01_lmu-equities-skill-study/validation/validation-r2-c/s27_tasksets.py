"""Round-2 lane c: the sweeps NOT re-run (g01-g05): would the README's commands produce the committed task sets?

Loads the harness as a module (no model is fitted) and expands each grid exactly as cmd_sweep does (grid datasets or
the whole registry, block_datasets, task_id from the registry checksum), then compares the task-id multiset and the
per-record (task_id, block) pairs with the committed results file. Also the README's compare-file naming.
Usage: PYTHONDONTWRITEBYTECODE=1 /opt/miniforge3/envs/JuniperCascor1/bin/python -I s27_tasksets.py WORKTREE_ROOT"""

import collections
import gzip
import importlib.util
import json
import os
import sys

W = sys.argv[1]
R = os.path.join(W, "reports", "2026-12-01_lmu-equities-skill-study")
spec = importlib.util.spec_from_file_location("lmu_harness", os.path.join(W, "util", "ad-hoc", "2026-12-01_lmu_equities_harness.py"))
H = importlib.util.module_from_spec(spec)
sys.modules["lmu_harness"] = H
sys.argv = [sys.argv[0], "--blas-threads", "1"]
spec.loader.exec_module(H)
REG = json.load(open(os.path.join(R, "datasets.json")))
REGC = json.load(open(os.path.join(R, "datasets_confirmation.json")))
README_PAIRS = [  # (grid as the README's sweep loop names it, registry, committed file the README's X-rule implies, the file that exists)
    ("g01_ofat_service_knobs", REG, "g01_ofat_service_knobs.jsonl.gz", "s1_ofat.jsonl.gz"),
    ("g02_prototypes", REG, "g02_prototypes.jsonl.gz", "g02_prototypes.jsonl.gz"),
    ("g03_volatility_control_trends", REG, "g03_volatility_control_trends.jsonl.gz", "g03_volatility_control_trends.jsonl.gz"),
    ("g04_std_guard_abstain", REG, "g04_std_guard_abstain.jsonl.gz", "g04_std_guard_abstain.jsonl.gz"),
    ("g05_clamp", REG, "g05_clamp.jsonl.gz", "g05_clamp.jsonl.gz"),
    ("g06_confirmation", REGC, "g06_confirmation.jsonl.gz", "g06_confirmation.jsonl.gz"),
    ("g10_posthoc", REG, "g10_posthoc.jsonl.gz", "g10_posthoc_dev.jsonl.gz"),
    ("g10_posthoc", REGC, "g10_posthoc.jsonl.gz", "g10_posthoc_confirm.jsonl.gz"),
]
for grid_name, reg, implied, actual in README_PAIRS:
    grid = json.load(open(os.path.join(R, "grids", grid_name + ".json")))
    datasets = grid.get("datasets") or sorted(reg)
    tasks = []
    for cfg, tags in H.expand_grid(grid):
        for ds in grid.get("block_datasets", {}).get(tags["block"], datasets):
            tasks.append((H.task_id(reg[ds]["checksum"], cfg), tags["block"], ds))
    recs = [json.loads(line) for line in gzip.open(os.path.join(R, "results", actual), "rt")]
    ok_recs = [r for r in recs if r.get("ok")]
    got = collections.Counter((r["task_id"], (r.get("tags") or {}).get("block"), r["dataset"]) for r in ok_recs)
    want = collections.Counter(tasks)
    ids_want, ids_got = {t[0] for t in tasks}, {r["task_id"] for r in ok_recs}
    print(f"{grid_name:30s} -> {actual:36s} implied name exists: {os.path.exists(os.path.join(R, 'results', implied))!s:5s} | grid names datasets: {bool(grid.get('datasets'))!s:5s} block_datasets: {'block_datasets' in grid!s:5s} | tasks {len(tasks)} (distinct ids {len(ids_want)}), committed ok records {len(ok_recs)} of {len(recs)} (distinct ids {len(ids_got)}) | ids missing from committed {len(ids_want - ids_got)}, committed ids not in grid {len(ids_got - ids_want)} | (id,block,dataset) multisets equal {got == want}")
    if got != want:
        extra_blocks = collections.Counter(b for (_, b, _), n in (got - want).items() for _ in range(n))
        missing_blocks = collections.Counter(b for (_, b, _), n in (want - got).items() for _ in range(n))
        print(f"   committed-only by block: {dict(extra_blocks)}; grid-only by block: {dict(missing_blocks)}")

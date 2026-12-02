"""Reproduce selection.json with select.py; find canonical configurations that are the same model (identical results)."""
import collections
import json
import os
import subprocess
import sys

sys.path.insert(0, "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/mossy-swimming-beaver/tmp/validation-laneC")
from hload import REPORTS, ROOT, load_script  # noqa: E402

S = load_script("2026-12-01_lmu_equities_select.py", "lmu_select")
R = os.path.join(REPORTS, "results")
out = os.path.join(ROOT, "tmp/validation-laneC/selection_recomputed.json")
files = [os.path.join(R, f) for f in ("s1_ofat.jsonl.gz", "g02_prototypes.jsonl.gz", "g04_std_guard_abstain.jsonl.gz", "g05_clamp.jsonl.gz")]
p = subprocess.run([sys.executable, os.path.join(ROOT, "util/ad-hoc/2026-12-01_lmu_equities_select.py"), *files, "--registry", os.path.join(REPORTS, "datasets.json"), "--out", out], capture_output=True, text=True)
print(p.stdout.splitlines()[0] if p.stdout else p.stderr[-2000:])
with open(out) as fh:
    mine = json.load(fh)
with open(os.path.join(R, "selection.json")) as fh:
    stored = json.load(fh)
for k in ("n_configs_measured_return_target", "n_configs_measured_service_supported", "n_configs_positive_control"):
    print(f"{k}: stored={stored[k]} recomputed={mine[k]}")
print("best_service equal:", stored["best_service_supported"] == mine["best_service_supported"], "| best_overall equal:", stored["best_overall"] == mine["best_overall"])
print("top_overall cfgs equal:", [r["cfg"] for r in stored["top_overall"]] == [r["cfg"] for r in mine["top_overall"]])

# Same-model groups: canonical configs whose 12 per-dataset fold_r2 vectors are identical
import gzip  # noqa: E402

D12 = mine["datasets"]
by_cfg = {}
for f in files:
    with gzip.open(f, "rt") as fh:
        for line in fh:
            r = json.loads(line)
            if not r.get("ok") or r["dataset"] not in D12:
                continue
            c = S.canonical(r["cfg"])
            by_cfg.setdefault(json.dumps(c, sort_keys=True), {})[r["dataset"]] = r["result"]["fold_r2"]
groups = collections.defaultdict(list)
for key, runs in by_cfg.items():
    if set(runs) != set(D12):
        continue
    c = json.loads(key)
    if c["proto"]["target"] != "y":
        continue
    groups[json.dumps([runs[d] for d in D12])].append(c)
dup_groups = [g for g in groups.values() if len(g) > 1]
print(f"\nreturn-target canonical configs={sum(len(g) for g in groups.values())}, distinct result vectors={len(groups)}, groups with >1 config={len(dup_groups)}")
same_model = 0
for g in dup_groups:
    protos = [{k: v for k, v in c["proto"].items() if S.PROTO_DEFAULTS[k] != v} for c in g]
    model = [{k: v for k, v in c.items() if k != "proto" and v is not None and k not in S.PROTOCOL_DEFAULTS} for c in g]
    print("  ", json.dumps(model[0], sort_keys=True), "|", [json.dumps(p, sort_keys=True) for p in protos], "| other model keys differ:", any(m != model[0] for m in model))
svc_dupes = sum(1 for g in dup_groups for c in g if not S.is_service(c) and any(S.is_service(o) for o in g))
print("non-service-labelled configs whose results equal a service-supported config:", svc_dupes)

"""G.3: port allocation, launch groups, teardown times; per suite, from the extracted run dirs."""
import glob
import json
import os
from collections import defaultdict
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
R = "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/mossy-swimming-beaver/reports/2026-12-01_lmu-equities-skill-study"


def ts(run_id):
    return datetime.strptime(run_id.split("-")[0], "%Y%m%dT%H%M%SZ")


for suite in sorted(os.listdir(os.path.join(HERE, "cells"))):
    regp = os.path.join(R, "service", "suites", suite, "registry.jsonl")
    with open(regp) as fh:
        reg = [json.loads(line) for line in fh if line.strip()]
    outcome = {r["run_id"]: r["outcome"] for r in reg}
    runs = []
    for pj in glob.glob(os.path.join(HERE, "cells", suite, "cells", "*", "*", "ports.json")):
        d = os.path.dirname(pj)
        with open(pj) as fh:
            p = json.load(fh)
        td = None
        tdp = os.path.join(d, "teardown.json")
        if os.path.exists(tdp):
            with open(tdp) as fh:
                td = json.load(fh).get("torn_down_utc")
        runs.append({"cell": d.split("/")[-2], "run_id": p["run_id"], "data": p["data"], "rec": p["recurrence"], "start": ts(p["run_id"]), "td": datetime.strptime(td, "%Y-%m-%dT%H:%M:%SZ") if td else None})
    runs.sort(key=lambda r: r["start"])
    groups = defaultdict(list)
    for r in runs:
        groups[r["start"]].append(r)
    shared_in_group = []
    for g, rs in groups.items():
        for key in ("data", "rec"):
            vals = [r[key] for r in rs]
            dup = {v for v in vals if vals.count(v) > 1}
            if dup:
                shared_in_group.append((g.strftime("%H:%M:%S"), key, sorted(dup), [r["cell"][:4] for r in rs if r[key] in dup]))
    # overlap-based sharing (lifetimes intersect and same port)
    overlap = []
    for i, a in enumerate(runs):
        for b in runs[i + 1:]:
            if a["td"] and b["start"] < a["td"] and (b["td"] is None or a["start"] < b["td"]):
                for key in ("data", "rec"):
                    if a[key] == b[key]:
                        overlap.append((a["cell"][:4], b["cell"][:4], key, a[key]))
    succ = sum(1 for r in reg if r["outcome"] == "succeeded")
    print(f"== {suite}: runs={len(runs)} registry={len(reg)} succeeded={succ} outcomes={sorted(set(outcome.values()))} launch groups (same second)={len(groups)}")
    print("   same-second shared ports:", shared_in_group)
    print("   overlapping-lifetime shared ports:", overlap[:20], "(n=%d)" % len(overlap))
    if "013550Z" in suite:
        for r in runs:
            life = (r["td"] - r["start"]).total_seconds() if r["td"] else None
            print(f"     {r['cell'][:4]} start={r['start']:%H:%M:%S} data={r['data']} rec={r['rec']} teardown={r['td']:%H:%M:%S} life={life}s outcome={outcome.get(r['run_id'])}")

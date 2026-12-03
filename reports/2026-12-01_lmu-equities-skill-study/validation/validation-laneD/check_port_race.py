"""Lane D validation: concurrent port sharing per archived suite (launch = run_id stamp, end = teardown stamp).

argv: CELLS_ROOT EVIDENCE_DIR
"""
import glob
import json
import os
import sys
from collections import defaultdict
from datetime import datetime, timezone

cells_root, ev = sys.argv[1], sys.argv[2]


def load(p):
    with open(p) as fh:
        return json.load(fh)


def ts(s):
    return datetime.strptime(s, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)


for suite in sorted(os.listdir(cells_root)):
    reg = {}
    with open(os.path.join(ev, "service", "suites", suite, "registry.jsonl")) as fh:
        for line in fh:
            r = json.loads(line)
            reg[r["cell_id"]] = r
    runs = []
    for run in sorted(glob.glob(os.path.join(cells_root, suite, "cells", "*", "*"))):
        cell = os.path.basename(os.path.dirname(run))
        rid = os.path.basename(run)
        start = ts(rid.split("-")[0])
        td = load(os.path.join(run, "teardown.json")) if os.path.exists(os.path.join(run, "teardown.json")) else {}
        end = datetime.strptime(td["torn_down_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc) if td.get("torn_down_utc") else None
        p = load(os.path.join(run, "ports.json"))
        runs.append({"cell": cell, "rid": rid, "start": start, "end": end, "data": p.get("data"), "rec": p.get("recurrence"), "outcome": reg.get(cell, {}).get("outcome")})
    groups = defaultdict(list)
    for r in runs:
        groups[r["start"]].append(r)
    same_sec_shared = []
    for start, rs in sorted(groups.items()):
        for key in ("data", "rec"):
            vals = defaultdict(list)
            for r in rs:
                vals[r[key]].append(r["cell"])
            for v, cs in vals.items():
                if len(cs) > 1:
                    same_sec_shared.append((start.strftime("%H:%M:%S"), key, v, cs))
    overlap_shared = []
    for i, a in enumerate(runs):
        for b in runs[i + 1:]:
            if a["end"] is None or b["end"] is None:
                continue
            # strict overlap: one started at least a second before the other ended, both ways
            if a["start"] < b["end"] and b["start"] < a["end"]:
                for key in ("data", "rec"):
                    if a[key] == b[key]:
                        overlap_shared.append((key, a[key], a["cell"], b["cell"], f"{a['start']:%H:%M:%S}-{a['end']:%H:%M:%S}", f"{b['start']:%H:%M:%S}-{b['end']:%H:%M:%S}"))
    print(f"== {suite}: {len(runs)} runs, {len(groups)} launch groups (distinct launch seconds)")
    print(f"   same-second shared ports: {same_sec_shared}")
    print(f"   overlapping-lifetime shared ports: {len(overlap_shared)} {overlap_shared[:12]}")
    if "013550Z" in suite:
        for r in runs:
            print(f"     {r['cell']} start={r['start']:%H:%M:%S} end={r['end']:%H:%M:%S} life={(r['end'] - r['start']).seconds}s data={r['data']} rec={r['rec']} outcome={r['outcome']}")

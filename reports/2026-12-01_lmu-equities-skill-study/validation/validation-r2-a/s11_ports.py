"""G.3 / H.1 / B.6: ports, teardowns, outcomes, C0's endpoints, manifests -- from each suite's cells.tar.gz, read in place
with tarfile (never extracted). Round-2 lane a."""

import itertools
import json
import os
import tarfile
from collections import Counter, defaultdict
from datetime import datetime

from vlib import p

SUITES = sorted(os.listdir(p("service", "suites")))


def load_suite(s):
    sdir = p("service", "suites", s)
    reg = [json.loads(x) for x in open(os.path.join(sdir, "registry.jsonl")) if x.strip()]
    outcome = {r["run_id"]: r.get("outcome") for r in reg}
    runs = defaultdict(dict)
    names = Counter()
    with tarfile.open(os.path.join(sdir, "cells.tar.gz"), "r:gz") as tf:
        for m in tf.getmembers():
            if not m.isfile():
                continue
            base = os.path.basename(m.name)
            names[base] += 1
            if base in ("ports.json", "teardown.json", "manifest.json"):
                doc = json.loads(tf.extractfile(m).read().decode())
                runs[os.path.dirname(m.name)][base] = doc
            if base in ("crossval_response.json", "train_response.json", "predict_response.json"):
                runs[os.path.dirname(m.name).split("/responses")[0] if "/responses" in m.name else os.path.dirname(m.name)].setdefault("responses", []).append(base)
    return reg, outcome, runs, names


for s in SUITES:
    reg, outcome, runs, names = load_suite(s)
    print(f"\n== {s}: registry rows {len(reg)}; member basenames {dict(sorted(names.items()))}")
    rr = []
    for d, docs in runs.items():
        if "ports.json" not in docs:
            continue
        pj = docs["ports.json"]
        td = docs.get("teardown.json") or {}
        start = datetime.strptime(pj["run_id"].split("-")[0], "%Y%m%dT%H%M%SZ")
        end = datetime.strptime(td["torn_down_utc"], "%Y-%m-%dT%H:%M:%SZ") if td.get("torn_down_utc") else None
        rr.append(dict(dir=d, run=pj["run_id"], data=pj.get("data"), rec=pj.get("recurrence"), start=start, end=end, outcome=outcome.get(pj["run_id"]), cell=d.split("/")[1] if "/" in d else d))
    rr.sort(key=lambda r: (r["start"], r["cell"]))
    secs = Counter(r["start"] for r in rr)
    print(f"  runs {len(rr)}; outcomes {dict(Counter(r['outcome'] for r in rr))}; launch seconds {len(secs)} (same-second groups {sum(1 for v in secs.values() if v > 1)}); data ports {sorted({r['data'] for r in rr})}; rec ports {sorted({r['rec'] for r in rr})}")
    shared = []
    for a, b in itertools.combinations(rr, 2):
        if a["end"] and b["end"] and a["start"] <= b["end"] and b["start"] <= a["end"]:
            for k in ("data", "rec"):
                if a[k] == b[k]:
                    shared.append((a["cell"][:4], b["cell"][:4], k, a[k]))
    print(f"  port pairs shared by runs alive at once (inclusive bounds): {len(shared)} {shared if len(shared) < 40 else ''}")
    if "013550Z" in s or "c3-" in s:
        for r in rr:
            print(f"    {r['cell'][:4]} launch {r['start']:%H:%M:%S} data {r['data']} rec {r['rec']} teardown {r['end']:%H:%M:%S} after {(r['end'] - r['start']).total_seconds():.0f}s {r['outcome']}")
    if "c0-" in s:
        print("  C0 response files:", Counter(x for d in runs.values() for x in d.get("responses", [])))
        mans = [d["manifest.json"] for d in runs.values() if "manifest.json" in d]
        if mans:
            m0 = mans[0]
            print("  a C0 manifest's keys:", list(m0.keys()))
            txt = json.dumps(m0)
            for key in ("crossval", "predict", "train"):
                i = txt.find(key)
                print(f"    '{key}' first context:", txt[max(0, i - 80): i + 120] if i >= 0 else None)
    mans = [d["manifest.json"] for d in runs.values() if "manifest.json" in d]
    if mans:
        txt = json.dumps(mans[0])
        i = txt.find("juniper-data")
        print("  manifest juniper-data context:", txt[max(0, i - 60): i + 100] if i >= 0 else None)

print("\n== cell_id_mapping_base_move.json")
cm = json.load(open(p("service", "cell_id_mapping_base_move.json")))
print("  type", type(cm).__name__, "keys", list(cm.keys())[:6] if isinstance(cm, dict) else None)
if isinstance(cm, dict):
    for k, v in cm.items():
        if isinstance(v, (dict, list)):
            print(f"  {k}: {type(v).__name__} len {len(v)}")

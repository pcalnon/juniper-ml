"""G.3: classify every shared-port pair by overlap: strict (both alive across a second boundary) vs a hand-off in the
very second the earlier run was torn down (second-resolution timestamps cannot order those). Round-2 lane a."""

import itertools
import json
import os
import tarfile
from collections import Counter
from datetime import datetime

from vlib import p

for s in sorted(os.listdir(p("service", "suites"))):
    runs = {}
    with tarfile.open(p("service", "suites", s, "cells.tar.gz"), "r:gz") as tf:
        for m in tf.getmembers():
            b = os.path.basename(m.name)
            if b in ("ports.json", "teardown.json"):
                runs.setdefault(os.path.dirname(m.name), {})[b] = json.loads(tf.extractfile(m).read().decode())
    rr = []
    for d, docs in runs.items():
        pj, td = docs["ports.json"], docs["teardown.json"]
        rr.append(dict(cell=d.split("/")[1][:4], start=datetime.strptime(pj["run_id"].split("-")[0], "%Y%m%dT%H%M%SZ"),
                       end=datetime.strptime(td["torn_down_utc"], "%Y-%m-%dT%H:%M:%SZ"), data=pj["data"], rec=pj["recurrence"]))
    kinds = Counter()
    for a, b in itertools.combinations(rr, 2):
        for k in ("data", "rec"):
            if a[k] != b[k]:
                continue
            if a["start"] < b["end"] and b["start"] < a["end"]:
                kinds[f"strict-{k}"] += 1
            elif a["start"] == b["end"] or b["start"] == a["end"]:
                kinds[f"same-second hand-off-{k}"] += 1
    secs = Counter(r["start"] for r in rr)
    print(f"{s}: runs {len(rr)}, launch seconds {len(secs)}, largest same-second launch group {max(secs.values())}; shared-port pairs {dict(kinds)}")

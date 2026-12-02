"""Lane D validation: make each archived suite dir usable WITHOUT the shared run root, by rewriting registry.jsonl's
absolute run_dir to the extracted cells.tar.gz tree (what a successor with only the committed evidence would need).

argv: EVIDENCE_DIR CELLS_ROOT OUT_ROOT
"""
import glob
import json
import os
import sys

ev, cells_root, out_root = sys.argv[1], sys.argv[2], sys.argv[3]
for sd in sorted(glob.glob(os.path.join(ev, "service", "suites", "*"))):
    sid = os.path.basename(sd)
    runs = {os.path.basename(p): p for p in glob.glob(os.path.join(cells_root, sid, "cells", "*", "*"))}
    os.makedirs(os.path.join(out_root, sid), exist_ok=True)
    n = miss = 0
    with open(os.path.join(sd, "registry.jsonl")) as fh, open(os.path.join(out_root, sid, "registry.jsonl"), "w") as out:
        for line in fh:
            row = json.loads(line)
            rd = row.get("run_dir")
            if rd:
                new = runs.get(os.path.basename(rd))
                if new:
                    row["run_dir"] = os.path.abspath(new)
                    n += 1
                else:
                    miss += 1
            out.write(json.dumps(row) + "\n")
    print(f"{sid}: rewired {n} run_dir(s), {miss} without an archived run")

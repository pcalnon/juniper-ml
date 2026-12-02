"""Lane D validation: is a re-mint BYTE-identical or only CONTENT-identical? Compare the NPZ sha256 of the 12 D
datasets in the harcot store (registered) with the NPZs the L1 suite re-minted for the same dataset ids (live run root,
read-only).

argv: EVIDENCE_DIR
"""
import glob
import hashlib
import json
import os
import sys

ev = sys.argv[1]
with open(os.path.join(ev, "datasets.json")) as fh:
    reg = json.load(fh)
by_id = {v["dataset_id"]: (k, v) for k, v in reg.items()}
reg_rows = []
with open(os.path.join(ev, "service", "suites", "lmu-equities-l1-lookback-datasets-20261202T003343Z", "registry.jsonl")) as fh:
    reg_rows = [json.loads(line) for line in fh]


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


same = differ = 0
for row in reg_rows:
    for npz in glob.glob(os.path.join(row["run_dir"], "data", "*.npz")):
        did = os.path.basename(npz)[:-4]
        if did in by_id and "juniper-harcot" in by_id[did][1]["path"]:
            if sha(npz) == by_id[did][1]["npz_sha256"]:
                same += 1
            else:
                differ += 1
print(f"L1 re-mints of the 12 harcot D datasets: NPZ bytes identical {same}, differ {differ} (checksums equal by registry construction)")

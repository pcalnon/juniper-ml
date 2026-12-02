"""Round-2 lane c: can `parity` run from the EVIDENCE alone (archive + archived cells), as it must on another host?

For a few cells of the L1 and C3 suites: copy the rehomed run dir (from the archived cells.tar.gz) to
tmp/validation-r2-c/archparity/<suite>/cells/<cell>/<run>/, put the archive's NPZ for the manifest's dataset_id into
its data/, and write a registry.jsonl naming those copies. Then the harness's parity reads them like a live run root.
Usage: python3 -I s25_archive_parity.py WORKTREE_ROOT"""

import json
import os
import shutil
import sys

W = sys.argv[1]
R = os.path.join(W, "reports", "2026-12-01_lmu-equities-skill-study")
V = os.path.join(W, "tmp", "validation-r2-c")
man = json.load(open(os.path.join(R, "binaries_manifest.json")))
by_id = {}
for m in man["members"]:
    if m["arcname"].endswith(".npz"):
        by_id.setdefault(m["dataset_id"], m["arcname"])
PICK = {
    "lmu-equities-l1-lookback-datasets-20261202T003343Z": ["c000", "c009", "c035"],
    "lmu-equities-c3-confirmation-2019-2026-20261202T013704Z": ["c001", "c011"],
}
for suite, cells in PICK.items():
    dst_suite = os.path.join(V, "archparity", suite)
    shutil.rmtree(dst_suite, ignore_errors=True)
    rows_out = []
    for line in open(os.path.join(R, "service", "suites", suite, "registry.jsonl")):
        row = json.loads(line)
        if row["cell_id"][:4] not in cells:
            continue
        run_name = os.path.basename(os.path.normpath(row["run_dir"]))
        src = os.path.join(V, "lmu-cells", suite, "cells", row["cell_id"], run_name)
        dst = os.path.join(dst_suite, "cells", row["cell_id"], run_name)
        shutil.copytree(src, dst)
        ds_id = json.load(open(os.path.join(dst, "manifest.json")))["dataset"]["dataset_id"]
        arc = by_id.get(ds_id)
        os.makedirs(os.path.join(dst, "data"), exist_ok=True)
        if arc:
            shutil.copy2(os.path.join(V, "lmu-archive", arc), os.path.join(dst, "data", f"{ds_id}.npz"))
        row["run_dir"] = dst
        rows_out.append(row)
        print(f"{suite[:28]} {row['cell_id']} dataset {ds_id} -> archive member {arc}")
    with open(os.path.join(dst_suite, "registry.jsonl"), "w") as fh:
        fh.writelines(json.dumps(r) + "\n" for r in rows_out)

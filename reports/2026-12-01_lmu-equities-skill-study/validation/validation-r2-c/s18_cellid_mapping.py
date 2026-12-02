"""Round-2 lane c: README section 7's cell-id claims, against the dry-run plans and the archived runs.

* "service/cell_id_mapping_base_move.json maps the archived runs' ids to today's (69 ids)"
* "The overrides are unchanged; the materialised configs differ only in experiment.name, which embeds the cell id."
For each archived suite: its suite_manifest cells (old id, overrides), today's dry-run plan (new id, overrides), the
mapping file, and every archived run's config/experiment.yaml against a re-materialisation with TODAY's base config
(run_suite.materialise_cell's logic: base YAML, dotted overrides, experiment.name = <suite name>-<cell id>).
Usage: /opt/miniforge3/envs/JuniperCascor1/bin/python -I s18_cellid_mapping.py WORKTREE_ROOT"""

import copy
import json
import os
import re
import sys

import yaml

W = sys.argv[1]
R = os.path.join(W, "reports", "2026-12-01_lmu-equities-skill-study")
V = os.path.join(W, "tmp", "validation-r2-c")
mapping = json.load(open(os.path.join(R, "service", "cell_id_mapping_base_move.json")))
print("mapping suites:", {k: len(v) for k, v in mapping["suites"].items()}, "total", sum(len(v) for v in mapping["suites"].values()), "distinct old ids", len({r["old"] for v in mapping["suites"].values() for r in v}))


def set_dotted(config, dotted, value):
    parts = dotted.split(".")
    node = config
    for part in parts[:-1]:
        node = node.setdefault(part, {})
    node[parts[-1]] = value


def plan(short):
    cells = []
    for line in open(os.path.join(V, "dryrun", f"{short}.a.out")):
        line = line.split("  name=")[0].split("  acceptance=")[0].rstrip("\n")
        m = re.match(r"^  (c\d{3}-[0-9a-f]{8})  config=(\S+)  overrides=(\{.*\})\s*$", line)
        if m:
            cells.append({"id": m.group(1), "config": m.group(2), "overrides": json.loads(m.group(3))})
    return cells


SUITES = {
    "l1-lookback-datasets": ["lmu-equities-l1-lookback-datasets-20261202T003343Z"],
    "c0-confirmation-mint": ["lmu-equities-c0-confirmation-mint-20261202T004245Z"],
    "c1-confirmation-2015-2022": ["lmu-equities-c1-confirmation-2015-2022-20261202T013550Z", "lmu-equities-c1-confirmation-2015-2022-20261202T014235Z"],
    "c3-confirmation-2019-2026": ["lmu-equities-c3-confirmation-2019-2026-20261202T013704Z"],
}
total_ids = set()
for short, suite_ids in SUITES.items():
    today = plan(short)
    maprows = mapping["suites"].get(short) or []
    m_old_new = {r["old"]: r["new"] for r in maprows}
    for sid in suite_ids:
        sm = json.load(open(os.path.join(R, "service", "suites", sid, "suite_manifest.json")))
        old = sm["cells"]
        total_ids.update(c["cell_id"] for c in old)
        # pair archived cells with today's plan by position (index) and check the overrides and the mapping
        same_over = all(json.dumps(a["overrides"], sort_keys=True) == json.dumps(b["overrides"], sort_keys=True) for a, b in zip(old, today))
        map_ok = all(m_old_new.get(a["cell_id"]) == b["id"] for a, b in zip(old, today))
        print(f"{sid}: archived cells {len(old)}, today {len(today)}, overrides equal by index {same_over}, mapping old->new == today's ids {map_ok}, ids changed {sum(1 for a, b in zip(old, today) if a['cell_id'] != b['id'])}")
        # materialised config: archived run copy vs today's base + overrides
        reg = {}
        for line in open(os.path.join(R, "service", "suites", sid, "registry.jsonl")):
            row = json.loads(line)
            reg[row["cell_id"]] = row
        diffs_other_than_name = []
        compared = 0
        for a, b in zip(old, today):
            row = reg.get(a["cell_id"])
            run = os.path.join(V, "lmu-cells", sid, "cells", a["cell_id"], os.path.basename(os.path.normpath(row["run_dir"])))
            arch_path = os.path.join(run, "config", "experiment.yaml")
            if not os.path.exists(arch_path):
                diffs_other_than_name.append((a["cell_id"], "no archived config"))
                continue
            arch = yaml.safe_load(open(arch_path))
            base = yaml.safe_load(open(os.path.join(W, "util", "ad-hoc", b["config"])))
            new = copy.deepcopy(base)
            for dotted, value in b["overrides"].items():
                set_dotted(new, dotted, value)
            new.setdefault("experiment", {})["name"] = f"{sm['suite']['name']}-{b['id']}"
            compared += 1
            a_n, n_n = copy.deepcopy(arch), copy.deepcopy(new)
            a_name = a_n.get("experiment", {}).pop("name", None)
            n_name = n_n.get("experiment", {}).pop("name", None)
            if a_n != n_n:
                keys = sorted(k for k in set(a_n) | set(n_n) if a_n.get(k) != n_n.get(k))
                diffs_other_than_name.append((a["cell_id"], keys))
            elif a_name != f"{sm['suite']['name']}-{a['cell_id']}":
                diffs_other_than_name.append((a["cell_id"], f"archived name {a_name!r} does not embed its old id"))
        print(f"   configs compared {compared}; differing in more than experiment.name: {len(diffs_other_than_name)} {diffs_other_than_name[:3]}")
print("distinct archived cell ids over the five suites:", len(total_ids))

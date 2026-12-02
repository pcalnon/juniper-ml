#!/usr/bin/env python3
"""Round-2 lane b: service/cell_id_mapping_base_move.json and note H.1's claim that the base-config move "changed
every cell id ... and nothing else: the materialised configs differ only in experiment.name".

For each suite: expand it with run_suite's own load_suite/expand_cells (no launch), check the mapping's NEW ids and
overrides against the expansion (in order), check its OLD ids against every archived registry of that suite, then
materialise each cell (materialise_cell, validate=None) into tmp/validation-r2-b/fx_mapping/ and compare it, as
parsed YAML, with the archived run's config/experiment.yaml read in place from the committed cells.tar.gz.
Run from the worktree root."""
from __future__ import annotations

import glob
import importlib.util
import json
import os
import shutil
import sys
import tarfile
from pathlib import Path

import yaml

W = os.getcwd()
FX = os.path.join(W, "tmp", "validation-r2-b", "fx_mapping")
R = os.path.join(W, "reports", "2026-12-01_lmu-equities-skill-study")
SUITES = os.path.join(W, "util", "experiments", "suites", "lmu-equities")


def load_run_suite():
    spec = importlib.util.spec_from_file_location("run_suite_for_check", os.path.join(W, "util", "experiments", "run_suite.py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules["run_suite_for_check"] = mod
    spec.loader.exec_module(mod)
    return mod


def diff_keys(a, b, prefix=""):
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for k in sorted(set(a) | set(b)):
            out += diff_keys(a.get(k), b.get(k), f"{prefix}.{k}" if prefix else k)
        return out
    return [] if a == b else [prefix]


def main() -> int:
    rs = load_run_suite()
    shutil.rmtree(FX, ignore_errors=True)
    mapping = json.load(open(os.path.join(R, "service", "cell_id_mapping_base_move.json")))["suites"]
    archived = {}
    for tgz in sorted(glob.glob(os.path.join(R, "service", "suites", "*", "cells.tar.gz"))):
        sid = os.path.basename(os.path.dirname(tgz))
        regs = [json.loads(line) for line in open(os.path.join(os.path.dirname(tgz), "registry.jsonl"))]
        configs = {}
        with tarfile.open(tgz) as tar:
            for m in tar.getmembers():
                if m.name.endswith("/config/experiment.yaml"):
                    configs[m.name.split("/")[1]] = yaml.safe_load(tar.extractfile(m))
        archived[sid] = (regs, configs)
    total = 0
    for name, rows in sorted(mapping.items()):
        suite_path = Path(SUITES) / f"{name}.yaml"
        doc = rs.load_suite(suite_path)
        cells = rs.expand_cells(doc, suite_path)
        new_ok = [c["cell_id"] for c in cells] == [r["new"] for r in rows] and all(c["overrides"] == r["overrides"] for c, r in zip(cells, rows))
        olds = [r["old"] for r in rows]
        arch = [sid for sid in archived if sid.startswith(f"lmu-equities-{name}-")]
        old_ok = {sid: [row["cell_id"] for row in archived[sid][0]] == olds or sorted(row["cell_id"] for row in archived[sid][0]) == sorted(olds) for sid in arch}
        diffs = {}
        for cell, row in zip(cells, rows):
            out = rs.materialise_cell(cell, doc["suite"], Path(FX) / name, None)
            mine = yaml.safe_load(out.read_text())
            for sid in arch:
                theirs = archived[sid][1].get(row["old"])
                if theirs is None:
                    diffs.setdefault("missing archived config", []).append(f"{sid[-16:]}:{row['old']}")
                    continue
                for key in diff_keys(mine, theirs):
                    diffs.setdefault(key, []).append(row["old"][:4])
        total += len(rows)
        print(f"{name}: {len(rows)} cells; new ids + overrides = run_suite's expansion: {new_ok}; old ids = archived registry: {old_ok}; materialised vs archived differing keys: { {k: len(v) for k, v in diffs.items()} }")
        if "experiment.name" in diffs:
            row = rows[0]
            cell = cells[0]
            mine = yaml.safe_load((Path(FX) / name / "cells" / cell["cell_id"] / "experiment.yaml").read_text())
            print(f"    e.g. experiment.name: new {mine['experiment']['name']!r} vs archived {archived[arch[0]][1][row['old']]['experiment']['name']!r}")
    print(f"total ids in the mapping: {total}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

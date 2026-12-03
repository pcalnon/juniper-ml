#!/usr/bin/env python3
"""
Line LD, step 0: copy the 44 study datasets' metas into the evidence, with their sha256, BEFORE any check relies on
them (plan Part 5A, "Sources"; the LD brief). A meta is not in the binary archive: it lives at
``<source_run>/data/<dataset_id>.meta.json`` in the run directory its registry entry names (for the 12 development
datasets, a juniper-harcot cell directory whose ``data/`` holds the meta but not the NPZ).

Each meta is checked to hold no price data before it is copied: only the keys juniper-data 0.17.1 writes into a
dataset meta are allowed, every value is a scalar, a short list of strings, or the ``params`` mapping, and no numeric
list appears anywhere. A meta that fails is not copied and the run exits 1.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-03
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line LD: plan Part 5A; pre-registration Part 4)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-03_lmu_reeval_ld_common.py; util/ad-hoc/2026-12-03_lmu_reeval_ld_checks.py (LD3 reads
         the copies); reports/2026-12-03_lmu-skill-reevaluation/ld/metas/

Usage (PYTHONDONTWRITEBYTECODE=1):
    /opt/miniforge3/envs/JuniperCascor1/bin/python -B util/ad-hoc/2026-12-03_lmu_reeval_ld_metas.py [--publish]
    (without --publish it writes into a new directory under tmp/reeval/ld/runs/, never reports/.../ld/)
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve()
_spec = importlib.util.spec_from_file_location("lmu_reeval_ld_common", HERE.parent / "2026-12-03_lmu_reeval_ld_common.py")
assert _spec is not None and _spec.loader is not None
common = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = common
_spec.loader.exec_module(common)

ALLOWED_KEYS = {
    "dataset_id", "generator", "generator_version", "params", "n_samples", "n_features", "task_type", "n_classes", "n_train", "n_val", "n_test",
    "class_distribution", "sequence", "lookback", "time_unit", "dt_scaling", "target_scaling", "truncation", "data_quality", "artifact_formats",
    "created_at", "checksum", "dataset_name", "dataset_version", "parent_dataset_id", "description", "created_by", "tags", "ttl_seconds",
    "expires_at", "last_accessed_at", "access_count",
}


def _numeric_lists(obj, path="") -> list[str]:
    found = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            found += _numeric_lists(v, f"{path}.{k}")
    elif isinstance(obj, list):
        if any(isinstance(x, (int, float)) and not isinstance(x, bool) for x in obj):
            found.append(path)
        for i, v in enumerate(obj):
            found += _numeric_lists(v, f"{path}[{i}]")
    return found


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--publish", action="store_true", help=common.PUBLISH_HELP)
    args = ap.parse_args(argv)
    record = common.activate_pinned()
    paths = common.archive()
    entries = common.load_registries(paths)
    out = common.output_dir(args.publish)
    out_dir = out / "metas"
    out_dir.mkdir(parents=True, exist_ok=True)
    rows, problems = [], []
    for name in sorted(entries):
        e = entries[name]
        src = Path(e["source_run"]) / "data" / f"{e['dataset_id']}.meta.json"
        row = {"name": name, "registry": e["registry"], "dataset_id": e["dataset_id"], "source": common.tilde(src)}
        if not src.is_file():
            problems.append(f"{name}: meta missing at {common.tilde(src)}")
            rows.append({**row, "present": False})
            continue
        raw = src.read_bytes()
        text = raw.decode("utf-8")
        meta = json.loads(text)
        extra = sorted(set(meta) - ALLOWED_KEYS)
        numeric = _numeric_lists(meta)
        has_at = "@" in text
        if extra or numeric or has_at:
            problems.append(f"{name}: not copied (unexpected keys {extra}, numeric lists {numeric}, '@' present {has_at})")
            rows.append({**row, "present": True, "copied": False})
            continue
        dst = out_dir / f"{name}__{e['dataset_id']}.meta.json"
        shutil.copyfile(src, common.guard_write(dst))
        st = src.stat()
        rows.append({
            **row, "present": True, "copied": True, "copy": common.tilde(dst), "bytes": len(raw),
            "sha256_source": common.sha256_file(src), "sha256_copy": common.sha256_file(dst),
            "source_mtime_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(st.st_mtime)),
            "meta_checksum": meta.get("checksum"), "registry_checksum": e.get("checksum"),
            "checksum_equal": meta.get("checksum") == e.get("checksum"), "data_quality": meta.get("data_quality"),
            "generator_version": meta.get("generator_version"), "created_at": meta.get("created_at"),
            "params_equal_registry": meta.get("params") == e.get("params"),
        })
    payload = {
        "what": "the 44 study dataset metas, copied with their sha256 before any LD check reads them (no price data: keys whitelisted, no numeric lists)",
        "n_registry_entries": len(entries), "n_present": sum(r.get("present", False) for r in rows), "n_copied": sum(r.get("copied", False) for r in rows),
        "n_checksum_equal": sum(bool(r.get("checksum_equal")) for r in rows), "n_data_quality_null": sum(r.get("copied", False) and r.get("data_quality") is None for r in rows),
        "n_params_equal_registry": sum(bool(r.get("params_equal_registry")) for r in rows),
        "problems": problems, "metas": rows,
    }
    prov = common.provenance(record, __file__, {"archive": {k: (common.tilde(v) if isinstance(v, str) and os.path.isabs(v) else v) for k, v in paths.items()}})
    digest = common.write_json(out / "metas_manifest.json", payload, prov)
    print(json.dumps({k: payload[k] for k in payload if k != "metas"}, indent=1))
    print("metas_manifest.json sha256", digest)
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())

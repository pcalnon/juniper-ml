#!/usr/bin/env python3
"""
Re-point the LMU x equities study's records at an EXTRACTED copy of its evidence, so every script runs on another
host (or after the shared run root is pruned) and fails loudly instead of comparing nothing.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-02
Status: ad-hoc -- investigation (LMU equities skill study); added for round-1 lane D finding 5
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md

The registries (``datasets.json``, ``datasets_confirmation.json``) and each archived suite's ``registry.jsonl`` hold
absolute host paths. Two modes, each writing a NEW file and never touching the committed one:

``registry``  -- every entry's ``path`` becomes ``<archive-root>/datasets/<name>__<npz basename>`` (the binary
                 archive's layout, ``binaries_manifest.json``); each NPZ must exist and match both the manifest's
                 sha256 and the registry's ``npz_sha256``, or the script exits 1 naming it.
``suite``     -- every ``run_dir`` of an archived suite's ``registry.jsonl`` becomes
                 ``<cells-root>/<cell_id>/<run basename>`` (the layout of the committed ``cells.tar.gz``, extracted);
                 a row whose run dir is absent there exits 1. The cells hold no NPZs: harness ``parity`` needs the
                 harcot store or the live run root, and now fails (exit 1) when it compares nothing.

Usage:
    tar -xzmf lmu-equities-skill-study-binaries.tar.gz -C ARCHIVE      # -m: see the README's note on the SEC cache
    python3 util/ad-hoc/2026-12-01_lmu_equities_rehome.py registry --archive-root ARCHIVE \
        --manifest reports/2026-12-01_lmu-equities-skill-study/binaries_manifest.json \
        --registry reports/2026-12-01_lmu-equities-skill-study/datasets.json --out tmp/datasets.rehomed.json
    tar -xzf reports/.../service/suites/<SUITE>/cells.tar.gz -C CELLS
    python3 util/ad-hoc/2026-12-01_lmu_equities_rehome.py suite --cells-root CELLS/cells \
        --suite-registry reports/.../service/suites/<SUITE>/registry.jsonl --out CELLS/registry.jsonl
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def rehome_registry(args: argparse.Namespace) -> int:
    with open(args.manifest) as fh:
        members = {m["arcname"]: m for m in json.load(fh)["members"]}
    with open(args.registry) as fh:
        registry = json.load(fh)
    problems = []
    for name, entry in sorted(registry.items()):
        arcname = f"datasets/{name}__{os.path.basename(entry['path'])}"
        member = members.get(arcname)
        target = os.path.join(args.archive_root, arcname)
        if member is None:
            problems.append(f"{name}: {arcname} is not in the manifest")
        elif not os.path.isfile(target):
            problems.append(f"{name}: {target} is missing")
        else:
            digest = sha256(target)
            if digest != member["sha256"] or digest != entry.get("npz_sha256", digest):
                problems.append(f"{name}: {target} sha256 {digest[:12]} differs from the manifest {member['sha256'][:12]} / registry {str(entry.get('npz_sha256'))[:12]}")
            entry["path"] = os.path.abspath(target)
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1
    with open(args.out, "w") as fh:
        json.dump(registry, fh, indent=2, sort_keys=True)
    print(f"{len(registry)} dataset path(s) re-pointed into {args.archive_root} -> {args.out}")
    return 0


def rehome_suite(args: argparse.Namespace) -> int:
    rows, problems = [], []
    with open(args.suite_registry) as fh:
        for line in fh:
            row = json.loads(line)
            run = row.get("run_dir")
            if run:
                target = os.path.join(args.cells_root, row["cell_id"], os.path.basename(os.path.normpath(run)))
                if not os.path.isdir(target):
                    problems.append(f"{row['cell_id']}: {target} is missing")
                row["run_dir"] = os.path.abspath(target)
            rows.append(row)
    if problems or not rows:
        print("\n".join(problems) or f"no rows in {args.suite_registry}", file=sys.stderr)
        return 1
    with open(args.out, "w") as fh:
        fh.writelines(json.dumps(r) + "\n" for r in rows)
    print(f"{len(rows)} row(s) re-pointed into {args.cells_root} -> {args.out}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("registry")
    p.add_argument("--archive-root", required=True)
    p.add_argument("--manifest", required=True)
    p.add_argument("--registry", required=True)
    p.add_argument("--out", required=True)
    p = sub.add_parser("suite")
    p.add_argument("--cells-root", required=True)
    p.add_argument("--suite-registry", required=True)
    p.add_argument("--out", required=True)
    args = ap.parse_args()
    return rehome_registry(args) if args.cmd == "registry" else rehome_suite(args)


if __name__ == "__main__":
    raise SystemExit(main())

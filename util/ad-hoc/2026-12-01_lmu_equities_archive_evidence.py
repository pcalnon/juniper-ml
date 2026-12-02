#!/usr/bin/env python3
"""
Archive the evidence of the LMU x equities study: copy each suite's text records out of the shared run root (which
any session may prune) into the study's reports directory, and pack every dataset NPZ plus the equities cache they
were minted from into one tar.gz outside git, with a per-file SHA-256 manifest that is committed.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-01
Status: ad-hoc -- investigation (LMU equities skill study)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md

Copied per suite: ``registry.jsonl``, ``suite_manifest.json``, ``aggregate.csv``, ``REPORT.md``; per run:
``manifest.json``, ``ports.json``, ``teardown.json``, ``config/experiment.yaml``, ``data/*.meta.json`` and
``artifacts/results/{crossval,train}_response.json``. Not copied: predictions, models, plots, logs and NPZs (the NPZs
go into the binary archive). Read-only on the sources.

``--pack-cells`` then replaces each suite's copied ``cells/`` tree by ``cells.tar.gz`` (sorted names, every mtime set to
``--cells-mtime``, owner 0/0, gzip header mtime 0). The committed tarballs were made on 2026-12-02 by the equivalent
GNU tar loop, before this option existed (round-1 lane D #1: the step was recorded nowhere):
    for D in <study>/service/suites/*/; do tar --sort=name --mtime='2026-12-02 00:00Z' --owner=0 --group=0 \
        --numeric-owner -czf $D/cells.tar.gz -C $D cells && rm -r $D/cells; done
The repository ignores ``*.tar.gz`` and ``*.log``; the study directory's own ``.gitignore`` re-includes them.

Usage:
    python3 util/ad-hoc/2026-12-01_lmu_equities_archive_evidence.py --study-dir reports/2026-12-01_lmu-equities-skill-study \
        --suite DIR [--suite DIR ...] --equities-cache DIR --binary-archive /path/outside/git/NAME.tar.gz
"""

from __future__ import annotations

import argparse
import calendar
import glob
import gzip
import hashlib
import json
import os
import shutil
import tarfile
import time

RUN_FILES = ("manifest.json", "ports.json", "teardown.json", "config/experiment.yaml", "artifacts/results/crossval_response.json", "artifacts/results/train_response.json")
SUITE_FILES = ("registry.jsonl", "suite_manifest.json", "aggregate.csv", "REPORT.md")


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def copy(src: str, dst: str) -> None:
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, dst)


def pack_cells(suite_dir: str, mtime: int) -> str:
    """Replace ``<suite_dir>/cells/`` by a deterministic ``cells.tar.gz`` (sorted, fixed mtime, owner 0/0, gzip mtime 0)."""
    src = os.path.join(suite_dir, "cells")
    out = os.path.join(suite_dir, "cells.tar.gz")
    # glob("cells/**") also yields "cells/" (trailing slash), which `p != src` let through as a SECOND "cells" member,
    # and it skips dot-files, which the rmtree below then deleted unpacked. Sorting by path components is the order GNU
    # tar's --sort=name writes; with both, the committed tarballs' members are reproduced exactly (round-2 lane b).
    found = [p for p in glob.glob(os.path.join(src, "**"), recursive=True, include_hidden=True) if os.path.normpath(p) != src]
    paths = [src] + sorted(found, key=lambda p: os.path.relpath(p, src).split(os.sep))

    def normalise(info: tarfile.TarInfo) -> tarfile.TarInfo:
        info.uid = info.gid = 0
        info.uname = info.gname = ""
        info.mtime = mtime
        return info

    with open(out, "wb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as gz, tarfile.open(fileobj=gz, mode="w", format=tarfile.GNU_FORMAT) as tar:
        for path in paths:
            tar.add(path, arcname=os.path.relpath(path, suite_dir), recursive=False, filter=normalise)
    shutil.rmtree(src)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--study-dir", required=True)
    ap.add_argument("--suite", action="append", required=True)
    ap.add_argument("--equities-cache", required=True)
    ap.add_argument("--binary-archive", required=True)
    ap.add_argument("--pack-cells", action="store_true", help="replace each suite's copied cells/ tree by a deterministic cells.tar.gz")
    ap.add_argument("--cells-mtime", default="2026-12-02T00:00:00Z", help="the mtime every packed member carries (UTC, ISO 8601)")
    args = ap.parse_args()
    out_root = os.path.join(args.study_dir, "service", "suites")
    copied = 0
    gone: dict[str, list[str]] = {}  # suite -> run dirs its registry names that the run root no longer holds
    for suite in args.suite:
        sid = os.path.basename(os.path.normpath(suite))
        for name in SUITE_FILES:
            if os.path.exists(os.path.join(suite, name)):
                copy(os.path.join(suite, name), os.path.join(out_root, sid, name))
                copied += 1
        latest = {}
        with open(os.path.join(suite, "registry.jsonl")) as fh:
            for line in fh:
                row = json.loads(line)
                latest.setdefault(row["cell_id"], []).append(row)
        for cell_id, rows in sorted(latest.items()):
            for row in rows:
                run = row.get("run_dir")
                if not run or not os.path.isdir(run):
                    if run:
                        gone.setdefault(sid, []).append(run)
                    continue
                dest = os.path.join(out_root, sid, "cells", cell_id, os.path.basename(run))
                for rel in RUN_FILES:
                    if os.path.exists(os.path.join(run, rel)):
                        copy(os.path.join(run, rel), os.path.join(dest, rel))
                        copied += 1
                for meta in glob.glob(os.path.join(run, "data", "*.meta.json")):
                    copy(meta, os.path.join(dest, "data", os.path.basename(meta)))
                    copied += 1
    if args.pack_cells:
        mtime = calendar.timegm(time.strptime(args.cells_mtime, "%Y-%m-%dT%H:%M:%SZ"))
        for suite in args.suite:
            sid = os.path.basename(os.path.normpath(suite))
            if gone.get(sid) and os.path.exists(os.path.join(out_root, sid, "cells.tar.gz")):
                # A pruned run root would otherwise replace the complete committed tarball by a partial one, exit 0.
                raise SystemExit(f"refusing to replace {sid}/cells.tar.gz: {len(gone[sid])} run dir(s) its registry names are gone from the run root (first: {gone[sid][0]}); the copied cells/ tree is left beside it")
            if os.path.isdir(os.path.join(out_root, sid, "cells")):
                print(f"packed {pack_cells(os.path.join(out_root, sid), mtime)}")
    # The binary archive: every registered dataset NPZ and the equities cache, with a committed manifest.
    members = []
    for reg in ("datasets.json", "datasets_confirmation.json"):
        with open(os.path.join(args.study_dir, reg)) as fh:
            for name, entry in sorted(json.load(fh).items()):
                members.append({"arcname": f"datasets/{name}__{os.path.basename(entry['path'])}", "path": entry["path"], "dataset": name, "dataset_id": entry["dataset_id"], "checksum": entry["checksum"]})
    for path in sorted(glob.glob(os.path.join(args.equities_cache, "**", "*"), recursive=True)):
        if os.path.isfile(path):
            members.append({"arcname": "equities-cache/" + os.path.relpath(path, args.equities_cache), "path": path})
    for m in members:
        m["sha256"] = sha256(m["path"])
        m["bytes"] = os.path.getsize(m["path"])
    os.makedirs(os.path.dirname(os.path.abspath(args.binary_archive)), exist_ok=True)
    with tarfile.open(args.binary_archive, "w:gz") as tar:
        for m in members:
            tar.add(m["path"], arcname=m["arcname"])
    manifest = {"archive": os.path.abspath(args.binary_archive), "archive_sha256": sha256(args.binary_archive), "members": [{k: v for k, v in m.items() if k != "path"} | {"source": m["path"]} for m in members]}
    with open(os.path.join(args.study_dir, "binaries_manifest.json"), "w") as fh:
        json.dump(manifest, fh, indent=1, sort_keys=True)
    print(f"copied {copied} text file(s) into {out_root}; archived {len(members)} binary file(s) -> {args.binary_archive} ({os.path.getsize(args.binary_archive)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

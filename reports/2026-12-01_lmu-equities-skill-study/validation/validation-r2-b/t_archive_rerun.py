#!/usr/bin/env python3
"""Round-2 lane b: re-running archive_evidence.py --pack-cells after the shared run root lost SOME of a suite's runs.
Fixture: a suite whose registry names two runs, one of them deleted since; a study dir whose committed
cells.tar.gz holds both. Question: does the re-run keep the complete tarball, or replace it with a partial one?
Everything lives under tmp/validation-r2-b/fx_archive/. Run from the worktree root."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tarfile

W = os.getcwd()
FX = os.path.join(W, "tmp", "validation-r2-b", "fx_archive")
AE = os.path.join(W, "util", "ad-hoc", "2026-12-01_lmu_equities_archive_evidence.py")


def write(path: str, text: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as fh:
        fh.write(text)


def names(tgz: str) -> list[str]:
    with tarfile.open(tgz) as tar:
        return [m.name for m in tar.getmembers() if m.isfile()]


def main() -> int:
    shutil.rmtree(FX, ignore_errors=True)
    runs = os.path.join(FX, "runroot")
    suite = os.path.join(FX, "runroot", "suites", "fx-suite-20261202T000000Z")
    rows = []
    for cell, run in (("c000-aaaa", "20261202T000001Z-0001"), ("c001-bbbb", "20261202T000002Z-0002")):
        rd = os.path.join(runs, run)
        for rel in ("manifest.json", "ports.json", "teardown.json", "config/experiment.yaml", "artifacts/results/crossval_response.json"):
            write(os.path.join(rd, rel), json.dumps({"run": run, "file": rel}))
        rows.append({"cell_id": cell, "run_dir": rd, "run_id": run, "outcome": "succeeded"})
    write(os.path.join(suite, "registry.jsonl"), "".join(json.dumps(r) + "\n" for r in rows))
    study = os.path.join(FX, "study")
    cache = os.path.join(FX, "cache")
    write(os.path.join(cache, "ohlcv", "X.csv"), "date,close\n")
    npz = os.path.join(FX, "fake.npz")
    write(npz, "not really an npz")
    for reg in ("datasets.json", "datasets_confirmation.json"):
        write(os.path.join(study, reg), json.dumps({f"d_{reg[:5]}": {"path": npz, "dataset_id": "x", "checksum": "y"}}))
    argv = ["python3", AE, "--study-dir", study, "--suite", suite, "--equities-cache", cache, "--binary-archive", os.path.join(FX, "binaries.tar.gz"), "--pack-cells"]
    r = subprocess.run(argv, capture_output=True, text=True)
    tgz = os.path.join(study, "service", "suites", os.path.basename(suite), "cells.tar.gz")
    print(f"first archive run: exit {r.returncode}; cells.tar.gz files: {len(names(tgz))}")
    shutil.rmtree(os.path.join(runs, "20261202T000002Z-0002"))  # the shared run root loses one run
    r = subprocess.run(argv, capture_output=True, text=True)
    print(f"re-run after one run dir was pruned: exit {r.returncode}; cells.tar.gz files now: {len(names(tgz))}: {sorted({n.split('/')[1] for n in names(tgz)})}")
    print(f"    stdout tail: {r.stdout.strip().splitlines()[-1][:160] if r.stdout.strip() else ''}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

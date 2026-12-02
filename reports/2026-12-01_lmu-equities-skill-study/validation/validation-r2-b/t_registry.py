#!/usr/bin/env python3
"""Round-2 lane b: the harness ``registry`` subcommand (round-1: pair metadata and NPZ by file stem; exit 1 when nothing
is found), on fixtures built from two real datasets, and the README's three registration commands (claimed BYTE).

Writes only under tmp/validation-r2-b/fx_registry/. Run from the worktree root.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys

W = os.getcwd()
B = os.path.join(W, "tmp", "validation-r2-b")
FX = os.path.join(B, "fx_registry")
H = os.path.join(W, "util", "ad-hoc", "2026-12-01_lmu_equities_harness.py")
R = os.path.join(W, "reports", "2026-12-01_lmu-equities-skill-study")
HARCOT = "/home/pcalnon/Development/python/Juniper/juniper-harcot/reports/studies/first-readout-sweep-20261118T010315Z"
L1 = os.path.expanduser("~/.local/state/juniper-experiments/suites/lmu-equities-l1-lookback-datasets-20261202T003343Z")
C0 = os.path.expanduser("~/.local/state/juniper-experiments/suites/lmu-equities-c0-confirmation-mint-20261202T004245Z")


def sha(path: str) -> str:
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def run(args: list[str], label: str) -> int:
    r = subprocess.run(["bash", os.path.join(B, "pyharness.bash"), H, *args], capture_output=True, text=True)
    print(f"--- {label}: exit {r.returncode}")
    for line in (r.stdout + r.stderr).strip().splitlines()[-4:]:
        print(f"    {line[:200]}")
    return r.returncode


def place(src_npz: str, dst_dir: str, meta: bool = True, npz: bool = True) -> str:
    """Copy one real dataset (its NPZ and its .meta.json, both named <dataset_id>.*) into dst_dir."""
    stem = os.path.basename(src_npz)[: -len(".npz")]
    src_meta = os.path.join(os.path.dirname(src_npz).replace(os.sep + "binaries" + os.sep + "data", os.sep + "data"), stem + ".meta.json")
    os.makedirs(dst_dir, exist_ok=True)
    if npz:
        shutil.copy2(src_npz, os.path.join(dst_dir, stem + ".npz"))
    if meta:
        shutil.copy2(src_meta, os.path.join(dst_dir, stem + ".meta.json"))
    return stem


def check(reg_path: str, expect: dict[str, str]) -> None:
    reg = json.load(open(reg_path))
    for name, entry in sorted(reg.items()):
        meta_path = entry["path"][: -len(".npz")] + ".meta.json"
        meta_path = meta_path.replace(os.sep + "binaries" + os.sep + "data", os.sep + "data")
        meta = json.load(open(meta_path)) if os.path.exists(meta_path) else {}
        ok = entry["npz_sha256"] == sha(entry["path"]) and entry["checksum"] == meta.get("checksum") and entry["dataset_id"] == os.path.basename(entry["path"])[: -len(".npz")]
        print(f"    {name}: path stem {os.path.basename(entry['path'])[-20:-4]} dataset_id {entry['dataset_id'][-16:]} paired-correctly={ok}")
    missing = sorted(set(expect) - set(reg))
    if missing:
        print(f"    MISSING from the registry: {missing}")


def main() -> int:
    shutil.rmtree(FX, ignore_errors=True)
    reg = json.load(open(os.path.join(R, "datasets.json")))
    a = reg["aapl_2015-2022_lb8"]["path"]
    b = reg["aapl_2015-2022_lb16"]["path"]

    # R1: one run dir holding two datasets (the port race); names chosen so NPZ and meta globs sort differently.
    run1 = os.path.join(FX, "R1", "cells", "c000-x", "run1", "data")
    sa, sb = place(a, run1), place(b, run1)
    print(f"R1 stems: {sa[-16:]} (lb8), {sb[-16:]} (lb16)")
    run(["registry", "--harcot-study", os.path.join(FX, "R1"), "--out", os.path.join(FX, "R1.json")], "R1 two datasets in one run dir")
    check(os.path.join(FX, "R1.json"), {"aapl_2015-2022_lb8": sa, "aapl_2015-2022_lb16": sb})

    # R2: metadata without its NPZ, the only run -> exit 1 and nothing written.
    place(a, os.path.join(FX, "R2", "cells", "c000-x", "run1", "data"), npz=False)
    rc = run(["registry", "--harcot-study", os.path.join(FX, "R2"), "--out", os.path.join(FX, "R2.json")], "R2 metadata, no NPZ")
    print(f"    R2.json written: {os.path.exists(os.path.join(FX, 'R2.json'))}")

    # R3: NPZ under binaries/data/ (the harcot store layout), metadata under data/.
    place(a, os.path.join(FX, "R3", "cells", "c000-x", "run1", "data"), npz=False)
    place(a, os.path.join(FX, "R3", "cells", "c000-x", "run1", "binaries", "data"), meta=False)
    run(["registry", "--harcot-study", os.path.join(FX, "R3"), "--out", os.path.join(FX, "R3.json")], "R3 NPZ in binaries/data, meta in data")
    check(os.path.join(FX, "R3.json"), {"aapl_2015-2022_lb8": sa})

    # R4: dataset A's NPZ under binaries/data/, dataset B's NPZ under data/, both metadata under data/.
    run4 = os.path.join(FX, "R4", "cells", "c000-x", "run1")
    place(a, os.path.join(run4, "data"), npz=False)
    place(a, os.path.join(run4, "binaries", "data"), meta=False)
    place(b, os.path.join(run4, "data"))
    run(["registry", "--harcot-study", os.path.join(FX, "R4"), "--out", os.path.join(FX, "R4.json")], "R4 NPZs split across binaries/data and data")
    check(os.path.join(FX, "R4.json"), {"aapl_2015-2022_lb8": sa, "aapl_2015-2022_lb16": sb})

    # R5: --out exists; nothing found -> exit 1, the existing file untouched.
    out5 = os.path.join(FX, "R5.json")
    shutil.copy2(os.path.join(FX, "R1.json"), out5)
    before = sha(out5)
    os.makedirs(os.path.join(FX, "R5empty", "cells"), exist_ok=True)
    run(["registry", "--harcot-study", os.path.join(FX, "R5empty"), "--out", out5], "R5 empty store into an existing registry")
    print(f"    R5.json unchanged: {sha(out5) == before}")

    # R6: everything found is excluded.
    run(["registry", "--harcot-study", os.path.join(FX, "R1"), "--out", os.path.join(FX, "R6.json"), "--exclude", "aapl_2015-2022_lb8", "aapl_2015-2022_lb16"], "R6 every dataset excluded")
    print(f"    R6.json = {open(os.path.join(FX, 'R6.json')).read().strip()!r}")

    # README: harcot store first, then L1 -> datasets.json; C0 -> datasets_confirmation.json (claimed BYTE).
    out_dev = os.path.join(FX, "datasets.json")
    run(["registry", "--harcot-study", HARCOT, "--out", out_dev], "README registry: harcot store")
    run(["registry", "--harcot-study", L1, "--out", out_dev], "README registry: L1 suite")
    print(f"    datasets.json BYTE-identical to the committed one: {sha(out_dev) == sha(os.path.join(R, 'datasets.json'))}")
    out_conf = os.path.join(FX, "datasets_confirmation.json")
    run(["registry", "--harcot-study", C0, "--out", out_conf, "--exclude", "aapl_2015-2022_lb64"], "README registry: C0 suite")
    print(f"    datasets_confirmation.json BYTE-identical to the committed one: {sha(out_conf) == sha(os.path.join(R, 'datasets_confirmation.json'))}")
    # The reverse order (README: changes path and source_run of the 12 development datasets)
    out_rev = os.path.join(FX, "datasets_reverse.json")
    run(["registry", "--harcot-study", L1, "--out", out_rev], "reverse order: L1 first")
    run(["registry", "--harcot-study", HARCOT, "--out", out_rev], "reverse order: harcot second")
    fwd, rev = json.load(open(out_dev)), json.load(open(out_rev))
    moved = sorted(k for k in fwd if fwd[k]["path"] != rev[k]["path"])
    print(f"    reverse order: {len(moved)} entries with another path; checksums equal for all: {all(fwd[k]['checksum'] == rev[k]['checksum'] for k in fwd)}; npz_sha256 equal for all: {all(fwd[k]['npz_sha256'] == rev[k]['npz_sha256'] for k in fwd)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

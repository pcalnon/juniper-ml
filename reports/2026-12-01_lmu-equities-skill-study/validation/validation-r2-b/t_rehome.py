#!/usr/bin/env python3
"""Round-2 lane b: ``2026-12-01_lmu_equities_rehome.py`` (registry / suite modes) on the real archive and on broken
copies of it, then the README's downstream uses of the rehomed files (null from the rehomed registry, claimed BYTE;
service_tables from a rehomed suite archive, claimed CONTENT-identical).

The binary archive is extracted ONCE into tmp/validation-r2-b/archive/ (tar -xzmf, as the README says); broken
variants are hard-to-confuse copies under tmp/validation-r2-b/fx_rehome/. Run from the worktree root.
"""
from __future__ import annotations

import glob
import json
import os
import shutil
import subprocess
import sys

W = os.getcwd()
B = os.path.join(W, "tmp", "validation-r2-b")
FX = os.path.join(B, "fx_rehome")
ARCH = os.path.join(B, "archive")
TGZ = "/home/pcalnon/Development/python/Juniper/backups/2026-12-01_lmu-equities-skill-study/lmu-equities-skill-study-binaries.tar.gz"
R = os.path.join(W, "reports", "2026-12-01_lmu-equities-skill-study")
RH = os.path.join(W, "util", "ad-hoc", "2026-12-01_lmu_equities_rehome.py")
H = os.path.join(W, "util", "ad-hoc", "2026-12-01_lmu_equities_harness.py")
ST = os.path.join(W, "util", "ad-hoc", "2026-12-01_lmu_equities_service_tables.py")
DEV = "aapl_2015-2022_lb32 aapl_2015-2022_lb64 aapl_2017-2024_lb32 aapl_2017-2024_lb64 megacap5_2015-2022_lb32 megacap5_2015-2022_lb64 megacap5_2017-2024_lb32 megacap5_2017-2024_lb64 sector5_2015-2022_lb32 sector5_2015-2022_lb64 sector5_2017-2024_lb32 sector5_2017-2024_lb64".split()


def run(argv: list[str], label: str) -> int:
    r = subprocess.run(argv, capture_output=True, text=True)
    print(f"--- {label}: exit {r.returncode}")
    for line in (r.stdout + r.stderr).strip().splitlines()[-5:]:
        print(f"    {line[:230]}")
    return r.returncode


def main() -> int:
    if not os.path.isdir(os.path.join(ARCH, "datasets")):
        os.makedirs(ARCH, exist_ok=True)
        subprocess.run(["tar", "-xzmf", TGZ, "-C", ARCH], check=True)
    shutil.rmtree(FX, ignore_errors=True)
    os.makedirs(FX)
    man = os.path.join(R, "binaries_manifest.json")

    # The README flow, both registries.
    run(["python3", RH, "registry", "--archive-root", ARCH, "--manifest", man, "--registry", os.path.join(R, "datasets.json"), "--out", os.path.join(FX, "datasets.rehomed.json")], "registry: datasets.json")
    run(["python3", RH, "registry", "--archive-root", ARCH, "--manifest", man, "--registry", os.path.join(R, "datasets_confirmation.json"), "--out", os.path.join(FX, "datasets_confirmation.rehomed.json")], "registry: datasets_confirmation.json")

    # Broken archive copies: one NPZ missing, one altered (one byte flipped), all else equal.
    reg = json.load(open(os.path.join(R, "datasets.json")))
    broken = os.path.join(FX, "archive_broken")
    shutil.copytree(os.path.join(ARCH, "datasets"), os.path.join(broken, "datasets"))
    gone = f"datasets/aapl_2015-2022_lb8__{os.path.basename(reg['aapl_2015-2022_lb8']['path'])}"
    os.remove(os.path.join(broken, gone))
    altered = os.path.join(broken, f"datasets/aapl_2015-2022_lb16__{os.path.basename(reg['aapl_2015-2022_lb16']['path'])}")
    data = bytearray(open(altered, "rb").read())
    data[-100] ^= 0xFF
    open(altered, "wb").write(bytes(data))
    out_b = os.path.join(FX, "broken.rehomed.json")
    run(["python3", RH, "registry", "--archive-root", broken, "--manifest", man, "--registry", os.path.join(R, "datasets.json"), "--out", out_b], "registry: one NPZ missing, one altered")
    print(f"    output written despite the problems: {os.path.exists(out_b)}")

    # A registry whose entry points at a file name the manifest does not hold.
    reg2 = json.loads(json.dumps(reg))
    reg2["aapl_2015-2022_lb8"]["path"] = reg2["aapl_2015-2022_lb8"]["path"].replace(".npz", "-renamed.npz")
    p2 = os.path.join(FX, "registry_renamed.json")
    json.dump(reg2, open(p2, "w"))
    run(["python3", RH, "registry", "--archive-root", ARCH, "--manifest", man, "--registry", p2, "--out", os.path.join(FX, "renamed.rehomed.json")], "registry: an entry the manifest does not hold")

    # null from the rehomed registry (handoff: byte-identical to null_reference_dev.json).
    nul = os.path.join(FX, "null_reference_dev.json")
    run(["bash", os.path.join(B, "pyharness.bash"), H, "null", "--registry", os.path.join(FX, "datasets.rehomed.json"), "--datasets", *DEV, "--out", nul], "null from the rehomed registry")
    print(f"    BYTE-identical to results/null_reference_dev.json: {open(nul, 'rb').read() == open(os.path.join(R, 'results', 'null_reference_dev.json'), 'rb').read()}")

    # Suite mode, every archived suite; then service_tables on the rehomed C3 / C1-rerun / L1 archives.
    for tgz in sorted(glob.glob(os.path.join(R, "service", "suites", "*", "cells.tar.gz"))):
        sid = os.path.basename(os.path.dirname(tgz))
        cells = os.path.join(FX, "cells", sid)
        os.makedirs(cells)
        subprocess.run(["tar", "-xzf", tgz, "-C", cells], check=True)
        run(["python3", RH, "suite", "--cells-root", os.path.join(cells, "cells"), "--suite-registry", os.path.join(R, "service", "suites", sid, "registry.jsonl"), "--out", os.path.join(cells, "registry.jsonl")], f"suite: {sid}")
    harcot = "/home/pcalnon/Development/python/Juniper/juniper-harcot/reports/studies/first-readout-sweep-20261118T010315Z"
    cmp = os.path.join(B, "compare_service_tables.py")
    for sid, table, extra in (
        ("lmu-equities-c3-confirmation-2019-2026-20261202T013704Z", "c3_confirmation_service_tables", ["--compare-harness", os.path.join(R, "results", "g06_confirmation.jsonl.gz"), "--registry", os.path.join(R, "datasets_confirmation.json")]),
        ("lmu-equities-c1-confirmation-2015-2022-20261202T014235Z", "c1_confirmation_service_tables", ["--compare-harness", os.path.join(R, "results", "g06_confirmation.jsonl.gz"), "--registry", os.path.join(R, "datasets_confirmation.json")]),
        ("lmu-equities-l1-lookback-datasets-20261202T003343Z", "l1_service_tables", ["--harcot-study", harcot]),
    ):
        out = os.path.join(FX, f"{table}.from_archive.json")
        run(["python3", ST, "--suite", os.path.join(FX, "cells", sid), *extra, "--out", out], f"service_tables from the rehomed archive: {sid}")
        run(["python3", cmp, out, os.path.join(R, "service", f"{table}.json")], f"compare with the committed {table}.json")

    # Suite mode with one run dir missing, and with an empty registry.
    sid = "lmu-equities-c3-confirmation-2019-2026-20261202T013704Z"
    victim = sorted(glob.glob(os.path.join(FX, "cells", sid, "cells", "*", "*")))[0]
    shutil.rmtree(victim)
    run(["python3", RH, "suite", "--cells-root", os.path.join(FX, "cells", sid, "cells"), "--suite-registry", os.path.join(R, "service", "suites", sid, "registry.jsonl"), "--out", os.path.join(FX, "c3_missing_run.registry.jsonl")], "suite: one run dir removed")
    empty = os.path.join(FX, "empty_registry.jsonl")
    open(empty, "w").close()
    run(["python3", RH, "suite", "--cells-root", os.path.join(FX, "cells", sid, "cells"), "--suite-registry", empty, "--out", os.path.join(FX, "empty.registry.jsonl")], "suite: empty registry")
    return 0


if __name__ == "__main__":
    sys.exit(main())

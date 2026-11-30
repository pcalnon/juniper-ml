#!/usr/bin/env python3
"""
Run tests/test_ci_host_tooling_macos.py on a clone with both halves of the macOS change, each half alone, and neither.

Project: juniper-ml
Sub-Project: ad-hoc tooling (Cursor flood-4 disposition, session 20)
Author: Paul Calnon
Created: 2026-11-30
Status: ad-hoc -- measured that the gate binds ci.yml's HOST_TOOLING_SUITES and the test's SUITES together
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-30_flood4_s20_build_small_prs.py; ruling 52 in section 8 of
         notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md ("Add the suite to macOS")

Uses the clone at tmp/flood4/session20/fix/ml-clone and the copies in tmp/flood4/session20/fix/macos/{base,final}; restores the
clone's two files from base/ afterwards. Measured 2026-11-30: both 18 passed; only ci.yml 1 failed; only SUITES 2 failed
(one a subtest); neither 18 passed. Usage: python3 util/ad-hoc/2026-11-30_flood4_s20_macos_gate_controls.py
"""
import shutil
import subprocess
import sys
from pathlib import Path

S = Path(__file__).resolve().parents[2]  # the worktree root (util/ad-hoc/<this file>)
M = S / "tmp/flood4/session20/fix/macos"
CLONE = S / "tmp/flood4/session20/fix/ml-clone"
CI = "." + "github/workflows/ci.yml"
TEST = "tests/test_ci_host_tooling_macos.py"


def place(ci_from: str, test_from: str) -> None:
    shutil.copyfile(M / ci_from / CI, CLONE / CI)
    shutil.copyfile(M / test_from / TEST, CLONE / TEST)


def run(argv: list[str]) -> str:
    r = subprocess.run(argv, cwd=CLONE, capture_output=True, text=True, timeout=600)
    tail = [l for l in (r.stdout + r.stderr).splitlines() if l.strip()][-3:]
    return f"rc={r.returncode} | " + " | ".join(tail)


cases = [("both changed", "final", "final"), ("only ci.yml changed", "final", "base"), ("only SUITES changed", "base", "final"), ("neither (main)", "base", "base")]
try:
    for name, ci_from, test_from in cases:
        place(ci_from, test_from)
        print(f"{name:22s}: " + run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-o", "addopts=", TEST]))
    place("final", "final")
    print(f"{'bounds suite':22s}: " + run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-o", "addopts=", "tests/test_host_state_gate_boundaries.py"]))
finally:
    place("base", "base")
    same = (CLONE / CI).read_bytes() == (M / "base" / CI).read_bytes() and (CLONE / TEST).read_bytes() == (M / "base" / TEST).read_bytes()
    print("clone restored to base copies:", same)

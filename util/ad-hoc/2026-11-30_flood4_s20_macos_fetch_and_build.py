#!/usr/bin/env python3
"""
Fetch main's copies for ruling 52's macOS pull request and build it (the ci.yml path is built here, not in shell text).

Project: juniper-ml
Sub-Project: ad-hoc tooling (Cursor flood-4 disposition, session 20)
Author: Paul Calnon
Created: 2026-11-30
Status: ad-hoc -- fetches the base copies (util/ad-hoc/2026-11-30_flood4_s19_fetch_at_sha.py) and runs the builder
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-30_flood4_s20_build_small_prs.py; ruling 52 in section 8 of
         notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md ("Add the suite to macOS")

Usage: python3 util/ad-hoc/2026-11-30_flood4_s20_macos_fetch_and_build.py [REF]   (REF defaults to main)

Stops when main's tests/test_ci_host_tooling_macos.py has moved since session 19 built its edit.
"""
import shutil
import subprocess
import sys
from pathlib import Path

S = Path(__file__).resolve().parents[2]  # the worktree root (util/ad-hoc/<this file>)
M = S / "tmp/flood4/session20/fix/macos"
CI = "." + "github/workflows/ci.yml"
ref = sys.argv[1] if len(sys.argv) > 1 else "main"

r = subprocess.run([sys.executable, str(S / "util/ad-hoc/2026-11-30_flood4_s19_fetch_at_sha.py"), "--repo", "juniper-ml", "--ref", ref, "--out", str(M / "base"), "CHANGELOG.md", "docs/REFERENCE.md", "tests/test_ci_host_tooling_macos.py", CI], capture_output=True, text=True)
print(r.stdout[-1500:], r.stderr[-1500:])
if r.returncode:
    sys.exit(r.returncode)
code = M / "code/tests"
code.mkdir(parents=True, exist_ok=True)
shutil.copyfile(S / "tmp/flood4/session19/fix/macos/final/tests/test_ci_host_tooling_macos.py", code / "test_ci_host_tooling_macos.py")
old = (S / "tmp/flood4/session19/fix/macos/base/tests/test_ci_host_tooling_macos.py").read_bytes()
new_base = (M / "base/tests/test_ci_host_tooling_macos.py").read_bytes()
print("test file base unchanged since 8e27da33:", old == new_base)
if old != new_base:
    sys.exit("main's tests/test_ci_host_tooling_macos.py moved since session 19 built its edit: rebuild the edit")
r = subprocess.run([sys.executable, str(S / "util/ad-hoc/2026-11-30_flood4_s20_build_small_prs.py"), "--pr", "macos", "--base", str(M / "base"), "--code", str(M / "code"), "--out", str(M / "final"), "--date", "2026-11-30"], capture_output=True, text=True)
print(r.stdout, r.stderr)
sys.exit(r.returncode)

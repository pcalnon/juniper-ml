#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 14, Lane 16P-R14A (replay and re-derivation of round 13's pass, records, probes, the G5 tool's three new refusals and the archive of round 12's rebuild check) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p01_replay.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R14A p01: replay round 13's pass on cc2bd0ba's copies of its 7 files and compare with c5bb0300's.

Builds replay/ under this lane's scratch directory from ext/cc2bd0ba (an extraction of `git archive cc2bd0ba`),
runs the pass (extracted from c5bb0300 as pass_r13.py) with --check and then for real from replay/'s root, and
compares each result byte for byte with ext/c5bb0300's copy. Also reports, for each of the 7 files, whether
cc2bd0ba's and c5bb0300's copies differ at all (the pass must reproduce every change there).
"""

import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE / "ext" / "cc2bd0ba"
FROZEN = HERE / "ext" / "c5bb0300"
REPLAY = HERE / "replay"
PASS = HERE / "pass_r13.py"

FILES = [
    "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md",
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-26_canopy-phase16-round10-next.md",
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-27_canopy-phase16-round12-reports-in-pass-next.md",
    "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()[:16]


def main():
    if REPLAY.exists():
        shutil.rmtree(REPLAY)
    for f in FILES:
        dst = REPLAY / f
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(BASE / f, dst)
    for args in (["--check"], ["--check"], []):
        r = subprocess.run([sys.executable, "-B", str(PASS)] + args, cwd=REPLAY, capture_output=True, text=True)
        print("run", args, "rc", r.returncode, "stdout:", r.stdout.strip(), "stderr:", r.stderr.strip()[:300])
    ok = 0
    for f in FILES:
        same = (REPLAY / f).read_bytes() == (FROZEN / f).read_bytes()
        changed = (BASE / f).read_bytes() != (FROZEN / f).read_bytes()
        ok += same
        print(f"{'IDENTICAL' if same else 'DIFFERS  '} changed-in-freeze={changed} {sha(REPLAY / f)} {sha(FROZEN / f)} {f}")
    print(f"{ok} of {len(FILES)} identical")
    # Second run must refuse (each old string is gone), proving the pass is not silently idempotent.
    r = subprocess.run([sys.executable, "-B", str(PASS), "--check"], cwd=REPLAY, capture_output=True, text=True)
    print("re-check after pass: rc", r.returncode, (r.stdout + r.stderr).strip()[:200])


if __name__ == "__main__":
    main()

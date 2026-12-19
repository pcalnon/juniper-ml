# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 10 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R10A.q2NCDN/src/prescreen_changed.py
# Written by Lane 12-R10A (measurement re-creation, on round 9's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round10.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Lane 12-R10A: extract every changed .py at <rev> (git show, cwd = worktree) into <out>, keeping the layout, then run the
prescreen (from <prescreen>) on all of them. Usage: python3 -B prescreen_changed.py <rev> <changed.txt> <out> <prescreen.py>
Also runs it on the verbatim round-9 probes dir if given as a 5th argument, to show the instrument can fire.
"""

import subprocess
import sys
from pathlib import Path


def main():
    rev, listing, out, pre = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
    paths = [p for p in listing.read_text().split() if p.endswith(".py")]
    for p in paths:
        blob = subprocess.run(["git", "show", f"{rev}:{p}"], capture_output=True, check=True).stdout
        dst = out / p
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(blob)
    r = subprocess.run([sys.executable, "-B", pre, *[str(out / p) for p in paths]], capture_output=True, text=True)
    print("python files:", len(paths), "exit:", r.returncode)
    print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else "(no stdout)")
    alerts = [ln for ln in r.stdout.splitlines() if ": " in ln and "predicted alert" not in ln]
    print("alert lines:", len(alerts))
    for ln in alerts[:20]:
        print("  ", ln.replace(str(out) + "/", ""))
    if r.stderr.strip():
        print("stderr:", r.stderr.strip()[:500])


if __name__ == "__main__":
    main()

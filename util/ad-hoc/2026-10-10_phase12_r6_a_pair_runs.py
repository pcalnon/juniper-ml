# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 6 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R6A.EYWGbA/scripts/pair_runs.py
# Written by Lane 12-R6A (measurement re-creation, on round 5's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round6.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Lane 12-R6A: run each CodeQL-edited round-5 probe, verbatim and fixed, on the same inputs; compare stdout,
stderr, exit code and (for r5_b_extract, which writes beside itself) the files written."""
import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

S = Path(__file__).resolve().parent.parent
env = dict(os.environ, TMPDIR=str(S), PYTHONHASHSEED="0")
V, F = S / "verbatim_r5", S / "rebuild/util/ad-hoc"
EV = S / "ev"
CASES = {
    "2026-10-10_phase12_r5_a_cadence.py": [str(EV / "fmc.json"), str(EV / "fmc_demo_merge.json"), str(EV / "fmc_demo_parent.json")],
    "2026-10-10_phase12_r5_b_peek_census.py": ["f058-census-demo-training-merge-25c5c887.json", "f058-census-demo-training-parent-4f69524b.json"],
    "2026-10-10_phase12_r5_b_extract.py": [],
}
for name, args in CASES.items():
    res = []
    for tag, src in (("verbatim", V / name), ("fixed", F / name)):
        d = S / "pairs" / tag / name.replace(".py", "")
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True)
        shutil.copy2(src, d / name)
        r = subprocess.run([sys.executable, "-I", "-B", str(d / name), *args], cwd=str(d), capture_output=True, env=env)
        written = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()[:16] for p in sorted(d.iterdir()) if p.name != name}
        res.append((r.returncode, r.stdout.replace(str(d).encode(), b"<D>"), r.stderr.replace(str(d).encode(), b"<D>"), written))
        print(f"{name} [{tag}] rc={r.returncode} stdout={len(r.stdout)}B stderr={len(r.stderr)}B written={len(written)}")
    (a, b) = res
    print("   SAME rc/stdout/stderr/written:", a[0] == b[0], a[1] == b[1], a[2] == b[2], a[3] == b[3])
    if a[1] != b[1]:
        print("   stdout differs; first 300B each:", a[1][:300], b[1][:300])
    if a[2]:
        print("   stderr (verbatim):", a[2][:300])

# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 2 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R2A.LFK2b7/bin/run_trace_all.py
# Written by Lane 12-R2A (measurement re-creation, on round 1's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round2.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Run the release trace (report and --self-test) and the replay (quick args) from a tree on every census v2 transcript.

usage: python3 -B run_trace_all.py <tree root> <outdir>
Writes each tool's full stdout+stderr to <outdir>/<n>_<tool>.txt and prints exit codes and key lines.
"""
import json
import subprocess
import sys
from pathlib import Path

root = Path(sys.argv[1]).resolve()
outdir = Path(sys.argv[2]).resolve()
outdir.mkdir(parents=True, exist_ok=True)
TRACE = root / "util/ad-hoc/2026-10-05_f058_census_v2_release_trace.py"
REPLAY = root / "util/ad-hoc/2026-10-05_f058_watchdog_alias_replay.py"
QUICK = ["--periods", "5000", "--step", "100", "--seeds", "2"]
ts = []
for p in sorted((root / "reports/e2e-canopy-2026-09-02").rglob("*.json")):
    try:
        d = json.loads(p.read_text())
    except Exception:
        continue
    if isinstance(d, dict) and isinstance(d.get("raw"), dict) and {"req", "lane", "fires"} <= set(d["raw"]):
        ts.append(p)
for k, p in enumerate(ts):
    rel = p.relative_to(root)
    res = {}
    for tool, cmd in (
        ("trace", [sys.executable, "-B", str(TRACE), str(p)]),
        ("selftest", [sys.executable, "-B", str(TRACE), str(p), "--self-test"]),
        ("replay", [sys.executable, "-B", str(REPLAY), str(p), *QUICK]),
    ):
        r = subprocess.run(cmd, capture_output=True, text=True, cwd=str(root))
        (outdir / f"{k:02d}_{tool}.txt").write_text(f"$ {' '.join(cmd)}\n{r.stdout}\n--stderr--\n{r.stderr}")
        res[tool] = r
    po = [l for l in res["trace"].stdout.splitlines() if l.startswith("lane, push-order walk") or l.startswith("!!")]
    st = [l for l in res["selftest"].stdout.splitlines() if l.startswith("self-test") or "SELF-TEST" in l]
    print(f"[{k:02d}] {rel}: trace exit {res['trace'].returncode}, self-test exit {res['selftest'].returncode}, replay(quick) exit {res['replay'].returncode}")
    for l in po:
        print("     ", l)
    for l in st:
        print("     ", l[:220])
    if res["trace"].stderr.strip():
        print("      trace stderr:", res["trace"].stderr.strip()[-300:])
    if res["replay"].stderr.strip():
        print("      replay stderr:", res["replay"].stderr.strip()[-300:])

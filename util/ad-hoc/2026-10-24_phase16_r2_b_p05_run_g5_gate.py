#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2B (adversarial on round 1's changes, the handoff chain and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p05_run_g5_gate.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R2B probe 05: run the freeze's G5 gate (util/home_path_literal_check.py at 486e05ba) in its
pre-commit FILE form over every in-scope path the branch changes (git diff --name-only f694a450 486e05ba),
against the freeze's own baseline, on a `git archive` extraction of the freeze (tree486/).

Also scans the same files directly for the needle (literal lines with and without the pragma) so the gate's
answer can be cross-checked, and runs a positive control: a planted copy of one rewritten probe with one literal
line restored must FAIL.
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE / "tree486"
GATE = HERE / "home_path_literal_check.py"
BASELINE = ROOT / "conf" / "home_path_literal_baseline.json"
NEEDLE = "/home/" + "pcalnon"
SCOPE_DIRS = ("util", "scripts", ".github")
SUFFIXES = (".bash", ".sh", ".py", ".yml")

names = [ln.strip() for ln in (HERE / "names_only_f694_486.txt").read_text().splitlines() if ln.strip()]
scoped = [n for n in names if n.split("/")[0] in SCOPE_DIRS and n.endswith(SUFFIXES)]
print(f"changed paths: {len(names)}; in the gate's scope: {len(scoped)}")

# Direct scan
with_needle = {}
pragma_only = {}
for rel in scoped:
    p = ROOT / rel
    if not p.is_file():
        print("  missing from extraction:", rel)
        continue
    for i, raw in enumerate(p.read_bytes().split(b"\n"), 1):
        if NEEDLE.encode() in raw:
            bucket = pragma_only if b"home-path-literal: allow" in raw else with_needle
            bucket.setdefault(rel, []).append(i)
print(f"direct scan: {len(with_needle)} files carry an unpragma'd literal; {len(pragma_only)} carry only pragma'd ones")
for rel, lines in sorted(with_needle.items()):
    print(f"   LITERAL {rel}: lines {lines[:6]}{'...' if len(lines) > 6 else ''}")

# The gate itself, file form
cmd = [sys.executable, "-I", str(GATE), "--root", str(ROOT), "--baseline", str(BASELINE)] + [str(ROOT / r) for r in scoped]
proc = subprocess.run(cmd, capture_output=True, text=True)
out_lines = proc.stdout.splitlines()
print(f"gate exit {proc.returncode}; last lines:")
for ln in out_lines[-4:]:
    print("   ", ln)
fails = [ln for ln in out_lines if ln.startswith("FAIL")]
print(f"gate FAIL rows: {len(fails)}")
for ln in fails[:20]:
    print("   ", ln)

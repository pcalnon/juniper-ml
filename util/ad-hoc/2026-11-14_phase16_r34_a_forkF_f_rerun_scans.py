#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF/f_rerun_scans.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F (Lane 16P-R34A): rerun three of the gate script's read-only scans on an extracted copy of a commit's tree,
from scratch copies of the tools, with the tree as the working directory:
  1. the CodeQL prescreen (util/ad-hoc/2026-10-05_codeql_python_prescreen.py) on the PR's Python files;
  2. the email and secret scan (util/ad-hoc/2026-10-26_phase16_orchestrator_email_secret_scan.py) on the PR's paths;
  3. the marker scan (tmp/phase16-round34/o/r34_marker_scan.py) on the pass's changed files under prompts/ and
     reports/, with the detect_private_key.py that pre-commit cached (read-only).
Each tool only reads in these modes. Outputs go to files beside this script; only summary lines are printed (the scans'
listings name a file and a line, never the matched text beyond a six-character prefix, which the tool itself cuts).

usage: f_rerun_scans.py <extracted tree> <PR path list> <marker path list> <detect_private_key.py> <tag>
"""
import subprocess  # nosec B404 - runs tool copies with fixed argv
import sys
from pathlib import Path

tree, pr_paths, marker_paths, dpk, tag = sys.argv[1:6]
here = Path(__file__).resolve().parent
paths = [p for p in Path(pr_paths).read_text(encoding="utf-8").split("\n") if p]
py = [p for p in paths if p.endswith(".py")]


def run(label, argv):
    proc = subprocess.run([sys.executable, "-B", *argv], cwd=tree, capture_output=True, text=True, check=False)  # nosec B603
    out = here / f"rerun_{label}_{tag}.txt"
    out.write_text(proc.stdout + ("\nSTDERR:\n" + proc.stderr if proc.stderr.strip() else ""), encoding="utf-8")
    lines = proc.stdout.splitlines()
    return proc.returncode, lines


code, lines = run("prescreen", [str(here / "tool_copies" / "prescreen.py"), *py])
print(f"prescreen exit {code}: {lines[-1] if lines else ''} ({len(py)} files given)")
code, lines = run("email_secret", [str(here / "tool_copies" / "email_secret_scan.py"), str(Path(pr_paths).resolve())])
print(f"email/secret exit {code}: {lines[0] if lines else ''}")
code, lines = run("marker", [str(here / "tool_copies" / "marker_scan.py"), dpk, str(Path(marker_paths).resolve())])
print(f"marker exit {code}: {lines[0] if lines else ''}")

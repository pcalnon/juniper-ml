# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-B (adversarial: what the port adds, and how it fits main) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'probe_run_trace.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-B probe: run the archived release trace (copied from 3050eaec into this scratch dir) on each
of the eleven census v2 transcripts, once plain and once with --self-test, and print the push-order line,
the exit codes and the self-test case verdicts. Runs each in a subprocess with -I from this directory."""
import pathlib
import re
import subprocess
import sys

here = pathlib.Path(__file__).resolve().parent
trace = here / "2026-10-05_f058_census_v2_release_trace.py"
tx = sorted((here / "tx").glob("t*.json"))
for t in tx:
    r = subprocess.run([sys.executable, "-I", str(trace), str(t)], capture_output=True, text=True, timeout=600)
    po = [ln for ln in r.stdout.splitlines() if "push-order walk" in ln or "PUSH-ORDER DIFFERENCE" in ln]
    s = subprocess.run([sys.executable, "-I", str(trace), str(t), "--self-test"], capture_output=True, text=True, timeout=1200)
    cases = [ln for ln in s.stdout.splitlines() if ln.startswith("self-test (")]
    verdicts = []
    for ln in cases:
        m = re.match(r"self-test \((\w)\)", ln)
        ok = ln.rstrip().endswith("True")
        verdicts.append(f"{m.group(1) if m else '?'}:{'P' if ok else 'F'}")
    tail = [ln for ln in s.stdout.splitlines()[-3:]]
    print(f"== {t.name}: report exit {r.returncode}; self-test exit {s.returncode}")
    for ln in po:
        print("   ", ln[:260])
    print("    self-test cases:", " ".join(verdicts))
    for ln in tail:
        print("    tail:", ln[:220])
    if r.stderr.strip():
        print("    report stderr:", r.stderr.strip()[-300:])
    if s.stderr.strip():
        print("    self-test stderr:", s.stderr.strip()[-300:])

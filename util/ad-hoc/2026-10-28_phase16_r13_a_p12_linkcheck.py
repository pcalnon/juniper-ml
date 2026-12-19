#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 13, Lane 16P-R13A (replay and re-derivation of round 12's pass, records, probes, the G5 tool's ast change and p06's fix) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p12_linkcheck.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R13A probe 12: the link check on clean extractions of 4dcd0cd7 and cc2bd0ba.

Extracts full_4d.tar and full_cc2.tar (git archive outputs) into full4d/ and fullcc2/, then runs, from each tree's
root, the tree's own juniper-doc-tools with the pre-commit hook's arguments plus ``--exclude tmp`` (as rounds 10 to 12
ran it), and prints the "Scanning N" and "All links valid across N files" lines and the return code.
"""

import os
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARGS = ["--exclude", "templates", "--exclude", "history", "--exclude", "legacy", "--exclude", "pull_requests", "--exclude", "releases", "--exclude", "analysis", "--exclude", "fixes", "--exclude", "development", "--exclude", "CHANGELOG.md", "--cross-repo", "skip", "--exclude", "tmp"]
for tar, d in (("full_4d.tar", "full4d"), ("full_cc2.tar", "fullcc2")):
    root = HERE / d
    if not root.exists():
        root.mkdir()
        with tarfile.open(HERE / tar) as tf:
            tf.extractall(root, filter="data")
    env = dict(os.environ)
    env["PYTHONPATH"] = str(root / "juniper-doc-tools")
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    r = subprocess.run([sys.executable, "-B", "-m", "juniper_doc_tools", *ARGS], cwd=root, env=env, capture_output=True, text=True, timeout=900)
    keep = [ln for ln in r.stdout.splitlines() if "Scanning" in ln or "All links valid" in ln or "PASSED" in ln or "FAILED" in ln or "broken" in ln.lower()]
    print(d, "rc", r.returncode, keep[:6], r.stderr.strip()[-200:])
shutil.rmtree(HERE / "full4d" / "__pycache__", ignore_errors=True)

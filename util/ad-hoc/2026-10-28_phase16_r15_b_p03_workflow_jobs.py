#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 15, Lane 16P-R15B (adversarial on round 14's changes: the baseline last under the armed auto-merge, the drivers' defaults, the trio's log copy, the ageing of the system temp directory, a restarted leg's log) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p03_workflow_jobs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R15B probe p03: map main's 17 required contexts to the workflow jobs at #2360's head, and print each job's run steps.

Reads mt/wf_96c5.txt (oid path) and mt/wf_96c5.bin (cat-file --batch dump). Prints, for each workflow file, its
`on:` triggers and each job's key and name; then, for the jobs whose names are required contexts, the `run:` lines.
Writes the extracted workflow files under mt/wf_96c5/ for reading. No network, no git.
"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from catbatch import read_batch  # noqa: E402

REQUIRED = [
    "Documentation Links",
    "Dependency Documentation",
    "Release-Train Archive Guard",
    "Build and Validate Package",
    "Quality Gate",
    "Analyze (python)",
    "Security Scan",
    "Pre-commit (Python 3.12)",
    "Pre-commit (Python 3.13)",
    "Pre-commit (Python 3.14)",
    "Regression Tests (Python 3.12)",
    "Regression Tests (Python 3.13)",
    "Regression Tests (Python 3.14)",
    "Claude.yml Access Audit",
    "Sequence Safety",
    "Memory Budget",
    "Guard PR base branch",
]


def main():
    blobs = read_batch(HERE / "mt" / "wf_96c5.bin")
    outdir = HERE / "mt" / "wf_96c5"
    outdir.mkdir(exist_ok=True)
    for line in (HERE / "mt" / "wf_96c5.txt").read_text().splitlines():
        oid, path = line.split(" ", 1)
        text = blobs[oid].decode("utf-8", "replace")
        (outdir / Path(path).name).write_text(text)
        names = re.findall(r"^  ([A-Za-z0-9_-]+):\n(?:    .*\n)*?    name: (.+)$", text, re.M)
        on = re.search(r"^on:\s*\n((?:  .*\n|\s*\n)+)", text, re.M)
        trig = sorted(set(re.findall(r"^  ([a-z_]+):", on.group(1), re.M))) if on else []
        print(f"{Path(path).name}: on={trig}")
        for key, name in names:
            flag = "REQUIRED" if any(name.strip().strip("'\"").startswith(r.split(" (")[0]) for r in REQUIRED) else ""
            print(f"    job {key}: {name.strip()} {flag}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

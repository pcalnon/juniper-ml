#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 13, Lane 16P-R13A (replay and re-derivation of round 12's pass, records, probes, the G5 tool's ast change and p06's fix) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p02_job_log_image.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R13A probe 2: from a downloaded job log, print only the runner image lines and the tmpfs refusal count.

Prints nothing else of the log (it may hold an email address). Usage: p02_job_log_image.py <log.txt>
"""

import re
import sys

with open(sys.argv[1], encoding="utf-8", errors="replace") as fh:
    text = fh.read().splitlines()
for ln in text:
    body = re.sub(r"^\S+Z\s", "", ln)
    if re.match(r"^\s*(Image|Version|Included Software|Image Release):", body):
        print("IMG:", body.strip()[:160])
print("tmpfs refusals:", sum(1 for ln in text if "is tmpfs (RAM-backed)" in ln))
fails = [re.sub(r"^\S+Z\s", "", ln).strip()[:120] for ln in text if re.search(r"FAILED \(failures=\d+", ln)]
print("FAILED lines:", fails[:5])

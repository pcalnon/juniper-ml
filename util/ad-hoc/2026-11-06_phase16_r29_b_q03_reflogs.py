#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29B (adversarial on round 28's changes: O13 and C6 with v1.15.12 merged and the plan's arc told, h1025's step 7, round 27's and round 26's records as corrected, the nine pulls, the banners, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'q03_reflogs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Read .git/logs/HEAD and .git/logs/refs/remotes/origin/main of each repository directly under Juniper/
as files (no git), and print, for entries at or after a UTC cutoff, the repository, the log, old and new sha
(8 chars), the UTC time and the message's first words. The identity part of each entry (name and email) is
never printed: only the two shas, the epoch seconds and the message after the tab are parsed out.
"""
import datetime as dt
import sys
from pathlib import Path

ROOT = Path.home() / "Development" / "python" / "Juniper"
CUTOFF = sys.argv[1] if len(sys.argv) > 1 else "2026-11-06T00:00:00"
cut = dt.datetime.fromisoformat(CUTOFF).replace(tzinfo=dt.timezone.utc).timestamp()
NWORDS = int(sys.argv[2]) if len(sys.argv) > 2 else 6


def parse(line):
    # format: <old> <new> <ident> <epoch> <tz>\t<message>
    if "\t" in line:
        head, msg = line.split("\t", 1)
    else:
        head, msg = line, ""
    parts = head.split(" ")
    old, new = parts[0], parts[1]
    # epoch and tz are the last two space-separated fields of head
    epoch = int(parts[-2])
    return old, new, epoch, msg.strip()


for repo in sorted(p for p in ROOT.iterdir() if (p / ".git").is_dir()):
    for rel in ("logs/HEAD", "logs/refs/remotes/origin/main"):
        f = repo / ".git" / rel
        if not f.is_file():
            continue
        for ln in f.read_text(errors="replace").splitlines():
            if not ln.strip():
                continue
            try:
                old, new, epoch, msg = parse(ln)
            except (ValueError, IndexError):
                continue
            if epoch < cut:
                continue
            t = dt.datetime.fromtimestamp(epoch, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            words = " ".join(msg.split()[:NWORDS])
            print(f"{repo.name:24s} {('HEAD' if rel == 'logs/HEAD' else 'origin/main'):11s} {t} {old[:8]} -> {new[:8]}  {words}")

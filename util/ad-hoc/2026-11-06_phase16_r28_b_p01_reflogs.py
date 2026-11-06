#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 28, Lane 16P-R28B (adversarial on round 27's changes: O13 and C6 with the owner's answer of 2026-11-06, round 26's record as corrected, item 29's .sha time, the G5 account at 97, the banners, the records, the pre-freeze HEAD move and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p01_reflogs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R28B probe p01: read the HEAD and origin/main reflogs of every repository directly under
Juniper/ as FILES (no git), printing only each entry's old and new sha (8 chars), its UTC time and the
first words of its message. Never prints the identity fields (name, email) of a reflog line.

Usage: python3 -I p01_reflogs.py <since-epoch> [<until-epoch>]
"""
import datetime as dt
import sys
from pathlib import Path

ROOT = Path.home() / "Development" / "python" / "Juniper"


def entries(path):
    out = []
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return out
    for line in text.splitlines():
        if "\t" not in line:
            continue
        head, msg = line.split("\t", 1)
        parts = head.split(" ")
        if len(parts) < 4:
            continue
        old, new = parts[0], parts[1]
        # the last two fields are the epoch and the tz offset; the identity sits between
        try:
            epoch = int(parts[-2])
        except ValueError:
            continue
        out.append((epoch, old[:8], new[:8], " ".join(msg.split()[:6])[:90]))
    return out


def main():
    since = int(sys.argv[1])
    until = int(sys.argv[2]) if len(sys.argv) > 2 else 2**40
    repos = sorted(p for p in ROOT.iterdir() if (p / ".git").is_dir())
    for repo in repos:
        for rel in (".git/logs/HEAD", ".git/logs/refs/remotes/origin/main"):
            f = repo / rel
            rows = [e for e in entries(f) if since <= e[0] <= until]
            for epoch, old, new, msg in rows:
                t = dt.datetime.fromtimestamp(epoch, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                kind = "HEAD" if rel.endswith("HEAD") else "origin/main"
                print(f"{repo.name:24s} {kind:11s} {t} {old} -> {new}  {msg}")
    print("repos read:", len(repos), [r.name for r in repos])


if __name__ == "__main__":
    main()

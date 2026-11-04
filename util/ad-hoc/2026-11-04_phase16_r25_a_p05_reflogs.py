#!/usr/bin/env python3
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-04: Phase 16 review, round 25, Lane 16P-R25A (replay and re-derivation of round 24's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p05_reflogs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R25A probe 05: read the eleven primaries' .git/logs/HEAD and .git/logs/refs/remotes/origin/main as files
and print, for every entry from a start date, only its old and new sha (8), its UTC time and its message's first
words. No name or email is printed (the identity field between the shas and the timestamp is skipped).
Usage: python3 p05_reflogs.py <start YYYY-MM-DD> [<end YYYY-MM-DD>]"""
import datetime as dt
import sys
from pathlib import Path

ROOT = Path.home() / "Development/python/Juniper"
start = dt.datetime.fromisoformat(sys.argv[1]).replace(tzinfo=dt.timezone.utc)
end = dt.datetime.fromisoformat(sys.argv[2]).replace(tzinfo=dt.timezone.utc) if len(sys.argv) > 2 else None
repos = sorted(p.parent.name for p in ROOT.glob("*/.git") if p.is_dir())
print(f"{len(repos)} primaries: {', '.join(repos)}")
for repo in repos:
    for rel in ("logs/HEAD", "logs/refs/remotes/origin/main"):
        f = ROOT / repo / ".git" / rel
        if not f.exists():
            print(f"{repo} {rel}: absent")
            continue
        for line in f.read_text(encoding="utf-8", errors="replace").splitlines():
            head, _, msg = line.partition("\t")
            parts = head.split()
            if len(parts) < 4:
                continue
            old, new, ts, tz = parts[0], parts[1], parts[-2], parts[-1]
            try:
                t = dt.datetime.fromtimestamp(int(ts), dt.timezone.utc)
            except ValueError:
                continue
            if t < start or (end and t >= end):
                continue
            words = " ".join(msg.split()[:7])
            print(f"{repo:22s} {rel.split('/')[-1]:5s} {t:%Y-%m-%d %H:%M:%S}Z {old[:8]} -> {new[:8]} | {words}")

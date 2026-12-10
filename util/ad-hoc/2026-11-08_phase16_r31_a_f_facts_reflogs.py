#!/usr/bin/env python3
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_facts/reflogs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Read each primary's .git/logs/HEAD and .git/logs/refs/remotes/origin/main AS FILES (no git), and print, for each
entry at or after a start time (UTC), only the old and new sha (8 chars), the UTC time and the message's first words.
Never prints the identity fields."""
import datetime as dt
import os
import sys
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

ROOT = str(Path.home()) + "/Development/python/Juniper"
REPOS = ["juniper-canopy", "juniper-cascor", "juniper-cascor-client", "juniper-cascor-worker", "juniper-data",
         "juniper-data-client", "juniper-deploy", "juniper-k8s", "juniper-ml", "juniper-recurrence", "juniper-slacker"]
start = dt.datetime.fromisoformat(sys.argv[1]).replace(tzinfo=dt.timezone.utc)
end = dt.datetime.fromisoformat(sys.argv[2]).replace(tzinfo=dt.timezone.utc) if len(sys.argv) > 2 else None

for which in ("HEAD", "refs/remotes/origin/main"):
    print(f"==== {which}")
    for repo in REPOS:
        path = os.path.join(ROOT, repo, ".git", "logs", which)
        if not os.path.exists(path):
            print(f"{repo}: (no {which} reflog)")
            continue
        with open(path, encoding="utf-8", errors="replace") as fh:
            lines = fh.read().splitlines()
        shown = 0
        for ln in lines:
            head, _, msg = ln.partition("\t")
            toks = head.split()
            if len(toks) < 4:
                continue
            old, new, ts = toks[0], toks[1], toks[-2]
            try:
                t = dt.datetime.fromtimestamp(int(ts), tz=dt.timezone.utc)
            except ValueError:
                continue
            if t < start or (end and t > end):
                continue
            words = " ".join(msg.split()[:4])
            print(f"{repo}: {old[:8]} -> {new[:8]} {t:%Y-%m-%d %H:%M:%SZ} | {words}")
            shown += 1
        if not shown:
            last = lines[-1].partition("\t")[0].split() if lines else []
            lt = dt.datetime.fromtimestamp(int(last[-2]), tz=dt.timezone.utc) if last else None
            print(f"{repo}: none in window (last entry {lt:%Y-%m-%d %H:%M:%SZ}, new {last[1][:8]})" if last else f"{repo}: empty")

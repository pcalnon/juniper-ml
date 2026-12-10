#!/usr/bin/env python3
# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35B (adversarial on round 35's pre-launch pass and round 34's standing changes: the re-pointed cite and its like, the pre-launch conclusion, what the pass recorded, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing, the G-TMP step, step 2's pin, O13, C6, item 37, the recipe, the G5 account, whether round 34 got answered, its record and what lands next) (lane 'b').
# Its own probe, copied from the lane's scratch path 'fork1/f1_reflog.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F1 (Lane 16P-R35B): print a reflog file's entries from a UTC time on, without identities.

Usage: python3 -I f1_reflog.py <reflog file> <since, YYYY-MM-DDTHH:MM:SSZ> <out catfile-input> <path> [<path> ...]

Reads the file as text (no git is run in the repository); for each entry prints the old and new sha (8 hex), the
time in UTC and the message's first eight words. The name and email between the shas and the time are never
printed. It also writes, for every distinct new sha, one ``<sha>:<path>`` line per path into the catfile input, for a
``git cat-file --batch-check`` run in this worktree, whose object store the primary shares.
"""
import sys
from datetime import datetime, timezone
from pathlib import Path

reflog, since, out, *paths = sys.argv[1:]
t0 = datetime.strptime(since, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp()
news = []
for line in Path(reflog).read_text(encoding="utf-8", errors="replace").splitlines():
    if "\t" not in line:
        continue
    left, msg = line.split("\t", 1)
    toks = left.split()
    old, new, ts = toks[0], toks[1], int(toks[-2])
    if ts < t0:
        continue
    when = datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    words = " ".join(msg.split()[:8])
    print(f"{when} {old[:8]} -> {new[:8]}  {words}")
    if new not in news:
        news.append(new)
Path(out).write_text("".join(f"{sha}:{p}\n" for sha in news for p in paths))
print(f"{len(news)} distinct new shas")

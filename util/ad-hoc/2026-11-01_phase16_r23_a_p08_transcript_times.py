# Archived 2026-11-01: Phase 16 review, round 23, Lane 16P-R23A (replay and re-derivation of round 22's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p08_transcript_times.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# Edited 2026-11-01 by hand for gate G5 (decision D12): line 20's path derives from Path.home() (the rewrite tool refuses this file, since its --reverse would also undo the lane's own Path.home() at line 18); as archived it read 'WRITER = Path("<home>/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round22/orch/r22rp_before_banner.md")'.
"""Lane 16P-R23A probe 8: the two transcripts' names, sizes and times (stat), and of each record only its ``type`` and
``timestamp`` keys: first and last timestamps, the count of each type, and timestamps around given instants.
Also the stat of round 22's writer's copy of its handoff.

    python3 p08_transcript_times.py
"""

import collections
import datetime as dt
import json
import os
from pathlib import Path

D = Path.home() / ".claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml--claude-worktrees-distributed-giggling-clarke"
NAMES = ("23936b77-11f3-43ee-a559-284680447d4e.jsonl", "4aa6f553-1e7b-4d5d-b740-c45dc2894dd3.jsonl")
WRITER = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round22/orch/r22rp_before_banner.md"


def utc(ts):
    return dt.datetime.fromtimestamp(ts, tz=dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S.%fZ")


for name in NAMES:
    p = D / name
    st = os.stat(p)
    print(f"== {name}: {st.st_size} bytes, mtime {utc(st.st_mtime)}")
    types = collections.Counter()
    stamps = []
    with p.open(encoding="utf-8") as fh:
        for line in fh:
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                types["(unparsable)"] += 1
                continue
            types[rec.get("type")] += 1
            if isinstance(rec.get("timestamp"), str):
                stamps.append((rec["timestamp"], rec.get("type")))
    print(f"   types: {dict(types)}")
    if stamps:
        s = sorted(stamps)
        print(f"   records with a timestamp: {len(s)}; first {s[0]}; last {s[-1]}")
        print(f"   first five: {s[:5]}")
        print(f"   last five: {s[-5:]}")
        # timestamps on 2026-11-01 between 19:45 and 20:00
        win = [x for x in s if "2026-11-01T19:45" <= x[0] <= "2026-11-01T20:00"]
        print(f"   between 19:45Z and 20:00Z: {len(win)}; first {win[:2]}; last {win[-2:]}")
st = os.stat(WRITER)
print(f"== {WRITER.name}: {st.st_size} bytes, mtime {utc(st.st_mtime)}")

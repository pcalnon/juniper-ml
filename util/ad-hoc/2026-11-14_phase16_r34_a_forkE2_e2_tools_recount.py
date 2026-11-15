#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkE2/e2_tools_recount.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork E2 of Lane 16P-R34A: recount which of round 33's o/ tools a Bash command named, in session 4d06bd18's
transcript and its first fork's, up to a cut-off time (the common brief allows the line, the timestamp and the command
of each Bash tool_use part of those two transcripts up to 2026-11-09 15:19:43Z).

usage: e2_tools_recount.py <tmp/phase16-round33/o> <cutoff ISO, e.g. 2026-11-09T15:19:43Z> <transcript> [<transcript> ...]

Prints NO command text: only tool names, transcript stems, line numbers, timestamps and counts.
- STRICT: the kept count tool's own pattern (an interpreter standing as a word of its own, then the o/ path).
- LOOSE: the name `r33_<x>.py` / `.bash` anywhere in a Bash command, with word boundaries (a mention, not a run).
- FORK_RD: `rd_<x>.py` named after an interpreter with a path ending fork_rd/ (the fork's probes under their names).
"""
import collections
import json
import os
import re
import sys

odir, cutoff = sys.argv[1], sys.argv[2]
STRICT = re.compile(r"(?<![\w./-])(?:python3?(?: -B| -I)*|bash) +(?:\S*/)?tmp/phase16-round33/o/(r33_[A-Za-z0-9_]+\.(?:py|bash))")
LOOSE = re.compile(r"(?<![A-Za-z0-9_])(r33_[A-Za-z0-9_]+\.(?:py|bash))(?![A-Za-z0-9_])")
FORKRD = re.compile(r"(?<![\w./-])(?:python3?(?: -B| -I)*|bash) +(?:\S*/)?fork_rd/(rd_[A-Za-z0-9_]+\.py)")
scripts = sorted(f for f in os.listdir(odir) if f.endswith((".py", ".bash")))
strict, loose, forkrd = {}, {}, collections.Counter()
strict_n = collections.Counter()
nbash = 0
late = []
for name in sys.argv[3:]:
    stem = os.path.basename(name)[:8]
    with open(name, encoding="utf-8", errors="replace") as fh:
        for n, line in enumerate(fh, 1):
            if '"tool_use"' not in line:
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            ts = rec.get("timestamp") or ""
            if ts and ts[:19] + "Z" > cutoff:
                continue
            content = (rec.get("message") or {}).get("content")
            if not isinstance(content, list):
                continue
            for part in content:
                if isinstance(part, dict) and part.get("type") == "tool_use" and part.get("name") == "Bash":
                    nbash += 1
                    cmd = (part.get("input") or {}).get("command", "")
                    for m in STRICT.finditer(cmd):
                        strict.setdefault(m.group(1), (stem, n, ts))
                        strict_n[m.group(1)] += 1
                        if ts[:19] > "2026-11-09T15:07:39":
                            late.append((m.group(1), stem, n, ts))
                    for m in LOOSE.finditer(cmd):
                        loose.setdefault(m.group(1), (stem, n, ts))
                    for m in FORKRD.finditer(cmd):
                        forkrd[m.group(1)] += 1
print(f"Bash tool_use parts read (up to {cutoff}): {nbash}")
print(f"STRICT: {len(strict)} of {len(scripts)} o/ scripts named after an interpreter:")
for s in sorted(strict):
    print(f"   {s}  first {strict[s][0]} line {strict[s][1]} {strict[s][2]}  ({strict_n[s]} times)")
print(f"STRICT matches after 15:07:39Z (up to the cut-off): {sorted(set(x[0] for x in late))}")
for x in late[:40]:
    print(f"   late {x[0]} {x[1]} line {x[2]} {x[3]}")
only_loose = sorted(set(loose) - set(strict))
print(f"LOOSE only (named in a Bash command but not after an interpreter with the o/ path): {len(only_loose)}")
for s in only_loose:
    print(f"   {s}  first {loose[s][0]} line {loose[s][1]} {loose[s][2]}  in o/: {s in scripts}")
print(f"o/ scripts named in no Bash command of these transcripts at all: {len([s for s in scripts if s not in loose])}")
print(f"FORK_RD probes run under their own names: {len(forkrd)}: {dict(sorted(forkrd.items()))}")

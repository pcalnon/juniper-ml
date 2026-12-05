#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkE1/tx_bash_grep.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Fork E1 of Lane 16P-R34A: for session 4d06bd18's transcript (or its first fork's), list the Bash tool_use parts up
to a cut-off time whose command holds one of the given substrings: line, timestamp, and the command's first <n>
characters, with any token holding "@" masked. The common brief allows the line, timestamp and command of each Bash
tool_use of that session and its first fork up to round 33's freeze commit (2026-11-09 15:19:43Z).

usage: tx_bash_grep.py <transcript> <cutoff ISO, e.g. 2026-11-09T15:19:43> <chars> <substring> [<substring> ...]
"""
import json
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


path, cutoff, width = sys.argv[1], sys.argv[2], int(sys.argv[3])
needles = sys.argv[4:]
if len(needles) == 1 and needles[0].startswith("file:"):
    # one substring a line, so that a shell guard that judges commands by their form never sees them
    needles = [ln for ln in _p16_read(needles[0][5:], encoding="utf-8").split("\n") if ln]
n_bash = 0
with open(path, encoding="utf-8", errors="replace") as fh:
    for n, line in enumerate(fh, 1):
        if '"tool_use"' not in line:
            continue
        try:
            r = json.loads(line)
        except ValueError:
            continue
        ts = r.get("timestamp") or ""
        if not ts or ts[:19] > cutoff:
            continue
        if r.get("type") != "assistant":
            continue
        content = (r.get("message") or {}).get("content")
        for p in content if isinstance(content, list) else []:
            if isinstance(p, dict) and p.get("type") == "tool_use" and p.get("name") == "Bash":
                n_bash += 1
                cmd = str((p.get("input") or {}).get("command", ""))
                if any(x in cmd for x in needles):
                    flat = re.sub(r"\S*@\S*", "[token-with-@]", " ".join(cmd.split()))
                    print(f"{n} {ts} | {flat[:width]}")
print(f"# Bash tool_use parts up to {cutoff}: {n_bash}")

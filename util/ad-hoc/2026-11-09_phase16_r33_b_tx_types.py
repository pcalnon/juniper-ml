#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33B (adversarial on round 32's changes: the settled run classes, O13 without the 14:25Z pull, step 2's check, the landing, the G-TMP wording, the questions as calls, the bound, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'tx_types.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R33B probe: print each record's line, `type` and `timestamp` keys (and nothing else) for a line range of
a transcript; with --cmdhash, also whether a tool_use part's command at that line has the same sha256 as the command
at a reference line (a boolean; no command text is printed).

Usage: python3 tx_types.py <transcript.jsonl> <first> <last> [--cmdhash <refline>]
"""
import hashlib
import json
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


path, first, last = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
ref = int(sys.argv[5]) if len(sys.argv) > 5 and sys.argv[4] == "--cmdhash" else None


def cmd_hashes(rec):
    out = []
    msg = rec.get("message") or {}
    content = msg.get("content") if isinstance(msg, dict) else None
    if isinstance(content, list):
        for part in content:
            if isinstance(part, dict) and part.get("type") == "tool_use":
                c = (part.get("input") or {}).get("command")
                if c is not None:
                    out.append(hashlib.sha256(c.encode("utf-8")).hexdigest())
    return out


lines = _p16_read(path, encoding="utf-8").splitlines()
ref_hashes = set()
if ref is not None:
    ref_hashes = set(cmd_hashes(json.loads(lines[ref - 1])))
for n in range(first, min(last, len(lines)) + 1):
    try:
        rec = json.loads(lines[n - 1])
    except ValueError:
        print(n, "not-json")
        continue
    extra = ""
    if ref is not None:
        hs = cmd_hashes(rec)
        if hs:
            extra = f" tool_use_cmds={len(hs)} same_as_ref={bool(ref_hashes & set(hs))}"
    print(n, rec.get("type"), rec.get("timestamp"), extra)

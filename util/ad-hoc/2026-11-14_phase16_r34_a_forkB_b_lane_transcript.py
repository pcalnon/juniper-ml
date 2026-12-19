#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkB/b_lane_transcript.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R34A fork B: of one first-launch lane's transcript, print its line count, the set of `model` values of
its assistant records (with counts), its first record's timestamp, and its last record's `type`, `timestamp` and,
where that record is an API error message, its text (the common brief allows exactly these).

usage: b_lane_transcript.py <transcript.jsonl>
"""
import collections
import json
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


path = sys.argv[1]
models = collections.Counter()
n = 0
rec = {}
first_ts = None
for n, line in enumerate(_p16_lines(path, encoding="utf-8", errors="replace"), 1):
    try:
        rec = json.loads(line)
    except ValueError:
        rec = {"type": "unparsed"}
        continue
    if first_ts is None and rec.get("timestamp"):
        first_ts = rec.get("timestamp")
    if rec.get("type") == "assistant":
        msg = rec.get("message") or {}
        models[msg.get("model")] += 1
print("lines", n)
print("first timestamp", first_ts)
print("assistant models", dict(models))
print("last record type", rec.get("type"), "timestamp", rec.get("timestamp"))
if rec.get("isApiErrorMessage") is True:
    msg = rec.get("message") or {}
    content = msg.get("content")
    texts = []
    if isinstance(content, list):
        for p in content:
            if isinstance(p, dict) and p.get("type") == "text":
                texts.append(p.get("text", ""))
    elif isinstance(content, str):
        texts.append(content)
    print("last record is an API error message; text:", " | ".join(texts))
else:
    print("last record isApiErrorMessage:", rec.get("isApiErrorMessage"))

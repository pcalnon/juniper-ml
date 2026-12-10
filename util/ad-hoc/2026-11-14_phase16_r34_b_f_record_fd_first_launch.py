#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_record/fd_first_launch.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Item 6(d): the first launch's facts, by the narrow transcript reads the common brief allows.

Prints, of session 4d06bd18's transcript: its line count, its last records' type and timestamp, and of the Agent
calls at lines 2220 and 2222 the timestamp, subagent_type, description and prompt LENGTH (never the text).
Of each first-launch lane's transcript: its line count, the models of its assistant records, and its last record's
type, timestamp and, where that record is an API error message, its text. Prints no prompt text.
"""
import json
import os
import time

PROJ = os.path.expanduser("~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml")
SESSION = os.path.join(PROJ, "4d06bd18-73ce-4aff-8a7b-01d7ba62b3a8.jsonl")
SUB = os.path.join(PROJ, "4d06bd18-73ce-4aff-8a7b-01d7ba62b3a8", "subagents")
LANES = ["agent-a352c748a8f85a914.jsonl", "agent-a608d4cd0cfe20ac9.jsonl"]


def utc(ts):
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(ts))


def load(path):
    out = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                out.append(None)
                continue
            try:
                out.append(json.loads(line))
            except ValueError:
                out.append(None)
    return out


def main():
    st = os.stat(SESSION)
    recs = load(SESSION)
    print(f"session 4d06bd18: {len(recs)} lines, {st.st_size} bytes, mtime {utc(st.st_mtime)}, ctime {utc(st.st_ctime)}")
    for n in range(max(0, len(recs) - 6), len(recs)):
        r = recs[n] or {}
        print(f"  line {n + 1}: type={r.get('type')} timestamp={r.get('timestamp')} subtype={r.get('subtype')}")
    last_ts = None
    for r in recs:
        if r and r.get("timestamp"):
            last_ts = r["timestamp"] if last_ts is None or r["timestamp"] > last_ts else last_ts
    print(f"  greatest timestamp in the file: {last_ts}")
    for ln in (2220, 2222):
        r = recs[ln - 1] or {}
        msg = r.get("message") or {}
        content = msg.get("content")
        print(f"  line {ln}: type={r.get('type')} timestamp={r.get('timestamp')}")
        if isinstance(content, list):
            for part in content:
                if isinstance(part, dict) and part.get("type") == "tool_use":
                    inp = part.get("input") or {}
                    print(f"    tool_use name={part.get('name')} subagent_type={inp.get('subagent_type')} description={inp.get('description')!r} prompt_len={len(inp.get('prompt') or '')} model_arg={inp.get('model')}")
    print()
    names = sorted(os.listdir(SUB))
    print(f"subagents dir: {len(names)} entries")
    for nm in names:
        s = os.stat(os.path.join(SUB, nm))
        print(f"  {nm} {s.st_size} bytes mtime {utc(s.st_mtime)}")
    for nm in LANES:
        p = os.path.join(SUB, nm)
        recs = load(p)
        models = {}
        for r in recs:
            if r and r.get("type") == "assistant":
                m = (r.get("message") or {}).get("model")
                models[m] = models.get(m, 0) + 1
        last = recs[-1] or {}
        print(f"lane {nm}: {len(recs)} lines; assistant models {models}")
        print(f"  first record: type={(recs[0] or {}).get('type')} timestamp={(recs[0] or {}).get('timestamp')}")
        print(f"  last record: type={last.get('type')} timestamp={last.get('timestamp')} isApiErrorMessage={last.get('isApiErrorMessage')}")
        if last.get("isApiErrorMessage"):
            content = (last.get("message") or {}).get("content")
            if isinstance(content, list):
                for part in content:
                    if isinstance(part, dict) and part.get("type") == "text":
                        print(f"  api error text: {part.get('text')!r}")
            elif isinstance(content, str):
                print(f"  api error text: {content!r}")


if __name__ == "__main__":
    main()

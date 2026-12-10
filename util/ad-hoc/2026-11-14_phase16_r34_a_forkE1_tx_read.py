#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkE1/tx_read.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork E1 of Lane 16P-R34A: read a session transcript only as the common brief allows.

modes:
  types   <file> <first> <last>     line, type, subtype, timestamp of each record in the range (no text)
  meta    <file>                    line count; first and last records' type and timestamp; the last record whose
                                    subtype is "relocated" (or whose type holds "relocat"): its line and timestamp
  tooluse <file> <n,n,...>          at the lines named: the type and timestamp, and for each tool_use part its name,
                                    its `command` input (Bash) and its `file_path` input (Edit / Write); lines of a
                                    command that hold "@" are dropped; nothing else of the record is printed
  user    <file>                    each `user` record whose message content is a plain string: line, timestamp,
                                    length, whether isCompactSummary is true, whether it holds "merge approval granted"
  hasblob <file> <n>                for line n: its type, whether it has a timestamp key, its top-level keys (names only)

Prints no prompt text and no tool result.
"""
import json
import sys


def recs(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        for n, line in enumerate(fh, 1):
            line = line.rstrip("\n")
            if not line:
                yield n, None
                continue
            try:
                yield n, json.loads(line)
            except json.JSONDecodeError:
                yield n, None


def parts(rec):
    msg = rec.get("message") if isinstance(rec, dict) else None
    content = msg.get("content") if isinstance(msg, dict) else None
    return content if isinstance(content, list) else []


def main():
    mode, path = sys.argv[1], sys.argv[2]
    if mode == "types":
        a, b = int(sys.argv[3]), int(sys.argv[4])
        for n, r in recs(path):
            if a <= n <= b:
                if r is None:
                    print(n, "UNPARSED")
                else:
                    kinds = ",".join(sorted({p.get("type", "?") for p in parts(r) if isinstance(p, dict)}))
                    print(n, r.get("type"), r.get("subtype", "-"), r.get("timestamp", "NO-TIMESTAMP"), f"parts[{kinds}]")
    elif mode == "meta":
        total = 0
        first = last = None
        reloc = None
        for n, r in recs(path):
            total = n
            if r is None:
                continue
            if first is None:
                first = (n, r.get("type"), r.get("timestamp"))
            last = (n, r.get("type"), r.get("subtype", "-"), r.get("timestamp"))
            if "relocat" in str(r.get("subtype", "")) or "relocat" in str(r.get("type", "")):
                reloc = (n, r.get("type"), r.get("subtype", "-"), r.get("timestamp"))
        print("lines", total)
        print("first", first)
        print("last", last)
        print("last relocated", reloc)
    elif mode == "tooluse":
        want = {int(x) for x in sys.argv[3].split(",")}
        for n, r in recs(path):
            if n not in want:
                continue
            if r is None:
                print(n, "UNPARSED")
                continue
            print(f"== line {n}: type {r.get('type')} timestamp {r.get('timestamp', 'NO-TIMESTAMP')}")
            found = False
            for p in parts(r):
                if isinstance(p, dict) and p.get("type") == "tool_use":
                    found = True
                    inp = p.get("input") or {}
                    print(f"   tool_use name={p.get('name')}")
                    if "file_path" in inp and p.get("name") in ("Edit", "Write", "MultiEdit"):
                        print(f"   file_path={inp['file_path']}")
                    cmd = inp.get("command")
                    if isinstance(cmd, str):
                        for ln in cmd.split("\n"):
                            print("   | " + ("[line holding @ dropped]" if "@" in ln else ln[:700]))
            if not found:
                print("   (no tool_use part)")
    elif mode == "user":
        for n, r in recs(path):
            if r is None or r.get("type") != "user":
                continue
            msg = r.get("message")
            c = msg.get("content") if isinstance(msg, dict) else None
            if isinstance(c, str):
                print(n, r.get("timestamp"), len(c), "compact" if r.get("isCompactSummary") is True else "-", "APPROVAL-PHRASE" if "merge approval granted" in c else "-")
    elif mode == "hasblob":
        want = int(sys.argv[3])
        for n, r in recs(path):
            if n == want:
                print(n, "type", r.get("type") if r else None, "has timestamp", ("timestamp" in r) if r else None, "keys", sorted(r.keys()) if r else None)


if __name__ == "__main__":
    main()

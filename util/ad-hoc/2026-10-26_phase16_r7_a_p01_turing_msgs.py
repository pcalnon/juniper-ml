#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 7, Lane 16P-R7A (replay and re-derivation of round 6's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'p01_turing_msgs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R7A probe: compare the turing record's two messages with the transcript it names.

Prints ONLY: for each of the two archived messages, the timestamps of transcript entries in a narrow window whose
decoded strings contain the message's opening, whether the record's text equals / is contained in that string, and,
on a mismatch, a unified diff restricted to that message. Nothing else from the transcript is printed.

usage: p01_turing_msgs.py <record.md> <transcript.jsonl>
"""

import difflib
import json
import re
import sys


def blocks(record_text):
    return re.findall(r"```text\n(.*?)\n```", record_text, flags=re.S)


def strings(obj, path=()):
    if isinstance(obj, str):
        yield path, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from strings(v, path + (k,))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from strings(v, path + (i,))


def main():
    rec_path, tr_path = sys.argv[1], sys.argv[2]
    with open(rec_path, encoding="utf-8") as fh:
        rec = fh.read()
    msgs = blocks(rec)
    print(f"record blocks: {len(msgs)}")
    openings = [m[:40] for m in msgs]
    windows = ["2026-10-25T22:0", "2026-10-25T22:1"]
    found = {i: [] for i in range(len(msgs))}
    with open(tr_path, encoding="utf-8") as fh:
        for n, line in enumerate(fh, 1):
            if not any(w in line for w in windows):
                continue
            try:
                entry = json.loads(line)
            except json.JSONDecodeError:
                continue
            ts = entry.get("timestamp", "")
            if not any(ts.startswith(w) for w in windows):
                continue
            for path, s in strings(entry):
                for i, op in enumerate(openings):
                    if op in s:
                        found[i].append((n, ts, path, s))
    for i, m in enumerate(msgs):
        print(f"--- block {i}: len={len(m)} opening={openings[i]!r}")
        for n, ts, path, s in found[i]:
            # path is structural (key names / indices) only
            kinds = "/".join(str(p) if isinstance(p, str) else "#" for p in path)
            eq = s == m
            contained = m in s
            print(f"  line {n} ts={ts} keypath={kinds} equal={eq} contained={contained} len_transcript_string={len(s)}")
            if contained and not eq:
                k = s.index(m)
                print(f"    prefix_len={k} suffix_len={len(s) - k - len(m)}")
                # Is the transcript string the message plus whitespace only?
                print(f"    prefix_is_ws={s[:k].strip() == ''} suffix_is_ws={s[k + len(m):].strip() == ''}")
            if not contained:
                # restrict the diff to the message region: start at the opening
                k = s.index(openings[i])
                region = s[k:k + len(m) + 200]
                d = list(difflib.unified_diff(m.splitlines(), region.splitlines(), "record", "transcript", lineterm="", n=0))
                print("    DIFF (record vs transcript message region):")
                for dl in d[:60]:
                    print("    " + dl)
    return 0


if __name__ == "__main__":
    sys.exit(main())

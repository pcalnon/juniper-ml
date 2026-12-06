#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_record/f12_sweep_counts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Item 12: count calls and questions in each kept ask-sweep output, and list each call's header line with whether
an answer was found (the answer's line and time, never its text beyond 0 characters).

usage: f12_sweep_counts.py <file> [<file> ...]    (add --list to print each call)
"""
import re
import sys

HEAD = re.compile(r"^=== (\S+) session (\w+) \((.*)\) line (\d+)")
ANS = re.compile(r"^  A \(line (\d+), ([^)]+)\)")


def parse(path):
    calls = []
    cur = None
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            m = HEAD.match(line)
            if m:
                cur = {"ts": m.group(1), "sess": m.group(2), "dir": m.group(3), "line": int(m.group(4)), "q": [], "a": None}
                calls.append(cur)
                continue
            if cur is None:
                continue
            if line.startswith("  Q["):
                cur["q"].append(line[4:line.index("]")] if "]" in line else "?")
            elif line.startswith("  A: none found"):
                cur["a"] = "none found"
            else:
                m = ANS.match(line)
                if m:
                    cur["a"] = f"line {m.group(1)} at {m.group(2)}"
    return calls


def main():
    args = [a for a in sys.argv[1:] if a != "--list"]
    show = "--list" in sys.argv
    for p in args:
        calls = parse(p)
        nq = sum(len(c["q"]) for c in calls)
        unanswered = [c for c in calls if c["a"] == "none found"]
        print(f"{p}: calls {len(calls)}; questions {nq}; with no answer found {len(unanswered)}")
        if show:
            for c in calls:
                print(f"   {c['ts']} {c['sess']} line {c['line']} q={len(c['q'])} {c['q']} A: {c['a']}")


if __name__ == "__main__":
    main()

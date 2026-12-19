#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 5, Lane 16P-R5A (replay and re-derivation of round 4's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p05_reflog_mentions.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Every reflog entry naming each target commit, as new (the entry's commit) or old (inferred: the next-older entry of
the same ref names it as new), from a `git log -g --all --date=unix --format='%H %gD | %gs'` dump.

Usage: p05_reflog_mentions.py DUMP NOW_UNIX TARGET [TARGET ...]
Prints, per target, each mention and the date 30 days after its last mention (git's default
gc.reflogExpireUnreachable), in UTC and in America/Chicago.
"""
import re
import sys
from collections import OrderedDict
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

LINE = re.compile(r"^([0-9a-f]{40}) (.+)@\{(\d+)\} \| (.*)$")
CHI = ZoneInfo("America/Chicago")


def fmt(ts):
    u = datetime.fromtimestamp(ts, timezone.utc)
    return f"{u:%Y-%m-%dT%H:%M:%SZ} ({u.astimezone(CHI):%Y-%m-%d %H:%M %Z})"


def main():
    dump, now = sys.argv[1], int(sys.argv[2])
    targets = sys.argv[3:]
    refs = OrderedDict()
    bad = 0
    with open(dump, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            m = LINE.match(line.rstrip("\n"))
            if not m:
                bad += 1
                continue
            sha, ref, ts, subj = m.group(1), m.group(2), int(m.group(3)), m.group(4)
            refs.setdefault(ref, []).append((sha, ts, subj))
    print(f"refs={len(refs)} unparsed={bad} now={fmt(now)}")
    # check per-ref ordering is newest -> oldest
    disorder = sum(1 for ents in refs.values() for a, b in zip(ents, ents[1:]) if a[1] < b[1])
    print(f"per-ref order violations (newer after older): {disorder}")
    for t in targets:
        mentions = []
        for ref, ents in refs.items():
            for i, (sha, ts, subj) in enumerate(ents):
                if sha.startswith(t):
                    mentions.append((ts, ref, "new", subj))
                # old of entry i is new of entry i+1 (older)
                if i + 1 < len(ents) and ents[i + 1][0].startswith(t):
                    mentions.append((ts, ref, "old", subj))
        mentions.sort()
        print(f"\n== {t}: {len(mentions)} mentions in {len({m[1] for m in mentions})} reflogs")
        for ts, ref, kind, subj in mentions:
            print(f"   {fmt(ts)} {kind:3} {ref} | {subj[:70]}")
        if mentions:
            last = max(m[0] for m in mentions)
            exp = last + 30 * 86400
            print(f"   last mention {fmt(last)}; 30 days on: {fmt(exp)}; past now: {exp <= now}")


if __name__ == "__main__":
    main()

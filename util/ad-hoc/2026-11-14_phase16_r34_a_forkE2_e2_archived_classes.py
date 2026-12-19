#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkE2/e2_archived_classes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork E2 of Lane 16P-R34A: classify util/ad-hoc's archived probes at a commit by the archiver's header.

usage: e2_archived_classes.py <extracted root> [<extracted root> ...]
A file is "archived" when one of its first three lines starts with "# Archived " (a shebang or coding line may come
first). Prints, per root: the count by suffix; by header class (the words between "# Archived <date>: " and the first
comma or parenthesis, with digits of a round number kept); the count whose name matches
YYYY-MM-DD_phase16_rNN_<lane>_; and the names of archived files that match no such name, grouped by their name's
prefix up to the second underscore.
"""
import collections
import os
import re
import sys

NAME = re.compile(r"^\d{4}-\d{2}-\d{2}_phase16_r\d+_[a-z]_")

for root in sys.argv[1:]:
    d = os.path.join(root, "util", "ad-hoc")
    arch = []
    for dirpath, _dn, files in os.walk(d):
        for f in files:
            p = os.path.join(dirpath, f)
            try:
                with open(p, encoding="utf-8", errors="replace") as fh:
                    head = [fh.readline() for _ in range(3)]
            except OSError:
                continue
            for k, ln in enumerate(head):
                if ln.startswith("# Archived "):
                    arch.append((os.path.relpath(p, d), k, ln.strip()))
                    break
    by_suffix = collections.Counter(os.path.splitext(a[0])[1] for a in arch)
    named = [a for a in arch if NAME.match(os.path.basename(a[0]))]
    unnamed = [a for a in arch if not NAME.match(os.path.basename(a[0]))]
    cls = collections.Counter()
    for a in arch:
        m = re.match(r"# Archived (\d{4}-\d{2}-\d{2}): ([^,(]*)", a[2])
        cls[(m.group(2).strip() if m else a[2][:60])] += 1
    print(f"== {root}: archived (header in first 3 lines): {len(arch)} {dict(by_suffix)}; header on line 1/2/3: {dict(collections.Counter(a[1] + 1 for a in arch))}")
    print(f"   named *_phase16_rNN_<lane>_*: {len(named)} ({dict(collections.Counter(os.path.splitext(a[0])[1] for a in named))}); not so named: {len(unnamed)} ({dict(collections.Counter(os.path.splitext(a[0])[1] for a in unnamed))})")
    pref = collections.Counter("_".join(os.path.basename(a[0]).split("_")[:2]) for a in unnamed)
    print(f"   not so named, by name prefix: {dict(pref.most_common(12))}")
    sub = collections.Counter(os.path.dirname(a[0]) or "." for a in arch)
    print(f"   by subdirectory: {dict(sub)}")
    top = cls.most_common(8)
    print(f"   header classes (top 8 of {len(cls)}): {top}")
    allnamed = []
    for dirpath, _dn, files in os.walk(d):
        for f in files:
            if NAME.match(f):
                allnamed.append(f)
    nohdr = sorted(set(allnamed) - set(os.path.basename(a[0]) for a in named))
    print(f"   files named *_phase16_rNN_<lane>_* in all: {len(allnamed)} ({dict(collections.Counter(os.path.splitext(f)[1] for f in allnamed))}); of them without the header: {len(nohdr)} {dict(collections.Counter('_'.join(f.split('_')[2:4]) for f in nohdr))}")

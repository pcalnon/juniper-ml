#!/usr/bin/env python3
# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-C (records, consistency, conventions and hygiene) (lane 'c').
# Its own probe, copied from the lane's tmpfs scratch path 'check4_linelen.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-C item 4: line lengths (chars, not bytes) of the frozen ledger's added lines,
and of main's ledger, plus every added markdown file in the freeze (read from a dump dir).

Usage: check4_linelen.py <ledger_diff.txt> <ledger_main.md> <ledger_freeze.md> [dumpdir]
"""
import os
import sys

diff, main_l, frz_l = sys.argv[1:4]
dumpdir = sys.argv[4] if len(sys.argv) > 4 else None


def over(lines, lim=512):
    return [(i + 1, len(s)) for i, s in enumerate(lines) if len(s) > lim]


with open(main_l, encoding="utf-8") as fh:
    ml = fh.read().split("\n")
with open(frz_l, encoding="utf-8") as fh:
    fl = fh.read().split("\n")
mo = over(ml)
fo = over(fl)
print("main ledger lines > 512 chars:", len(mo))
print("frozen ledger lines > 512 chars:", len(fo))
# map frozen over-length lines to whether they are added lines
added = []
with open(diff, encoding="utf-8") as fh:
    cur_new = None
    for line in fh:
        line = line.rstrip("\n")
        if line.startswith("@@"):
            # @@ -a,b +c,d @@
            part = line.split("+", 1)[1].split(" ", 1)[0]
            cur_new = int(part.split(",")[0])
            continue
        if cur_new is None:
            continue
        if line.startswith("+") and not line.startswith("+++"):
            added.append((cur_new, line[1:]))
            cur_new += 1
        elif line.startswith("-") and not line.startswith("---"):
            pass
        else:
            cur_new += 1
print("added lines in ledger diff:", len(added))
ao = [(n, len(s), s[:90]) for n, s in added if len(s) > 512]
print("added ledger lines > 512 chars:", len(ao))
for n, ln, s in ao:
    print("   line", n, "len", ln, "|", s)
# byte lengths too
ab = [(n, len(s.encode("utf-8"))) for n, s in added if len(s.encode("utf-8")) > 512 and len(s) <= 512]
print("added ledger lines <=512 chars but >512 bytes:", len(ab), ab[:10])
# trailing whitespace / tabs in added lines
tw = [n for n, s in added if s != s.rstrip()]
print("added lines with trailing whitespace:", tw)
tabs = [n for n, s in added if "\t" in s]
print("added lines with tabs:", tabs)
# main ledger over-length lines: are they headers?
hdr = sum(1 for n, ln in mo if ml[n - 1].startswith("**F-") or ml[n - 1].startswith("#"))
print("main over-length lines that are headers (**F- or #):", hdr, "of", len(mo))
if dumpdir:
    print("--- markdown files in dump dir ---")
    for root, _, files in os.walk(dumpdir):
        for f in sorted(files):
            if not f.endswith(".md"):
                continue
            p = os.path.join(root, f)
            with open(p, encoding="utf-8", errors="replace") as fh:
                ls = fh.read().split("\n")
            o = over(ls)
            if o:
                print(os.path.relpath(p, dumpdir), "lines>512:", len(o), "max", max(x[1] for x in o))

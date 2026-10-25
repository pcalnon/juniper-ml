#!/usr/bin/env python3
# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-C (records, consistency, conventions and hygiene) (lane 'c').
# Its own probe, copied from the lane's tmpfs scratch path 'check6_md_links.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
<<<<<<< HEAD
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 4 open() closed.
=======
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 4 open() closed, 0 unused import(s), 0 unread global(s) renamed.
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
"""List markdown inline links [text](target) in the changed .md files, and check that each relative target
resolves to a path in the 3050eaec tree (relative to the linking file's directory). External URLs and
pure anchors are counted, not checked. Only the ledger's added lines are considered for the ledger."""
import os
import posixpath
import re


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()

def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


D = os.path.dirname(os.path.abspath(__file__))
paths = set()
dirs = set()
for line in _p16_lines(os.path.join(D, "tree_3050eaec.txt")):
    p = line.rstrip("\n").split("\t", 1)[1]
    paths.add(p)
    parts = p.split("/")
    for i in range(1, len(parts)):
        dirs.add("/".join(parts[:i]))
LINK = re.compile(r"(?<!\!)\[[^\]\n]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
added_ledger = []
for line in _p16_lines(os.path.join(D, "ledger_diff.txt"), encoding="utf-8"):
    if line.startswith("+") and not line.startswith("+++"):
        added_ledger.append(line[1:])
stats = {"files": 0, "links": 0, "external": 0, "anchor": 0, "ok": 0, "broken": 0}
broken = []
for line in _p16_lines(os.path.join(D, "freeze_namestatus.txt")):
    st, p = line.rstrip("\n").split("\t", 1)
    if not p.endswith(".md"):
        continue
    stats["files"] += 1
    text = "".join(added_ledger) if p == LEDGER else _p16_read(os.path.join(D, "changed", p), encoding="utf-8")
    for m in LINK.finditer(text):
        t = m.group(1)
        stats["links"] += 1
        if re.match(r"^[a-z][a-z0-9+.-]*:", t):
            stats["external"] += 1
            continue
        if t.startswith("#"):
            stats["anchor"] += 1
            continue
        target = t.split("#", 1)[0]
        resolved = posixpath.normpath(posixpath.join(posixpath.dirname(p), target))
        if resolved in paths or resolved in dirs:
            stats["ok"] += 1
        else:
            stats["broken"] += 1
            broken.append((p, t))
print(stats)
for b in broken[:30]:
    print("  BROKEN", b)

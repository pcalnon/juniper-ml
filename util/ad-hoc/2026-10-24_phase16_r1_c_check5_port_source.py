#!/usr/bin/env python3
# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-C (records, consistency, conventions and hygiene) (lane 'c').
# Its own probe, copied from the lane's tmpfs scratch path 'check5_port_source.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 3 open() closed, 0 unused import(s), 1 unread global(s) renamed.
"""Lane 16P-C item 5: verify the README's description of port_source_2026-10-10_text.md.

The README says: lines 1-631 (Summary to Instruments) and 1286-1453 (Matrix effect and counts, Still owed)
of a0c731e2's Phase 12 section, followed by the lines its passes added before Phase 12 (the headers and
Status bullets of F-CANOPY-016, -019, -055, -058 and -068, and F-CANOPY-067's cadence note).

Inputs (all saved beforehand in this dir): ledger_a0c7.md (a0c731e2's ledger), ledger_base.md (2a69b817's ledger),
p16port/port_source_2026-10-10_text.md.
"""
import difflib
import os


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


D = os.path.dirname(os.path.abspath(__file__))
a0 = _p16_read(os.path.join(D, "ledger_a0c7.md"), encoding="utf-8").split("\n")
base = _p16_read(os.path.join(D, "ledger_base.md"), encoding="utf-8").split("\n")
ps = _p16_read(os.path.join(D, "p16port", "port_source_2026-10-10_text.md"), encoding="utf-8").split("\n")

start = next(i for i, s in enumerate(a0) if s.startswith("## Phase 12 "))
p12 = a0[start:]
print("a0c7 Phase 12 starts at line", start + 1, "; section length", len(p12), "(incl. trailing empty after final newline)")
# headings with their Phase-12-relative line numbers
for i, s in enumerate(p12, 1):
    if s.startswith("### ") or s.startswith("## "):
        print(f"   p12 line {i}: {s[:90]}")
seg1 = p12[0:631]
seg2 = p12[1285:1453]
print("seg1 last line:", repr(seg1[-1][:80]))
print("seg2 first line:", repr(seg2[0][:80]), " last:", repr(seg2[-1][:80]))
# What does port_source contain?
_n1 = len(seg1)
print("port_source lines:", len(ps))
print("ps[0:631] == seg1:", ps[0:631] == seg1)
# find seg2 within ps
def find(sub, hay):
    for i in range(len(hay) - len(sub) + 1):
        if hay[i:i + len(sub)] == sub:
            return i
    return -1
i2 = find(seg2, ps)
print("seg2 found in port_source at index:", i2)
rest = ps[i2 + len(seg2):] if i2 >= 0 else []
print("lines after seg2:", len(rest))
for s in rest[:12]:
    print("   |", s[:110])
# Lines a0c7 added before Phase 12, relative to base (2a69b817)
pre_a0 = a0[:start]
bstart = next(i for i, s in enumerate(base) if s.startswith("## Phase 12 ") or False) if any(s.startswith("## Phase 12 ") for s in base) else len(base)
pre_b = base[:bstart]
sm = difflib.SequenceMatcher(a=pre_b, b=pre_a0, autojunk=False)
added_blocks = []
for tag, i1, i2_, j1, j2 in sm.get_opcodes():
    if tag in ("insert", "replace"):
        added_blocks.append((tag, i1, i2_, j1, j2, pre_a0[j1:j2]))
print("blocks a0c7 added/replaced before Phase 12 (relative to 2a69b817):", len(added_blocks))
for tag, i1, i2_, j1, j2, lines in added_blocks:
    print(f"  {tag} base[{i1+1}:{i2_}] -> a0c7[{j1+1}:{j2}] ({len(lines)} lines): {lines[0][:100]!r}")
added_lines = [l for b in added_blocks for l in b[5]]
# Is each added line present in port_source's tail?
tail = rest
missing = [l for l in added_lines if l.strip() and l not in tail]
print("added pre-Phase-12 lines missing from port_source tail:", len(missing))
for l in missing[:20]:
    print("   MISSING |", l[:120])
extra = [l for l in tail if l.strip() and l not in added_lines and not l.startswith("<!--") and not l.startswith("#")]
print("port_source tail lines not among the added lines:", len(extra))
for l in extra[:20]:
    print("   EXTRA |", l[:120])

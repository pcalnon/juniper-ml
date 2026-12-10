#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2A (replay and re-derivation of round 1's pass) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'landing_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: typ -> _typ.
"""Lane 16P-R2A: which of the 2026-10-10 work's paths (changed 2a69b817 -> 1c38266a, minus the ledger and
HANDOFF_2026-10-08) differ at 486e05ba from 1c38266a; and what else 486e05ba adds or changes against f694a450.

Usage: landing_check.py <scratch dir holding tree_*.txt>
"""
import sys
from pathlib import Path

d = Path(sys.argv[1])


def tree(name):
    out = {}
    for ln in (d / f"tree_{name}.txt").read_text(encoding="utf-8").splitlines():
        meta, path = ln.split("\t", 1)
        mode, _typ, blob = meta.split()
        out[path] = (mode, blob)
    return out


base, prov, r0, r1, main = tree("2a69b817"), tree("1c38266a"), tree("3050eaec"), tree("486e05ba"), tree("f694a450")
work = sorted(p for p in set(base) | set(prov) if base.get(p) != prov.get(p))
LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
excl = {LEDGER} | {p for p in work if "HANDOFF_2026-10-08" in p}
restored = [p for p in work if p not in excl]
print("changed 2a69b817->1c38266a:", len(work), " excluded:", sorted(excl), " restored:", len(restored))
deleted_in_prov = [p for p in restored if p not in prov]
print("restored paths absent at 1c38266a (deletions):", deleted_in_prov)
diff_r0 = [p for p in restored if r0.get(p) != prov.get(p)]
diff_r1 = [p for p in restored if r1.get(p) != prov.get(p)]
print("restored paths differing at 3050eaec from 1c38266a:", len(diff_r0))
print("restored paths differing at 486e05ba from 1c38266a:", len(diff_r1))
probes = [p for p in diff_r1 if p.startswith("util/ad-hoc/2026-10-10_phase12_r")]
others = [p for p in diff_r1 if p not in probes]
print("  of which 2026-10-10_phase12_r* probes:", len(probes))
print("  others:")
for p in others:
    print("    ", p)
# Glob checks
import fnmatch
g_old = [p for p in r1 if fnmatch.fnmatch(p, "util/ad-hoc/2026-10-10_phase12_r*_*.py")]
g_new = [p for p in r1 if fnmatch.fnmatch(p, "util/ad-hoc/2026-10-10_phase12_r[0-9]*_*.py")]
print("glob r*_*.py:", len(g_old), " glob r[0-9]*_*.py:", len(g_new), " extra in old:", sorted(set(g_old) - set(g_new)))
# what does 486e05ba change against f694a450 outside the restored set?
ch = sorted(p for p in set(main) | set(r1) if main.get(p) != r1.get(p))
outside = [p for p in ch if p not in restored]
print("486e05ba vs f694a450 changed paths:", len(ch), " outside the restored set:", len(outside))
for p in outside:
    tag = "A" if p not in main else ("D" if p not in r1 else "M")
    print("   ", tag, p)
# round 1's own adds/changes vs 3050eaec
ch1 = sorted(p for p in set(r0) | set(r1) if r0.get(p) != r1.get(p))
print("486e05ba vs 3050eaec changed paths:", len(ch1))

#!/usr/bin/env python3
# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-C (records, consistency, conventions and hygiene) (lane 'c').
# Its own probe, copied from the lane's tmpfs scratch path 'check1_landing.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed, 1 unused import(s), 0 unread global(s) renamed.
"""Lane 16P-C item 1: what lands unchanged.

Reads ls-tree dumps and name-status dumps saved in this directory (no git calls).
"""
import os

D = os.path.dirname(os.path.abspath(__file__))

LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
H1008 = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-08_canopy-pacer-731-landed-phase12-owed.md"
RELOC = "util/ad-hoc/2026-10-23_phase16_canopy_line_relocator.py"
P16 = "reports/e2e-canopy-2026-09-02/phase16-port/"
CENSUS4 = [
    "util/ad-hoc/2026-10-04_f058_census_v2_live.py",
    "util/ad-hoc/2026-10-04_f058_census_v2_shim.py",
    "util/ad-hoc/2026-10-05_f058_census_v2_release_trace.py",
    "util/ad-hoc/2026-10-05_f058_watchdog_alias_replay.py",
]


def tree(name):
    out = {}
    with open(os.path.join(D, name)) as fh:
        for line in fh:
            meta, path = line.rstrip("\n").split("\t", 1)
            mode, typ, sha = meta.split()
            out[path] = (mode, typ, sha)
    return out


def namestatus(name):
    out = {}
    with open(os.path.join(D, name)) as fh:
        for line in fh:
            st, path = line.rstrip("\n").split("\t", 1)
            out[path] = st
    return out


t_freeze = tree("tree_3050eaec.txt")
t_main = tree("tree_f694a450.txt")
t_local = tree("tree_1c38266a.txt")
t_base = tree("tree_2a69b817.txt")

ns_freeze = namestatus("freeze_namestatus.txt")
ns_local = namestatus("local_namestatus.txt")
ns_main = namestatus("main_namestatus_2a69_f694.txt")

print("freeze changed paths:", len(ns_freeze))
print("local (2a69b817..1c38266a) changed paths:", len(ns_local))

restored = set(ns_local) - {LEDGER, H1008}
print("restored set (local minus ledger, H1008):", len(restored))
print("ledger in local:", LEDGER in ns_local, " H1008 in local:", H1008 in ns_local)

# Each of the restored paths: same blob (and mode) at freeze as at 1c38266a
mismatch = []
missing = []
for p in sorted(restored):
    if p not in t_freeze:
        missing.append(p)
        continue
    if p not in t_local:
        missing.append("(not in 1c38266a) " + p)
        continue
    if t_freeze[p] != t_local[p]:
        mismatch.append((p, t_freeze[p], t_local[p]))
print("restored paths missing from freeze or 1c38266a:", len(missing))
for m in missing:
    print("   ", m)
print("restored paths whose (mode,type,blob) differ freeze vs 1c38266a:", len(mismatch))
for m in mismatch:
    print("   ", m)

# Any local-changed path deleted in local? (status D)
dels = [p for p, s in ns_local.items() if s.startswith("D")]
print("local deletions:", dels)

# The four census instruments on main between 2a69b817 and f694a450
print("--- census instruments ---")
for p in CENSUS4:
    b = t_base.get(p)
    m = t_main.get(p)
    l = t_local.get(p)
    f = t_freeze.get(p)
    print(p)
    print("    base==main:", b == m, " in main-diff:", p in ns_main, " freeze==local:", f == l, " local!=base:", l != b)

# Nothing else in freeze differs from f694a450
allowed = set(restored) | {LEDGER, RELOC}
extra = []
for p, v in t_freeze.items():
    if t_main.get(p) != v:
        if p in allowed or p.startswith(P16):
            continue
        extra.append(p)
deleted = [p for p in t_main if p not in t_freeze]
print("--- freeze vs f694a450 ---")
print("paths differing outside restored+ledger+relocator+phase16-port:", len(extra))
for e in extra:
    print("   ", e)
print("paths in f694a450 deleted in freeze:", len(deleted))
for e in deleted:
    print("   ", e)
p16 = sorted(p for p in t_freeze if p.startswith(P16))
print("phase16-port files:", len(p16))
for p in p16:
    print("   ", p, "in main:", p in t_main)
print("relocator in main:", RELOC in t_main, " in freeze:", RELOC in t_freeze)
# restored paths that are unchanged vs main (i.e. would not appear in freeze diff)
same_as_main = [p for p in restored if t_main.get(p) == t_freeze.get(p)]
print("restored paths identical to main already (no-op landing):", len(same_as_main))
for p in same_as_main:
    print("   ", p)
# restored paths which main ALSO changed between 2a69b817 and f694a450 (collision)
coll = sorted(p for p in restored if p in ns_main)
print("restored paths that main ALSO changed between 2a69b817 and f694a450:", len(coll))
for p in coll:
    print("   ", p, ns_main[p])
# The freeze changed set equals restored | ledger | relocator | p16?
expect = set(restored) | {LEDGER, RELOC} | set(p16)
print("freeze changed set == restored|ledger|relocator|phase16-port:", set(ns_freeze) == expect)
print("  in freeze-diff not expected:", sorted(set(ns_freeze) - expect))
print("  expected not in freeze-diff:", sorted(expect - set(ns_freeze)))
# H1008 at freeze == main?
print("H1008 freeze==main:", t_freeze.get(H1008) == t_main.get(H1008), " main==base:", t_main.get(H1008) == t_base.get(H1008), " local==base:", t_local.get(H1008) == t_base.get(H1008))
print("H1008 changed on main 2a69..f694:", H1008 in ns_main)
# ledger: main changed it since base?
print("ledger changed on main 2a69..f694:", LEDGER in ns_main)
# Modes of added files: any executable bits?
modes = {}
for p in ns_freeze:
    modes.setdefault(t_freeze[p][0], []).append(p)
for m, ps in modes.items():
    print("mode", m, len(ps))
    if m != "100644":
        for p in ps:
            print("    ", p)

#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkE2/e2_excluded.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 6 open() closed.
"""Fork E2 of Lane 16P-R34A: recount round 33's lane archive from the lanes' directories and the kept run output.

usage: e2_excluded.py <tmp/phase16-round33> <ref_4963 root> <tmp root holding phase16-roundNN dirs>
- counts the .py files under lane16PR33A/ and lane16PR33B/ (symlinks not followed) and compares the set with the
  run output's ARCHIVE + EXCLUDED entries;
- for each ARCHIVE entry, checks the archived file exists at 4963cb52 under the printed name;
- for the 16 unrecognised: git blob sha of each (against the two blobs of #2360's files given as argv 4 and 5),
  a byte comparison of the ten scratch copies with their scratch sources, and a unified diff of the control with the
  archived round-32 builder.
"""
import difflib
import hashlib
import os
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()

def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


r33, ref, tmproot, blob_test, blob_check = sys.argv[1:6]


def blob_sha(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


run = _p16_read(os.path.join(r33, "r33_archive_run.txt"), encoding="utf-8").splitlines()
arch, excl = {}, {}
for ln in run:
    m = re.match(r"^ARCHIVE\s+([ab]): (\S+) -> (\S+)$", ln)
    if m:
        arch[(m.group(1), m.group(2))] = m.group(3)
        continue
    m = re.match(r"^EXCLUDED\s+([ab]): (\S+)", ln)
    if m:
        excl[(m.group(1), m.group(2))] = ln
print(f"run output: ARCHIVE {len(arch)}, EXCLUDED {len(excl)}")
for lane, d in (("a", "lane16PR33A"), ("b", "lane16PR33B")):
    base = os.path.join(r33, d)
    found = set()
    others = 0
    for dp, dn, files in os.walk(base, followlinks=False):
        for f in files:
            rel = os.path.relpath(os.path.join(dp, f), base)
            if f.endswith(".py"):
                found.add(rel)
            else:
                others += 1
    a = {k[1] for k in arch if k[0] == lane}
    e = {k[1] for k in excl if k[0] == lane}
    print(f"lane {lane}: .py files on disk {len(found)}; archived {len(a)}; excluded {len(e)}; on disk in neither {len(found - a - e)}; listed but not on disk {len((a | e) - found)}; in both {len(a & e)}; non-.py files {others}")
    for x in sorted(found - a - e)[:10]:
        print("   NEITHER", x)
    for x in sorted((a | e) - found)[:10]:
        print("   NOT ON DISK", x)
missing = [v for v in arch.values() if not os.path.isfile(os.path.join(ref, "util/ad-hoc", v))]
print(f"archived names present at 4963cb52: {len(arch) - len(missing)} of {len(arch)}; target names distinct: {len(set(arch.values()))}")

print("== the 16 unrecognised")
unrec = [ln.split(":", 1)[1].strip() for ln in _p16_lines(os.path.join(r33, "r33_excluded_by_content.txt"), encoding="utf-8") if ln.startswith("   a:")]
base = os.path.join(r33, "lane16PR33A")
for rel in unrec:
    data = _p16_read(os.path.join(base, rel), "rb")
    sha = blob_sha(data)
    note = ""
    if sha == blob_test:
        note = "== #2360's tests/test_tmp_path_literal_check.py blob"
    elif sha == blob_check:
        note = "== #2360's util/tmp_path_literal_check.py blob"
    else:
        m = re.search(r"(tmp/phase16-round\d+/o/[^/]+\.py)$", rel)
        if m:
            src = os.path.join(tmproot, m.group(1)[4:])
            if os.path.isfile(src):
                sdata = _p16_read(src, "rb")
                if sdata == data:
                    note = f"byte copy of {m.group(1)}"
                else:
                    note = f"DIFFERS from {m.group(1)}"
    print(f"  {sha[:8]} {rel}: {note}")
ctl = os.path.join(base, "testroot_mut/tmp/phase16-round32/o/r32_spec_build.py")
archd = os.path.join(ref, "util/ad-hoc/2026-11-09_phase16_r32_o_r32_spec_build.py")
a = _p16_read(archd, encoding="utf-8").splitlines()
b = _p16_read(ctl, encoding="utf-8").splitlines()
d = [ln for ln in difflib.unified_diff(a, b, "archived r32 builder (4963cb52)", "the control", lineterm="", n=0)]
print("control vs the archived round-32 builder:")
for ln in d:
    print("   ", ln[:160])

#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF/f_leg_launcher_default.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F (Lane 16P-R34A): with round 15's census regexes (the archived probe
util/ad-hoc/2026-10-28_phase16_r15_a_p01_e2e_default_census.py), say (1) whether the leg launcher
(util/ad-hoc/2026-09-04_canopy_verify_instance.bash) still defaults a path under the canopy E2E run directory in each
of the tar archives given, and which of its lines hold a system temp-directory literal by main's checker; and (2) of
the 34 defaulting scripts in the first archive, how many take the default only through TMPDIR (a `TMPDIR` on the
defaulting line).

usage: f_leg_launcher_default.py <checker copy> <adhoc tar> [<adhoc tar> ...]
"""
import importlib.util
import re
import sys
import tarfile

RUN_TOKEN = "juniper" + "-e2e"
DEFAULT_RES = [
    re.compile(r"\$\{[A-Za-z0-9_]+:-.*" + re.escape(RUN_TOKEN)),
    re.compile(r"environ\.get\(\s*\"[A-Za-z0-9_]+\"\s*,\s*\"[^\"]*" + re.escape(RUN_TOKEN)),
    re.compile(r"default=\"[^\"]*" + re.escape(RUN_TOKEN)),
]
LEG = "util/ad-hoc/2026-09-04_canopy_verify_instance.bash"
spec = importlib.util.spec_from_file_location("gtmp_checker", sys.argv[1])
chk = importlib.util.module_from_spec(spec)
sys.modules["gtmp_checker"] = chk
spec.loader.exec_module(chk)


def read_tar(path):
    out = {}
    with tarfile.open(path) as tf:
        for m in tf.getmembers():
            if m.isfile():
                out[m.name] = tf.extractfile(m).read()
    return out


def default_lines(data):
    hits = []
    for no, line in enumerate(data.decode("utf-8", "replace").split("\n"), 1):
        if RUN_TOKEN not in line or line.lstrip().startswith("#"):
            continue
        if any(r.search(line) for r in DEFAULT_RES):
            hits.append((no, line.strip()[:150]))
    return hits


for k, tar in enumerate(sys.argv[2:]):
    files = read_tar(tar)
    leg = files.get(LEG)
    print(f"== {tar.split('/')[-1]} (from {tar.split('/')[-3]})")
    if leg is None:
        print("   leg launcher absent")
    else:
        d = default_lines(leg)
        print(f"   leg launcher: {len(d)} defaulting line(s) under the run directory: {d}")
        print(f"   leg launcher: {len(chk.literal_lines(leg))} G-TMP literal line(s): {[(n, t[:110]) for n, t in chk.literal_lines(leg)]}")
    if k == 0:
        rows = {rel: default_lines(data) for rel, data in files.items() if rel.endswith(('.py', '.bash', '.sh'))}
        rows = {rel: d for rel, d in rows.items() if d}
        only_tmpdir = sorted(rel.split('/')[-1] for rel, d in rows.items() if all('TMPDIR' in text for _n, text in d))
        some_tmpdir = sorted(rel.split('/')[-1] for rel, d in rows.items() if any('TMPDIR' in text for _n, text in d))
        print(f"   defaulting scripts {len(rows)}; every defaulting line through TMPDIR: {len(only_tmpdir)}; some: {len(some_tmpdir)}")
        print(f"   {only_tmpdir}")

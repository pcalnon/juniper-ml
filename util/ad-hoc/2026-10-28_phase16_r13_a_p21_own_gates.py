#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 13, Lane 16P-R13A (replay and re-derivation of round 12's pass, records, probes, the G5 tool's ast change and p06's fix) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p21_own_gates.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R13A probe 21: the archive gates on this lane's own probes (p*.py at the lane root): G-TMP lines by
#2360's checker (tools/gtmp_96c5.py), the G5 needle, the archiver's secret and email shapes, and compile."""

import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, HERE / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


gtmp = load("gtmp", "tools/gtmp_96c5.py")
arch = load("arch", "tools/archiver_cc2.py")
needle = "/home/" + "pcalnon"
probes = sorted(p for p in HERE.glob("p[0-9][0-9]_*.py"))
for p in probes:
    data = p.read_bytes()
    t = data.decode("utf-8")
    compile(t, p.name, "exec")
    g = [n for n, _ in gtmp.literal_lines(data)]
    h = [i + 1 for i, ln in enumerate(t.splitlines()) if needle in ln]
    s = bool(arch.SECRET.search(t))
    e = len(arch.emails(t))
    if g or h or s or e:
        print(f"{p.name}: G-TMP lines {g}, G5 lines {h}, secret-shape {s}, emails {e}")
print(f"{len(probes)} probes compiled; any line above is a flag")

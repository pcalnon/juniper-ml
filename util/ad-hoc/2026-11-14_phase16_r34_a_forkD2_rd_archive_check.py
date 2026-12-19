#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkD2/rd_archive_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork D2 of Lane 16P-R34A: round 33's fork's probes against their archived copies.

For each fork_rd/rd_<x>.py: is it byte-equal to o/r33_rd_<x>.py (the copy the orchestrator made), to the pre-fix
copy orch/pre_codeql_o/2026-11-09_phase16_r33_o_r33_rd_<x>.py below its first three lines, and to the archived
ref_4963/util/ad-hoc/2026-11-09_phase16_r33_o_r33_rd_<x>.py below its first three lines? Prints the three header
lines of the first archived file (cut to 150 characters) and one result line per probe. Then: are fork_rd/rd_parity.py
and rd_relocated.py byte copies of round 32's fork's (tmp/phase16-round32/orch/fork_rd/) and of round 32's lane-`o`
copies (tmp/phase16-round32/o/r32_rd_*.py), and of round 32's archived copies below three lines?

usage: rd_archive_check.py <tmp dir holding phase16-round32 and phase16-round33> <ref_4963 root>
"""
import sys
from pathlib import Path

tmp, ref = Path(sys.argv[1]), Path(sys.argv[2])
r33 = tmp / "phase16-round33"
adhoc = ref / "util" / "ad-hoc"
fork_rd = r33 / "orch" / "fork_rd"
shown = False
n_ok = n = 0
for src in sorted(fork_rd.glob("rd_*.py")):
    x = src.stem[3:]
    data = src.read_bytes()
    o_copy = r33 / "o" / f"r33_rd_{x}.py"
    arch = adhoc / f"2026-11-09_phase16_r33_o_r33_rd_{x}.py"
    pre = r33 / "orch" / "pre_codeql_o" / arch.name
    if not arch.exists():
        print(f"{src.name}: NOT ARCHIVED (o/ copy exists: {o_copy.exists()})")
        continue
    n += 1
    a = arch.read_bytes().split(b"\n")
    if not shown:
        for h in a[:3]:
            print("   header:", h.decode("utf-8")[:150])
        shown = True
    body = b"\n".join(a[3:])
    eq_o = o_copy.exists() and o_copy.read_bytes() == data
    eq_arch = body == data
    eq_pre = pre.exists() and b"\n".join(pre.read_bytes().split(b"\n")[3:]) == data
    hdr_ok = a[0].startswith(b"# Archived 2026-11-09") and a[1].startswith(b"# ") and a[2].startswith(b"# ")
    n_ok += eq_o and eq_arch and eq_pre and hdr_ok
    print(f"{src.name}: o/ copy equal {eq_o}; archived below 3 header lines equal {eq_arch}; pre-fix copy below 3 lines equal {eq_pre}; headers shaped {hdr_ok}; {len(data)} bytes")
print(f"# {n_ok} of {n} archived fork probes equal their fork_rd source below the three header lines (and their o/ and pre-fix copies)")
r32 = tmp / "phase16-round32"
for name in ("parity", "relocated"):
    mine = (fork_rd / f"rd_{name}.py").read_bytes()
    f32 = (r32 / "orch" / "fork_rd" / f"rd_{name}.py").read_bytes()
    o32 = (r32 / "o" / f"r32_rd_{name}.py").read_bytes()
    arch32 = adhoc / f"2026-11-09_phase16_r32_o_r32_rd_{name}.py"
    a32 = b"\n".join(arch32.read_bytes().split(b"\n")[3:]) if arch32.exists() else None
    print(f"rd_{name}.py: equals round 32's fork_rd copy {mine == f32}; equals round 32's o/ copy {mine == o32}; equals round 32's archived copy below 3 lines {mine == a32}; archived in round 33: {(adhoc / f'2026-11-09_phase16_r33_o_r33_rd_{name}.py').exists()}; in round 33's o/: {(r33 / 'o' / f'r33_rd_{name}.py').exists()}")

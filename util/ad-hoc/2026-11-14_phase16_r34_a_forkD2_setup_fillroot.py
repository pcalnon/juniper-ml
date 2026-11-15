#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkD2/setup_fillroot.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork D2 of Lane 16P-R34A: build a scratch root for round 33's fill.

Into <root>/tmp/phase16-round33/o/ go the two ARCHIVED fill tools from an extracted tree of `4963cb52`
(`util/ad-hoc/2026-11-09_phase16_r33_o_r33_fill_{json,facts}.py`) with the archiver's three header lines stripped,
under their lane names; into <root>/tmp/phase16-round33/orch/ go byte copies of the kept inputs named on the command
line (from the worktree's tmp/phase16-round33/orch/, read-only). Nothing else is written. The banner tool is NOT
copied, so nothing in the scratch root can insert into a handoff.

usage: setup_fillroot.py <ref_4963 root> <round 33 orch dir> <scratch root> <input name> [<input name> ...]
"""
import shutil
import sys
from pathlib import Path

ref, orch, root = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
o_dst = root / "tmp" / "phase16-round33" / "o"
orch_dst = root / "tmp" / "phase16-round33" / "orch"
o_dst.mkdir(parents=True, exist_ok=True)
orch_dst.mkdir(parents=True, exist_ok=True)
for name in ("fill_json", "fill_facts"):
    src = ref / "util" / "ad-hoc" / f"2026-11-09_phase16_r33_o_r33_{name}.py"
    lines = src.read_bytes().split(b"\n")
    assert lines[0].startswith(b"# Archived 2026-11-09"), lines[0][:40]
    (o_dst / f"r33_{name}.py").write_bytes(b"\n".join(lines[3:]))
    print(f"tool r33_{name}.py: {len(lines) - 3} lines below the header")
for name in sys.argv[4:]:
    shutil.copyfile(orch / name, orch_dst / name)
    print(f"input {name}: {(orch_dst / name).stat().st_size} bytes")

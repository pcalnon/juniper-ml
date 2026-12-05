#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkG/g_gate_script.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R34A, fork G: rebuild round 33's hand-archived gate script from its scratch source by the rule of
r33_archive_bash.py (shebang, the archiver's header() with its third line naming the hand copy and the round, then
the body unchanged) and compare with the archived file byte for byte. Writes a scratch copy of the archived file for
shellcheck.

usage: g_gate_script.py <ref root> <tmp/phase16-round33 dir> <stage_tools dir> <copy out path>
"""
import hashlib
import importlib.util
import sys
from pathlib import Path


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


REF, R33, TOOLS, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
spec = importlib.util.spec_from_file_location("arch", TOOLS / "2026-10-24_archive_phase16_lane_probes.py")
arch = importlib.util.module_from_spec(spec)
spec.loader.exec_module(arch)

src = (R33 / "o" / "r33_rebuild_and_gate.bash").read_text(encoding="utf-8")
label = (R33 / "orch" / "r33_o_label.txt").read_text(encoding="utf-8").strip()
archived_path = REF / "util" / "ad-hoc" / "2026-11-09_phase16_r33_o_r33_rebuild_and_gate.bash"
archived = archived_path.read_text(encoding="utf-8")
first, _, body = src.partition("\n")
head = arch.header("2026-11-09", "33", "o", label, "r33_rebuild_and_gate.bash").split("\n")
head[2] = "# Paths and ports inside are the lane's own. Archived by hand in round 33 with the header of util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py, which copies *.py only."
rebuilt = first + "\n" + "\n".join(head[:3]) + "\n" + body
print("label length:", len(label), "| file bytes:", (R33 / "orch" / "r33_o_label.txt").stat().st_size)
print("archived == rebuilt from source:", archived == rebuilt)
alines = archived.split("\n")
print("line 1:", alines[0])
print("line 2 starts:", alines[1][:60], "... ends:", alines[1][-22:])
print("line 3:", alines[2])
print("line 4:", alines[3])
print("third header line names round 33:", "in round 33" in alines[3], "| the hand copy:", "Archived by hand" in alines[3])
print("body sha256 (source below shebang):", hashlib.sha256(body.encode()).hexdigest()[:16], "| archived below header:", hashlib.sha256("\n".join(alines[4:]).encode()).hexdigest()[:16])
print("mode in tree (from lstree):", [ln.split()[0] for ln in _p16_lines(sys.argv[5], encoding="utf-8") if ln.rstrip().endswith("2026-11-09_phase16_r33_o_r33_rebuild_and_gate.bash")] if len(sys.argv) > 5 else "n/a")
OUT.write_bytes(archived_path.read_bytes())
print("scratch copy for shellcheck:", OUT)

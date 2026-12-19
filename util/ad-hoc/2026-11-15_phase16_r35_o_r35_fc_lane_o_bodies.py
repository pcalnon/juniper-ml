# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'fc_lane_o_bodies.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by hand in round 35 with the header of util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py, after round 35's lane-o archive had run.
"""Round 35's check fork: for every ``tmp/phase16-round35/o/*.py``, rebuild the source from its archived copy as it was
before the CodeQL fixes (``orch/pre_codeql_o/2026-11-15_phase16_r35_o_<name>``) by dropping the archiver's three
header lines (after a shebang, if any), and compare it with ``o/``'s file byte for byte; then say which archived files
differ from their pre-fix copies now (the CodeQL fixes) and whether each of those differs only by the fixer's header
line and edits. Prints one line per mismatch and the totals. Read-only. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round35/orch/fork_check/fc_lane_o_bodies.py
"""

from pathlib import Path

O = Path("tmp/phase16-round35/o")
PRE = Path("tmp/phase16-round35/orch/pre_codeql_o")
ARCH = Path("util/ad-hoc")
same = mism = fixed = 0
for src in sorted(O.glob("*.py")):
    name = f"2026-11-15_phase16_r35_o_{src.name}"
    pre = (PRE / name).read_text(encoding="utf-8")
    lines = pre.split("\n")
    start = 1 if lines[0].startswith("#!") else 0
    heads = lines[start:start + 3]
    ok_head = heads[0].startswith("# Archived 2026-11-15: Phase 16 review, round 35, ") and heads[1].startswith("# Its own probe") and heads[2].startswith("# Paths and ports")
    rebuilt = "\n".join(lines[:start] + lines[start + 3:])
    if ok_head and rebuilt == src.read_text(encoding="utf-8"):
        same += 1
    else:
        mism += 1
        print(f"MISMATCH {src.name} (header ok: {ok_head})")
    if (ARCH / name).read_text(encoding="utf-8") != pre:
        fixed += 1
        print(f"FIXED SINCE ARCHIVE {name}")
print(f"TOTAL {same} archived bodies equal o/'s, {mism} not; {fixed} changed since the archive")

# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_probes/unrec_cmp.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Re-derive the 17 excluded-but-unrecognised files' nature by byte comparison (Lane 16P-R32A fork, item 4).

Usage: python3 -B unrec_cmp.py <tmp dir of the worktree>
"""

import difflib
import sys
from pathlib import Path

PAIRS = [
    ("buildroot/tmp/phase16-round19/o/r19_wrap_items.py", "phase16-round19/o/r19_wrap_items.py"),
    ("buildroot/tmp/phase16-round19/o/r19_wrap_spans.py", "phase16-round19/o/r19_wrap_spans.py"),
    ("fill_body.py", "phase16-round30/o/r30_fill_facts.py"),
    ("fillroot/fill_facts.py", "phase16-round30/o/r30_fill_facts.py"),
    ("moveroot/tmp/phase16-round30/o/r30_build_pass.py", "phase16-round30/o/r30_build_pass.py"),
    ("moveroot/tmp/phase16-round30/o/r30_fill_facts.py", "phase16-round30/o/r30_fill_facts.py"),
    ("moveroot/tmp/phase16-round30/o/r30_replace_lines.py", "phase16-round30/o/r30_replace_lines.py"),
    ("moveroot/tmp/phase16-round30/o/r30_spec_build.py", "phase16-round30/o/r30_spec_build.py"),
    ("moveroot/tmp/phase16-round30/o/r30_test_builder.py", "phase16-round30/o/r30_test_builder.py"),
    ("para_sweep.py", "phase16-round30/o/r30_para_sweep.py"),
    ("short_lines.py", "phase16-round30/o/r30_short_lines.py"),
    ("testroot/tmp/phase16-round22/o/r22_spec_build.py", "phase16-round22/o/r22_spec_build.py"),
    ("testroot/tmp/phase16-round29/o/r29_spec_build.py", "phase16-round29/o/r29_spec_build.py"),
    ("testroot_mut/tmp/phase16-round22/o/r22_spec_build.py", "phase16-round22/o/r22_spec_build.py"),
    ("testroot_mut/tmp/phase16-round29/o/r29_spec_build.py", "phase16-round29/o/r29_spec_build.py"),
]


def main():
    tmp = Path(sys.argv[1])
    lane = tmp / "phase16-round31/lane16PR31A"
    same = 0
    for a, b in PAIRS:
        eq = (lane / a).read_bytes() == (tmp / b).read_bytes()
        same += eq
        print(("COPY     " if eq else "DIFFERS  ") + f"{a} vs tmp/{b}")
    print(f"byte copies: {same} of {len(PAIRS)}")
    # the extraction: round 29's move tool's pre-fix archived copy below the archiver's three header lines
    ext = (lane / "f_facts/counts/move_tools_pre_codeql_body.py").read_text(encoding="utf-8")
    cands = sorted(tmp.glob("phase16-round29/orch/pre_codeql_o/*move_tools*.py")) + sorted(tmp.glob("phase16-round30/orch/pre_codeql_o/*r29*move_tools*.py"))
    for c in cands:
        t = c.read_text(encoding="utf-8")
        lines = t.split("\n")
        body = "\n".join(lines[3:]) if not lines[0].startswith("#!") else lines[0] + "\n" + "\n".join(lines[4:])
        print(f"extraction == {c.relative_to(tmp)} below 3 header lines: {ext == body}; == whole: {ext == t}")
    kept = tmp / "phase16-round31/orch/r31_r29_move_tools_pre_codeql_body.txt"
    if kept.exists():
        print("extraction == orch/r31_r29_move_tools_pre_codeql_body.txt:", ext == kept.read_text(encoding="utf-8"))
    # the control
    mut = (lane / "testroot_mut/tmp/phase16-round30/o/r30_spec_build.py").read_text(encoding="utf-8")
    orig = (tmp / "phase16-round30/o/r30_spec_build.py").read_text(encoding="utf-8")
    d = [ln for ln in difflib.unified_diff(orig.splitlines(), mut.splitlines(), n=0, lineterm="") if ln[:1] in "+-" and not ln.startswith(("+++", "---"))]
    print(f"control vs tmp/phase16-round30/o/r30_spec_build.py: {len(d)} changed lines")
    for ln in d:
        print("   ", ln[:200])


if __name__ == "__main__":
    main()

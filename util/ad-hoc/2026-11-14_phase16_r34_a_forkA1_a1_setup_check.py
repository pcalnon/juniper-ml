#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkA1/a1_setup_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork A1 of Lane 16P-R34A: make a scratch root in which tmp/phase16-round34/o/r34_pre_test_builder.py can be rerun
(lane brief, item 2, "The builder and its check"): run in the worktree it rewrites orch/r34_pre_test_p2_spec.txt.

usage: a1_setup_check.py <dest root> [--tree-from-ref]

Copies the check, the two builders, round 33's spec source, spec, build output and template_mid_consts.txt, and the
ten files of tmp/phase16-round34/orch/tree_36ef/ (or, with --tree-from-ref, the same ten paths from the lane's
ref_36ef/, the `git archive` extraction of 36ef1019) to the same relative paths under <dest root>.
"""
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LANE = HERE.parent
WT = LANE.parent.parent.parent
R33 = "tmp/phase16-round33"
R34 = "tmp/phase16-round34"
FILES = [
    f"{R34}/o/r34_pre_test_builder.py",
    f"{R34}/o/r34_spec_build.py",
    f"{R33}/o/r33_spec_build.py",
    f"{R33}/orch/r33_spec_src.txt",
    f"{R33}/orch/r33_spec.txt",
    f"{R33}/orch/r33_build_stdout.txt",
    f"{R33}/orch/template_mid_consts.txt",
]


def main() -> None:
    dest = Path(sys.argv[1]).resolve()
    assert str(dest).startswith(str(HERE))
    from_ref = "--tree-from-ref" in sys.argv[2:]
    for rel in FILES:
        (dest / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(WT / rel, dest / rel)
    consts = re.findall(r'^(\w+) = "([^"]+)"$', (WT / R33 / "orch/template_mid_consts.txt").read_text(encoding="utf-8"), re.MULTILINE)
    for c, p in consts:
        src = (LANE / "ref_36ef" / p) if from_ref else (WT / R34 / "orch/tree_36ef" / p)
        dst = dest / R34 / "orch/tree_36ef" / p
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
        print(c, p, dst.stat().st_size)
    print(f"{len(consts)} file constants; tree from {'ref_36ef' if from_ref else 'orch/tree_36ef'}")


if __name__ == "__main__":
    main()

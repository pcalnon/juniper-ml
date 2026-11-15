#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkA1/a1_setup_build.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork A1 of Lane 16P-R34A: make a scratch root for round 34's pre-launch pass's build (lane brief, item 2).

usage: a1_setup_build.py <dest root> <values file name in orch/>

Copies into <dest root>, at the same relative paths:
- 4963cb52's 4 files, from the lane's ref_4963/ (a `git archive` extraction, each text file byte-equal to its blob);
- the build's inputs from the worktree's tmp/phase16-round34/orch/ (read-only there);
- round 19's r19_wrap_items.py and r19_wrap_spans.py;
- tmp/phase16-round34/o/'s r34_spec_build.py, r34_wrap_q.py and r34_pre_build_pass.py;
- 1e5ac104's copy of round 15's generator, from the lane's ref_1e5a/.
Prints each copied file's size and sha256.
"""
import hashlib
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LANE = HERE.parent
WT = LANE.parent.parent.parent  # the worktree root
assert WT.name == "distributed-giggling-clarke", WT

D = "prompts/thread-handoff_automated-prompts"
FOUR = [
    "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    f"{D}/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    f"{D}/HANDOFF_2026-10-03_canopy-consolidated.md",
]
ORCH_INPUTS = [
    "r34_pre_src_h1025.txt",
    "r34_pre_src_ledger.txt",
    "r34_pre_src_rest.txt",
    "r34_pre_record_part1.txt",
    "r34_pre_record_part2.txt",
    "r34_pre_doc_src.txt",
    "r34_pre_template_head.txt",
    "r34_pre_template_mid_consts.txt",
    "r34_pre_template_tail.txt",
]
TOOLS = [
    "tmp/phase16-round19/o/r19_wrap_items.py",
    "tmp/phase16-round19/o/r19_wrap_spans.py",
    "tmp/phase16-round34/o/r34_spec_build.py",
    "tmp/phase16-round34/o/r34_wrap_q.py",
    "tmp/phase16-round34/o/r34_pre_build_pass.py",
]
GEN = "util/ad-hoc/2026-10-28_phase16_r15_o_gen_pass_r15.py"


def put(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)
    data = dst.read_bytes()
    print(f"{hashlib.sha256(data).hexdigest()[:16]} {len(data):8d} {dst}")


def main() -> None:
    dest = Path(sys.argv[1]).resolve()
    assert str(dest).startswith(str(HERE)), "destination must be under the fork's directory"
    values = sys.argv[2]
    for rel in FOUR:
        put(LANE / "ref_4963" / rel, dest / rel)
    for name in ORCH_INPUTS + [values]:
        put(WT / "tmp/phase16-round34/orch" / name, dest / "tmp/phase16-round34/orch" / name)
    for rel in TOOLS:
        put(WT / rel, dest / rel)
    put(LANE / "ref_1e5a" / GEN, dest / GEN)


if __name__ == "__main__":
    main()

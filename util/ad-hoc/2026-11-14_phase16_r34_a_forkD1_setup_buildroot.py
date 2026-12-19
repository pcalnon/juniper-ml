#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkD1/setup_buildroot.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork D1 (Lane 16P-R34A): build the scratch root that lane brief item 8 describes for round 33's build.

usage: setup_buildroot.py <dest root> <archived|stripped>

Into <dest root> go, at the same relative paths:
- 36ef1019's ten files (from the lane's ref_36ef/);
- tmp/phase16-round33/orch/'s inputs: r33_src_{h1025,ledger,rest}.txt, r33_{record,archive}_src.txt,
  template_{head,tail}.txt, template_doc_src.txt, template_mid_consts.txt (copied from the worktree's tmp/, read-only);
- round 19's tmp/phase16-round19/o/r19_wrap_items.py and r19_wrap_spans.py;
- 4963cb52's copies (from ref_4963/) of the generator at its own path, of ..._r33_o_r33_spec_build.py as
  tmp/phase16-round33/o/r33_spec_build.py, of ..._r33_o_r33_wrap_q.py as tmp/phase16-round33/o/r33_wrap_q.py, and of
  ..._r33_o_r33_build_pass.py at its own util/ad-hoc path.
With "stripped", the archiver's three header lines are removed from the three round-33 tools (the generator, a
round-15 archive that the original build also ran as archived, is never stripped). Prints what it copied, and for
each round-33 tool whether its text below the header equals tmp/phase16-round33/o/'s source.
"""
import shutil
import sys
from pathlib import Path

LANE = Path(__file__).resolve().parent.parent
WT = LANE.parent.parent.parent  # the worktree root: .../distributed-giggling-clarke
R33 = WT / "tmp" / "phase16-round33"
R19 = WT / "tmp" / "phase16-round19"
D = "prompts/thread-handoff_automated-prompts"
TEN = [
    "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    f"{D}/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
    f"{D}/HANDOFF_2026-10-03_canopy-consolidated.md",
    f"{D}/HANDOFF_2026-11-07_canopy-phase16-round30-reports-in-pass-next.md",
    f"{D}/HANDOFF_2026-11-08_canopy-phase16-round30-frozen-round31-next.md",
    f"{D}/HANDOFF_2026-11-08_canopy-phase16-round31-reports-in-pass-next.md",
    f"{D}/HANDOFF_2026-11-08_canopy-phase16-round31-frozen-round32-next.md",
    f"{D}/HANDOFF_2026-11-09_canopy-phase16-round32-reports-in-pass-next.md",
]
ORCH_INPUTS = [
    "r33_src_h1025.txt", "r33_src_ledger.txt", "r33_src_rest.txt", "r33_record_src.txt", "r33_archive_src.txt",
    "template_head.txt", "template_tail.txt", "template_doc_src.txt", "template_mid_consts.txt",
]
TOOLS = {  # archived name -> (destination in the root, name in round 33's o/)
    "util/ad-hoc/2026-11-09_phase16_r33_o_r33_spec_build.py": ("tmp/phase16-round33/o/r33_spec_build.py", "r33_spec_build.py"),
    "util/ad-hoc/2026-11-09_phase16_r33_o_r33_wrap_q.py": ("tmp/phase16-round33/o/r33_wrap_q.py", "r33_wrap_q.py"),
    "util/ad-hoc/2026-11-09_phase16_r33_o_r33_build_pass.py": ("util/ad-hoc/2026-11-09_phase16_r33_o_r33_build_pass.py", "r33_build_pass.py"),
}
GEN = "util/ad-hoc/2026-10-28_phase16_r15_o_gen_pass_r15.py"


def put(src: Path, dst: Path):
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)


def main():
    dest, variant = Path(sys.argv[1]).resolve(), sys.argv[2]
    assert variant in ("archived", "stripped")
    assert LANE in dest.parents, "destination must be inside the lane's scratch"
    for rel in TEN:
        put(LANE / "ref_36ef" / rel, dest / rel)
    for name in ORCH_INPUTS:
        put(R33 / "orch" / name, dest / "tmp/phase16-round33/orch" / name)
    for name in ("r19_wrap_items.py", "r19_wrap_spans.py"):
        put(R19 / "o" / name, dest / "tmp/phase16-round19/o" / name)
    put(LANE / "ref_4963" / GEN, dest / GEN)
    for arch, (rel, oname) in TOOLS.items():
        text = (LANE / "ref_4963" / arch).read_text(encoding="utf-8")
        head, body = text.split("\n", 3)[:3], text.split("\n", 3)[3]
        assert all(h.startswith("#") for h in head), head
        src = (R33 / "o" / oname).read_text(encoding="utf-8")
        print(f"{arch}: below its 3 header lines equals tmp/phase16-round33/o/{oname}: {body == src}")
        out = dest / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text if variant == "archived" else body, encoding="utf-8")
    print(f"built {dest} ({variant}): {len(TEN)} files at 36ef1019, {len(ORCH_INPUTS)} orch inputs, 2 round-19 tools, the generator, 3 round-33 tools")


if __name__ == "__main__":
    main()

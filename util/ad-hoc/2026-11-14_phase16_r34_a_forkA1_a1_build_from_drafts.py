#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkA1/a1_build_from_drafts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork A1 of Lane 16P-R34A: build the pass from the fork's DRAFTS as it returned them, with the final values, and
show what differs from the frozen pass: that difference is what the orchestrator's four edits made of the pass.

usage: a1_build_from_drafts.py   (from forkA1/; needs build_final/ as a1_setup_build.py made it)

Copies build_final/ to build_drafts/, restores 4963cb52's four files there, replaces the six build inputs that have a
draft (the three spec sources, the record's two parts and the docstring source) with the fork's drafts from
tmp/phase16-round34/orch/fork_pre/, runs the build with r34_pre_values_final.json, applies the pass it wrote to the
four files (in build_drafts/_applied/), and prints the line hunks by which each of the four results, and the pass,
differ from 1e5ac104's.
"""
import difflib
import shutil
import subprocess  # nosec B404 - fixed argv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LANE = HERE.parent
WT = LANE.parent.parent.parent
FP = WT / "tmp/phase16-round34/orch/fork_pre"
D = "prompts/thread-handoff_automated-prompts"
FOUR = [
    "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    f"{D}/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    f"{D}/HANDOFF_2026-10-03_canopy-consolidated.md",
]
PASS = "util/ad-hoc/2026-11-13_phase16_ledger_round34_prelaunch_corrections.py"
DRAFTS = {
    "pre_src_h1025.txt": "r34_pre_src_h1025.txt",
    "pre_src_ledger.txt": "r34_pre_src_ledger.txt",
    "pre_src_rest.txt": "r34_pre_src_rest.txt",
    "pre_record_part1.txt": "r34_pre_record_part1.txt",
    "pre_record_part2.txt": "r34_pre_record_part2.txt",
    "pre_doc_src.txt": "r34_pre_doc_src.txt",
}


def hunks(a, b, label):
    al, bl = a.split("\n"), b.split("\n")
    sm = difflib.SequenceMatcher(None, al, bl, autojunk=False)
    n = 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        n += 1
        print(f"  [{label}] hunk {n}: from-drafts lines {i1 + 1}-{i2} ({i2 - i1}) -> frozen lines {j1 + 1}-{j2} ({j2 - j1})")
        for ln in al[i1:i2][:12]:
            print("    - " + ln[:200])
        for ln in bl[j1:j2][:12]:
            print("    + " + ln[:200])
    print(f"  [{label}] {n} hunk(s); from-drafts {len(al)} lines, frozen {len(bl)} lines")


root = HERE / "build_drafts"
if root.exists():
    shutil.rmtree(root)
shutil.copytree(HERE / "build_final", root)
for rel in FOUR:
    shutil.copyfile(LANE / "ref_4963" / rel, root / rel)
for draft, name in DRAFTS.items():
    shutil.copyfile(FP / draft, root / "tmp/phase16-round34/orch" / name)
r = subprocess.run([sys.executable, "-B", "tmp/phase16-round34/o/r34_pre_build_pass.py", "tmp/phase16-round34/orch/r34_pre_values_final.json", "2,197", "1,781"], cwd=root, capture_output=True, text=True, check=False)  # nosec B603
print("build from the drafts: exit", r.returncode, (r.stderr.strip().splitlines() or [""])[-1][:200])
for ln in r.stdout.splitlines():
    if " GROW 161-" in ln or " GROW 332-" in ln or "lines, widest 118, over" in ln:
        print("  ", ln[:160])
app = root / "_applied"
for rel in FOUR:
    (app / rel).parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(LANE / "ref_4963" / rel, app / rel)
(app / PASS).parent.mkdir(parents=True, exist_ok=True)
shutil.copyfile(root / PASS, app / PASS)
r = subprocess.run([sys.executable, "-B", PASS], cwd=app, capture_output=True, text=True, check=False)  # nosec B603
print("apply:", r.returncode, r.stdout.strip(), r.stderr.strip()[:200])
for rel in FOUR:
    a = (app / rel).read_text(encoding="utf-8")
    b = (LANE / "ref_1e5a" / rel).read_text(encoding="utf-8")
    name = rel.rsplit("/", 1)[1]
    print(f"{'EQUAL ' if a == b else 'DIFFER'} {name}")
    if a != b:
        hunks(a, b, name[:26])

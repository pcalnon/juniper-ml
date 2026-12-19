#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkA1/a1_mutant_effects.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork A1 of Lane 16P-R34A: what the two builder paths that P2 cannot see do in practice. Deliberate controls.

usage: a1_mutant_effects.py   (from forkA1/; needs chk_mut_maxend/, chk_mut_hashcol/ and build_final/)

Runs the two mutant builders that a1_check_mutations.py made (one ignoring a maximum end line, one without the
column-0 ``#`` rule):
1. on round 33's T1, T2 and T2b inputs (rounds 32's, 31's and 25's source specs on their kept trees), and says whether
   each mutant still rebuilds the round's kept spec byte for byte, that is, whether that regression would catch it;
2. on the pre-launch pass's own spec source in build_final/, and prints a line diff of the mutant's spec against the
   real one: what each path changed in this pass.
Writes only under forkA1/mut_fx/.
"""
import difflib
import subprocess  # nosec B404 - fixed argv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WT = HERE.parent.parent.parent.parent
TMP = WT / "tmp"
sys.path.insert(0, str(HERE))
OUT = HERE / "mut_fx"
OUT.mkdir(exist_ok=True)
D = "prompts/thread-handoff_automated-prompts"
COMMON = {
    "LEDGER": "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "H_1025": f"{D}/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "H_PARENT": f"{D}/HANDOFF_2026-10-03_canopy-consolidated.md",
    "PR_DRAFT": "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "ARCHIVE_RUNS": "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
}
FILES25 = dict(COMMON, H_R23RP=f"{D}/HANDOFF_2026-11-01_canopy-phase16-round23-reports-in-pass-next.md", H_1103=f"{D}/HANDOFF_2026-11-03_canopy-phase16-round23-sources-written-build-next.md", H_R24RP=f"{D}/HANDOFF_2026-11-03_canopy-phase16-round24-reports-in-pass-next.md")
FILES31 = dict(
    COMMON,
    H_R25F=f"{D}/HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md",
    H_R28RP=f"{D}/HANDOFF_2026-11-06_canopy-phase16-round28-reports-in-pass-next.md",
    H_R29RP=f"{D}/HANDOFF_2026-11-06_canopy-phase16-round29-reports-in-pass-next.md",
    H_R29F=f"{D}/HANDOFF_2026-11-07_canopy-phase16-round29-frozen-round30-next.md",
    H_R30RP=f"{D}/HANDOFF_2026-11-07_canopy-phase16-round30-reports-in-pass-next.md",
)
FILES32 = dict(
    COMMON,
    H_R25F=f"{D}/HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md",
    H_R28RP=f"{D}/HANDOFF_2026-11-06_canopy-phase16-round28-reports-in-pass-next.md",
    H_R30F=f"{D}/HANDOFF_2026-11-08_canopy-phase16-round30-frozen-round31-next.md",
    H_R31RP=f"{D}/HANDOFF_2026-11-08_canopy-phase16-round31-reports-in-pass-next.md",
)
CASES = [
    ("T1 (round 32's spec)", TMP / "phase16-round32/orch/r32_spec_src.txt", TMP / "phase16-round32/orch/r32_spec.txt", TMP / "phase16-round33/orch/tree_1067", FILES32),
    ("T2 (round 31's spec)", TMP / "phase16-round31/orch/r31_spec_src.txt", TMP / "phase16-round31/orch/r31_spec.txt", TMP / "phase16-round32/orch/tree_36f4", FILES31),
    ("T2b (round 25's spec)", TMP / "phase16-round25/orch/r25_spec_src.txt", TMP / "phase16-round25/orch/r25_spec.txt", TMP / "phase16-round26/orch/tree_c356", FILES25),
]
PRE_FILES = {
    "LEDGER": COMMON["LEDGER"],
    "H_1025": COMMON["H_1025"],
    "PR_DRAFT": COMMON["PR_DRAFT"],
    "H_PARENT": COMMON["H_PARENT"],
}
for mut in ("maxend", "hashcol"):
    builder = HERE / f"chk_mut_{mut}/tmp/phase16-round34/o/r34_spec_build.py"
    print(f"===== mutant {mut}")
    for tag, src, want, tree, files in CASES:
        out = OUT / f"{mut}_{tag.split()[0]}_spec.txt"
        r = subprocess.run([sys.executable, "-B", str(builder), str(src), str(out)] + [f"{c}={tree / p}" for c, p in files.items()], capture_output=True, text=True, check=False)  # nosec B603
        same = r.returncode == 0 and out.read_bytes() == want.read_bytes()
        print(f"  {tag}: exit {r.returncode}; rebuilds the kept spec byte for byte: {same} -> the regression {'does NOT catch' if same else 'catches'} this mutant")
    root = HERE / "build_final"
    out = OUT / f"{mut}_pre_spec.txt"
    r = subprocess.run([sys.executable, "-B", str(builder), "tmp/phase16-round34/orch/r34_pre_spec_src.txt", str(out)] + [f"{c}={p}" for c, p in PRE_FILES.items()], cwd=root, capture_output=True, text=True, check=False)  # nosec B603
    real = (root / "tmp/phase16-round34/orch/r34_pre_spec.txt").read_text(encoding="utf-8").split("\n")
    print(f"  the pre-launch spec by this mutant: exit {r.returncode}")
    if r.returncode:
        print("   ", r.stderr.strip()[-400:])
        continue
    got = out.read_text(encoding="utf-8").split("\n")
    stops = [ln for ln in r.stdout.splitlines() if "GROW" in ln]
    real_stops = [ln for ln in (root.parent / "a1_build_final_stdout.txt").read_text(encoding="utf-8").splitlines() if " GROW " in ln]
    for a, b in zip(real_stops, stops):
        if a != b:
            print(f"    real  : {a}")
            print(f"    mutant: {b}")
    n = 0
    for ln in difflib.unified_diff(real, got, "real spec", f"{mut} mutant's spec", lineterm="", n=0):
        n += 1
        if n <= 40:
            print("    " + ln[:200])
    print(f"    ({n} diff lines)")

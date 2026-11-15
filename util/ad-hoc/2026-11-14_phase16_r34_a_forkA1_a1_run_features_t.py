#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkA1/a1_run_features_t.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork A1 of Lane 16P-R34A: the builder code paths that round 33's T1, T2 and T2b exercised (rounds 32's, 31's and
25's specs on their trees), by a1_builder_features.py and a1_retry_why.py, run on the scratch copy of round 34's
builder (AST-equal to round 33's). Reads the earlier rounds' sources and trees in place, read-only; writes its specs
under forkA1/feat_t/.

usage: a1_run_features_t.py   (from forkA1/)
"""
import subprocess  # nosec B404 - fixed argv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WT = HERE.parent.parent.parent.parent
TMP = WT / "tmp"
BUILDER = HERE / "chk_root/tmp/phase16-round34/o/r34_spec_build.py"
D = "prompts/thread-handoff_automated-prompts"
COMMON = {
    "LEDGER": "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "H_1025": f"{D}/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "H_PARENT": f"{D}/HANDOFF_2026-10-03_canopy-consolidated.md",
    "PR_DRAFT": "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "ARCHIVE_RUNS": "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
}
FILES25 = dict(
    COMMON,
    H_R23RP=f"{D}/HANDOFF_2026-11-01_canopy-phase16-round23-reports-in-pass-next.md",
    H_1103=f"{D}/HANDOFF_2026-11-03_canopy-phase16-round23-sources-written-build-next.md",
    H_R24RP=f"{D}/HANDOFF_2026-11-03_canopy-phase16-round24-reports-in-pass-next.md",
)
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
    ("T1", TMP / "phase16-round32/orch/r32_spec_src.txt", TMP / "phase16-round32/orch/r32_spec.txt", TMP / "phase16-round33/orch/tree_1067", FILES32),
    ("T2", TMP / "phase16-round31/orch/r31_spec_src.txt", TMP / "phase16-round31/orch/r31_spec.txt", TMP / "phase16-round32/orch/tree_36f4", FILES31),
    ("T2b", TMP / "phase16-round25/orch/r25_spec_src.txt", TMP / "phase16-round25/orch/r25_spec.txt", TMP / "phase16-round26/orch/tree_c356", FILES25),
]
out_dir = HERE / "feat_t"
out_dir.mkdir(exist_ok=True)
for tag, src, want, tree, files in CASES:
    args = [f"{c}={tree / p}" for c, p in files.items()]
    for tool, suffix in (("a1_builder_features.py", "feat"), ("a1_retry_why.py", "retry")):
        out = out_dir / f"{tag}_{suffix}_spec.txt"
        r = subprocess.run([sys.executable, "-B", str(HERE / tool), str(BUILDER), str(src), str(out), *args], capture_output=True, text=True, check=False)  # nosec B603
        text = r.stdout if r.returncode == 0 else f"EXIT {r.returncode}: {r.stderr[-500:]}"
        if suffix == "feat":
            # keep only the feature summary
            text = text[text.index("== features"):] if "== features" in text else text
        print(f"##### {tag} ({suffix}); spec equals the round's kept spec: {out.exists() and out.read_bytes() == want.read_bytes()}")
        print(text.replace(str(TMP) + "/", "tmp/"))

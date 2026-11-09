# Archived 2026-11-09: Phase 16 review, round 32, The orchestrator of round 32 (its report and lane archives with their excludes, the excluded files' comparison by blob and by bytes, two banners' writers' versions, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 32's findings, its citation sweep by phrase class, its building of the round-32 pass and its banners, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r32_rd_spec_trial.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 32 (fork of session 6290230e): validate round 32's three drafted sources by running the round's builder,
``tmp/phase16-round32/o/r32_spec_build.py``, on their concatenation with the nine file constants the pass edits (round
31's ten less the round-29 reports-in, round-29 frozen and round-30 reports-in handoffs, plus the round-30 frozen and
round-31 reports-in handoffs as ``H_R30F`` and ``H_R31RP``), writing ``fork_rd/spec_src_<tag>.txt``,
``fork_rd/spec_<tag>.txt`` and ``fork_rd/spec_<tag>_stdout.txt``, and printing the builder's exit and stdout. Usage,
from the juniper-ml worktree root:
    python3 -B tmp/phase16-round32/orch/fork_rd/rd_spec_trial.py <tag>
"""

import subprocess  # nosec B404 - runs the round's own builder with fixed argv
import sys
from pathlib import Path

ORCH = Path("tmp/phase16-round32/orch")
D = ORCH / "fork_rd"
P = "prompts/thread-handoff_automated-prompts/"
FILES = {
    "LEDGER": "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "H_1025": P + "HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "PR_DRAFT": "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "ARCHIVE_RUNS": "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
    "H_PARENT": P + "HANDOFF_2026-10-03_canopy-consolidated.md",
    "H_R25F": P + "HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md",
    "H_R28RP": P + "HANDOFF_2026-11-06_canopy-phase16-round28-reports-in-pass-next.md",
    "H_R30F": P + "HANDOFF_2026-11-08_canopy-phase16-round30-frozen-round31-next.md",
    "H_R31RP": P + "HANDOFF_2026-11-08_canopy-phase16-round31-reports-in-pass-next.md",
}


def main():
    tag = sys.argv[1]
    src = D / f"spec_src_{tag}.txt"
    src.write_text("".join((ORCH / f"r32_src_{s}.txt").read_text(encoding="utf-8") for s in ("h1025", "ledger", "rest")), encoding="utf-8")
    out = D / f"spec_{tag}.txt"
    r = subprocess.run([sys.executable, "-B", "tmp/phase16-round32/o/r32_spec_build.py", str(src), str(out), *(f"{k}={v}" for k, v in FILES.items())], capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
    (D / f"spec_{tag}_stdout.txt").write_text(r.stdout + r.stderr, encoding="utf-8")
    print(f"exit {r.returncode}")
    print(r.stdout + r.stderr)


if __name__ == "__main__":
    main()

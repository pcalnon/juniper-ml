# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_rd_spec_trial.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 33 (fork of session 4d06bd18): validate round 33's three drafted sources by running the round's builder,
``tmp/phase16-round33/o/r33_spec_build.py``, on their concatenation with the file constants the pass edits (round 32's
nine less the round-25 frozen and round-28 reports-in handoffs, plus the round-31 frozen and round-32 reports-in
handoffs as ``H_R31F`` and ``H_R32RP``; with ``extra``, also the round-30 reports-in handoff as ``H_R30RP`` and the
block in ``orch/r33_src_extra_r30rp.txt``), writing ``fork_rd/spec_src_<tag>.txt``, ``fork_rd/spec_<tag>.txt`` and
``fork_rd/spec_<tag>_stdout.txt``, and printing the builder's exit and stdout. Round 32's fork's ``rd_spec_trial.py``
moved to round 33. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round33/orch/fork_rd/rd_spec_trial.py <tag> [extra]
"""

import subprocess  # nosec B404 - runs the round's own builder with fixed argv
import sys
from pathlib import Path

ORCH = Path("tmp/phase16-round33/orch")
D = ORCH / "fork_rd"
P = "prompts/thread-handoff_automated-prompts/"
FILES = {
    "LEDGER": "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "H_1025": P + "HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "PR_DRAFT": "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "ARCHIVE_RUNS": "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
    "H_PARENT": P + "HANDOFF_2026-10-03_canopy-consolidated.md",
    "H_R30F": P + "HANDOFF_2026-11-08_canopy-phase16-round30-frozen-round31-next.md",
    "H_R31RP": P + "HANDOFF_2026-11-08_canopy-phase16-round31-reports-in-pass-next.md",
    "H_R31F": P + "HANDOFF_2026-11-08_canopy-phase16-round31-frozen-round32-next.md",
    "H_R32RP": P + "HANDOFF_2026-11-09_canopy-phase16-round32-reports-in-pass-next.md",
}
EXTRA = {"H_R30RP": P + "HANDOFF_2026-11-07_canopy-phase16-round30-reports-in-pass-next.md"}


def main():
    tag = sys.argv[1]
    extra = "extra" in sys.argv[2:]
    names = [f"r33_src_{s}.txt" for s in ("h1025", "ledger", "rest")] + (["r33_src_extra_r30rp.txt"] if extra else [])
    src = D / f"spec_src_{tag}.txt"
    src.write_text("".join((ORCH / n).read_text(encoding="utf-8") for n in names), encoding="utf-8")
    out = D / f"spec_{tag}.txt"
    files = dict(FILES, **(EXTRA if extra else {}))
    r = subprocess.run([sys.executable, "-B", "tmp/phase16-round33/o/r33_spec_build.py", str(src), str(out), *(f"{k}={v}" for k, v in files.items())], capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
    (D / f"spec_{tag}_stdout.txt").write_text(r.stdout + r.stderr, encoding="utf-8")
    print(f"exit {r.returncode}")
    print(r.stdout + r.stderr)


if __name__ == "__main__":
    main()

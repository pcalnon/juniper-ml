# Archived 2026-11-09: Phase 16 review, round 32, The orchestrator of round 32 (its report and lane archives with their excludes, the excluded files' comparison by blob and by bytes, two banners' writers' versions, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 32's findings, its citation sweep by phrase class, its building of the round-32 pass and its banners, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r32_rd_extract.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 32 (fork of session 6290230e): extract the files round 32's pass may edit, as committed at a given revision
(``1067347f``, the freeze), into ``tmp/phase16-round32/orch/fork_rd/x/<KEY>_<rev8>.md`` by ``git show``, so that every
line number the pass's sources cite is read from the frozen blob and not from a working tree a later step may change.
Prints each key, its path and its line count. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round32/orch/fork_rd/rd_extract.py <rev>
"""

import subprocess  # nosec B404 - runs git show with fixed argv
import sys
from pathlib import Path

P = "prompts/thread-handoff_automated-prompts/"
FILES = {
    "LEDGER": "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "H_1025": P + "HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "PR_DRAFT": "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "ARCHIVE_RUNS": "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
    "H_PARENT": P + "HANDOFF_2026-10-03_canopy-consolidated.md",
    "H_R25F": P + "HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md",
    "H_R28RP": P + "HANDOFF_2026-11-06_canopy-phase16-round28-reports-in-pass-next.md",
    "H_R29RP": P + "HANDOFF_2026-11-06_canopy-phase16-round29-reports-in-pass-next.md",
    "H_R29F": P + "HANDOFF_2026-11-07_canopy-phase16-round29-frozen-round30-next.md",
    "H_R30RP": P + "HANDOFF_2026-11-07_canopy-phase16-round30-reports-in-pass-next.md",
    "H_R30F": P + "HANDOFF_2026-11-08_canopy-phase16-round30-frozen-round31-next.md",
    "H_R31RP": P + "HANDOFF_2026-11-08_canopy-phase16-round31-reports-in-pass-next.md",
}


def main():
    rev = sys.argv[1]
    out = Path("tmp/phase16-round32/orch/fork_rd/x")
    out.mkdir(parents=True, exist_ok=True)
    for key, path in FILES.items():
        r = subprocess.run(["git", "show", f"{rev}:{path}"], capture_output=True, text=True, check=False)  # nosec B603 B607 - fixed argv
        if r.returncode:
            print(f"{key}: MISSING at {rev}")
            continue
        dest = out / f"{key}_{rev[:8]}.md"
        dest.write_text(r.stdout, encoding="utf-8")
        print(f"{key} {path} {len(r.stdout.splitlines())} lines")


if __name__ == "__main__":
    main()

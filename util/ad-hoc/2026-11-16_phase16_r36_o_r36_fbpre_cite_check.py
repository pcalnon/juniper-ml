# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_fbpre_cite_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 36's brief fork (the fork of session 6d72d0f4): check that each line range round 36's three briefs cite holds
what the brief says it holds, at the commit the brief gives (``b35c3e5e`` unless the brief dates it ``f89a60a2``): for
each (commit, file, first, last, phrase at first, phrase in range), print OK or FAIL with the lines' starts. Reads
``git show <commit>:<path>`` and one scratch file of round 35 (its last build's output), nothing else. Round 35's
``fb_cite_check.py``'s form, with round 36's cites. Usage, from the worktree root:
    python3 -B tmp/phase16-round36/orch/fork_briefs/fb_cite_check.py
"""

import subprocess  # nosec B404 - runs git show with fixed argv
import sys
from pathlib import Path

H = "prompts/thread-handoff_automated-prompts/"
F = {
    "h1025": H + "HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "parent": H + "HANDOFF_2026-10-03_canopy-consolidated.md",
    "ledger": "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "archive": "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
    "prbody": "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "groups": "util/ad-hoc/2026-09-24_push_phase9_signed_groups.py",
    "psc": "util/push_signed_commit.py",
    "ctl": "util/ad-hoc/2026-11-15_phase16_r35_a_forkF1_ctl_refusals.py",
    "t6": "util/ad-hoc/2026-11-15_phase16_r35_a_forkF1_t6_mutation.py",
}
B, P = "b35c3e5e", "f89a60a2"
# (commit, file, first, last, phrase the first line holds, phrase the range holds)
CITES = [
    (B, "ledger", 18222, 18360, "- **Round 35's pre-launch pass (2026-11-15)**", "its lanes review this pass's freeze"),
    (B, "ledger", 18361, 18650, "- **Round 35** (launched and reported 2026-11-15)", "requires round 36"),
    (B, "ledger", 18651, 18777, "- **Round 36's pre-launch pass (2026-11-15)**", "its lanes review this pass's freeze"),
    (P, "ledger", 18222, 18360, "- **Round 35's pre-launch pass (2026-11-15)**", "its lanes review this pass's freeze"),
    (P, "ledger", 18361, 18647, "- **Round 35** (launched and reported 2026-11-15)", "requires round 36"),
    (B, "archive", 1906, 2074, "## Round 35 (archived 2026-11-15)", "fc_sweep_answered.py"),
    (P, "archive", 1906, 2067, "## Round 35 (archived 2026-11-15)", "all kept there."),
    (B, "h1025", 409, 432, "two for each path", "1,735,483"),
    (B, "h1025", 880, 897, "", "round 36's pre-launch passes"),
    (B, "h1025", 1053, 1056, "", "round 36's (its own record)"),
    (B, "ledger", 18570, 18576, "- outside the pass: those two handoffs", "one of them fixed for CodeQL"),
    (B, "ledger", 18595, 18612, "(`r35_gate_final2.txt`)", "by eight bytes in its four-run form"),
    (B, "prbody", 72, 72, "", "round 34's, round 35's and round 36's pre-launch passes"),
    (B, "archive", 2065, 2074, "source's (`orch/r35_archive_bash_stdout.txt`)", "fc_sweep_answered.py"),
    (P, "h1025", 409, 431, "two for each path", "1,722,199"),
    (P, "h1025", 878, 894, "each round and for round 34's and round 35's pre-launch passes", "never pushed"),
    (P, "h1025", 1050, 1053, "round 34's pre-launch pass (round 34, Lane 16P-R34B's NIT)", "round 35's (its own record"),
    (P, "ledger", 18594, 18609, "(`r35_gate_final2.txt`)", "this paragraph's final wording"),
    (P, "h1025", 212, 235, "pre-launch pass froze, its pass holding none", "juniper-e2e` defaults on purpose"),
    (B, "archive", 1859, 1859, "#2360's regression", "#2360's regression"),
    (P, "ledger", 18575, 18575, "", "the check fork's eleven probes, archived by hand"),
    (P, "ledger", 18576, 18576, "  - **Round 34's findings and round 35's pre-launch pass's", ""),
    (P, "ledger", 18609, 18609, "", ""),
    (P, "ledger", 18610, 18610, "  - **Recorded, not changed:**", ""),
    (P, "ledger", 18647, 18647, "", "consensus procedure requires round 36."),
    (P, "h1025", 430, 430, "", ""),
    (P, "h1025", 431, 431, "", ""),
    (P, "h1025", 894, 894, "", ""),
    (P, "h1025", 895, 895, "", ""),
    (B, "ctl", 30, 30, "", "Path.home()"),
    (B, "t6", 23, 23, "", "Path.home()"),
    (B, "h1025", 100, 119, "- **Gate G5, decision D12.**", "143"),
    (B, "ledger", 14152, 14152, "### Instruments", ""),
    (B, "prbody", 70, 72, "  - Phase 16's relocator, its G5 rewrite (143 probes", "round 36's"),
    (B, "h1025", 196, 216, "   - **Gate G-TMP.**", "recount on the"),
    (B, "h1025", 381, 493, "   - **If no PR exists**", "MEMORY.md"),
    (B, "h1025", 407, 430, "", "read the REST budget first"),
    (B, "h1025", 879, 879, "- **juniper-ml.** Branch", ""),
    (B, "h1025", 430, 452, "", "if the script stops at any group"),
    (B, "groups", 114, 114, "", "signed upload {i}/{len(groups)}"),
    (B, "groups", 121, 121, "", "for attempt in range(1, 6)"),
    (B, "groups", 108, 110, "", "branch_head(args.branch) != head"),
    (B, "groups", 142, 151, "    bad = []", "return 1 if bad else 0"),
    (B, "groups", 64, 78, "def pack(", "return groups"),
    (B, "psc", 278, 278, "", "commit {args.message}"),
    (B, "psc", 269, 271, "    if head != args.expected_head:", "return 1"),
    (B, "h1025", 425, 430, "", "#2054"),
    (B, "h1025", 407, 421, "", "the `reset`"),
    (B, "h1025", 125, 195, "1. **Land the PR**", "Opus now, 2 at a time"),
    (B, "h1025", 113, 113, "", "`:29` and `:73`"),
    (B, "parent", 509, 538, "- **C6**", "Probe per environment"),
    (B, "parent", 551, 747, "", "O14 X8 release"),
    (B, "h1025", 494, 494, "2. **Item 29**", ""),
    (B, "h1025", 125, 493, "1. **Land the PR**", "MEMORY.md"),
]


def main():
    texts = {}
    for commit in (B, P):
        for k, v in F.items():
            r = subprocess.run(["git", "show", f"{commit}:{v}"], capture_output=True, text=True, check=False)  # nosec B603 B607
            texts[(commit, k)] = r.stdout.split("\n") if r.returncode == 0 else None
    bad = 0
    for commit, f, a, b, at_first, in_range in CITES:
        lines = texts[(commit, f)]
        if lines is None:
            print(f"FAIL {commit} {f}:{a}-{b}: not at that commit")
            bad += 1
            continue
        chunk = lines[a - 1 : b]
        ok = len(chunk) == b - a + 1 and chunk[0].strip() != "" or (at_first == "" and len(chunk) == b - a + 1)
        ok = ok and (not at_first or chunk[0].lstrip().startswith(at_first.lstrip()) or at_first in chunk[0])
        ok = ok and (not in_range or in_range in " ".join(ln.strip() for ln in chunk))
        print(f"{'OK  ' if ok else 'FAIL'} {commit} {f}:{a}-{b}: {chunk[0].strip()[:70]!r}")
        bad += not ok
    stdout47 = Path("tmp/phase16-round35/orch/r35_build_stdout.txt").read_text(encoding="utf-8").split("\n")[46]
    ok = "ARCHIVE_RUNS GROW 1854-1857" in stdout47 and "last 20" in stdout47 and "stop: next block" in stdout47
    print(f"{'OK  ' if ok else 'FAIL'} file tmp/phase16-round35/orch/r35_build_stdout.txt:47: {stdout47[:70]!r}")
    bad += not ok
    print(f"{len(CITES) + 1} cites, {bad} failed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

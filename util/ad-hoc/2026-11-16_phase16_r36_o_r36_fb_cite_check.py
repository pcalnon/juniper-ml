# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_fb_cite_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 35's brief fork: check that each line range the round-35 briefs cite at ``57ab577a`` holds what the brief says
it holds: for each (file, first, last, phrase at first, phrase in range), print OK or FAIL with the lines' starts.
Reads ``git show 57ab577a:<path>`` only. Usage, from the worktree root:
    python3 -B tmp/phase16-round35/orch/fork_briefs/fb_cite_check.py
"""

import subprocess  # nosec B404 - runs git show with fixed argv

H = "prompts/thread-handoff_automated-prompts/"
F = {
    "h1025": H + "HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "parent": H + "HANDOFF_2026-10-03_canopy-consolidated.md",
    "ledger": "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "archive": "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
    "prbody": "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
}
# (file, first, last, phrase the first line holds, phrase the range holds)
CITES = [
    ("h1025", 97, 111, "- **Gate G5, decision D12.**", "137 archived probes"),
    ("h1025", 117, 128, "1. **Land the PR**", "Every round"),
    ("h1025", 181, 357, "- **Gate G-TMP.**", "Never run `--update-baseline` in this worktree"),
    ("h1025", 297, 307, "", "is and stays"),
    ("h1025", 309, 312, "", "opens a"),
    ("h1025", 313, 316, "", "`ci.yml:183` at `a949d504`"),
    ("h1025", 320, 337, "", "--update-baseline"),
    ("h1025", 351, 357, "", "Never run `--update-baseline` in this worktree"),
    ("h1025", 358, 453, "- **If no PR exists**", "safe_merge.py --pr N --execute"),
    ("h1025", 373, 374, "", "git/refs"),
    ("h1025", 375, 416, "", "push_phase9_signed_groups.py"),
    ("h1025", 384, 399, "", "5,417"),
    ("h1025", 417, 421, "- open the PR", "gh pr create"),
    ("h1025", 422, 437, "- message turing", "acknowledgement"),
    ("h1025", 438, 439, "- bring the PR up to date", "update-branch"),
    ("h1025", 440, 442, "- list this branch's files", "_BASELINE_"),
    ("h1025", 443, 452, "- Then, once that commit", "wait_for_checks.py"),
    ("h1025", 453, 453, "- Ask the owner", "safe_merge.py"),
    ("h1025", 454, 457, "- **Then message turing", "MEMORY.md"),
    ("h1025", 604, 704, "- **Nothing may reap unless", "e2e-trio-2026-09-22"),
    ("h1025", 656, 666, "", "281df263"),
    ("h1025", 799, 825, "**Key context and traps:**", "**Never push `docs/canopy-e2e-phase12`.**"),
    ("h1025", 842, 882, "- **juniper-ml.** Branch", "9bfb8996"),
    ("h1025", 887, 937, "- **juniper-canopy.**", "55ac2168"),
    ("h1025", 931, 935, "", "the owner's ruling of 2026-11-13"),
    ("parent", 509, 534, "- **C6**", "as read at 2026-11-15 01:54:04Z"),
    ("parent", 547, 738, "", "O13 who may stop"),
    ("parent", 634, 638, "juniper-harcot's alone three times", "fast-forward"),
    ("parent", 649, 650, "", "Extend, then close"),
    ("parent", 653, 662, "", "Guarded session pulls (Recommended)"),
    ("ledger", 13498, 13509, "  - **juniper-ml's own lines**", "`:322-323`"),
    ("ledger", 14216, 14264, "  - `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py`", "That makes 137 files"),
    ("ledger", 17632, 17890, "- **Round 34's pre-launch pass (2026-11-13)**", "Not verified"),
    ("ledger", 17757, 17759, "", "r34_ask_sweep{,_all_1107}_final.txt"),
    ("ledger", 17891, 18181, "- **Round 34** (launched", "requires round 35"),
    ("ledger", 18002, 18002, "", "r34_ask_sweep{,_all_1107}_final.txt"),
    ("ledger", 18264, 18474, "- **Item 29**", "isolated_stack"),
    ("ledger", 18593, 18634, "37. **F-CANOPY-019's disposition**", "55ac2168"),
    ("archive", 1739, 1900, "## Round 34 (archived 2026-11-14)", "pass_r34_template.py.txt"),
    ("prbody", 54, 55, "", "HANDOFF_2026-11-15_canopy-phase16-round34-reports-in-pass-next.md"),
    ("prbody", 68, 70, "", "137 probes"),
]


def main():
    texts = {k: subprocess.run(["git", "show", f"57ab577a:{v}"], capture_output=True, text=True, check=True).stdout.split("\n") for k, v in F.items()}  # nosec B603 B607
    bad = 0
    for key, a, b, first, inside in CITES:
        lines = texts[key]
        block = "\n".join(lines[a - 1 : b])
        ok_first = (not first) or lines[a - 1].lstrip().startswith(first.lstrip())
        ok_in = inside in block or inside in " ".join(ln.strip() for ln in lines[a - 1 : b])
        ok = ok_first and ok_in
        bad += not ok
        print(f"{'OK  ' if ok else 'FAIL'} {key} :{a}-{b} first={ok_first} inside={ok_in} | {lines[a - 1].strip()[:70]}")
    print(f"{len(CITES)} cites, {bad} failed")


if __name__ == "__main__":
    main()

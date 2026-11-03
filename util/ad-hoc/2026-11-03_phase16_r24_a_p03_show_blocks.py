# Archived 2026-11-03: Phase 16 review, round 24, Lane 16P-R24A (replay and re-derivation of round 23's generated pass, its builder and template, its wrapped texts, records, probes, hand edit and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p03_show_blocks.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R24A probe: for chosen blocks of round 23's spec, print the old window at 7be65215 and the new one at
da8a682d (one line of context each side), in round 15's show format: line number, [indent], (width), text.

Usage, from the lane directory:
    python3 p03_show_blocks.py <spec> <old root> <new root> <block index> [<block index> ...]
"""

import sys
from pathlib import Path

D = "prompts/thread-handoff_automated-prompts"
FILES = {
    "LEDGER": "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "H_1025": f"{D}/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "H_PARENT": f"{D}/HANDOFF_2026-10-03_canopy-consolidated.md",
    "PR_DRAFT": "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "ARCHIVE_RUNS": "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
    "H_R21P": f"{D}/HANDOFF_2026-10-30_canopy-phase16-round21-reports-in-pass-next.md",
    "H_R22P": f"{D}/HANDOFF_2026-11-01_canopy-phase16-round22-reports-in-pass-next.md",
}


def parse_spec(path):
    blocks, cur, mode = [], None, None
    for line in Path(path).read_text(encoding="utf-8").split("\n"):
        if line.startswith("@@ "):
            cur = {"head": line[3:].split(" | ")[0].split(), "old": [], "new": []}
            blocks.append(cur)
            mode = None
        elif cur is None:
            continue
        elif line == "<<<" and mode is None:
            mode = "old"
        elif line == ">>>" and mode == "old":
            mode = "new"
        elif mode == "new" and line.startswith("{{+ "):
            continue
        elif mode:
            cur[mode].append(line)
    for b in blocks:
        while b["new"] and b["new"][-1] == "":
            b["new"].pop()
    return blocks


def find(lines, seq):
    n = len(seq)
    hits = [i for i in range(len(lines) - n + 1) if lines[i:i + n] == seq]
    return hits


def show(lines, a, b, mark=""):
    for n in range(max(1, a), min(len(lines), b) + 1):
        s = lines[n - 1]
        ind = len(s) - len(s.lstrip(" "))
        print(f"{mark}{n:6d} [{ind:2d}] ({len(s):3d}) {s.lstrip(' ')}")


def main():
    blocks = parse_spec(sys.argv[1])
    old_root, new_root = Path(sys.argv[2]), Path(sys.argv[3])
    for idx in map(int, sys.argv[4:]):
        b = blocks[idx]
        const = b["head"][1]
        old_lines = (old_root / FILES[const]).read_text(encoding="utf-8").split("\n")
        new_lines = (new_root / FILES[const]).read_text(encoding="utf-8").split("\n")
        oh = find(old_lines, b["old"])
        nh = find(new_lines, b["new"])
        print(f"===== block {idx} {const}: old at {[h + 1 for h in oh]} ({len(b['old'])} lines), new at {[h + 1 for h in nh]} ({len(b['new'])} lines)")
        if oh:
            a = oh[0] + 1
            print("--- old (7be65215)")
            show(old_lines, a - 1, a + len(b["old"]))
        if nh:
            a = nh[0] + 1
            print("--- new (da8a682d)")
            show(new_lines, a - 1, a + len(b["new"]))


if __name__ == "__main__":
    main()

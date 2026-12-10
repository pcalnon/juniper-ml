# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_rd_pre_drafts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 34's fork: compare the pre-launch pass's fork drafts (``orch/fork_pre/pre_*``) with the orchestrator's
working copies (``orch/r34_pre_*``), counting each pair's changed lines by difflib, and list the keys of the three
values files with the values that differ between them. Reads files only; writes nothing. Usage, from the juniper-ml
worktree root:
    python3 -B tmp/phase16-round34/orch/fork_rd/rd_pre_drafts.py
"""

import difflib
import json
from pathlib import Path

O = Path("tmp/phase16-round34/orch")
PAIRS = (
    ("fork_pre/pre_src_h1025.txt", "r34_pre_src_h1025.txt"),
    ("fork_pre/pre_src_ledger.txt", "r34_pre_src_ledger.txt"),
    ("fork_pre/pre_src_rest.txt", "r34_pre_src_rest.txt"),
    ("fork_pre/pre_record_part1.txt", "r34_pre_record_part1.txt"),
    ("fork_pre/pre_record_part2.txt", "r34_pre_record_part2.txt"),
    ("fork_pre/pre_doc_src.txt", "r34_pre_doc_src.txt"),
    ("fork_pre/pre_banner_src.txt", "r34_pre_banner_src.txt"),
)


def main():
    for a, b in PAIRS:
        x = (O / a).read_text(encoding="utf-8").splitlines()
        y = (O / b).read_text(encoding="utf-8").splitlines()
        hunks = [g for g in difflib.SequenceMatcher(None, x, y, autojunk=False).get_opcodes() if g[0] != "equal"]
        minus = sum(i2 - i1 for _t, i1, i2, _j1, _j2 in hunks)
        plus = sum(j2 - j1 for _t, _i1, _i2, j1, j2 in hunks)
        print(f"{a} vs {b}: {len(hunks)} hunks, -{minus} +{plus} lines; {[(t, i1 + 1, i2, j1 + 1, j2) for t, i1, i2, j1, j2 in hunks]}")
    files = ["fork_pre/pre_fill_values_trial.json", "r34_pre_values_trial.json", "r34_pre_values_second.json", "r34_pre_values_final.json"]
    vals = {}
    for f in files:
        p = O / f
        if p.exists():
            vals[f] = json.loads(p.read_text(encoding="utf-8"))
            print(f"{f}: {len(vals[f])} keys")
        else:
            print(f"{f}: absent")
    names = [f for f in files if f in vals]
    for i in range(len(names) - 1):
        a, b = vals[names[i]], vals[names[i + 1]]
        diff = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
        print(f"{names[i]} -> {names[i + 1]}: {len(diff)} keys differ: {diff}")


if __name__ == "__main__":
    main()

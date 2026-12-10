# Archived 2026-11-08: Phase 16 review, round 31, The orchestrator of round 31 (its report and lane archives with their excludes, the excluded files' byte comparison, the primaries' reflogs and the sessions' activity in the windows of their moves, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 31's findings, its citation sweep by phrase class, its building of the round-31 pass, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r31_rd_tighten_windows.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork of round 31's pass (re-derivation): start each source block's window at the first line its phrases touch,
and end round 30's Since-the-freeze and the round-29 frozen handoff's banner windows at their last change, after the
first builder trial showed unchanged head and tail lines (fork_rd/resync.py). Each replacement must match once.
    python3 -B tmp/phase16-round31/orch/fork_rd/tighten_windows.py
"""

from pathlib import Path

D = Path("tmp/phase16-round31/orch")
EDITS = {
    "r31_src_h1025.txt": [
        ("@@ GROW H_1025 592 594 5 5 118 |", "@@ GROW H_1025 593 594 5 5 118 |"),
        ("<<< Run them from the juniper-ml primary checkout, with `TMPDIR`", "<<< juniper-ml primary checkout, with `TMPDIR`"),
        (">>> Run them from the juniper-ml primary checkout, whatever", ">>> juniper-ml primary checkout, whatever"),
        ("@@ GROW H_1025 788 797 2 2 118 |", "@@ GROW H_1025 793 797 2 2 118 |"),
    ],
    "r31_src_ledger.txt": [
        ("@@ GROW LEDGER 14241 14244 4 4 118 |", "@@ GROW LEDGER 14242 14244 4 4 118 |"),
        ("@@ GROW LEDGER 16121 16124 4 4 118 |", "@@ GROW LEDGER 16122 16124 4 4 118 |"),
        ("@@ GROW LEDGER 16245 16248 4 4 118 |", "@@ GROW LEDGER 16246 16248 4 4 118 |"),
        ("@@ GROW LEDGER 16370 16378 4 4 118 |", "@@ GROW LEDGER 16371 16378 4 4 118 |"),
        ("@@ GROW LEDGER 16527 16534 4 4 118 |", "@@ GROW LEDGER 16532 16534 4 4 118 |"),
        ("@@ GROW LEDGER 16729 16730 6 6 118 |", "@@ GROW LEDGER 16730 16730 6 6 118 |"),
        ("<<< and the round-25 frozen handoff's `:93` (Lane 16P-R29A's NIT 2);", "<<< handoff's `:93` (Lane 16P-R29A's NIT 2);"),
        (">>> and the round-25 frozen handoff's `:93` at `63129d40`,", ">>> handoff's `:93` at `63129d40`,"),
        ("@@ GROW LEDGER 16749 16752 4 4 118 |", "@@ GROW LEDGER 16751 16752 4 4 118 |"),
        ("@@ GROW LEDGER 16776 16779 4 4 118 |", "@@ GROW LEDGER 16779 16779 4 4 118 |"),
        ("@@ GROW LEDGER 16788 16800 2 4 118 |", "@@ GROW LEDGER 16790 16800 4 4 118 |"),
        ("@@ GROW LEDGER 16801 16822 2 4 118 |", "@@ GROW LEDGER 16802 16816 4 4 118 |"),
        ("@@ GROW LEDGER 16823 16855 2 4 118 |", "@@ GROW LEDGER 16824 16855 4 4 118 |"),
        ("@@ GROW LEDGER 16874 16876 4 6 118 |", "@@ GROW LEDGER 16875 16876 6 6 118 |"),
        ("@@ GROW LEDGER 16889 16892 2 4 118 |", "@@ GROW LEDGER 16891 16892 4 4 118 |"),
        ("@@ GROW LEDGER 16893 16904 2 4 118 |", "@@ GROW LEDGER 16901 16904 4 4 118 |"),
        ("@@ GROW LEDGER 17339 17344 6 6 118 |", "@@ GROW LEDGER 17341 17344 6 6 118 |"),
    ],
    "r31_src_rest.txt": [
        ("@@ GROW H_PARENT 518 521 2 2 135 |", "@@ GROW H_PARENT 521 521 2 2 135 |"),
        ("@@ GROW H_R29F 9 18 q q 117 |", "@@ GROW H_R29F 9 14 q q 117 |"),
    ],
}
for name, pairs in EDITS.items():
    p = D / name
    t = p.read_text(encoding="utf-8")
    for old, new in pairs:
        if t.count(old) != 1:
            raise SystemExit(f"{name}: {t.count(old)} matches for {old!r}")
        t = t.replace(old, new, 1)
    p.write_text(t, encoding="utf-8")
    print(name, len(pairs), "edits")

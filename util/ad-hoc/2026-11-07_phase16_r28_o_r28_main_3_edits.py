# Archived 2026-11-07: Phase 16 review, round 28, The orchestrator of round 28 (its round-28 common brief and lane launches, its report and lane archives with their excludes, its re-derivation of round 28's findings, of other sessions' transcripts, of the primaries' reflogs and pulls, the open PRs' paths and #2360's conflicts with main, its word diff of the spec's blocks, its width gate and compile check, its building of the round-28 pass, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r28_main_3_edits.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by hand in round 29 with the header of util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py, after round 28's lane-o archive had run.
"""One-off: move round 28's texts from main's second merge to its third (juniper-ml#2482, 957f0e94), found by the
final re-read at 13:47Z. Exact replacements, each required to occur once. Run from the juniper-ml worktree root."""

from pathlib import Path

O = Path("tmp/phase16-round28/orch")
EDITS = {
    "r28_record_src_tmpl.txt": [
        ("`main` moved twice, to `87181fed`", "`main` moved three times, to `87181fed`"),
        ("and to `84569b4a` (juniper-ml#2473, 13:25:33Z: the `[recurrence]` floor at `juniper-recurrence>=0.8.1`, eight files), 94 commits and 328 paths since `f694a450`",
         "to `84569b4a` (juniper-ml#2473, 13:25:33Z: the `[recurrence]` floor at `juniper-recurrence>=0.8.1`, eight files) and to `957f0e94` (juniper-ml#2482, 13:41:24Z: the juniper-ml 0.11.4 release proposal, six files), 95 commits and 329 paths since `f694a450`"),
        ("was fetched to each, at 13:01:08Z and 13:25:50Z, by session `61859b4a-13c4-4a05-a074-9e8f8e659d96` (its transcript's lines 143 and 1356)",
         "was fetched to each, at 13:01:08Z, 13:25:50Z and 13:41:35Z, by session `61859b4a-13c4-4a05-a074-9e8f8e659d96` (its transcript's lines 143, 1356 and 1633)"),
        ("`git merge-tree` of it with `84569b4a` naming", "`git merge-tree` of it with `957f0e94` naming"),
        ("the PR OPEN, DIRTY and armed to squash,", "the PR OPEN and armed to squash, DIRTY at 13:33Z and recomputing (UNKNOWN) after `main` moved,"),
    ],
    "template_doc_src.txt": [
        ("``main`` at ``84569b4a``, 94 commits and 328 paths", "``main`` at ``957f0e94``, 95 commits and 329 paths"),
    ],
    "r28_src_rest.txt": [
        ("and to `87181fed` at 2026-11-06 13:01:08Z and `84569b4a` at 13:25:50Z by session `61859b4a`;",
         "and to `87181fed` at 2026-11-06 13:01:08Z, `84569b4a` at 13:25:50Z and `957f0e94` at 13:41:35Z by session `61859b4a`;"),
    ],
    "banner_r28rp.txt": [
        ("Its `main`, `8d553b41`, became `87181fed` at 12:54:35Z (#2467) and `84569b4a` at 13:25:33Z (juniper-ml#2473), neither sharing a path with the branch;",
         "Its `main`, `8d553b41`, moved three times by the pass's final re-read, from 12:54:35Z (#2467) to 13:41:24Z, none of the merges sharing a path with the branch;"),
    ],
}

for name, pairs in EDITS.items():
    p = O / name
    t = p.read_text(encoding="utf-8")
    for old, new in pairs:
        n = t.count(old)
        if n != 1:
            raise SystemExit(f"{name}: {n} matches for {old[:80]!r}")
        t = t.replace(old, new, 1)
    p.write_text(t, encoding="utf-8")
    print(f"{name}: {len(pairs)} edit(s)")

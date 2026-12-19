# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'fc_draft_diffs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by hand in round 36 with the header of util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py, after round 36's lane-o archive had run.
"""Round 36's check fork (session 5c37c94e): diff each of the drafting fork's eleven drafts as it stands in
``tmp/phase16-round36/orch/`` with its kept copy in ``orch/fork_drafts/`` and print, per file, EQUAL or the unified
diff's changed lines (capped at 600 characters each), so that every edit the orchestrator made after the drafting
fork returned is listed. Read-only. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round36/orch/fork_check/fc_draft_diffs.py
"""

import difflib
from pathlib import Path

ORCH = Path("tmp/phase16-round36/orch")
NAMES = ["r36_src_h1025_tmpl.txt", "r36_src_ledger_tmpl.txt", "r36_src_rest_tmpl.txt", "r36_record_part1.txt",
         "r36_record_part2.txt", "r36_archive_src_tmpl.txt", "template_doc_src.txt", "banner_h1115g_src.txt",
         "banner_h1115s_src.txt", "r36_findings_rederived.md", "r36_fill_values_pass1.json"]


def main():
    for name in NAMES:
        cur = (ORCH / name).read_text(encoding="utf-8").splitlines()
        kept = (ORCH / "fork_drafts" / name).read_text(encoding="utf-8").splitlines()
        if cur == kept:
            print(f"EQUAL  {name}")
            continue
        diff = [d for d in difflib.unified_diff(kept, cur, "kept", "now", lineterm="", n=0) if not d.startswith(("---", "+++"))]
        print(f"DIFF   {name}: {sum(1 for d in diff if d.startswith('-'))} removed, {sum(1 for d in diff if d.startswith('+'))} added")
        for d in diff:
            if d.startswith("@@"):
                print("   " + d)
                continue
            text = d[1:]
            print(f"   {d[0]} len {len(text)}")
            # Print the changed words only: the shortest window around the first and last differing characters.
        olds = [d[1:] for d in diff if d.startswith("-")]
        news = [d[1:] for d in diff if d.startswith("+")]
        for o, n in zip(olds, news):
            sm = difflib.SequenceMatcher(None, o, n, autojunk=False)
            for tag, i1, i2, j1, j2 in sm.get_opcodes():
                if tag != "equal":
                    print(f"   {tag}: -[{o[max(0, i1 - 40):i2 + 40][:600]}]")
                    print(f"   {' ' * len(tag)}  +[{n[max(0, j1 - 40):j2 + 40][:600]}]")


if __name__ == "__main__":
    main()

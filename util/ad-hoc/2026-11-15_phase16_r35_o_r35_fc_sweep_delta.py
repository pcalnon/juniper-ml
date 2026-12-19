# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'fc_sweep_delta.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by hand in round 35 with the header of util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py, after round 35's lane-o archive had run.
"""Round 35's check fork: compare, class by class, the citation sweep before the pass (the drafting fork's
``orch/fork_rd/sweep_<class>.txt``, on ``9645cbbc``'s text) with the sweep on the applied tree
(``orch/r35_para_sweep_<class>_final1.txt``). Hits are compared as (list, path, excerpt), line numbers dropped, since the
pass moves lines. For each class it prints the counts of hits only before (the pass changed them), only after (the
pass's new text, or text a block rewrapped) and in both (text the pass left), and, with ``--both``, lists the left
hits in the living documents (short path, line range, 100 characters). Read-only. Run from the juniper-ml worktree
root:
    python3 -B tmp/phase16-round35/orch/fork_check/fc_sweep_delta.py [--both]
"""

import re
import sys
from pathlib import Path

ORCH = Path("tmp/phase16-round35/orch")
HIT = re.compile(r"^(\S+?):(\d+)-(\d+): (.*)$")
SHORT = {"HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md": "h1025",
         "JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md": "ledger", "phase16_pr_body_draft.md": "prdraft",
         "probe_archive_runs.md": "archive", "HANDOFF_2026-10-03_canopy-consolidated.md": "parent"}


def hits(path, new_format):
    out, lst = [], None
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("== "):
            lst = "living" if "living" in line.split()[1] else "handoffs"
            continue
        m = HIT.match(line)
        if m and lst:
            out.append((lst, m.group(1), m.group(4), f"{m.group(2)}-{m.group(3)}"))
    return out


def main():
    both_flag = "--both" in sys.argv
    classes = sorted(p.name[len("sweep_"):-4] for p in (ORCH / "fork_rd").glob("sweep_*.txt"))
    for c in classes:
        pre = hits(ORCH / "fork_rd" / f"sweep_{c}.txt", False)
        post_path = ORCH / f"r35_para_sweep_{c}_final1.txt"
        if not post_path.exists():
            print(f"{c}: no applied-tree output")
            continue
        post = hits(post_path, True)
        k = lambda h: (h[0], h[1], h[2])  # noqa: E731
        pre_k, post_k = set(map(k, pre)), set(map(k, post))
        print(f"{c}: before {len(pre_k)}, after {len(post_k)}: changed {len(pre_k - post_k)}, new {len(post_k - pre_k)}, left {len(pre_k & post_k)}")
        if both_flag:
            for h in post:
                if k(h) in pre_k and h[0] == "living":
                    name = SHORT.get(Path(h[1]).name, Path(h[1]).name)
                    print(f"    left {name}:{h[3]} {h[2][:100]}")


if __name__ == "__main__":
    main()

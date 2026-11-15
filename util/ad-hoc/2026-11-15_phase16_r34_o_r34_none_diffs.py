# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_none_diffs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 34 (orchestrator, session 0fe90bb3): for each lane file the byte comparison (``r34_unrecognised_cmp.py``)
calls NONE, diff it against the file it was made from, named by its path below the lane's control or build root, and
print one line per file: its path, the original's path, and the counts of lines added and removed (``difflib``), then
the diff itself, capped, so that a control's mutation or a build's difference can be read. Read-only. Round 33 kept
one such diff by hand (``r33_unrecognised_mut_diff.txt``); round 34's lane A has fourteen. Usage, from the juniper-ml
worktree root:
    python3 -B tmp/phase16-round34/o/r34_none_diffs.py <r34_unrecognised_cmp_a.txt> <lane a dir> > <out>
"""

import difflib
import sys
from pathlib import Path

# The original each NONE file was made from: the tail of its path after its root, at the freeze or in the scratch.
ROOTS = ("build_drafts/_applied/", "build_drafts/", "build_trial1/_applied/", "build_trial1/", "build_trial2/_applied/",
         "build_trial2/", "chk_mut_hashcol/", "chk_mut_label/", "chk_mut_maxend/", "chk_mut_rule/", "ph_ctl_1/",
         "moveroot_run1/", "testroot_m_label/", "testroot_m_ratio/")


def original(rel):
    for root in ROOTS:
        i = rel.find(root)
        if i >= 0:
            return Path(rel[i + len(root):])
    return None


def main():
    cmp_out, lane = Path(sys.argv[1]), Path(sys.argv[2])
    for line in cmp_out.read_text(encoding="utf-8").splitlines():
        if not line.startswith("NONE  "):
            continue
        rel = line[len("NONE  "):].split(" (tried", 1)[0]
        orig = original(rel)
        if orig is None or not orig.is_file():
            print(f"NO ORIGINAL  {rel} ({orig})")
            continue
        a = orig.read_text(encoding="utf-8").splitlines()
        b = (lane / rel).read_text(encoding="utf-8").splitlines()
        diff = list(difflib.unified_diff(a, b, str(orig), rel, lineterm="", n=0))
        plus = sum(1 for d in diff if d.startswith("+") and not d.startswith("+++"))
        minus = sum(1 for d in diff if d.startswith("-") and not d.startswith("---"))
        print(f"DIFF  {rel} vs {orig}: +{plus} -{minus}")
        for d in diff[2:14]:
            print("      " + d[:160])


if __name__ == "__main__":
    main()

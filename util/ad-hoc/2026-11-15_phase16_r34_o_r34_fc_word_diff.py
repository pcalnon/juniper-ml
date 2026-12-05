# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'fc_word_diff.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by hand in round 34 with the header of util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py, after round 34's lane-o archive had run.
"""Check fork of session 65eabfc3: print, for a kept draft and its final source, each changed line's changed words only
(difflib over whitespace-split tokens), with a few words of context, so that each orchestrator edit can be read whole.
Reads two files; writes nothing. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/orch/fork_check/fc_word_diff.py <draft> <final>
"""

import difflib
import sys
from pathlib import Path


def main():
    a = Path(sys.argv[1]).read_text(encoding="utf-8").split("\n")
    b = Path(sys.argv[2]).read_text(encoding="utf-8").split("\n")
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        old = " ".join(a[i1:i2]).split(" ")
        new = " ".join(b[j1:j2]).split(" ")
        print(f"== {tag} draft lines {i1 + 1}-{i2} -> final lines {j1 + 1}-{j2}")
        w = difflib.SequenceMatcher(a=old, b=new, autojunk=False)
        for t, x1, x2, y1, y2 in w.get_opcodes():
            if t == "equal":
                continue
            ctx = " ".join(old[max(0, x1 - 6):x1])
            print(f"  [{t}] ...{ctx}")
            if x2 > x1:
                print(f"     - {' '.join(old[x1:x2])}")
            if y2 > y1:
                print(f"     + {' '.join(new[y1:y2])}")


if __name__ == "__main__":
    main()

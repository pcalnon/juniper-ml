# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'fc_banner_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by hand in round 34 with the header of util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py, after round 34's lane-o archive had run.
"""Check fork of session 65eabfc3: for each of round 34's two new banners, check that the handoff is its kept pre-banner
copy with only the banner (``orch/banner_<key>_q.txt``) and one blank line inserted at line 3, and that the banner's
filled text (``orch/banner_<key>_filled.txt``) is its source with the values the banner tool was given. Reads only;
writes nothing. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/orch/fork_check/fc_banner_check.py
"""

import json
import re
from pathlib import Path

ORCH = Path("tmp/phase16-round34/orch")
D = Path("prompts/thread-handoff_automated-prompts")
H = {
    "h1113": D / "HANDOFF_2026-11-13_canopy-phase16-round34-prelaunch-frozen-relaunched-reports-next.md",
    "h1115": D / "HANDOFF_2026-11-15_canopy-phase16-round34-reports-in-pass-next.md",
}


def main():
    vals = json.loads((ORCH / "r34_fill_values_trial2.json").read_text(encoding="utf-8"))
    for key, path in H.items():
        doc = path.read_text(encoding="utf-8").split("\n")
        q = (ORCH / f"banner_{key}_q.txt").read_text(encoding="utf-8").rstrip("\n").split("\n")
        kept = (ORCH / f"{key}_before_banner.md").read_text(encoding="utf-8").split("\n")
        ins = doc[2:2 + len(q)] == q
        blank = doc[2 + len(q)] == ""
        rest = doc[:2] + doc[3 + len(q):] == kept
        src = (ORCH / f"banner_{key}_src.txt").read_text(encoding="utf-8")
        for k in ("FINALMAIN", "FINALT", "NPR"):
            src = src.replace(f"@@{k}@@", vals[k])
        filled = (ORCH / f"banner_{key}_filled.txt").read_text(encoding="utf-8")
        same = re.sub(r"\s+", " ", src).strip() + "\n" == filled
        joined = " ".join(ln[2:] for ln in q) + "\n" == filled
        print(f"{key}: {len(q)} banner lines inserted at line 3: {ins}; one blank line after: {blank}; the rest is the kept copy: {rest}; filled = source with trial2's values: {same}; wrapped lines rejoin to it: {joined}; widest {max(map(len, q))}")


if __name__ == "__main__":
    main()

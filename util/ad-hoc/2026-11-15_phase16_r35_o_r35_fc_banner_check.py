# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'fc_banner_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by hand in round 35 with the header of util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py, after round 35's lane-o archive had run.
"""Round 35's check fork: for h1115f and h1115r, check that the bannered handoff equals its pre-banner copy with the
quoted banner (``orch/banner_<key>_q.txt``) and one blank line inserted at line 3; that the quoted banner is the filled
source (``orch/banner_<key>_filled.txt``) under ``> `` prefixes, word for word; that no banner line is wider than 117
and every line starts with ``> ``; that the filled source holds no ``@@`` name; that the first run's copy in
``orch/banner_run1/`` equals the bannered file now; and that each staged blob equals the working file. Prints one line
per check. Read-only. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round35/orch/fork_check/fc_banner_check.py
"""

import subprocess  # nosec B404 - runs git hash-object and git ls-files with fixed argv
from pathlib import Path

ORCH = Path("tmp/phase16-round35/orch")
D = Path("prompts/thread-handoff_automated-prompts")
FILES = {"h1115f": "HANDOFF_2026-11-15_canopy-phase16-round34-frozen-round35-next.md",
         "h1115r": "HANDOFF_2026-11-15_canopy-phase16-round35-prelaunch-frozen-reports-in-archive-next.md"}
for key, name in FILES.items():
    now = (D / name).read_text(encoding="utf-8").split("\n")
    before = (ORCH / f"{key}_before_banner.md").read_text(encoding="utf-8").split("\n")
    q = (ORCH / f"banner_{key}_q.txt").read_text(encoding="utf-8").rstrip("\n").split("\n")
    filled = (ORCH / f"banner_{key}_filled.txt").read_text(encoding="utf-8")
    rebuilt = before[:2] + q + [""] + before[2:]
    print(f"{key}: bannered == before[:2] + q + blank + before[2:]: {rebuilt == now}")
    words_q = " ".join(ln[2:] if ln.startswith("> ") else "!!" + ln for ln in q).split()
    print(f"{key}: q is the filled source word for word: {words_q == filled.split()}; widest {max(len(ln) for ln in q)}; all '> ': {all(ln.startswith('> ') for ln in q)}; lines {len(q)}")
    print(f"{key}: '@@' left in filled: {'@@' in filled}")
    run1 = (ORCH / "banner_run1" / name).read_text(encoding="utf-8").split("\n")
    print(f"{key}: equals banner_run1 copy: {run1 == now}")
    wt = subprocess.run(["git", "hash-object", str(D / name)], capture_output=True, text=True, check=False).stdout.strip()  # nosec B603 B607
    staged = subprocess.run(["git", "ls-files", "-s", str(D / name)], capture_output=True, text=True, check=False).stdout.split()  # nosec B603 B607
    print(f"{key}: staged blob equals the working file: {bool(staged) and staged[1] == wt}")

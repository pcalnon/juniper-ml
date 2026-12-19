# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_fp_extract_tree.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 35's pre-launch pass (the brief-building fork of session 71f42d9f): extract a commit's copies of the files a
template's constants name (``NAME = "path"`` lines) into a directory, at their paths, by ``git show``, for the
builder check's P2. Refuses to write into a directory that already holds any of them. Usage, from the worktree root:
    python3 -B tmp/phase16-round35/orch/fork_pre/fp_extract_tree.py <commit> <out dir> <template_mid_consts file>
"""

import re
import subprocess  # nosec B404 - runs git show with fixed argv
import sys
from pathlib import Path

commit, out, consts = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
paths = re.findall(r'^\w+ = "([^"]+)"$', consts.read_text(encoding="utf-8"), re.MULTILINE)
for p in paths:
    target = out / p
    if target.exists():
        sys.exit(f"refusing to overwrite {target}")
for p in paths:
    data = subprocess.run(["git", "show", f"{commit}:{p}"], capture_output=True, check=True).stdout  # nosec B603 B607
    target = out / p
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    print(f"{commit}:{p} -> {target} ({len(data)} bytes)")
print(len(paths), "files")

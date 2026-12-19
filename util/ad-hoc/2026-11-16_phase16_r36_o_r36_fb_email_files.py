# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_fb_email_files.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 35's brief fork: list every file under the given directories (recursively) that holds an email-shaped
string, with the count of such lines and their line numbers, never the strings themselves, so that the common brief
can name each file a lane must read through a filter that drops lines holding ``@``. Reads only. Usage:
    python3 -B tmp/phase16-round35/orch/fork_briefs/fb_email_files.py <dir-or-file> [...]
"""

import re
import sys
from pathlib import Path

PAT = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
for arg in sys.argv[1:]:
    root = Path(arg)
    files = [root] if root.is_file() else sorted(p for p in root.rglob("*") if p.is_file())
    for p in files:
        try:
            text = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        hits = [n for n, line in enumerate(text.split("\n"), 1) if PAT.search(line)]
        if hits:
            print(f"{p}: {len(hits)} line(s) {hits[:12]}")

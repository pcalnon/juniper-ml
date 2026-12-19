# Archived 2026-10-29: Phase 16 review, round 18, Lane 16P-R18B (adversarial on round 17's changes: the f008 and apply bars, the drivers' screenshots, the owner's five-option menu, the re-arm's read-back, the primaries pulled under the trio, and the kill rule's stops) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p01_scan_drivers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Scan the undated util/ad-hoc/e2e_* files (extracted at c5350c98) for sites that kill, signal or restart a process,
run a subprocess, write a file, name /tmp or TMPDIR, read an environment variable with a default, or touch a checkout.
Usage: python3 p01_scan_drivers.py <dir holding the e2e_* files> <out file>"""

import re
import sys
from pathlib import Path

src = Path(sys.argv[1])
out = Path(sys.argv[2])

CATS = {
    "KILL": re.compile(r"\bkill\b|pkill|killall|fuser|os\.kill|killpg|SIGTERM|SIGKILL|SIGINT|SIGHUP|\.terminate\(|\.kill\(|signal\.", re.I),
    "PROC": re.compile(r"subprocess|Popen|os\.system|check_call|check_output|os\.exec|nohup|setsid|\bexec\b|bash\s|\.bash\b|systemctl"),
    "TMP": re.compile(r"/tmp|TMPDIR|tempfile|gettempdir|mkdtemp|/var/tmp"),
    "WRITE": re.compile(r"write_text|write_bytes|open\([^)]*['\"][wax]b?\+?['\"]|shutil\.|os\.replace|os\.rename|\.rename\(|\.unlink\(|rmtree|os\.remove|mkdir|>\s*\"?\$|>>|\btee\b|\bcp\b|\bmv\b|\brm\b|screenshot|save\(|\.png"),
    "ENV": re.compile(r"environ\.get|os\.getenv|environ\[|\$\{[A-Z_]+:-"),
    "GIT": re.compile(r"\bgit\b|checkout|\.git/|git_dir|worktree"),
}

files = sorted(p for p in src.iterdir() if p.name.startswith("e2e_"))
with out.open("w", encoding="utf-8") as fh:
    for p in files:
        lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
        hits = {k: [] for k in CATS}
        for i, line in enumerate(lines, 1):
            for k, rx in CATS.items():
                if rx.search(line):
                    hits[k].append((i, line.strip()[:220]))
        fh.write(f"===== {p.name} ({len(lines)} lines)\n")
        for k in CATS:
            for i, t in hits[k]:
                fh.write(f"  {k:5} :{i}: {t}\n")
print(f"scanned {len(files)} files -> {out}")

#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 11, Lane 16P-R11B (adversarial on round 10's changes: the removals under the retention ruling, the TMPDIR bound, the leg restart's command, the reaper check, O13 and the G-TMP step) (lane 'b').
# Its own probe, copied from the lane's scratch path 'probes/p07_own_probe_gates.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R11B probe p07: this lane's own probes against gate G-TMP's matcher and a home-directory literal check.

Loads juniper-ml#2360's checker from its .txt download (SourceFileLoader) and counts G-TMP literal lines in each
probe of this lane's probes/ directory; also flags any line holding the home directory's absolute path, an email
shape, or a whole detect-private-key marker (the marker is built from parts here).
"""
import importlib.machinery
import importlib.util
import re
import sys
from pathlib import Path

SCR = Path(__file__).resolve().parent.parent
loader = importlib.machinery.SourceFileLoader("gtmp2360", str(SCR / "dl2360" / "tmp_path_literal_check.py.txt"))
spec = importlib.util.spec_from_loader("gtmp2360", loader)
gtmp = importlib.util.module_from_spec(spec)
sys.modules["gtmp2360"] = gtmp
loader.exec_module(gtmp)
home = str(Path.home())
marker = "BEGIN " + "PRIVATE " + "KEY"
email = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
for p in sorted((SCR / "probes").glob("*.py")):
    data = p.read_bytes()
    text = data.decode("utf-8", "replace")
    g = gtmp.literal_lines(data)
    print(f"{p.name}: G-TMP lines {len(g)}; home literal {home in text}; email shape {bool(email.search(text))}; key marker {marker in text}")

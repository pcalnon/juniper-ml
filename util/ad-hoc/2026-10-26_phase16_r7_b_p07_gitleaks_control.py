#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 7, Lane 16P-R7B (adversarial on round 6's changes: the reaper rule, the trio, the holders and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p07_gitleaks_control.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R7B probe p07: write a deliberate control file holding a FABRICATED token (built by concatenation, so
this script never holds it whole) and a juniper-secret-assignment shaped line, so the gitleaks run with main's
config can be shown to load rules (a scan that cannot fail proves nothing).

Usage: p07_gitleaks_control.py <control dir>"""
import random
import string
import sys
from pathlib import Path

d = Path(sys.argv[1])
d.mkdir(parents=True, exist_ok=True)
rnd = random.Random(7)
body = "".join(rnd.choice(string.ascii_letters + string.digits) for _ in range(36))
tok = "gh" + "p_" + body  # fabricated; never a real credential
pw = "".join(rnd.choice(string.ascii_letters + string.digits) for _ in range(24))
(d / "control.py").write_text(
    "GITHUB_TOKEN = '" + tok + "'\n" + "api_" + "secret = \"" + pw + " with spaces\"\n", encoding="utf-8"
)
print("control written")

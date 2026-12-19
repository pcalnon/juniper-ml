#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 8, Lane 16P-R8B (adversarial on round 7's changes: the guard rule, O13, the canopy removal and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p07_settings_two_keys.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R8B probe p07: print only `env` and `hooks.SessionStart` of ~/.claude/settings.json, as the brief allows.
`env`: key NAMES only; a value is printed only for a key whose name ends in TMPDIR (a path), and only if it looks like
a path. JUNIPER_* names are flagged. `hooks.SessionStart`: each hook's command, with any run of 20+ token-like
characters masked. Nothing else in the file is read out."""
import json
import re
import sys
from pathlib import Path

p = Path.home() / ".claude" / "settings.json"
d = json.loads(p.read_text(encoding="utf-8"))
env = d.get("env", {}) or {}
print("env keys:", sorted(env))
for k, v in sorted(env.items()):
    if k.endswith("TMPDIR") and isinstance(v, str) and v.startswith(("/", "~", "$")):
        print(f"  {k} = {v}")
print("JUNIPER_* keys in env:", [k for k in env if k.startswith("JUNIPER_")])
mask = re.compile(r"[A-Za-z0-9_\-]{20,}")
ss = ((d.get("hooks", {}) or {}).get("SessionStart")) or []
print("SessionStart entries:", len(ss))
for i, entry in enumerate(ss):
    print(f"  [{i}] matcher={entry.get('matcher')!r}")
    for h in entry.get("hooks", []) or []:
        cmd = str(h.get("command", ""))
        print(f"     type={h.get('type')} command={mask.sub('<masked>', cmd)[:600]!r}")
sys.exit(0)

#!/usr/bin/env python3
# Edited 2026-10-26 by hand for gate G5 (decision D12): line 32's path derives from Path.home() (the rewrite tool refuses a chained call); as archived it read Path("<home>/Development/python/Juniper/AGENTS.md").
# Archived 2026-10-26: Phase 16 review, round 9, Lane 16P-R9B (adversarial on round 8's changes: the guard check, O13 and the /tmp writes, item 35's guards, A9 and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p04_settings_and_rule_texts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R9B probe 04: the two permitted settings keys, and the two permitted rule texts.

From ~/.claude/settings.json prints only: the NAMES of the keys under `env` (no values), whether a TMPDIR-named
key's value starts with /tmp (boolean), and the `hooks.SessionStart` entries' commands (paths and shell, which
hold no secret). From the parent Juniper/AGENTS.md prints the "Temporary files" bullet; from ~/.claude/CLAUDE.md the
"Temporary Files" section. Nothing else.
"""
import json
import re
import sys
from pathlib import Path

home = Path.home()
s = json.loads((home / ".claude/settings.json").read_text(encoding="utf-8"))
env = s.get("env", {})
print("env keys:", sorted(env.keys()))
for k, v in env.items():
    if "TMP" in k.upper():
        print(f"  {k}: starts_with_/tmp={str(v).startswith('/tmp')} under_home={str(v).startswith(str(home))}")
ss = s.get("hooks", {}).get("SessionStart", [])
print("hooks.SessionStart entries:", len(ss))
for i, entry in enumerate(ss):
    print(f"  [{i}] matcher={entry.get('matcher')!r}")
    for h in entry.get("hooks", []):
        print(f"      type={h.get('type')} command={h.get('command')!r}")

agents = (Path.home() / "Development/python/Juniper/AGENTS.md").read_text(encoding="utf-8").splitlines()
print("--- Juniper/AGENTS.md 'Temporary files' bullet")
for i, l in enumerate(agents):
    if re.match(r"^- \*\*Temporary files", l, re.I):
        j = i + 1
        while j < len(agents) and (agents[j].startswith("  ") or agents[j].strip() == "") and not agents[j].startswith("- "):
            if agents[j].strip() == "" and j + 1 < len(agents) and agents[j + 1].startswith("- "):
                break
            j += 1
        for k in range(i, j):
            print(f"{k + 1}: {agents[k]}")
        break
else:
    print("(no bullet starting '- **Temporary files')")

cm = (home / ".claude/CLAUDE.md").read_text(encoding="utf-8").splitlines()
print("--- ~/.claude/CLAUDE.md 'Temporary Files' section")
start = None
for i, l in enumerate(cm):
    if re.match(r"^#+ .*Temporary Files", l, re.I):
        start = i
        break
if start is None:
    print("(no Temporary Files heading)")
else:
    lvl = len(cm[start]) - len(cm[start].lstrip("#"))
    j = start + 1
    while j < len(cm) and not (cm[j].startswith("#") and len(cm[j]) - len(cm[j].lstrip("#")) <= lvl):
        j += 1
    for k in range(start, j):
        print(f"{k + 1}: {cm[k]}")
sys.exit(0)

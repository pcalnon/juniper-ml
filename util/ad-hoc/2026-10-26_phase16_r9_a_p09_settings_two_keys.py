#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 9, Lane 16P-R9A (replay and re-derivation of round 8's pass, records, probes, archiver change and fifth helper) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p09_settings_two_keys.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R9A probe p09: print only two keys of ~/.claude/settings.json, safely.

- env: key NAMES only; for a key whose name contains TMPDIR, whether its value is under /tmp, under the home
  directory, or neither (a boolean class, never the value).
- hooks.SessionStart: the hook structure; each command with any secret-shaped token redacted.
Prints nothing else. Reads only that file.
"""
import json
import re
import sys
from pathlib import Path

SECRET = re.compile(r"(gh[pousr]_[A-Za-z0-9]{10,}|github_pat_\w{10,}|sk-[A-Za-z0-9_-]{10,}|xox[abprs]-[\w-]{10,}|AKIA[0-9A-Z]{12,}|pypi-[\w-]{10,})")


def main():
    s = json.loads((Path.home() / ".claude/settings.json").read_text(encoding="utf-8"))
    env = s.get("env", {}) or {}
    print(f"env: {len(env)} keys: {sorted(env)}")
    home = str(Path.home())
    for k, v in env.items():
        if "TMPDIR" in k:
            v = str(v)
            print(f"  {k}: under_/tmp={v.startswith('/tmp')} under_home={v.startswith(home)} ends_with_tmp={v.rstrip('/').endswith('/tmp')}")
    ss = (s.get("hooks", {}) or {}).get("SessionStart", [])
    print(f"hooks.SessionStart: {len(ss)} matcher group(s)")
    for i, grp in enumerate(ss):
        print(f"  group {i}: matcher={grp.get('matcher')!r}")
        for j, h in enumerate(grp.get("hooks", [])):
            cmd = SECRET.sub("<redacted>", str(h.get("command", "")))
            print(f"    hook {j}: type={h.get('type')!r} timeout={h.get('timeout')!r}")
            print(f"      command: {cmd.replace(home, '~')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

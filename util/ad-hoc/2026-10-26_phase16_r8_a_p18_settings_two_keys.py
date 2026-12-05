#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 8, Lane 16P-R8A (replay and re-derivation of round 7's pass, records, probes and gate helpers) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p18_settings_two_keys.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R8A probe 18: from ~/.claude/settings.json print ONLY `env`'s key names (never their values, which can
be secrets) plus the value of CLAUDE_CODE_TMPDIR (a path), and `hooks.SessionStart`.
"""

import json
from pathlib import Path


def main():
    data = json.loads((Path.home() / ".claude" / "settings.json").read_text(encoding="utf-8"))
    env = data.get("env") or {}
    print("env keys:", sorted(env))
    print("env.CLAUDE_CODE_TMPDIR:", env.get("CLAUDE_CODE_TMPDIR"))
    print("hooks.SessionStart:", json.dumps((data.get("hooks") or {}).get("SessionStart"), indent=1))


if __name__ == "__main__":
    main()

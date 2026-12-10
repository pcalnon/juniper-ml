#!/usr/bin/env python
# Archived 2026-10-28: Phase 16 review, round 15, Lane 16P-R15A (replay and re-derivation of round 14's pass, records, probes, the G5 tool's fourth refusal and the lane-o re-archive) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p23_pass_anchor_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R15A probe p23: for each of round 14's 36 substitutions (pass_r14.py, loaded by path), find where its old
text matches at its own turn in c5bb0300's file (gitobj extraction under replay_src/, refilled from replay/ is not used:
this reads the c5bb0300 copies the replay started from, re-extracted below), and report whether an old text that starts
with whitespace starts at a line start, and whether an old text that ends mid-line is followed by the rest of a line
(so the new text's last line continues an existing line). Writes nothing.
"""

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    spec = importlib.util.spec_from_file_location("pass_r14", HERE / "pass_r14.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["pass_r14"] = mod
    spec.loader.exec_module(mod)
    src = HERE / "c5bb_src"
    texts = {}
    problems = []
    for k, (path, old, new) in enumerate(mod.SUBS):
        if path not in texts:
            texts[path] = (src / path).read_text(encoding="utf-8")
        t = texts[path]
        i = t.find(old)
        at_line_start = i == 0 or t[i - 1] == "\n"
        ends_line = old.endswith("\n") or t[i + len(old) : i + len(old) + 1] in ("\n", "")
        lead_ws = old[: len(old) - len(old.lstrip(" "))]
        if lead_ws and not at_line_start:
            problems.append((k, path.split("/")[-1][:30], "starts with spaces but matches mid-line"))
        if not at_line_start and not lead_ws:
            problems.append((k, path.split("/")[-1][:30], "matches mid-line (no leading spaces)"))
        if not ends_line:
            problems.append((k, path.split("/")[-1][:30], "ends mid-line; next chars: " + repr(t[i + len(old) : i + len(old) + 20])))
        texts[path] = t.replace(old, new, 1)
    print("substitutions:", len(mod.SUBS), " anchor notes:", len(problems))
    for p in problems:
        print("   ", p)
    return 0


if __name__ == "__main__":
    sys.exit(main())

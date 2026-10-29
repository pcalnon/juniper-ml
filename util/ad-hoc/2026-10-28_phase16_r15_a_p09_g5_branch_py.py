#!/usr/bin/env python
# Archived 2026-10-28: Phase 16 review, round 15, Lane 16P-R15A (replay and re-derivation of round 14's pass, records, probes, the G5 tool's fourth refusal and the lane-o re-archive) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p09_g5_branch_py.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R15A probe p09: run the G5 tool's rewrite (no --reverse) on each of the branch's .py files at 216b4985
(branch_paths_216.txt, read from the scratch extraction ext216/), and report what it would rewrite or refuse, so the
"nothing to rewrite or refuse" claim can be bounded beyond the 630 archived probes. Writes nothing.
"""

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load_tool():
    spec = importlib.util.spec_from_file_location("g5_tool_216", HERE / "g5" / "g5_tool_216.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["g5_tool_216"] = mod
    spec.loader.exec_module(mod)
    return mod


def main():
    tool = load_tool()
    paths = [p for p in (HERE / "branch_paths_216.txt").read_text(encoding="utf-8").splitlines() if p.endswith(".py")]
    rew, ref, missing = [], [], []
    for p in paths:
        f = HERE / "ext216" / p
        if not f.is_file():
            missing.append(p)
            continue
        text = f.read_text(encoding="utf-8")
        try:
            _new, changes = tool.rewrite(text)
        except ValueError as e:
            ref.append((p, str(e)[:100]))
            continue
        if changes:
            rew.append((p, len(changes)))
    print(f"branch .py: {len(paths)}  read: {len(paths) - len(missing)}  to rewrite: {len(rew)}  refused: {len(ref)}  missing: {len(missing)}")
    for r in rew + ref + [(m, "missing") for m in missing]:
        print("   ", r)
    return 0


if __name__ == "__main__":
    sys.exit(main())

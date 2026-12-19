#!/usr/bin/env python
# Archived 2026-10-28: Phase 16 review, round 15, Lane 16P-R15A (replay and re-derivation of round 14's pass, records, probes, the G5 tool's fourth refusal and the lane-o re-archive) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p21_c5bb_tool_s1.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R15A probe p21: did the G5 tool as frozen at c5bb0300 (g5/g5_tool_c5bb.py) pass the shape round 14's
fourth refusal targets (a module-level use of Path before the module's own ``from pathlib import Path``), and does the
216b4985 tool refuse it? Supports the archive record's bounded round-13 sentence. Writes nothing.
"""

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = "/home/" + "pcalnon"
SRC = 'import sys\nB = "' + N + '/x"\nfrom pathlib import Path\n'


def load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / "g5" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def main():
    for name in ("g5_tool_c5bb", "g5_tool_216"):
        tool = load(name)
        try:
            new, _changes = tool.rewrite(SRC)
            g = {}
            try:
                exec(compile(new, "<s1>", "exec"), g)  # noqa: S102 -- the probe's own fixed shape
                ran = "runs"
            except NameError:
                ran = "NameError"
            print(f"{name}: PASSED, rewritten module {ran}")
        except ValueError as e:
            print(f"{name}: REFUSED ({e})")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 14, Lane 16P-R14A (replay and re-derivation of round 13's pass, records, probes, the G5 tool's three new refusals and the archive of round 12's rebuild check) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p20_fixtest.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R14A p20: try the proposed fix for the G5 tool's under-refusal (a needle before the module's own
``from pathlib import Path``) on a scratch copy, fixtest/g5_tool_fixed.py: its self-test (18 cases with the new one),
the rebuild of all 83 marker files in ext/c5bb0300, and p04's shapes (which must keep every other answer)."""

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


fixed = load("g5_fixed", HERE / "fixtest" / "g5_tool_fixed.py")
p04 = load("p04", HERE / "p04_g5_shapes.py")


def main():
    rc = fixed.self_test()
    print("self-test rc", rc)
    adhoc = HERE / "ext" / "c5bb0300" / "util" / "ad-hoc"
    holders = [p for p in sorted(adhoc.glob("*.py")) if fixed.MARKER in p.read_text(encoding="utf-8").splitlines(keepends=True)]
    same = sum(1 for p in holders if fixed.rewrite(fixed.reverse(p.read_text(encoding="utf-8")))[0] == p.read_text(encoding="utf-8"))
    print(f"marker holders {len(holders)}; rebuild exactly with the fixed tool: {same}")
    for i, (label, src, child) in enumerate(p04.SHAPES, 1):
        try:
            new, _c = fixed.rewrite(src)
        except ValueError as e:
            print(f"[{i}] {label}: REFUSED ({str(e)[:90]})")
            continue
        extra = f", child={p04.run(p04.child_of(new))}" if child else ""
        print(f"[{i}] {label}: rewritten, module={p04.run(new)}{extra}")


if __name__ == "__main__":
    main()

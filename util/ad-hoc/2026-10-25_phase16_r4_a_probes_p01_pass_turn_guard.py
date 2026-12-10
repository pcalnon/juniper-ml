# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4A (replay and re-derivation of round 3's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p01_pass_turn_guard.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4A probe p01: exercise round 3's pass's 'at its own turn' guard and its write-nothing promise.

Loads the extracted pass (objs/r3_corrections.py) as a module, swaps its SUBS / GLOB_SUBS for small synthetic
lists over a scratch file, and runs main() in three cases:
  A. two substitutions where the first consumes the second's old string  -> must refuse at the second's turn;
  B. a substitution whose old string occurs twice in the original         -> must refuse before the pass;
  C. a glob whose pattern matches no file                                 -> must refuse.
In each case the scratch file must be unchanged afterwards. Also case D: a clean pair applies, to show the probe
could have reported success.
"""
import importlib.util
import os
import sys
from pathlib import Path

LANE = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/537acbf9-3e35-4f0c-987e-c0012459ad15/scratchpad/lane16PR4A")
WORK = LANE / "work" / "p01"
WORK.mkdir(parents=True, exist_ok=True)

spec = importlib.util.spec_from_file_location("r3pass", LANE / "objs" / "r3_corrections.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

os.chdir(WORK)
target = Path("t.txt")


def run(subs, globs, label, original):
    target.write_text(original, encoding="utf-8")
    mod.SUBS = subs
    mod.GLOB_SUBS = globs
    sys.argv = ["r3pass"]
    try:
        rc = mod.main()
        outcome = f"returned {rc}"
    except SystemExit as e:
        outcome = f"SystemExit: {e}"
    after = target.read_text(encoding="utf-8")
    print(f"{label}: {outcome}; file unchanged: {after == original}; file now: {after!r}")


run([("t.txt", "alpha beta", "gamma"), ("t.txt", "beta", "delta")], [], "A overlap", "alpha beta\n")
run([("t.txt", "x", "y")], [], "B twice", "x x\n")
run([], [("nomatch_*.zzz", "a", "b")], "C empty glob", "a\n")
run([("t.txt", "alpha", "ALPHA"), ("t.txt", "beta", "BETA")], [], "D clean", "alpha beta\n")

# Archived 2026-11-04: Phase 16 review, round 26, Lane 16P-R26A (replay and re-derivation of round 25's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'mut_test.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R26A: deliberate controls for round 25's archived builder test.

Copies the scratch root ``tbuild/`` to ``mut/<name>/`` once per mutation, applies one text replacement to one
builder there, runs the test from that root, and prints its T lines and verdict. The mutations:
- r22_raises: round 22's builder, the control, raises on a line that begins ``>=`` (a control that fails T3 for
  another reason than growing through it): the test must FAIL.
- r22_stops_full: the control stops growing as "full" at once (another wrong reason): the test must FAIL.
- r25_no_gt: round 25's builder loses ``>`` from OPENS: T3/T4 and T5 must fail.
- r25_comment: round 25's builder gains a comment only: the test must PASS (T5 ignores comments).
- r25_func_doc: round 25's builder's ``grow`` gains a docstring: T5 must fail.
- r25_width_off: round 25's builder treats 80% as 79%: T5 must fail even if T1 to T4 pass.

Usage: python3 mut_test.py <lane dir>
"""

import shutil
import subprocess  # nosec B404 - runs the copied test with fixed argv
import sys
from pathlib import Path

B22 = "tmp/phase16-round22/o/r22_spec_build.py"
B25 = "tmp/phase16-round25/o/r25_spec_build.py"
MUTS = [
    ("r22_raises", B22, "    while True:\n", "    if any(ln.strip().startswith('>=') for ln in lines):\n        raise SystemExit('control raised')\n    while True:\n"),
    ("r22_stops_full", B22, "        if not ln.startswith(rest) or not body.strip()", "        if True:\n            STOPS.append('full')\n            return b, out\n        if not ln.startswith(rest) or not body.strip()"),
    ("r25_no_gt", B25, r"\||>|```", r"\||```"),
    ("r25_comment", B25, "def opens(body, rest):\n", "# a comment added by a control\ndef opens(body, rest):\n"),
    ("r25_func_doc", B25, "def grow(lines, a, b, first, rest, width, pairs, limit, limit_label=\"next block\"):\n", "def grow(lines, a, b, first, rest, width, pairs, limit, limit_label=\"next block\"):\n    \"\"\"A docstring added by a control.\"\"\"\n"),
    ("r25_width_off", B25, "len(out[-1]) >= 0.8 * width", "len(out[-1]) >= 0.79 * width"),
]


def main():
    lane = Path(sys.argv[1])
    for name, target, old, new in MUTS:
        root = lane / "mut" / name
        if root.exists():
            shutil.rmtree(root)
        shutil.copytree(lane / "tbuild", root)
        path = root / target
        text = path.read_text(encoding="utf-8")
        if text.count(old) < 1:
            print(f"[{name}] mutation does not apply")
            continue
        path.write_text(text.replace(old, new, 1), encoding="utf-8")
        r = subprocess.run([sys.executable, "tmp/phase16-round25/o/r25_test_builder.py"], cwd=root, capture_output=True, text=True, check=False)  # nosec B603
        lines = [ln for ln in r.stdout.splitlines() if ln.startswith(("T", "PASS", "FAIL", "   control"))]
        print(f"[{name}] exit {r.returncode}")
        for ln in lines:
            print(f"    {ln[:170]}")
        if r.stderr.strip():
            print(f"    stderr: {r.stderr.strip().splitlines()[-1][:170]}")


if __name__ == "__main__":
    main()

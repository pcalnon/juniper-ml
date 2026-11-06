# Archived 2026-11-04: Phase 16 review, round 27, Lane 16P-R27A (replay and re-derivation of round 26's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o, its two hand-archived gate scripts and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 't3_controls.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R27A: run round 26's builder test (T3's control line) against two mutated round-22 controls.

Builds two scratch roots from tbuild/ (copies), each with round 22's builder mutated:
  raise: grow() raises SystemExit at its first statement;
  grow2: the line limit is forced to 2, so the control grows to 2 and stops 'next block'.
Then runs the test in each and prints its T3 lines, to see whether the control line prints the values observed.
"""
import shutil
import subprocess  # nosec B404
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "tbuild"
R22 = "tmp/phase16-round22/o/r22_spec_build.py"
ANCHOR = 'def grow(lines, a, b, first, rest, width, pairs, limit, limit_label="next block"):\n'
MUTS = {
    "raise": ANCHOR + '    raise SystemExit("mutant: raises")\n',
    "grow2": ANCHOR + "    limit = min(limit, 2)\n",
}


def main():
    for name, repl in MUTS.items():
        root = HERE / f"tbuild_{name}"
        if root.exists():
            shutil.rmtree(root)
        shutil.copytree(SRC, root)
        p = root / R22
        text = p.read_text(encoding="utf-8")
        assert text.count(ANCHOR) == 1
        p.write_text(text.replace(ANCHOR, repl, 1), encoding="utf-8")
        r = subprocess.run([sys.executable, "-B", "tmp/phase16-round26/o/r26_test_builder.py"], cwd=root, capture_output=True, text=True, check=False)  # nosec B603
        print(f"== control {name}: exit {r.returncode}")
        for ln in r.stdout.splitlines():
            if ln.startswith("T3") or "control fails" in ln or ln.startswith(("PASS", "FAIL")):
                print("  " + ln)
        if r.stderr.strip():
            print("  stderr:", r.stderr.strip()[:300])


if __name__ == "__main__":
    main()

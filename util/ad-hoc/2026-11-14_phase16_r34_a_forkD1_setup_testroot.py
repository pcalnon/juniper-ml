#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkD1/setup_testroot.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# Edited 2026-11-14 by hand for gate G5 (decision D12): line 73's TMPDIR value derives from Path.home() (the rewrite tool refuses the needle as a keyword argument of a call); as archived it read TMPDIR="<home>/Development/python/Juniper/juniper-ml/tmp".
"""Fork D1 (Lane 16P-R34A): build a scratch root in which round 33's builder test can run without touching the
worktree's kept files, optionally with one deliberate mutation, and run it.

usage: setup_testroot.py <dest name under forkD1/> [none|label|ratio|refstop]

The root gets, at the same relative paths: 4963cb52's archived builder and builder test (ref_4963/, as archived,
header and all) as tmp/phase16-round33/o/r33_spec_build.py and r33_test_builder.py; and copies of the test's other
inputs from the worktree's tmp/ (read-only): tmp/phase16-round33/orch/tree_1067/, tmp/phase16-round32/orch/
{r32_spec_src.txt,r32_spec.txt,r32_build_stdout.txt,tree_36f4/}, tmp/phase16-round32/o/r32_spec_build.py,
tmp/phase16-round31/orch/{r31_spec_src.txt,r31_spec.txt,r31_build_stdout.txt}, tmp/phase16-round25/orch/
{r25_spec_src.txt,r25_spec.txt}, tmp/phase16-round26/orch/tree_c356/ and tmp/phase16-round22/o/r22_spec_build.py.
Mutations (deliberate controls, each in its own root):
  label   - the builder's stop label "full" becomes "fullX" (the spec's bytes do not change, the printed stops do);
  ratio   - the builder's 0.8 becomes 0.7 in the stop test (windows stop elsewhere);
  refstop - the builder is untouched; in the copy of round 32's build output the first "stop: full" becomes
            "stop: paragraph end".
Then runs the test from the root, its output to d1_test_<dest>.txt beside this script, and prints it with a
comparison against the kept tmp/phase16-round33/orch/r33_test_builder_stdout.txt and the kept test specs.
"""
import os
import shutil
import subprocess  # nosec B404 - fixed argv, scratch copies only
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LANE = HERE.parent
WT = LANE.parent.parent.parent
TMP = WT / "tmp"
ARCH = LANE / "ref_4963" / "util" / "ad-hoc"
COPY_FILES = [
    "phase16-round32/orch/r32_spec_src.txt", "phase16-round32/orch/r32_spec.txt", "phase16-round32/orch/r32_build_stdout.txt",
    "phase16-round32/o/r32_spec_build.py",
    "phase16-round31/orch/r31_spec_src.txt", "phase16-round31/orch/r31_spec.txt", "phase16-round31/orch/r31_build_stdout.txt",
    "phase16-round25/orch/r25_spec_src.txt", "phase16-round25/orch/r25_spec.txt",
    "phase16-round22/o/r22_spec_build.py",
]
COPY_TREES = ["phase16-round33/orch/tree_1067", "phase16-round32/orch/tree_36f4", "phase16-round26/orch/tree_c356"]


def main():
    name = sys.argv[1]
    mut = sys.argv[2] if len(sys.argv) > 2 else "none"
    root = HERE / name
    if root.exists():
        shutil.rmtree(root)
    for rel in COPY_FILES:
        dst = root / "tmp" / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(TMP / rel, dst)
    for rel in COPY_TREES:
        shutil.copytree(TMP / rel, root / "tmp" / rel)
    o = root / "tmp" / "phase16-round33" / "o"
    o.mkdir(parents=True, exist_ok=True)
    builder = (ARCH / "2026-11-09_phase16_r33_o_r33_spec_build.py").read_text(encoding="utf-8")
    if mut == "label":
        assert builder.count('STOPS.append("full")') == 1
        builder = builder.replace('STOPS.append("full")', 'STOPS.append("fullX")')
    elif mut == "ratio":
        assert builder.count("0.8 * width") == 1
        builder = builder.replace("0.8 * width", "0.7 * width")
    (o / "r33_spec_build.py").write_text(builder, encoding="utf-8")
    shutil.copyfile(ARCH / "2026-11-09_phase16_r33_o_r33_test_builder.py", o / "r33_test_builder.py")
    if mut == "refstop":
        ref = root / "tmp" / "phase16-round32" / "orch" / "r32_build_stdout.txt"
        text = ref.read_text(encoding="utf-8")
        assert "stop: full" in text
        ref.write_text(text.replace("stop: full", "stop: paragraph end", 1), encoding="utf-8")
    env = dict(os.environ, TMPDIR=str(Path.home() / "Development/python/Juniper/juniper-ml/tmp"))
    r = subprocess.run([sys.executable, "-B", "tmp/phase16-round33/o/r33_test_builder.py"], cwd=root, env=env, capture_output=True, text=True, check=False)  # nosec B603
    out = r.stdout + r.stderr
    (HERE / f"d1_test_{name}.txt").write_text(out + f"exit {r.returncode}\n", encoding="utf-8")
    kept = (TMP / "phase16-round33" / "orch" / "r33_test_builder_stdout.txt").read_text(encoding="utf-8")
    print(f"== {name} (mutation: {mut}): exit {r.returncode}; output equals the kept r33_test_builder_stdout.txt: {out == kept}")
    for ln in out.splitlines():
        print("   ", ln[:200])
    for tag in ("t1", "t2", "t2b"):
        mine = root / "tmp" / "phase16-round33" / "orch" / f"r33_test_{tag}_spec.txt"
        keptspec = TMP / "phase16-round33" / "orch" / f"r33_test_{tag}_spec.txt"
        if mine.exists():
            print(f"    r33_test_{tag}_spec.txt equals the kept one: {mine.read_bytes() == keptspec.read_bytes()} ({mine.stat().st_size} bytes)")


if __name__ == "__main__":
    main()

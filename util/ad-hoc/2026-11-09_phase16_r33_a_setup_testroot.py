# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'setup_testroot.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Set up a scratch root for round 32's builder test and run it there (Lane 16P-R33A item 2).

Usage (from the lane's scratch directory):
    python3 -B setup_testroot.py <root> <arch dir> <tar of 36f40700's ten files> [--mutate]

Copies into <root> every input the archived r32_test_builder.py reads, at the relative paths it reads them from, the
archived round-32 builder (36ef1019's copy) and the archived test, compares round 32's tree_36f4/ with 36f40700's ten
files (from the tar), then runs the test from <root> and compares its stdout with the kept
tmp/phase16-round32/orch/r32_test_builder_stdout.txt. With --mutate, the builder copy has its stop label "full"
changed to "fullX" (a deliberate control): T1, T2 and T5 must fail.
"""

import filecmp
import shutil
import subprocess  # nosec B404 - runs the archived test with a fixed argv
import sys
import tarfile
from pathlib import Path

WT = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
COPIES = [
    "tmp/phase16-round22/o/r22_spec_build.py",
    "tmp/phase16-round25/orch/r25_spec_src.txt",
    "tmp/phase16-round25/orch/r25_spec.txt",
    "tmp/phase16-round30/orch/r30_spec_src.txt",
    "tmp/phase16-round30/orch/r30_spec.txt",
    "tmp/phase16-round30/orch/r30_build_stdout.txt",
    "tmp/phase16-round31/orch/r31_spec_src.txt",
    "tmp/phase16-round31/orch/r31_spec.txt",
    "tmp/phase16-round31/orch/r31_build_stdout.txt",
    "tmp/phase16-round31/o/r31_spec_build.py",
]
TREES = [
    "tmp/phase16-round26/orch/tree_c356",
    "tmp/phase16-round31/orch/tree_6312",
    "tmp/phase16-round32/orch/tree_36f4",
]


def main():
    root, arch, tar = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    mutate = "--mutate" in sys.argv[4:]
    if root.exists():
        shutil.rmtree(root)
    for rel in COPIES:
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(WT / rel, root / rel)
    for rel in TREES:
        shutil.copytree(WT / rel, root / rel)
    o = root / "tmp/phase16-round32/o"
    o.mkdir(parents=True, exist_ok=True)
    builder = (arch / "spec_build.py").read_text(encoding="utf-8")
    if mutate:
        assert builder.count('STOPS.append("full")') == 1
        builder = builder.replace('STOPS.append("full")', 'STOPS.append("fullX")')
    (o / "r32_spec_build.py").write_text(builder, encoding="utf-8")
    shutil.copy2(arch / "test_builder.py", o / "r32_test_builder.py")
    # tree_36f4 against 36f40700's ten files
    ref = root.parent / (root.name + "_ref36f4")
    if ref.exists():
        shutil.rmtree(ref)
    ref.mkdir()
    with tarfile.open(tar) as t:
        t.extractall(ref, filter="data")
    names = sorted(str(p.relative_to(ref)) for p in ref.rglob("*") if p.is_file())
    tree = WT / "tmp/phase16-round32/orch/tree_36f4"
    tnames = sorted(str(p.relative_to(tree)) for p in tree.rglob("*") if p.is_file())
    print("tree_36f4 names == 36f40700's ten:", names == tnames, len(names), len(tnames))
    print("tree_36f4 files byte-equal:", all(filecmp.cmp(ref / n, tree / n, shallow=False) for n in names))
    r = subprocess.run([sys.executable, "-B", "tmp/phase16-round32/o/r32_test_builder.py"], cwd=root, capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
    out = root.parent / (root.name + "_stdout.txt")
    out.write_text(r.stdout, encoding="utf-8")
    print("exit", r.returncode, "stderr:", r.stderr.strip()[:300])
    kept = (WT / "tmp/phase16-round32/orch/r32_test_builder_stdout.txt").read_text(encoding="utf-8")
    print("stdout == kept r32_test_builder_stdout.txt:", r.stdout == kept)
    if r.stdout != kept:
        print(r.stdout)
    for n in ("r32_test_t1_spec.txt", "r32_test_t2_spec.txt", "r32_test_t2b_spec.txt"):
        a = root / "tmp/phase16-round32/orch" / n
        b = WT / "tmp/phase16-round32/orch" / n
        print(n, "== kept:", a.exists() and a.read_bytes() == b.read_bytes())


if __name__ == "__main__":
    main()

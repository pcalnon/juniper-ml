# Archived 2026-10-26: Phase 16 review, round 10, The orchestrator of round 10 (its re-derivations: the G-TMP exposure and pass split, the whole scope against #2360's baseline, and the AF_UNIX bound) (lane 'o').
# Its own probe, copied from the lane's scratch path 'gtmp_whole_scope_vs_baseline.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Whole-scope G-TMP comparison of a freeze's tree against juniper-ml#2360's baseline (read-only).

Usage: python3 gtmp_whole_scope_vs_baseline.py <tar of the freeze's scope dirs> <file of the branch's changed paths>

Prints the non-branch files whose count differs from #2360's baseline (over or under), and the baseline entries
whose files do not exist in the tree.
"""

import importlib.util
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gtmp", HERE / "dl2360" / "tmp_path_literal_check.py")
gtmp = importlib.util.module_from_spec(spec)
sys.modules["gtmp"] = gtmp
spec.loader.exec_module(gtmp)

tar_path, paths_file = sys.argv[1], sys.argv[2]
branch = set(p for p in Path(paths_file).read_text().split("\n") if p)
baseline = gtmp.load_baseline(HERE / "dl2360" / "tmp_path_literal_baseline.json")
with tarfile.open(tar_path) as tf:
    blobs = {m.name: tf.extractfile(m).read() for m in tf.getmembers() if m.isfile()}

counts = {rel: len(gtmp.literal_lines(data)) for rel, data in blobs.items() if gtmp.in_scope(rel)}
over = sorted((r, n, baseline.get(r, 0)) for r, n in counts.items() if r not in branch and n > baseline.get(r, 0))
under = sorted((r, n, baseline.get(r, 0)) for r, n in counts.items() if r not in branch and n < baseline.get(r, 0))
missing = sorted(r for r in baseline if r not in counts)
print(f"non-branch files OVER #2360's baseline: {len(over)}")
for r, n, b in over:
    print(f"   {r}: {n} against {b}")
print(f"non-branch files UNDER #2360's baseline: {len(under)}")
for r, n, b in under:
    print(f"   {r}: {n} against {b}")
print(f"baseline entries absent from the tree: {len(missing)}")
for r in missing:
    print(f"   {r}: allowance {baseline[r]}")

# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_probes/marker_scan.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Read detect-private-key's markers from pre-commit-hooks' cached copy by AST (never importing it), print each by
index and length only, and report whether any file round 30 added, or any line round 30 added to a modified file,
holds one whole. Usage:
    python3 -B marker_scan.py <detect_private_key.py> <diff_ns.txt> <ext dir>
"""
import ast
import difflib
import sys
from pathlib import Path

tree = ast.parse(Path(sys.argv[1]).read_text(encoding="utf-8"))
markers = []
for node in ast.walk(tree):
    if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "BLACKLIST" for t in node.targets):
        markers = [e.value for e in node.value.elts]
print(f"{len(markers)} markers; lengths {[len(m) for m in markers]}; each split: " + ", ".join(repr(m[:5]) + "+..." for m in markers))
rows = [ln.split("\t") for ln in Path(sys.argv[2]).read_text().splitlines() if ln.strip()]
ext = Path(sys.argv[3])
hits = []
n_added = n_mod = 0
for st, path in rows:
    if st == "A":
        n_added += 1
        data = (ext / "36f40700" / path).read_bytes()
        for i, m in enumerate(markers):
            if m in data:
                hits.append((path, i, "whole file"))
    elif st == "M":
        n_mod += 1
        old = (ext / "63129d40" / path).read_bytes().decode("utf-8").splitlines()
        new = (ext / "36f40700" / path).read_bytes().decode("utf-8").splitlines()
        added = [ln for ln in difflib.ndiff(old, new) if ln.startswith("+ ")]
        blob = "\n".join(a[2:] for a in added).encode()
        for i, m in enumerate(markers):
            if m in blob:
                hits.append((path, i, "added lines"))
        # a marker split over two added lines would not trip the hook, which reads the file whole: check the file too
        whole = (ext / "36f40700" / path).read_bytes()
        for i, m in enumerate(markers):
            if m in whole:
                hits.append((path, i, "file at 36f40700"))
print(f"scanned {n_added} added files and the added lines (and whole 36f40700 copies) of {n_mod} modified files")
print(f"hits: {len(hits)}")
for h in hits:
    print("HIT", h[0], "marker", h[1], h[2])

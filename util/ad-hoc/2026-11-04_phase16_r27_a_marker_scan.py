# Archived 2026-11-04: Phase 16 review, round 27, Lane 16P-R27A (replay and re-derivation of round 26's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o, its two hand-archived gate scripts and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'marker_scan.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R27A: read detect-private-key's markers from pre-commit's cached copies (read-only) and scan files.

The markers are loaded at run time from the cached ``detect_private_key.py`` (its BLACKLIST), so this file never
holds one whole. Prints, per cached rev, the number of markers and whether the lists are equal, then for every file
given (paths of a list file, one per line, relative to a root), whether it holds any marker whole (by count only).
Usage: python3 marker_scan.py <root> <list file>
"""
import ast
import sys
from pathlib import Path

CACHE = Path.home() / ".cache/pre-commit"
REVS = {"v4.6.0": "repont47qy89", "v5.0.0": "repogd0vm50x", "v6.0.0": "repoq1ups93q"}


def markers(rev_dir):
    src = (CACHE / rev_dir / "pre_commit_hooks/detect_private_key.py").read_text(encoding="utf-8")
    tree = ast.parse(src)
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "BLACKLIST" for t in node.targets):
            return [ast.literal_eval(e) for e in node.value.elts]
    raise SystemExit("no BLACKLIST")


def main():
    lists = {rev: markers(d) for rev, d in REVS.items()}
    for rev, ms in lists.items():
        print(f"{rev}: {len(ms)} markers; equal to v6.0.0's: {ms == lists['v6.0.0']}")
    ms = lists["v6.0.0"]
    root = Path(sys.argv[1])
    paths = [p for p in Path(sys.argv[2]).read_text(encoding="utf-8").split("\n") if p.strip()]
    hits = 0
    for p in paths:
        data = (root / p).read_bytes()
        n = sum(data.count(m) for m in ms)
        if n:
            hits += 1
            print(f"HOLDS {n} marker(s): {p}")
    print(f"scanned {len(paths)} files; {hits} hold a marker whole")


if __name__ == "__main__":
    main()

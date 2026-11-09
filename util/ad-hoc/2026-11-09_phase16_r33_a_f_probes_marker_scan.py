# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_probes/marker_scan.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R33A (probes fork): read detect-private-key's marker list from pre-commit's cached copy of the rev the
configuration pins (read-only, by ``ast``; nothing imported), and count, for each file round 32 added (extracted at
the freeze into ``arch36/``), how many markers it holds whole. Prints counts and file names only, never a marker.
Also scans the nine files the pass changed, as extracted by the caller into a second directory, if given. Usage:
    python3 -B marker_scan.py <detect_private_key.py> <dir> [<dir> ...]
"""

import ast
import sys
from pathlib import Path


def markers(path):
    tree = ast.parse(Path(path).read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "BLACKLIST" for t in node.targets):
            return [ast.literal_eval(e) for e in node.value.elts]
    raise SystemExit("no BLACKLIST in " + str(path))


def main():
    ms = markers(sys.argv[1])
    print(f"{len(ms)} markers read (types {sorted({type(m).__name__ for m in ms})}, lengths {sorted(len(m) for m in ms)})")
    for d in sys.argv[2:]:
        files = sorted(p for p in Path(d).rglob("*") if p.is_file())
        hits = []
        for p in files:
            data = p.read_bytes()
            n = sum(1 for m in ms if m in data)
            if n:
                hits.append((p.relative_to(d).as_posix(), n))
        print(f"{d}: {len(files)} files scanned; {len(hits)} with a whole marker")
        for rel, n in hits:
            print(f"   {rel}: {n} marker(s)")


if __name__ == "__main__":
    main()

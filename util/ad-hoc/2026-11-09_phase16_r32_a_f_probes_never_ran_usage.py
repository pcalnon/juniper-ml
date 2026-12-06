# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_probes/never_ran_usage.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; 1 empty except commented.
"""For each named o/ tool, print its docstring's first line and its Usage line(s), and which round-31 scratch files
(outside lane dirs) mention its name; and list orch/ and o/ output files with their mtimes (UTC) for matching by hand.
Prints no transcript content (Lane 16P-R32A fork).

Usage: python3 -B never_ran_usage.py <round31 dir> <name> [<name> ...]
"""

import ast
import sys
from pathlib import Path


def main():
    r31 = Path(sys.argv[1])
    for name in sys.argv[2:]:
        src = (r31 / "o" / name).read_text(encoding="utf-8")
        try:
            doc = ast.get_docstring(ast.parse(src)) or ""
        except SyntaxError:
            doc = ""
        lines = doc.splitlines()
        usage = [ln.strip() for ln in lines if "python3" in ln or "Usage" in ln]
        writes = sorted({tok.strip("\"'(),") for tok in src.replace("/", " / ").split() if tok.strip("\"'(),").endswith(".txt")})
        print(f"== {name}: {lines[0][:150] if lines else ''}")
        for u in usage[:3]:
            print(f"   usage: {u[:200]}")
        if writes:
            print(f"   .txt names in code: {writes[:8]}")
        hits = []
        for p in sorted(r31.rglob("*")):
            if not p.is_file() or "lane16PR31" in str(p) or p.suffix not in (".txt", ".md", ".json"):
                continue
            try:
                if name in p.read_text(encoding="utf-8", errors="replace"):
                    hits.append(str(p.relative_to(r31)))
            except OSError:
                pass  # deliberately ignored
        print(f"   named in: {hits[:12]}")


if __name__ == "__main__":
    main()

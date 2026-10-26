#!/usr/bin/env python3
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-10-26: Phase 16 review, round 9, Lane 16P-R9B (adversarial on round 8's changes: the guard check, O13 and the /tmp writes, item 35's guards, A9 and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p01_r8_probe_vs_source.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R9B probe 01: compare each round-8 archived probe (extracted from 76d5f2c7) with its lane's source.

Strips the archiver's 3-line header (after any shebang), then diffs the body against the source in
tmp/phase16-round8/lane16PR8{A,B}/. Prints, per file: the header's second line's 'tmpfs' word presence, whether
the body equals the source, and for differing ones the count of changed lines and whether changed lines mention
the home directory form or the scratch prefix. Prints no file content beyond short markers.
"""
import difflib
import sys
from pathlib import Path

WT = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
EXT = WT / "tmp/phase16-round9/lane16PR9B/ext76/util/ad-hoc"
SRC = {"a": WT / "tmp/phase16-round8/lane16PR8A", "b": WT / "tmp/phase16-round8/lane16PR8B"}

rows = []
for f in sorted(EXT.glob("2026-10-26_phase16_r8_*.py")):
    name = f.name
    lane = name.split("_")[3]  # 2026-10-26_phase16_r8_<lane>_...
    rest = name.split("_", 4)[4]
    text = f.read_text(encoding="utf-8")
    lines = text.splitlines(keepends=True)
    shebang = []
    if lines and lines[0].startswith("#!"):
        shebang = [lines[0]]
        lines = lines[1:]
    hdr = lines[:3]
    body = shebang + lines[3:]
    tmpfs_word = "tmpfs" in hdr[1] if len(hdr) > 1 else None
    hdr_extra = [h for h in lines[3:8] if h.startswith("# ") and ("rewrit" in h.lower() or "edited" in h.lower() or "fixer" in h.lower() or "G5" in h)]
    # locate the source: the archiver replaced '/' with '_' in rel; try direct name first
    cand = SRC[lane] / rest
    if not cand.exists():
        # search recursively for a file whose rel path with / -> _ equals rest
        found = None
        for p in SRC[lane].rglob("*.py"):
            if p.relative_to(SRC[lane]).as_posix().replace("/", "_") == rest:
                found = p
                break
        cand = found
    if cand is None:
        rows.append((name, tmpfs_word, "NO-SOURCE", 0, "", len(hdr_extra)))
        continue
    src = cand.read_text(encoding="utf-8").splitlines(keepends=True)
    if src == body:
        rows.append((name, tmpfs_word, "EQUAL", 0, "", len(hdr_extra)))
        continue
    diff = [d for d in difflib.unified_diff(src, body, n=0) if d[:1] in "+-" and not d.startswith(("+++", "---"))]
    marks = set()
    for d in diff:
        if "/home/" in d:
            marks.add("homelit")
        if "Path.home()" in d or "expanduser" in d or "HOME" in d:
            marks.add("homeexpr")
        if "open(" in d or "with " in d:
            marks.add("open")
        if "import" in d:
            marks.add("import")
    rows.append((name, tmpfs_word, "DIFF", len(diff), ",".join(sorted(marks)), len(hdr_extra)))

for r in rows:
    print(f"{r[0]}\ttmpfs_in_header={r[1]}\t{r[2]}\tchanged_lines={r[3]}\tmarks={r[4]}\textra_header_lines={r[5]}")
print(f"TOTAL {len(rows)} equal={sum(1 for r in rows if r[2]=='EQUAL')} diff={sum(1 for r in rows if r[2]=='DIFF')} nosource={sum(1 for r in rows if r[2]=='NO-SOURCE')}")
sys.exit(0)

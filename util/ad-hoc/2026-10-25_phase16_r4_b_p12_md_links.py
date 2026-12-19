#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4B (adversarial on round 3's changes, the provenance refs and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p12_md_links.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4B probe 12: relative markdown links in the branch's .md files that do not resolve in the 45f3281f tree.

Inputs: branch_names.txt, freeze/lstree_45f3.txt (git ls-tree -r -l 45f3281f), and the .md texts from the reports
tar, the util/notes tar, and the freeze/h_*.md copies of the handoffs. Skips http(s), mailto and pure #anchors, and
links inside fenced code blocks or inline code spans (the checker reads rendered links). Prints each unresolved one.
"""
import posixpath
import re
import sys
import tarfile
from pathlib import Path

D = Path(sys.argv[1])
branch = [p for p in (D / "branch_names.txt").read_text(encoding="utf-8").split() if p.endswith(".md")]
tree = set()
for ln in (D / "freeze/lstree_45f3.txt").read_text(encoding="utf-8").splitlines():
    p = ln.split("\t", 1)[1]
    tree.add(p)
    parts = p.split("/")
    for i in range(1, len(parts)):
        tree.add("/".join(parts[:i]))
texts = {}
for tar in ("reports_45f3.tar", "util_notes_45f3.tar"):
    with tarfile.open(D / "freeze" / tar) as t:
        for m in t.getmembers():
            if m.isfile() and m.name in branch:
                texts[m.name] = t.extractfile(m).read().decode("utf-8", errors="replace")
hmap = {"h_index.md": "HANDOFF_2026-10-03_INDEX_consolidated-development-paths.md", "h_parent.md": "HANDOFF_2026-10-03_canopy-consolidated.md",
        "h_1010_r11.md": "HANDOFF_2026-10-10_canopy-phase12-round11-next.md", "h_1010_r8.md": "HANDOFF_2026-10-10_canopy-phase12-round8-next.md",
        "h_1021.md": "HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md",
        "h_1025.md": "HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md"}
for k, v in hmap.items():
    texts["prompts/thread-handoff_automated-prompts/" + v] = (D / "freeze" / k).read_text(encoding="utf-8")
link = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
bad = []
for path, txt in sorted(texts.items()):
    infence = False
    for i, ln in enumerate(txt.splitlines(), 1):
        if ln.lstrip().startswith("```"):
            infence = not infence
            continue
        if infence:
            continue
        stripped = re.sub(r"`[^`]*`", "", ln)
        for m in link.finditer(stripped):
            target = m.group(1)
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            t = target.split("#", 1)[0]
            if not t:
                continue
            resolved = posixpath.normpath(posixpath.join(posixpath.dirname(path), t))
            if resolved not in tree:
                bad.append((path, i, target))
print("md files scanned:", len(texts))
print("unresolved relative links:", len(bad))
for b in bad[:40]:
    print("  ", b)

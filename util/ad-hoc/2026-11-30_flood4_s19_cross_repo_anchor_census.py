#!/usr/bin/env python3
"""
Census: links from one Juniper repository to a heading in a SIBLING repository's markdown, checked against it.

Project: juniper-ml
Sub-Project: ad-hoc tooling (Cursor flood-4 disposition, session 19)
Author: Paul Calnon
Created: 2026-11-30
Status: ad-hoc -- sizes the cross-repository half of ruling 51's checker change before it is designed
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-29_flood4_s19_cross_file_anchor_census.py (the in-repository half);
         juniper-doc-tools/juniper_doc_tools/check_doc_links.py (``CROSS_REPO_PATTERN``, ``_extract_headings``)

Why
---
``juniper-check-doc-links --cross-repo check`` (juniper-ml's weekly full docs check) resolves a ``../juniper-<repo>/...``
link inside the ecosystem root and checks that the file exists. Like an in-repository link, its anchor is never read.
If the checker starts reading anchors there too, every broken one turns that lane red, so they are counted first.

What it does
------------
``--eco`` is a directory holding the repositories side by side (``<eco>/juniper-ml``, ``<eco>/juniper-canopy``, ...;
symlinks are fine). For each repository under it, walks its markdown with the same excludes and fence rule as the
in-repository census, takes each inline link whose file part matches the checker's ``CROSS_REPO_PATTERN`` and has an
anchor, resolves it to ``<eco>/<repo>/<path>``, and, when that is a markdown file, checks the anchor against its
headings with the checker's ``_extract_headings``. Prints per-repository totals and every broken link. Exit 0 always.

Usage
-----
    python3 util/ad-hoc/2026-11-30_flood4_s19_cross_repo_anchor_census.py --eco DIR
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "juniper-doc-tools"))

from juniper_doc_tools import check_doc_links as cdl  # noqa: E402

EXCLUDED_NAMES = {"templates", "history", "legacy", "pull_requests", "releases", "analysis", "fixes", "development", "CHANGELOG.md", "tmp", "." + "git", "node_modules", "__pycache__"}


def links(md: Path):
    code_fence = None
    for line_num, line in enumerate(md.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        stripped = line.strip()
        if code_fence is None:
            m = re.match(r"^(`{3,}|~{3,})", stripped)
            if m:
                code_fence = m.group(1)
                continue
        else:
            m = re.match(r"^(`{3,}|~{3,})\s*$", stripped)
            if m and m.group(1)[0] == code_fence[0] and len(m.group(1)) >= len(code_fence):
                code_fence = None
            continue
        for match in cdl._LINK_PATTERN.finditer(re.sub(r"`[^`]+`", "", line)):
            yield line_num, match.group(2).strip()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--eco", required=True, type=Path)
    eco = ap.parse_args().eco.resolve()
    cache: dict[Path, set[str]] = {}
    grand = 0
    grand_broken = []
    for repo_dir in sorted(p for p in eco.iterdir() if p.is_dir()):
        total = 0
        sibling_links = [0]
        anchored_to_md = [0]
        for md in sorted(repo_dir.rglob("*.md")):
            rel = md.relative_to(repo_dir)
            if any(part in EXCLUDED_NAMES for part in rel.parts) or not md.is_file():
                continue
            for line_num, target in links(md):
                if cdl.CROSS_REPO_PATTERN.match(target.split("#", 1)[0]):
                    sibling_links[0] += 1  # the non-vacuity count: every sibling-repository link, anchored or not
                if "#" not in target or any(target.startswith(p) for p in cdl._EXTERNAL_PREFIXES):
                    continue
                file_part, anchor = target.split("#", 1)
                m = cdl.CROSS_REPO_PATTERN.match(file_part)
                if not m or not anchor or not file_part.endswith(".md"):
                    continue
                anchored_to_md[0] += 1
                resolved = (eco / m.group(1) / file_part[m.end():]).resolve()
                if not resolved.is_file():
                    continue
                total += 1
                if resolved not in cache:
                    cache[resolved] = cdl._extract_headings(resolved.read_text(encoding="utf-8", errors="replace"))
                if anchor not in cache[resolved]:
                    grand_broken.append(f"{repo_dir.name}/{rel}:{line_num}: {target}")
        grand += total
        print(f"{repo_dir.name}: {sibling_links[0]} sibling-repository links; {anchored_to_md[0]} of them to an anchor in a .md file; {total} of those resolve to a file here")
    print(f"TOTAL {grand}; BROKEN {len(grand_broken)}")
    for line in grand_broken:
        print("  " + line)
    return 0


if __name__ == "__main__":
    sys.exit(main())

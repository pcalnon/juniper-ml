#!/usr/bin/env python3
"""
Census: links to a heading in ANOTHER markdown file, which juniper-check-doc-links resolves to the file only.

Project: juniper-ml
Sub-Project: ad-hoc tooling (Cursor flood-4 disposition, session 19)
Author: Paul Calnon
Created: 2026-11-29
Status: ad-hoc -- evidence for a residue item of the flood-4 record (the juniper-canopy docs manifest's
        open_questions[2]: a broken cross-file anchor that "juniper-check-doc-links does not catch")
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: juniper-doc-tools/juniper_doc_tools/check_doc_links.py (``validate_file``: a ``file#anchor`` target is
         checked for the file's existence only); juniper-doc-tools/README.md ("What it validates")

Why
---
``validate_file`` splits a target at ``#``. With no file part it checks the anchor against the file's own headings;
with a file part it checks only that the file exists, and the anchor is never read. So a link to a heading that was
renamed, or never existed, in another file passes every documentation-link CI lane. This script counts such links
and checks each anchor against the target's headings, using the checker's own heading-to-anchor function, so the
two cannot disagree on what an anchor is.

What it does
------------
Walks the markdown files under ``--root`` (default: this checkout) the way the repo's documented invocation does
(AGENTS.md: ``--exclude templates --exclude history --exclude legacy --exclude pull_requests --exclude releases
--exclude analysis --exclude fixes --exclude development --exclude CHANGELOG.md --exclude tmp``). ``tmp/`` is
excluded deliberately (the counting-scope ruling of 2026-10-26: the repo with its ``tmp/`` excluded). For every
inline link whose target has a file part ending in ``.md`` and a non-empty anchor, it resolves the file as the
checker does (relative to the linking file, then to the root), skips one outside the root (cross-repo and
ecosystem-root links), and reports the anchor as BROKEN when the resolved file's headings do not produce it.
Prints the totals and every broken link; ``--json`` writes them too. Exit 0 always (a census, not a gate).

Usage
-----
    python3 util/ad-hoc/2026-11-29_flood4_s19_cross_file_anchor_census.py [--root DIR] [--json OUT]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "juniper-doc-tools"))

from juniper_doc_tools import check_doc_links as cdl  # noqa: E402

EXCLUDED_NAMES = {"templates", "history", "legacy", "pull_requests", "releases", "analysis", "fixes", "development", "CHANGELOG.md", "tmp", ".git", "node_modules", "__pycache__"}


DANGLING: list[str] = []


def markdown_files(root: Path) -> list[Path]:
    found = []
    for path in sorted(root.rglob("*.md")):
        rel = path.relative_to(root)
        if any(part in EXCLUDED_NAMES for part in rel.parts):
            continue
        if not path.is_file():  # a symlink whose target is gone: nothing to read, and the checker cannot read it either
            DANGLING.append(str(rel))
            continue
        found.append(path)
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("--root", type=Path, default=REPO_ROOT)
    parser.add_argument("--json", type=Path, default=None)
    args = parser.parse_args()
    root = args.root.resolve()
    module_path = Path(cdl.__file__).resolve()
    if (REPO_ROOT / "juniper-doc-tools") not in module_path.parents:
        print(f"REFUSED: juniper_doc_tools resolved to {module_path}, outside this checkout")
        return 2
    heading_cache: dict[Path, set[str]] = {}
    total = 0
    broken = []
    files = markdown_files(root)
    for md in files:
        text = md.read_text(encoding="utf-8", errors="replace")
        code_fence: str | None = None  # the checker's own fence rule (validate_file), so the two skip the same lines
        for line_num, line in enumerate(text.splitlines(), 1):
            stripped_line = line.strip()
            if code_fence is None:
                fence_match = re.match(r"^(`{3,}|~{3,})", stripped_line)
                if fence_match:
                    code_fence = fence_match.group(1)
                    continue
            else:
                close_match = re.match(r"^(`{3,}|~{3,})\s*$", stripped_line)
                if close_match and close_match.group(1)[0] == code_fence[0] and len(close_match.group(1)) >= len(code_fence):
                    code_fence = None
                continue
            check_line = re.sub(r"`[^`]+`", "", line)
            for match in cdl._LINK_PATTERN.finditer(check_line):
                target = match.group(2).strip()
                if any(target.startswith(p) for p in cdl._EXTERNAL_PREFIXES) or "#" not in target:
                    continue
                file_part, anchor = target.split("#", 1)
                if not file_part or not anchor or not file_part.endswith(".md"):
                    continue
                candidates = [(md.parent / file_part).resolve(), (root / file_part).resolve()]
                resolved = next((c for c in candidates if c.is_relative_to(root) and c.is_file()), None)
                if resolved is None:
                    continue  # missing file (the checker reports it) or outside the root (cross-repo policy)
                total += 1
                if resolved not in heading_cache:
                    heading_cache[resolved] = cdl._extract_headings(resolved.read_text(encoding="utf-8", errors="replace"))
                if anchor not in heading_cache[resolved]:
                    broken.append({"file": str(md.relative_to(root)), "line": line_num, "target": target, "resolved": str(resolved.relative_to(root))})
    print(f"root: {root}")
    print(f"markdown files scanned (tmp/ and the documented excludes left out): {len(files)}")
    print(f"dangling markdown symlinks skipped: {len(DANGLING)}{' -- ' + ', '.join(DANGLING) if DANGLING else ''}")
    print(f"links to a heading in another in-root .md file: {total}")
    print(f"BROKEN (the target file exists, the heading does not): {len(broken)}")
    for item in broken:
        print(f"  {item['file']}:{item['line']}: {item['target']}")
    if args.json:
        args.json.write_text(json.dumps({"root": str(root), "files": len(files), "dangling_symlinks": DANGLING, "cross_file_anchor_links": total, "broken": broken}, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())

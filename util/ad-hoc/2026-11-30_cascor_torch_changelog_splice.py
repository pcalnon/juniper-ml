#!/usr/bin/env python3
"""
Append a Changed entry and a Fixed entry to the ``[Unreleased]`` section of a CHANGELOG.md, after each subsection's
last entry.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon (authored via Claude Code)
Created: 2026-11-30
Status: ad-hoc -- the juniper-cascor torch 2.15.0 bump and the port of juniper-cascor-worker#240: its CHANGELOG
        entries are kept as files and spliced into whichever ``main`` the pull request is finally built on (juniper-
        cascor#784 adds its own entries to the same two subsections)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-30_cascor_torch_lock_regen_and_gate.py

The ``[Unreleased]`` section runs from ``## [Unreleased]`` to the next ``## [`` heading and must hold ``### Changed``
followed by ``### Fixed``. The Changed entry goes after the last line before ``### Fixed``; the Fixed entry after the
section's last line. Each entry file is one Markdown list item (and its sub-items), ending in a newline. Refuses when
either entry's first line is already in the file. Rewrites ``--changelog`` in place.

Usage:
    python3 util/ad-hoc/2026-11-30_cascor_torch_changelog_splice.py --changelog CHANGELOG.md --changed C.md --fixed F.md
"""

from __future__ import annotations

import argparse
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0].strip())
    parser.add_argument("--changelog", required=True, type=Path)
    parser.add_argument("--changed", required=True, type=Path)
    parser.add_argument("--fixed", required=True, type=Path)
    args = parser.parse_args()
    text = args.changelog.read_text(encoding="utf-8")
    changed, fixed = (path.read_text(encoding="utf-8") for path in (args.changed, args.fixed))
    for entry in (changed, fixed):
        if not entry.endswith("\n") or not entry.startswith("- **"):
            raise SystemExit("an entry must be one list item starting with '- **' and ending in a newline")
        if entry.splitlines()[0] in text:
            raise SystemExit(f"already present: {entry.splitlines()[0]!r}")
    start = text.index("## [Unreleased]\n")
    end = text.index("\n## [", start + 1)
    section = text[start:end]
    fixed_at = section.index("\n### Fixed\n")
    if "\n### Changed\n" not in section[:fixed_at]:
        raise SystemExit("[Unreleased] holds no ### Changed before ### Fixed")
    head, tail = section[:fixed_at].rstrip("\n"), section[fixed_at:]
    section = head + "\n" + changed + tail
    section = section.rstrip("\n") + "\n" + fixed
    args.changelog.write_text(text[:start] + section + text[end:], encoding="utf-8")
    print(f"spliced into {args.changelog}: Changed entry ({len(changed.splitlines())} lines), Fixed entry ({len(fixed.splitlines())} lines)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""
Build ruling 51's juniper-doc-tools pull request (cross-file anchors are checked) over whatever main is at landing time.

Project: juniper-ml
Sub-Project: ad-hoc tooling (Cursor flood-4 disposition, session 20)
Author: Paul Calnon
Created: 2026-11-30
Status: ad-hoc -- builder for ruling 51's checker (ruling 51 in section 8 of
        notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md, "Links, then the checker")
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-30_flood4_s20_build_small_prs.py (the same approach, for ruling 52's two pull requests);
         util/ad-hoc/2026-11-30_flood4_s19_fetch_at_sha.py (fetches the base copies this reads)

Why
---
The checker and its tests were drafted in session 19 and are copied as they are. The three documents the change edits,
``juniper-doc-tools/README.md``, ``juniper-doc-tools/CHANGELOG.md`` and the root ``CHANGELOG.md``, are edited here as
exact, once-only insertions into main's copies, so the pull request can be rebuilt over the main it lands on. The root
CHANGELOG is shared with every other juniper-ml pull request; its entry goes at the end of ``[Unreleased]``'s
``### Changed``, because the change alters what an existing check reports.

What it does
------------
``--base`` holds main's copies of the three documents (``BASE_SHA`` beside them); ``--code`` holds the checker and the
test file at their repository paths; ``--out`` receives all five files. Every anchor must match exactly once, or the
script stops before writing anything.

Usage
-----
    python3 util/ad-hoc/2026-11-30_flood4_s20_build_doctools_pr.py --base DIR --code DIR --out DIR
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

REC = "`notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`"
README = "juniper-doc-tools/README.md"
DT_CHANGELOG = "juniper-doc-tools/CHANGELOG.md"
CHANGELOG = "CHANGELOG.md"
CODE = ("juniper-doc-tools/juniper_doc_tools/check_doc_links.py", "juniper-doc-tools/tests/test_cross_file_anchors.py")

README_OLD = "| Same-file anchors | `[text](#some-heading)` | heading exists in the file |\n"
README_INTRO_OLD = "same-file heading anchors, cross-repo links into sibling repositories, and links into a parent\n"
README_INTRO_NEW = "same-file heading anchors, heading anchors in other markdown files, cross-repo links into sibling\nrepositories, and links into a parent\n"
README_NEW = README_OLD + (
    "| Cross-file anchors | `[text](other.md#some-heading)` | heading exists in the target markdown file (a sibling"
    " repository's under `--cross-repo check` only); an anchor into a file that is not markdown, such as a GitHub line"
    " anchor (`script.py#L10`), into a directory or into an ecosystem-root file is not checked |\n"
)

DT_OLD = "## [Unreleased]\n\n## [0.1.2] - 2026-08-30\n"
DT_NEW = (
    "## [Unreleased]\n\n"
    "### Changed\n\n"
    "- **An anchor into another markdown file is checked.** A link such as `other.md#some-heading` was checked for the\n"
    "  file only, so an anchor that named no heading passed. A census of the nine Juniper repositories on 2026-11-29\n"
    "  (juniper-ml's `util/ad-hoc/2026-11-29_flood4_s19_cross_file_anchor_census.py`) found 1,061 such links (it\n"
    "  printed 1,146: it read each AGENTS.md twice, once through its CLAUDE.md symlink), 4 of them broken;\n"
    "  juniper-ml#2709, juniper-canopy#849 and juniper-data-client#276 fixed them. The target's headings\n"
    "  come from the function that checks same-file anchors, read once per target file per run. A sibling\n"
    "  repository's file is checked under `--cross-repo check` only. An anchor into a file that is not markdown (a\n"
    "  GitHub line anchor such as `script.py#L10`), into a directory or into an ecosystem-root file is not checked.\n"
    "  A link that passed 0.1.2 can therefore fail this version: a repository whose docs carry a broken cross-file\n"
    "  anchor fails its doc-links lane once that lane runs it. juniper-ml's Cursor flood-4 ruling 51 (2026-11-30;\n"
    "  section 8 of juniper-ml's " + REC + ").\n"
    "  - **Tests**: `tests/test_cross_file_anchors.py` (21 cases). Against 0.1.2's checker 10 of them fail; the\n"
    "    other 11 pin what does not change (a present heading, non-markdown targets and directories, a missing\n"
    "    file, same-file anchors, the verbose OK line, the `skip` and `warn` modes, which read no sibling, and an\n"
    "    ecosystem-root target).\n\n"
    "## [0.1.2] - 2026-08-30\n"
)

ROOT_ENTRY = (
    "- **`juniper-doc-tools`: an anchor into another markdown file is checked** (ruling 51 in section 8 of\n"
    "  " + REC + ", \"Links, then the checker\"). `juniper-check-doc-links`\n"
    "  checked a link such as `other.md#some-heading` for the file only, so 4 of the 1,061 such links in the nine\n"
    "  Juniper repositories named no heading (fixed by juniper-ml#2709, juniper-canopy#849 and juniper-data-client#276;\n"
    "  the census printed 1,146, reading each AGENTS.md a second time through its CLAUDE.md symlink).\n"
    "  The target's headings now come from the function that checks same-file anchors; a sibling repository's file is\n"
    "  checked under `--cross-repo check` only, and an anchor into a non-markdown or ecosystem-root file is not checked.\n"
    "  Pinned by `juniper-doc-tools/tests/test_cross_file_anchors.py` (21 cases, 10 failing without this change).\n"
    "  Unreleased: the doc-links lanes install `juniper-doc-tools>=0.1.0,<0.2.0` from PyPI, so the change reaches a lane\n"
    "  only through a release, which, with each repository's move to it, is the Overtoad's (ruling 51).\n"
)


def replace_once(text: str, old: str, new: str, where: str) -> str:
    n = text.count(old)
    if n != 1:
        raise SystemExit(f"{where}: anchor occurs {n} times: {old[:80]!r}")
    return text.replace(old, new, 1)


def insert_end_of_unreleased_changed(text: str) -> str:
    """Insert ROOT_ENTRY at the end of [Unreleased]'s ### Changed, i.e. before the first ### Fixed after it."""
    start = text.find("\n## [Unreleased]\n")
    if start < 0 or text.count("\n## [Unreleased]\n") != 1:
        raise SystemExit("CHANGELOG.md: [Unreleased] heading not found exactly once")
    end = text.find("\n## [", start + 1)
    changed = text.find("\n### Changed\n", start, end)
    fixed = text.find("\n### Fixed\n", changed if changed >= 0 else start, end)
    if changed < 0 or fixed < 0:
        raise SystemExit("CHANGELOG.md: [Unreleased] lacks ### Changed followed by ### Fixed")
    head = text[:fixed].rstrip("\n") + "\n"
    return head + ROOT_ENTRY + "\n" + text[fixed + 1 :]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--base", required=True, type=Path)
    ap.add_argument("--code", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()
    out = {
        README: replace_once(replace_once((args.base / README).read_text(encoding="utf-8"), README_OLD, README_NEW, README), README_INTRO_OLD, README_INTRO_NEW, README),
        DT_CHANGELOG: replace_once((args.base / DT_CHANGELOG).read_text(encoding="utf-8"), DT_OLD, DT_NEW, DT_CHANGELOG),
        CHANGELOG: insert_end_of_unreleased_changed((args.base / CHANGELOG).read_text(encoding="utf-8")),
    }
    for rel in CODE:
        if not (args.code / rel).is_file():
            raise SystemExit(f"--code lacks {rel}")
    if args.out.exists():
        shutil.rmtree(args.out)
    for rel, text in out.items():
        dest = args.out / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(text, encoding="utf-8")
    for rel in CODE:
        dest = args.out / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(args.code / rel, dest)
    print("doctools: wrote " + ", ".join(sorted(str(p.relative_to(args.out)) for p in args.out.rglob("*") if p.is_file())))
    return 0


if __name__ == "__main__":
    sys.exit(main())

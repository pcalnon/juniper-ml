#!/usr/bin/env python3
"""
Add the recovery-tag rule to the parent ``Juniper/AGENTS.md`` § Worktree Procedures, Rules.

Project: juniper-ml
Sub-Project: ad-hoc tooling (local branch closing)
Author: Paul Calnon (authored via Amp)
Created: 2026-12-30
Status: ad-hoc -- one-off (one edit of the unversioned parent AGENTS.md)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/close_merged_branches.py; docs/REFERENCE.md section "Closing Merged Local Branches"

The parent AGENTS.md is in no repository, so this script is the edit's history. Every active repo now holds local
``archive/branch/*`` tags, and a session in a sibling repo loads the parent file but not juniper-ml's reference.

    python3 util/ad-hoc/2026-12-30_parent_agents_recovery_tags_rule.py [--path FILE]

Exit 0 when written or already present, 1 when the anchor is missing or ambiguous (nothing is written).
"""

import argparse
import sys
from pathlib import Path

ANCHOR = "- **Do not leave stale worktrees**: Clean up worktrees promptly after merging.\n"
RULE = """- **Closed branches leave local recovery tags** (every repo, since 2026-12-30): `juniper-ml/util/close_merged_branches.py`
  closes local branches whose content is on `main` and tags each `archive/branch/<branch>--<sha8>`. Find one with
  `git tag -n9 -l 'archive/branch/*<words>*'`; bring it back with `git branch <branch> <tag>`. **Never run
  `git push --tags` or `git push --follow-tags`** (they publish these tags; push a release tag by name) or
  `git fetch --prune-tags` (it deletes them). Full contract: `juniper-ml/docs/REFERENCE.md` § Closing Merged Local
  Branches.
"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    parser.add_argument("--path", type=Path)
    path = parser.parse_args().path or next((p / "AGENTS.md" for p in Path(__file__).resolve().parents if (p / "juniper-ml").is_dir() and (p / "AGENTS.md").is_file()), None)
    if path is None:
        print("no ancestor holds both juniper-ml/ and AGENTS.md; pass --path", file=sys.stderr)
        return 1
    text = path.read_text(encoding="utf-8")
    if RULE in text:
        print(f"{path}: already present")
        return 0
    if text.count(ANCHOR) != 1:
        print(f"{path}: the anchor occurs {text.count(ANCHOR)} times; nothing written", file=sys.stderr)
        return 1
    path.write_text(text.replace(ANCHOR, ANCHOR + RULE), encoding="utf-8")
    print(f"{path}: rule added")
    return 0


if __name__ == "__main__":
    sys.exit(main())

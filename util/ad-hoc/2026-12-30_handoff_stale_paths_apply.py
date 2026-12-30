#!/usr/bin/env python3
"""Name every moved handoff in notes/ by its present path: the monthly directory it now lives in.

Project:     juniper-ml
Sub-Project: ad-hoc tooling (documentation upkeep)
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-30
Status:      ad-hoc -- one-off: the corrections of the lines orchestrator plan §9.23 left stale
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record
Related:     util/ad-hoc/2026-12-30_orch_o8_unseen_batch2_build.py (found 42 of these lines, as tasks for local models);
             notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md §9.23

The handoffs moved from prompts/thread-handoff_automated-prompts/ into its monthly directories (HANDOFF_2026-08/,
HANDOFF_2026-09/, ...), and lines of notes/ still name them by the old path. The Overtoad, 2026-12-30: "let's correct
the stale paths first."

A reference is corrected when the old path is not a tracked file and the same file name is one under its month's
directory. A path with no such file is listed and left. The form of the reference does not matter (in backticks or
bare); a Markdown link whose target already has the new path is not matched, because the month directory follows
`HANDOFF_YYYY-MM` there.

Scope, chosen deliberately: the tracked Markdown files of notes/, read through `git ls-files`, so the gitignored tmp/
is out by construction. Left out: notes/releases, notes/history, notes/legacy, notes/pull_requests and
notes/templates, which are archives or templates and which the doc-link check leaves out too.

  (no option)   list each stale reference: file, line, old path, and whether its month directory holds the file
  --apply       rewrite those lines in place

Usage: python3 util/ad-hoc/2026-12-30_handoff_stale_paths_apply.py [--apply]
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HANDOFFS = "prompts/thread-handoff_automated-prompts/"
STALE = re.compile(re.escape(HANDOFFS) + r"(HANDOFF_(\d{4}-\d{2})-\d{2}_[A-Za-z0-9_.-]+\.md)")
PATHS = ["notes/*.md", ":!notes/releases", ":!notes/history", ":!notes/legacy", ":!notes/pull_requests", ":!notes/templates"]


def git(*args: str) -> list[str]:
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, check=True).stdout.splitlines()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    tracked = set(git("ls-files"))
    corrected = left = 0
    for rel in git("ls-files", "--", *PATHS):
        path = ROOT / rel
        lines = path.read_bytes().decode("utf-8").split("\n")  # bytes in, bytes out: no newline translation, and git's line numbers
        changed = False
        for i, line in enumerate(lines):

            def present(match: re.Match) -> str:
                nonlocal corrected, left
                new = f"{HANDOFFS}HANDOFF_{match[2]}/{match[1]}"
                if match[0] in tracked:
                    return match[0]
                if new not in tracked:
                    left += 1
                    print(f"LEFT\t{rel}\t{i + 1}\t{match[0]}\tno file of that name in its month's directory")
                    return match[0]
                corrected += 1
                print(f"{'CORRECTED' if args.apply else 'STALE'}\t{rel}\t{i + 1}\t{match[0]}")
                return new

            fixed = STALE.sub(present, line)
            if fixed != line:
                lines[i], changed = fixed, True
        if changed and args.apply:
            path.write_bytes("\n".join(lines).encode("utf-8"))
    print(f"{corrected} reference(s) {'corrected' if args.apply else 'stale'}; {left} left", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())

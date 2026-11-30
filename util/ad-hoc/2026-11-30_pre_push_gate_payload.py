#!/usr/bin/env python3
"""
Build the pre-push gitleaks gate's payload directory for a whole-file carrier from a juniper-ml worktree.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-11-30
Status: ad-hoc — one-off (the British-spelling sweep's uploads; reusable for any whole-file carrier)
Retire when: RETAINED — ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-15_pre_push_gate_run.bash (the gate it feeds; its header defines the layout);
         util/ad-hoc/2026-11-30_gate_new_token_kinds.py (classifies what the masked read flags); juniper-ml#2718

Writes, under OUT (refused if it exists):
  files/             a copy of exactly each path to be pushed, flattened ("/" -> "__")
  text/              pr_title.txt, and each TEXT_FILE (the PR body, the commit body, the squash body) as-is
  added/added_lines.txt  "path: line" for every line the diff adds to a tracked file, and every line of a new one
  accept.files.txt   copied from --accept, when given: finding keys read masked earlier and judged not credentials

Usage:
    python3 util/ad-hoc/2026-11-30_pre_push_gate_payload.py --paths PATHS_TXT --out OUT --title TITLE \
        --text FILE [--text FILE ...] [--accept ACCEPT_TXT]
"""

from __future__ import annotations

import argparse
import shutil
import subprocess  # nosec B404 - git ls-files / git diff only
import sys
from pathlib import Path


def git(*args: str) -> str:
    return subprocess.run(["git", *args], capture_output=True, check=True).stdout.decode("utf-8")  # nosec B603 B607


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0].strip())
    ap.add_argument("--paths", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--text", type=Path, action="append", required=True)
    ap.add_argument("--accept", type=Path)
    args = ap.parse_args(argv)
    if args.out.exists():
        print(f"refusing: {args.out} exists", file=sys.stderr)
        return 1
    paths = [p for p in args.paths.read_text(encoding="utf-8").splitlines() if p]
    for part in ("files", "text", "added"):
        (args.out / part).mkdir(parents=True)
    for name in paths:
        shutil.copyfile(name, args.out / "files" / name.replace("/", "__"))
    (args.out / "text" / "pr_title.txt").write_text(args.title + "\n", encoding="utf-8")
    for text in args.text:
        shutil.copyfile(text, args.out / "text" / text.name)
    tracked = set(git("ls-files", "-z", "--", *paths).split("\0")) - {""}
    added = []
    for name in paths:
        if name in tracked:
            diff = git("diff", "--no-color", "-U0", "--", name)
            added += [f"{name}: {ln[1:]}" for ln in diff.split("\n") if ln.startswith("+") and not ln.startswith("+++")]
        else:
            added += [f"{name}: {ln}" for ln in Path(name).read_text(encoding="utf-8").split("\n")]
    (args.out / "added" / "added_lines.txt").write_text("\n".join(added) + "\n", encoding="utf-8")
    if args.accept:
        shutil.copyfile(args.accept, args.out / "accept.files.txt")
    print(f"files {len(paths)} (tracked {len(tracked)}, new {len(paths) - len(tracked)}); added lines {len(added)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

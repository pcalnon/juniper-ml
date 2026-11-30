#!/usr/bin/env python3
"""
Classify every random-looking token a carrier adds that origin/main lacks, by role, without printing a value.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-11-30
Status: ad-hoc — investigation (read-only)
Retire when: RETAINED — ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-10-05_masked_finding_shape.py (random_looking, LONG_RUN_RE: the test this reuses);
         util/ad-hoc/2026-11-30_pre_push_gate_payload.py (writes the ADDED_LINES_TXT it reads); juniper-ml#2718

The gate's masked read scores random-looking runs, and a whole-file carrier adds many that are no secret: long
mixed-case repo paths (".../laneB1-refute"; the run stops at a dot) and digests a tool computes (the sweep's
decisions file keys each row by a sha256 of its line). A token already on origin/main in the same file is not
new. Each new one is a line_key digest (column 2 of a decisions-file row), a repo path or a prefix of one, or
OTHER; only an OTHER is described, by line, length and shape, never its value. Judge each OTHER before pushing.

Usage:
    python3 util/ad-hoc/2026-11-30_gate_new_token_kinds.py ADDED_LINES_TXT [--base REF]
REF (default origin/main) is what "already there" means: the carrier's base.
"""

from __future__ import annotations

import collections
import importlib.util
import re
import subprocess  # nosec B404 - git ls-files / git show only
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
MASKED = REPO / "util" / "ad-hoc" / "2026-10-05_masked_finding_shape.py"


def main(argv: list[str]) -> int:
    base = argv[argv.index("--base") + 1] if "--base" in argv[:-1] else "origin/main"
    argv = [a for i, a in enumerate(argv) if a != "--base" and (i == 0 or argv[i - 1] != "--base")]
    if len(argv) != 1:
        print(__doc__.split("Usage:")[1].strip(), file=sys.stderr)
        return 2
    spec = importlib.util.spec_from_file_location("masked_finding_shape", MASKED)
    masked = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(masked)
    listed = subprocess.run(["git", "-C", str(REPO), "ls-files", "-z"], capture_output=True, check=True).stdout  # nosec B603 B607
    tracked = set(listed.decode("utf-8").split("\0")) - {""}
    main_text: dict[str, str] = {}
    roles: collections.Counter = collections.Counter()
    odd = []
    for n, raw in enumerate(Path(argv[0]).read_text(encoding="utf-8").split("\n"), 1):
        path, _, text = raw.partition(": ")
        if not text or masked.random_looking(text) == 0:
            continue
        if path not in main_text:
            shown = subprocess.run(["git", "-C", str(REPO), "show", f"{base}:{path}"], capture_output=True)  # nosec B603 B607
            main_text[path] = shown.stdout.decode("utf-8", "replace") if shown.returncode == 0 else ""
        cols = text.split("\t")
        for tok in masked.LONG_RUN_RE.findall(text):
            if masked.random_looking(tok) == 0 or tok in main_text[path]:
                continue
            bare = tok.strip("`'\"()[],;:").rstrip(".")
            if re.fullmatch(r"[0-9a-f]{64}", bare) and len(cols) > 1 and cols[1] == bare:
                roles[(path, "line_key digest (column 2)")] += 1
            elif bare in tracked or (REPO / bare).exists() or any(t.startswith((bare + ".", bare + "/")) for t in tracked):
                roles[(path, "repo path")] += 1
            else:
                odd.append((n, path, len(tok), "/" in tok, bool(re.search(r"\.(md|txt|py|tsv|json)\b", tok))))
                roles[(path, "OTHER")] += 1
    for (path, role), count in sorted(roles.items()):
        print(f"{count:4d} {path} | {role}")
    for n, path, length, slash, ext in odd:
        print(f"OTHER L{n} {path}: len {length}, has '/': {slash}, has a file extension: {ext}")
    print(f"new random-looking tokens: {sum(roles.values())}; OTHER: {len(odd)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

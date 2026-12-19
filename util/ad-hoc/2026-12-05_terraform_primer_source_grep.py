"""Print the context around each regex match in the Terraform primer's cached primary sources.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-05
Status: ad-hoc -- documentation verification
Related: notes/JUNIPER_2026-12-05_JUNIPER-ECOSYSTEM_TERRAFORM-PRIMER.md;
         util/ad-hoc/2026-12-05_fetch_terraform_primer_sources.bash (builds the cache)

The cached documentation pages are text with one token per line (HTML stripped). This joins
each file's whitespace, finds every pattern (case-insensitive), and prints a window around the
first --max matches, so a reviewer can re-derive a quoted claim from the source in one command.

Usage::

    python3 util/ad-hoc/2026-12-05_terraform_primer_source_grep.py [--before 160] [--after 260] [--max 1] FILE PATTERN [PATTERN ...]

Exit codes: 0 every pattern matched / 1 some pattern did not match / 2 unreadable file.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("file", type=Path)
    parser.add_argument("patterns", nargs="+")
    parser.add_argument("--before", type=int, default=160)
    parser.add_argument("--after", type=int, default=260)
    parser.add_argument("--max", type=int, default=1, help="matches to show per pattern")
    args = parser.parse_args(argv)
    try:
        text = " ".join(args.file.read_text(encoding="utf-8").split())
    except OSError as exc:
        print(f"cannot read {args.file}: {exc}", file=sys.stderr)
        return 2
    status = 0
    for pattern in args.patterns:
        matches = list(re.finditer(pattern, text, re.IGNORECASE))
        if not matches:
            print(f"[{args.file.name}] {pattern!r}: NOT FOUND")
            status = 1
            continue
        for match in matches[: args.max]:
            window = text[max(0, match.start() - args.before) : match.end() + args.after]
            print(f"[{args.file.name}] {pattern!r} ({len(matches)} hits): ...{window}...")
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

"""Replace one marked region of the Terraform primer with the content of a file.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-05
Status: ad-hoc -- documentation validation rounds
Related: notes/JUNIPER_2026-12-05_JUNIPER-ECOSYSTEM_TERRAFORM-PRIMER.md (the run-result sections, §9.14-§9.16, Appendix A)

The run-result sections are rewritten wholesale after each definitive harness run. The region
starts at the first line that begins with --start and ends just before the first later line that
begins with --end (the end line is kept). Both markers must occur exactly once.

Usage::

    python3 util/ad-hoc/2026-12-05_terraform_primer_replace_region.py --doc <primer> \\
        --start "Observed in the definitive run" --end "### 9.15" --with <file>

Exit codes: 0 replaced / 2 a marker is missing or ambiguous.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--doc", type=Path, default=Path("notes/JUNIPER_2026-12-05_JUNIPER-ECOSYSTEM_TERRAFORM-PRIMER.md"))
    parser.add_argument("--start", required=True)
    parser.add_argument("--end", required=True)
    parser.add_argument("--with", dest="source", type=Path, required=True)
    args = parser.parse_args(argv)
    lines = args.doc.read_text(encoding="utf-8").split("\n")
    starts = [i for i, line in enumerate(lines) if line.startswith(args.start)]
    if len(starts) != 1:
        print(f"start marker found {len(starts)} times", file=sys.stderr)
        return 2
    ends = [i for i, line in enumerate(lines) if i > starts[0] and line.startswith(args.end)]
    if not ends:
        print("end marker not found after the start marker", file=sys.stderr)
        return 2
    replacement = args.source.read_text(encoding="utf-8").rstrip("\n").split("\n") + [""]
    lines[starts[0] : ends[0]] = replacement
    args.doc.write_text("\n".join(lines), encoding="utf-8")
    print(f"replaced lines {starts[0] + 1}-{ends[0]} with {len(replacement)} lines")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

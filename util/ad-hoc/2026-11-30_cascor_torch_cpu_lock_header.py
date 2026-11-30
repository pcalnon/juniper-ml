#!/usr/bin/env python3
"""
Set the torch version in juniper-cascor's requirements-cpu.lock header recipe, and add the note that requirements.lock
is resolved at the same ARG, to a given copy of that lock.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon (authored via Claude Code)
Created: 2026-11-30
Status: ad-hoc -- the juniper-cascor torch 2.15.0 bump and the port of juniper-cascor-worker#240 (the Overtoad's ruling
        of 2026-11-30): re-applies the pull request's two header edits to whichever main's lock it is built on, before
        util/ad-hoc/2026-11-30_cascor_torch_lock_regen_and_gate.py regenerates the body
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-30_cascor_torch_lock_regen_and_gate.py; util/ad-hoc/2026-11-30_cascor_torch_changelog_splice.py

Both edits are idempotent and each must apply exactly once: the header's single ``echo "torch==X.Y.Z+cpu"`` line, and
the note inserted after the paragraph that ends ``declares no nvidia-* dependencies at all.``. Rewrites ``--lock``.

Usage:
    python3 util/ad-hoc/2026-11-30_cascor_torch_cpu_lock_header.py --lock requirements-cpu.lock --torch 2.15.0
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

ANCHOR = "# against the CPU wheel, whose metadata declares no nvidia-* dependencies at all.\n"
NOTE = (
    "# requirements.lock is resolved at the same ARG (``--constraint tmp/torch-constraint``,\n"
    "# its own header), and `Lockfile Freshness` fails it when it holds another torch's CUDA\n"
    "# stack, so a torch bump regenerates that lock first, then this one.\n"
)
ECHO = re.compile(r'^(#   echo "torch==)(\d+\.\d+\.\d+)(\+cpu" > tmp/torch-cpu-override)$', re.MULTILINE)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0].strip())
    parser.add_argument("--lock", required=True, type=Path)
    parser.add_argument("--torch", required=True)
    args = parser.parse_args()
    text = args.lock.read_text(encoding="utf-8")
    if len(ECHO.findall(text)) != 1:
        raise SystemExit("the header must hold exactly one `echo \"torch==X.Y.Z+cpu\" > tmp/torch-cpu-override` line")
    text = ECHO.sub(lambda m: m.group(1) + args.torch + m.group(3), text)
    if NOTE not in text:
        if text.count(ANCHOR) != 1:
            raise SystemExit(f"the anchor line occurs {text.count(ANCHOR)} times")
        text = text.replace(ANCHOR, ANCHOR + NOTE)
    args.lock.write_text(text, encoding="utf-8")
    print(f"{args.lock}: torch=={args.torch}+cpu in the recipe; note present")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

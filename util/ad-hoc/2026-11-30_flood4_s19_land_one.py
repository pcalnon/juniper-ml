#!/usr/bin/env python3
"""
Land ONE pull request the way session 10's pair-lander does: CodeQL first, only fixed CodeQL threads resolved, then safe_merge.

Project: juniper-ml
Sub-Project: ad-hoc tooling (Cursor flood-4 disposition, session 19)
Author: Paul Calnon
Created: 2026-11-30
Status: ad-hoc -- landed juniper-ml#2715 after CodeQL review threads blocked its merge
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-23_flood4_s10_land_d14_pair.py (whose ``land`` this calls unchanged); util/safe_merge.py

Why
---
``util/safe_merge.py`` refuses a pull request whose required checks are green while a CodeQL review thread is
unresolved, and CodeQL never resolves its own thread. Session 10's lander resolves a thread only when that thread's
alert instance on ``refs/pull/N/merge`` reads ``fixed`` (resolving before the fix is confirmed would be dishonest), and
stops on anything else. Its ``main`` hard-codes the pair it was written for, so this loads it and calls its ``land``.

Usage
-----
    python3 util/ad-hoc/2026-11-30_flood4_s19_land_one.py --repo juniper-ml --pr 2715 [--poll 60] [--max-wait 3600]
"""

from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path

LANDER = Path(__file__).resolve().parent / "2026-11-23_flood4_s10_land_d14_pair.py"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--repo", required=True)
    ap.add_argument("--pr", required=True, type=int)
    ap.add_argument("--poll", type=int, default=60)
    ap.add_argument("--max-wait", type=int, default=3600)
    args = ap.parse_args()
    spec = importlib.util.spec_from_file_location("flood4_s10_lander", LANDER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return 0 if module.land(args.repo, args.pr, args.poll, args.max_wait) else 1


if __name__ == "__main__":
    sys.exit(main())

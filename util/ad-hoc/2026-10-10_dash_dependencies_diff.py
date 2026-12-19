#!/usr/bin/env python
# ---------------------------------------------------------------------------
# Project     : Juniper
# Sub-Project : juniper-ml (ad-hoc)
# Application : canopy E2E validation arc
# Author      : Paul Calnon
# License     : MIT License
# Created     : 2026-10-10
# Status      : ad-hoc — provenance check; RETAINED as provenance (owner policy 2026-08-25)
# ---------------------------------------------------------------------------
"""Diff two live legs' ``_dash-dependencies`` captures, callback by callback.

Each callback is normalised as ``2026-10-08_compare_canopy_wiring.py`` normalises it (outputs with the
``allow_duplicate`` hash dropped, Inputs, States, and whether it carries a ``running=`` guard), and printed with a
``-`` when only the first capture has it and a ``+`` when only the second does. Used to show that two legs differ by
exactly one PR's rewiring: canopy#731's merge (``25c5c887``) against its first parent (``4f69524b``).

    python3 util/ad-hoc/2026-10-10_dash_dependencies_diff.py <before.json> <after.json>
"""

import json
import sys


def norm(entries):
    out = []
    for e in entries:
        out.append(
            json.dumps(
                {
                    "o": str(e["output"]).split("@")[0],
                    "i": [(d["id"], d["property"]) for d in e["inputs"]],
                    "s": [(d["id"], d["property"]) for d in e.get("state", [])],
                    "r": bool(e.get("running")),
                    "clientside": bool(e.get("clientside_function")),
                },
                sort_keys=True,
            )
        )
    return out


def main(argv):
    with open(argv[0], encoding="utf-8") as fh:
        before = norm(json.load(fh))
    with open(argv[1], encoding="utf-8") as fh:
        after = norm(json.load(fh))
    gone = sorted(set(before) - set(after))
    new = sorted(set(after) - set(before))
    print(f"before={len(before)} after={len(after)} removed={len(gone)} added={len(new)}")
    for g in gone:
        print("-", g)
    for n in new:
        print("+", n)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

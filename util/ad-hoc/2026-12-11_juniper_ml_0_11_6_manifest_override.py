#!/usr/bin/env python3
"""Turn ``detect.py``'s juniper-ml entry into the patch the Overtoad ruled: 0.11.5 -> 0.11.6, for ``propose.py --manifest``.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-11
Status: ad-hoc -- one-off (the juniper-ml 0.11.6 release proposal)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-11_juniper_ml_0_11_6_cut_cochanges.py (the commit that moves the floors);
         util/release_train/detect.py, util/release_train/propose.py (``PROPOSABLE``, ``build_proposal``)

Why this exists
---------------
The Overtoad ruled on 2026-12-09 that juniper-ml 0.11.6 raises the ``[recurrence]`` floors ON its
``release/juniper-ml-v0.11.6`` branch. ``detect.py`` judges ``main``, where nothing that ships has moved since
``v0.11.5`` (``pyproject.toml`` is unchanged), so it reports juniper-ml ``UP_TO_DATE`` with ``proposed_bump:
none``, and flags ``[Unreleased]``'s three categories as a ``changelog_conflict`` for review. ``propose.py``
proposes only ``UNRELEASED_CHANGES`` entries and refuses one that carries a ``changelog_conflict``, so it would
propose nothing. The release IS owed: the ruling names it, and the floors that make it ship ride its proposal.

``detect.py`` has no override flag (the 0.11.2 cut met the same gap for a bump level). This rewrites the one entry,
after asserting every field it changes holds exactly what ``detect.py`` reported on 2026-12-11 at ``main``
``39431dfc`` and that nothing ships since the tag, so a re-detect on a moved tree cannot pass through silently:

* ``classification``: ``UP_TO_DATE`` -> ``UNRELEASED_CHANGES``;
* ``proposed_bump`` / ``proposed_version``: ``none`` / null -> ``patch`` / ``0.11.6``;
* ``changelog_conflict``: the review flag -> null (reviewed: ``[Unreleased]`` holds the repository's changes since
  ``v0.11.5``, which become the 0.11.6 notes);
* ``notes``: gains one line saying why, which ``propose.py`` does not read.

Every other field and every other package entry is left as it was.

Usage
-----
    python3 util/release_train/detect.py --repo-root . --package juniper-ml --json > <dir>/manifest-detect.json
    python3 util/ad-hoc/2026-12-11_juniper_ml_0_11_6_manifest_override.py <dir>/manifest-detect.json <dir>/manifest-0.11.6.json

Exit status: 0 written; 2 refused (nothing written).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import NoReturn

_EXPECTED = {
    "pypi_name": "juniper-ml",
    "repo": "juniper-ml",
    "released_version": "0.11.5",
    "declared_version": "0.11.5",
    "diff_base_tag": "v0.11.5",
    "classification": "UP_TO_DATE",
    "proposed_bump": "none",
    "proposed_version": None,
    "ship_evidence": [],
    "changelog_unreleased_categories": ["added", "changed", "fixed"],
    "changelog_conflict": "UP_TO_DATE but CHANGELOG [Unreleased] lists ['added', 'changed', 'fixed'] (review)",
    "propagation_edges": [],
}
_OVERRIDE = {
    "classification": "UNRELEASED_CHANGES",
    "proposed_bump": "patch",
    "proposed_version": "0.11.6",
    "changelog_conflict": None,
}
_NOTE = (
    "util/ad-hoc/2026-12-11_juniper_ml_0_11_6_manifest_override.py: the Overtoad's ruling of 2026-12-09 cuts 0.11.6 "
    "with the [recurrence] floors raised on its release/ branch; detect.py judged main, where nothing that ships moved."
)


def _refuse(message: str) -> NoReturn:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(2)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("detected", type=Path, help="detect.py --json output")
    ap.add_argument("out", type=Path, help="where to write the edited manifest (must not exist)")
    args = ap.parse_args()
    if args.out.exists():
        _refuse(f"{args.out} exists; refusing to overwrite it")
    manifest = json.loads(args.detected.read_text(encoding="utf-8"))
    entries = [pkg for pkg in manifest.get("packages", []) if pkg.get("pypi_name") == "juniper-ml"]
    if len(entries) != 1:
        _refuse(f"expected one juniper-ml entry, found {len(entries)}")
    entry = entries[0]
    for key, value in _EXPECTED.items():
        if entry.get(key) != value:
            _refuse(f"detect.py's juniper-ml {key} is {entry.get(key)!r}, expected {value!r} -- re-check before overriding")
    entry.update(_OVERRIDE)
    entry["notes"] = list(entry.get("notes") or []) + [_NOTE]
    args.out.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {args.out}: juniper-ml {entry['released_version']} -> {entry['proposed_version']} [{entry['proposed_bump']}], {entry['classification']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

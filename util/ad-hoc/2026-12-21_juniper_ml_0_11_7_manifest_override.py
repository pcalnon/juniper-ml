#!/usr/bin/env python3
"""Turn ``detect.py``'s juniper-ml entry into the patch the Overtoad asked for: 0.11.6 -> 0.11.7, for ``propose.py --manifest``.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-21
Status: ad-hoc -- one-off (the juniper-ml 0.11.7 release proposal)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-11_juniper_ml_0_11_6_manifest_override.py (the pattern);
         util/release_train/detect.py, util/release_train/propose.py

Why this exists
---------------
On 2026-12-21 the Overtoad asked for juniper-ml 0.11.7, the release that publishes juniper-ml#3037's ``[recurrence]``
pin ``juniper-recurrence-client>=0.3.0,<0.5.0``. ``detect.py`` (at ``main`` ``5883adbd``) proposes ``minor`` /
``0.12.0``: the shipping evidence is that one ``pyproject.toml`` change, and the ``minor`` comes from the repository's
``feat:`` commits, which change tooling that the meta-package does not ship. Widening a dependency cap is a PATCH.

``detect.py`` has no override flag. This rewrites ``proposed_bump`` / ``proposed_version`` after asserting every field
it relies on holds exactly what ``detect.py`` reported, so a re-detect on a moved tree cannot pass through silently.
Every other field is left as it was.

Usage
-----
    python3 util/release_train/detect.py --repo-root . --package juniper-ml --json > <dir>/manifest-detect.json
    python3 util/ad-hoc/2026-12-21_juniper_ml_0_11_7_manifest_override.py <dir>/manifest-detect.json <dir>/manifest-0.11.7.json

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
    "released_version": "0.11.6",
    "declared_version": "0.11.6",
    "diff_base_tag": "v0.11.6",
    "classification": "UNRELEASED_CHANGES",
    "proposed_bump": "minor",
    "proposed_version": "0.12.0",
    "ship_evidence": [{"file": "pyproject.toml", "reason": "pyproject runtime/deps/version/extras"}],
    "changelog_unreleased_categories": ["added", "changed", "fixed"],
    "changelog_conflict": None,
    "propagation_edges": [],
}
_OVERRIDE = {
    "proposed_bump": "patch",
    "proposed_version": "0.11.7",
}
_NOTE = (
    "util/ad-hoc/2026-12-21_juniper_ml_0_11_7_manifest_override.py: the only shipping change since v0.11.6 is "
    "juniper-ml#3037's widened [recurrence] client cap, a PATCH; detect.py's minor comes from repository feat: commits."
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

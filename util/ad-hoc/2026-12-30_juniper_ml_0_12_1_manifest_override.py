#!/usr/bin/env python3
"""Turn ``detect.py``'s juniper-ml entry into a patch: 0.12.0 -> 0.12.1, for ``propose.py --manifest``.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-30
Status: ad-hoc -- one-off (the juniper-ml 0.12.1 release proposal)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-21_juniper_ml_0_11_7_manifest_override.py (the pattern);
         util/release_train/detect.py, util/release_train/propose.py

Why this exists
---------------
On 2026-12-30 the Overtoad asked for a juniper-ml release that publishes the widened extras. Three caps moved on
``main`` since v0.12.0, and nothing else ships: ``juniper-doc-tools<0.3.0`` in ``[tools]`` and ``[doc-tools]``
(juniper-ml#3203), ``juniper-service-core<0.10.0`` in ``[tools]`` (juniper-ml#3166) and ``juniper-recurrence<0.11.0``
in ``[recurrence]``. No floor moved. ``detect.py`` (at ``main`` ``025710b3``) proposes ``minor`` / ``0.13.0``: the
shipping evidence is ``pyproject.toml`` alone, and the ``minor`` comes from the repository's ``feat:`` commits, which
change tooling that the meta-package does not ship. Widening a dependency cap is a PATCH, as it was for 0.11.7.

``detect.py`` has no override flag. This rewrites ``proposed_bump`` / ``proposed_version`` after asserting every field
it relies on holds exactly what ``detect.py`` reported, so a re-detect on a moved tree cannot pass through silently.
Every other field is left as it was.

Usage
-----
    python3 util/release_train/detect.py --repo-root . --package juniper-ml --json > <dir>/manifest-detect.json
    python3 util/ad-hoc/2026-12-30_juniper_ml_0_12_1_manifest_override.py <dir>/manifest-detect.json <dir>/manifest-0.12.1.json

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
    "released_version": "0.12.0",
    "declared_version": "0.12.0",
    "diff_base_tag": "v0.12.0",
    "classification": "UNRELEASED_CHANGES",
    "proposed_bump": "minor",
    "proposed_version": "0.13.0",
    "ship_evidence": [{"file": "pyproject.toml", "reason": "pyproject runtime/deps/version/extras"}],
    "changelog_unreleased_categories": ["removed", "changed"],
    "changelog_conflict": None,
    "propagation_edges": [],
}
_OVERRIDE = {
    "proposed_bump": "patch",
    "proposed_version": "0.12.1",
}
_NOTE = (
    "util/ad-hoc/2026-12-30_juniper_ml_0_12_1_manifest_override.py: the only shipping changes since v0.12.0 are three "
    "widened caps (juniper-doc-tools, juniper-service-core, juniper-recurrence), a PATCH; detect.py's minor comes from "
    "repository feat: commits."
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

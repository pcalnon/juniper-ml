#!/usr/bin/env python3
"""Turn ``detect.py``'s juniper-observability and juniper-service-core entries into patches: 0.5.1 and 0.9.1.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-30
Status: ad-hoc -- one-off (the juniper-observability 0.5.1 and juniper-service-core 0.9.1 release proposals)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-30_juniper_ml_0_12_1_manifest_override.py (the pattern);
         notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md §3.1 (releases 1 and 2);
         juniper-ml#3217, juniper-ml#3218 (the proposals)

Why this exists
---------------
Both packages cap ``juniper-logging<0.2.0`` on PyPI (0.5.0, 0.9.0) and ``<0.3.0`` on ``main`` (juniper-ml#3210).
``detect.py`` (at ``main`` ``48cc7ba4``) proposes ``minor`` for both, 0.6.0 and 0.10.0, because each ``[Unreleased]``
section has a ``### Changed`` heading. The plan's §3.1 names 0.5.1 and 0.9.1, which the Overtoad approved on
2026-12-30, and a minor would defeat the releases:

- juniper-canopy, juniper-data and juniper-recurrence cap ``juniper-observability<0.6.0`` on ``main``, so a 0.6.0
  would be shut out of all three and they would keep resolving 0.5.0 and its ``juniper-logging<0.2.0``.
- juniper-data and juniper-ml's ``[tools]`` cap ``juniper-service-core<0.10.0``, so a 0.10.0 would be shut out of both.

juniper-service-core 0.9.1 also carries ``start_service``'s new default log directory (juniper-ml#3200), a changed
default that the pre-1.0 rule would call a minor. No Juniper service calls ``juniper_service_core.launcher.start_service``
(juniper-cascor has its own ``api/service_launcher.py``).

``detect.py`` has no override flag. This rewrites ``proposed_bump`` / ``proposed_version`` after asserting every field
it relies on holds exactly what ``detect.py`` reported, so a re-detect on a moved tree cannot pass through silently.
The proposals of 2026-12-30 were generated from a manifest edited by hand in the same two fields; this script records
that edit and reproduces it.

Usage
-----
    python3 util/release_train/detect.py --repo-root . --package juniper-observability --package juniper-service-core --json > <dir>/manifest-detect.json
    python3 util/ad-hoc/2026-12-30_logging_caps_manifest_override.py <dir>/manifest-detect.json <dir>/manifest-patch.json

Exit status: 0 written; 2 refused (nothing written).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import NoReturn

_COMMON = {
    "repo": "juniper-ml",
    "classification": "UNRELEASED_CHANGES",
    "proposed_bump": "minor",
    "changelog_unreleased_categories": ["changed", "fixed"],
    "changelog_conflict": None,
    "propagation_edges": [],
}
_EXPECTED = {
    "juniper-observability": {
        **_COMMON,
        "released_version": "0.5.0",
        "declared_version": "0.5.0",
        "diff_base_tag": "juniper-observability-v0.5.0",
        "proposed_version": "0.6.0",
        "ship_evidence": [{"file": "juniper-observability/pyproject.toml", "reason": "pyproject runtime/deps/version/extras"}],
    },
    "juniper-service-core": {
        **_COMMON,
        "released_version": "0.9.0",
        "declared_version": "0.9.0",
        "diff_base_tag": "juniper-service-core-v0.9.0",
        "proposed_version": "0.10.0",
        "ship_evidence": [
            {"file": "juniper-service-core/juniper_service_core/launcher.py", "reason": "substantive code hunk"},
            {"file": "juniper-service-core/pyproject.toml", "reason": "pyproject runtime/deps/version/extras"},
        ],
    },
}
_PATCH = {"juniper-observability": "0.5.1", "juniper-service-core": "0.9.1"}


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
    by_name = {pkg.get("pypi_name"): pkg for pkg in manifest.get("packages", [])}
    if sorted(by_name) != sorted(_EXPECTED):
        _refuse(f"expected entries for {sorted(_EXPECTED)}, found {sorted(by_name)}")
    for name, expected in _EXPECTED.items():
        entry = by_name[name]
        for key, value in expected.items():
            if entry.get(key) != value:
                _refuse(f"detect.py's {name} {key} is {entry.get(key)!r}, expected {value!r} -- re-check before overriding")
    for name, version in _PATCH.items():
        entry = by_name[name]
        note = f"util/ad-hoc/2026-12-30_logging_caps_manifest_override.py: detect.py proposed minor ({entry['proposed_version']}); set to patch {version} (logging plan §3.1), because a minor falls outside the consumers' caps."
        entry.update({"proposed_bump": "patch", "proposed_version": version})
        entry["notes"] = list(entry.get("notes") or []) + [note]
    args.out.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    for name in _PATCH:
        entry = by_name[name]
        print(f"wrote {args.out}: {name} {entry['released_version']} -> {entry['proposed_version']} [{entry['proposed_bump']}]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

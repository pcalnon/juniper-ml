"""Turn ``detect.py``'s juniper-recurrence entries into the versions the Overtoad's 2026-12-20 request cuts, for ``propose.py --manifest``.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-20
Status: ad-hoc -- one-off (the juniper-recurrence-model 0.8.1, juniper-recurrence-client 0.4.0 and juniper-recurrence 0.9.1 proposals)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-11_juniper_ml_0_11_6_manifest_override.py (the pattern);
         util/release_train/detect.py, util/release_train/propose.py

Why this exists
---------------
On 2026-12-20 the Overtoad asked for three releases: the model (juniper-recurrence#271), the client MINOR 0.4.0
(#270) and the app (#269's README). ``detect.py`` (at juniper-recurrence ``main`` ``770d66e0``) gets two of them
wrong, and has no override flag:

* **juniper-recurrence-model**: it proposes ``minor`` / ``0.9.0``. The model's ``[Unreleased]`` holds one
  ``### Fixed`` entry and nothing else; the ``minor`` is the repo-wide ``feat:`` confound (the client's #270 is a
  ``feat``). The release is the PATCH ``0.8.1``.
* **juniper-recurrence**: it reports ``UP_TO_DATE`` / ``none`` with a ``changelog_conflict``, because #269 changed
  only the README, which ``ship_paths`` does not cover. The README is the package's PyPI description, so the change
  reaches users only through a release: the PATCH ``0.9.1``.

The client's entry (``minor`` / ``0.4.0``) is right and passes through unchanged. Each rewritten entry is first
checked against exactly what ``detect.py`` reported, so a re-detect on a moved tree cannot pass silently.

Usage
-----
    python3 util/release_train/detect.py --repo-root . --ecosystem-root <eco> --package <pkg> --json > <dir>/manifest_<pkg>.json   # each of the three
    python3 util/ad-hoc/2026-12-20_recurrence_releases_manifest_override.py <dir>/manifest_juniper-recurrence-model.json \\
        <dir>/manifest_juniper-recurrence-client.json <dir>/manifest_juniper-recurrence.json <dir>/manifest-rec-releases.json

Exit status: 0 written; 2 refused (nothing written).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import NoReturn

_EXPECTED = {
    "juniper-recurrence-model": {
        "released_version": "0.8.0",
        "declared_version": "0.8.0",
        "diff_base_tag": "juniper-recurrence-model-v0.8.0",
        "classification": "UNRELEASED_CHANGES",
        "proposed_bump": "minor",
        "proposed_version": "0.9.0",
        "changelog_unreleased_categories": ["fixed"],
        "changelog_conflict": None,
    },
    "juniper-recurrence-client": {
        "released_version": "0.3.1",
        "declared_version": "0.3.1",
        "diff_base_tag": "juniper-recurrence-client-v0.3.1",
        "classification": "UNRELEASED_CHANGES",
        "proposed_bump": "minor",
        "proposed_version": "0.4.0",
        "changelog_unreleased_categories": ["added"],
        "changelog_conflict": None,
    },
    "juniper-recurrence": {
        "released_version": "0.9.0",
        "declared_version": "0.9.0",
        "diff_base_tag": "juniper-recurrence-v0.9.0",
        "classification": "UP_TO_DATE",
        "proposed_bump": "none",
        "proposed_version": None,
        "ship_evidence": [],
        "changelog_unreleased_categories": ["changed"],
        "changelog_conflict": "UP_TO_DATE but CHANGELOG [Unreleased] lists ['changed'] (review)",
    },
}
_OVERRIDE = {
    "juniper-recurrence-model": {"proposed_bump": "patch", "proposed_version": "0.8.1"},
    "juniper-recurrence": {
        "classification": "UNRELEASED_CHANGES",
        "proposed_bump": "patch",
        "proposed_version": "0.9.1",
        "changelog_conflict": None,
    },
}
_NOTE = {
    "juniper-recurrence-model": "util/ad-hoc/2026-12-20_recurrence_releases_manifest_override.py: [Unreleased] holds one Fixed entry (#271); detect.py's minor is the repo-wide feat: confound, so the release is the PATCH 0.8.1.",
    "juniper-recurrence": "util/ad-hoc/2026-12-20_recurrence_releases_manifest_override.py: #269 changed only the README, the package's PyPI description, which ship_paths does not cover; the Overtoad asked for the release (2026-12-20), the PATCH 0.9.1.",
}


def _refuse(message: str) -> NoReturn:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(2)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("detected", type=Path, nargs=3, help="detect.py --json output for each of the three packages")
    ap.add_argument("out", type=Path, help="where to write the merged, edited manifest (must not exist)")
    args = ap.parse_args()
    if args.out.exists():
        _refuse(f"{args.out} exists; refusing to overwrite it")
    manifests = [json.loads(path.read_text(encoding="utf-8")) for path in args.detected]
    entries = [pkg for manifest in manifests for pkg in manifest.get("packages", [])]
    names = sorted(pkg.get("pypi_name") for pkg in entries)
    if names != sorted(_EXPECTED):
        _refuse(f"expected one entry each for {sorted(_EXPECTED)}, found {names}")
    for entry in entries:
        name = entry["pypi_name"]
        for key, value in _EXPECTED[name].items():
            if entry.get(key) != value:
                _refuse(f"detect.py's {name} {key} is {entry.get(key)!r}, expected {value!r} -- re-check before overriding")
        if name in _OVERRIDE:
            entry.update(_OVERRIDE[name])
            entry["notes"] = list(entry.get("notes") or []) + [_NOTE[name]]
    merged = dict(manifests[0])
    merged["packages"] = entries
    counts: dict[str, int] = {}
    for entry in entries:
        counts[entry["classification"]] = counts.get(entry["classification"], 0) + 1
    merged["summary"] = {"total": len(entries), "by_classification": counts}
    args.out.write_text(json.dumps(merged, indent=2) + "\n", encoding="utf-8")
    for entry in entries:
        print(f"{entry['pypi_name']} {entry['released_version']} -> {entry['proposed_version']} [{entry['proposed_bump']}], {entry['classification']}")
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

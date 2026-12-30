#!/usr/bin/env python3
"""The juniper-ml 0.13.0 cut's co-changes: ``docs/REFERENCE.md`` says what 0.13.0 publishes.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-30
Status: ad-hoc -- one-off (the juniper-ml 0.13.0 release proposal, juniper-ml#3230)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-30_juniper_ml_0_12_1_cut_cochanges.py (the 0.12.1 cut this follows);
         util/ad-hoc/2026-12-30_juniper_ml_0_13_0_resolution_check.py (the measurement the history row cites);
         util/ad-hoc/2026-12-30_juniper_ml_0_13_0_known_issues_notes.py (the release notes' hand-written blocks)

Why this exists
---------------
juniper-ml 0.13.0 publishes one cap that is already on ``main`` (juniper-ml#3223), so no pin moves in this cut.
``util/release_train/propose.py`` bumps the version, moves ``[Unreleased]``, adds the ``0.13.x`` matrix row and renames
the compatibility paragraph's ``X.Y.Z declares`` and ``X.Y.Z sets them to``. It leaves text that described ``main``
between 0.12.1 and this release. ``docs/REFERENCE.md`` owes: the compatibility paragraph, which stays ONE physical line
with one ``sets them to`` clause (``ReferenceCompatibilityMatrixTest`` reads it); the ``[recurrence]`` floors
paragraph; the version header and footer; and a version-history row. ``CHANGELOG.md`` owes nothing: its
``[recurrence]`` entry already states what a new install resolves.

Each edit is exact text that must occur once. Nothing is written unless every edit applies.
Run it on a checkout of the train's ``release/juniper-ml-v0.13.0`` branch.

Usage
-----
    python3 util/ad-hoc/2026-12-30_juniper_ml_0_13_0_cut_cochanges.py <checkout>

Exit status: 0 written (the edited path is printed); 2 refused (nothing written).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

_PARA_START = "`juniper-ml` 0.13.0 declares the following pins."
_EDITS = [
    (
        "The `0.12.x` row is 0.12.1's. Its floors are 0.12.0's, ",
        "The `0.13.x` row is 0.13.0's and equals the `0.12.x` row: 0.13.0 moves only the `juniper-recurrence` cap, which has no column here. The `0.12.x` row is 0.12.1's. Its floors are 0.12.0's, ",
    ),
    (
        "admitting juniper-recurrence 0.10.0; `main` widened it to `<0.12.0` on 2026-12-30 for juniper-recurrence 0.11.0, and the next juniper-ml release publishes it. ",
        "admitting juniper-recurrence 0.10.0; 0.13.0 widens it to `<0.12.0`, admitting juniper-recurrence 0.11.0. ",
    ),
    (
        "(0.12.0 published `<0.10.0` and 0.12.1 `<0.11.0`; `main` widened the cap to `<0.12.0` for 0.11.0)",
        "(0.12.0 published `<0.10.0`, 0.12.1 `<0.11.0` and 0.13.0 `<0.12.0`)",
    ),
]
_OLD_VERSION, _NEW_VERSION = "0.6.165", "0.6.166"
_ROW = (
    f"| {_NEW_VERSION} | 2026-12-30 | juniper-ml 0.13.0: the [Ecosystem Compatibility](#ecosystem-compatibility) paragraph and the `[recurrence]` floors paragraph say what 0.13.0 publishes, "
    "`juniper-recurrence<0.12.0`, where they said what `main` held for the next release; the matrix gains its `0.13.x` row. No pin moves in the cut. "
    f"This supersedes {_OLD_VERSION}'s \"The pin reaches PyPI with the next juniper-ml release.\" A new `[recurrence]` or `[all]` install resolves juniper-recurrence 0.11.0, was 0.10.0 "
    "(`util/ad-hoc/2026-12-30_juniper_ml_0_13_0_resolution_check.py`). |"
)


def _refuse(message: str):
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(2)


def _reference(text: str) -> str:
    for number, (old, new) in enumerate(_EDITS, 1):
        if text.count(old) != 1:
            _refuse(f"docs/REFERENCE.md edit {number}: old text occurs {text.count(old)} times, expected 1")
        text = text.replace(old, new)
    lines = text.split("\n")
    para = [line for line in lines if line.startswith(_PARA_START)]
    if len(para) != 1 or para[0].count(" sets them to ") != 1 or "next juniper-ml release" in para[0]:
        _refuse("docs/REFERENCE.md: expected one 0.13.0 paragraph with one 'sets them to' clause and no pending-release wording")
    rows = [i for i, line in enumerate(lines) if line.startswith(f"| {_OLD_VERSION} |")]
    if len(rows) != 1 or any(line.startswith(f"| {_NEW_VERSION} |") for line in lines):
        _refuse(f"docs/REFERENCE.md: expected one {_OLD_VERSION} row and no {_NEW_VERSION} row")
    lines.insert(rows[0] + 1, _ROW)
    text = "\n".join(lines)
    if text.count(f"**Version:** {_OLD_VERSION}") != 2:
        _refuse(f"docs/REFERENCE.md: expected two '**Version:** {_OLD_VERSION}' lines")
    return text.replace(f"**Version:** {_OLD_VERSION}", f"**Version:** {_NEW_VERSION}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("checkout", type=Path, help="checkout of release/juniper-ml-v0.13.0")
    path = ap.parse_args().checkout / "docs" / "REFERENCE.md"
    path.write_text(_reference(path.read_text(encoding="utf-8")), encoding="utf-8")
    print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""The juniper-ml 0.12.1 cut's co-changes: ``[0.12.1]``'s wording, the service-core entry, and the compatibility paragraph.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-30
Status: ad-hoc -- one-off (the juniper-ml 0.12.1 release proposal, juniper-ml#3207)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-30_juniper_ml_0_12_1_manifest_override.py (the version);
         util/ad-hoc/2026-12-30_juniper_ml_0_12_1_resolution_check.py (the measurement the new wording cites);
         util/ad-hoc/2026-12-24_juniper_ml_0_12_0_cut_cochanges.py (the 0.12.0 cut this follows)

Why this exists
---------------
juniper-ml 0.12.1 publishes three caps that are already on ``main``, so no pin moves in this cut.
``util/release_train/propose.py`` bumps the version, moves ``[Unreleased]`` and renames the ``docs/REFERENCE.md``
compatibility paragraph's ``X.Y.Z declares`` and ``X.Y.Z sets them to`` to 0.12.1. It leaves text that described
``main`` between 0.12.0 and this release. This commit owes:

* ``CHANGELOG.md``, inside ``[0.12.1]`` only: the two entries that say "the pin reaches PyPI with the next juniper-ml
  release" say that this release publishes it, with what a fresh install resolves; and the ``[tools]`` cap
  ``juniper-service-core<0.10.0`` (juniper-ml#3166) gets the entry it never had.
* ``docs/REFERENCE.md``: the compatibility paragraph, which stays ONE physical line with one ``sets them to`` clause
  (``ReferenceCompatibilityMatrixTest`` reads it); the version header; and a version-history row.

Each edit is exact text and states how often its old text must occur. Nothing is written unless every edit applies.
Run it on a checkout of the train's ``release/juniper-ml-v0.12.1`` branch.

Usage
-----
    python3 util/ad-hoc/2026-12-30_juniper_ml_0_12_1_cut_cochanges.py <checkout>

Exit status: 0 written (the edited paths are printed); 2 refused (nothing written).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

_NEXT = "The pin reaches PyPI with the next juniper-ml release. "
_DOC_OLD = "  an environment on 0.1.x keeps resolving. " + _NEXT + "`pyproject.toml`,\n  `tests/test_pyproject_extras.py`, the extras tables in `AGENTS.md`, `README.md` and `docs/QUICK_START.md`, and\n  `docs/REFERENCE.md` 0.6.162.\n"
_DOC_NEW = (
    "  an environment on 0.1.x keeps resolving. This release publishes the pin: a new `[doc-tools]`, `[tools]` or `[all]`\n"
    "  install resolves 0.2.0, was 0.1.2. `pyproject.toml`, `tests/test_pyproject_extras.py`, the extras tables in\n"
    "  `AGENTS.md`, `README.md` and `docs/QUICK_START.md`, and `docs/REFERENCE.md` 0.6.162.\n"
)
_REC_OLD = "  " + _NEXT + "`pyproject.toml`, `tests/test_pyproject_extras.py`, the extras\n  tables in `AGENTS.md`, `README.md` and `docs/QUICK_START.md`, and `docs/REFERENCE.md` 0.6.149.\n"
_REC_NEW = (
    "  This release publishes the pin: a new `[recurrence]` or `[all]` install resolves 0.10.0, was 0.9.2. `pyproject.toml`,\n"
    "  `tests/test_pyproject_extras.py`, the extras tables in `AGENTS.md`, `README.md` and `docs/QUICK_START.md`, and\n"
    "  `docs/REFERENCE.md` 0.6.149.\n"
)
_SVC_ANCHOR = "- **`[recurrence]` admits juniper-recurrence 0.10.0: the pin is `juniper-recurrence>=0.9.2,<0.11.0`**, from `<0.10.0`.\n"
_SVC_ENTRY = (
    "- **`[tools]` admits juniper-service-core 0.9.0: the pin is `juniper-service-core>=0.7.2,<0.10.0`**, from `<0.9.0`\n"
    "  (juniper-ml#3166, on `main` since 2026-12-27; it had no entry here). 0.9.0 (PyPI 2026-12-27) defines\n"
    "  `workers.AUDIT_LEVEL` as juniper-logging's `AUDIT`, the same value, and so depends on juniper-logging. The floor\n"
    "  stays at 0.7.2. A new `[tools]` install resolves 0.9.0, was 0.8.2. A new `[servers]`, `[recurrence]` or `[all]`\n"
    "  install still resolves 0.8.2, because the three servers and juniper-recurrence 0.10.0 cap it `<0.9.0`.\n"
    "  `util/ad-hoc/2026-12-30_juniper_ml_0_12_1_resolution_check.py` measured each extra on Python 3.14 on 2026-12-30.\n"
    "\n"
)
_PARA_EDITS = [
    (
        "The `0.12.x` row is 0.12.0's, which raised `juniper-canopy` from `>=0.9.0` to `>=0.11.0` and `juniper-data` from `>=0.17.1` to `>=0.18.1`, the first release of each that admits juniper-service-core 0.8, which juniper-cascor 0.15.0 and later require. ",
        "The `0.12.x` row is 0.12.1's. Its floors are 0.12.0's, which raised `juniper-canopy` from `>=0.9.0` to `>=0.11.0` and `juniper-data` from `>=0.17.1` to `>=0.18.1`, the first release of each that admits juniper-service-core 0.8, which juniper-cascor 0.15.0 and later require. 0.12.1 moves no floor: it widens `juniper-doc-tools` from 0.12.0's `>=0.1.0,<0.2.0` to `<0.3.0`, admitting juniper-doc-tools 0.2.0. ",
    ),
    (
        "0.12.0 widened it to `>=0.7.2,<0.9.0`. `main` widened it to `<0.10.0` on 2026-12-27, for juniper-service-core 0.9.0, and the next juniper-ml release publishes it. ",
        "0.12.0 widened it to `>=0.7.2,<0.9.0`, and 0.12.1 to `<0.10.0`, for juniper-service-core 0.9.0. ",
    ),
    (
        "0.12.0 published the `juniper-recurrence` pin as `>=0.9.2,<0.10.0`; `main` widened it to `<0.11.0` on 2026-12-26, after juniper-recurrence 0.10.0 reached PyPI, and the next juniper-ml release publishes it. ",
        "0.12.0 published the `juniper-recurrence` pin as `>=0.9.2,<0.10.0`; 0.12.1 widens it to `<0.11.0`, admitting juniper-recurrence 0.10.0. ",
    ),
]
_ROW_ANCHOR = "| 0.6.162 | 2026-12-30 |"
_ROW = (
    "| 0.6.163 | 2026-12-30 | juniper-ml 0.12.1: the [Ecosystem Compatibility](#ecosystem-compatibility) paragraph says what 0.12.1 publishes, where it said what `main` held for the next release: `juniper-doc-tools<0.3.0` (0.6.162), "
    "`juniper-service-core<0.10.0` and `juniper-recurrence<0.11.0` (0.6.149). No pin moves in the cut. This supersedes 0.6.162's \"The pin reaches PyPI with the next juniper-ml release.\" "
    "A new `[tools]` install resolves juniper-service-core 0.9.0; a new `[servers]`, `[recurrence]` or `[all]` install still resolves 0.8.2 (`util/ad-hoc/2026-12-30_juniper_ml_0_12_1_resolution_check.py`). |"
)


def _refuse(message: str):
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(2)


def _once(text: str, old: str, new: str, what: str) -> str:
    if text.count(old) != 1:
        _refuse(f"{what}: old text occurs {text.count(old)} times, expected 1")
    if new in text:
        _refuse(f"{what}: new text is already present")
    return text.replace(old, new)


def _changelog(text: str) -> str:
    head = "## [0.12.1] - 2026-12-30\n"
    if text.count(head) != 1 or text.count("\n## [0.12.0] - ") != 1:
        _refuse("CHANGELOG.md: expected one [0.12.1] heading and one [0.12.0] heading")
    start, end = text.index(head), text.index("\n## [0.12.0] - ")
    before, section, after = text[:start], text[start:end], text[end:]
    section = _once(section, _DOC_OLD, _DOC_NEW, "CHANGELOG doc-tools entry")
    section = _once(section, _REC_OLD, _REC_NEW, "CHANGELOG recurrence entry")
    section = _once(section, _SVC_ANCHOR, _SVC_ENTRY + _SVC_ANCHOR, "CHANGELOG service-core entry")
    if "next juniper-ml release" in section:
        _refuse("CHANGELOG.md: [0.12.1] still names the next juniper-ml release")
    return before + section + after


def _reference(text: str) -> str:
    lines = text.split("\n")
    para = [i for i, line in enumerate(lines) if line.startswith("`juniper-ml` 0.12.1 declares the following pins.")]
    if len(para) != 1:
        _refuse(f"docs/REFERENCE.md: expected one compatibility paragraph for 0.12.1, found {len(para)}")
    line = lines[para[0]]
    for number, (old, new) in enumerate(_PARA_EDITS, 1):
        line = _once(line, old, new, f"docs/REFERENCE.md paragraph edit {number}")
    if line.count(" sets them to ") != 1 or "next juniper-ml release" in line or "`main` widened" in line:
        _refuse("docs/REFERENCE.md: the paragraph must hold one 'sets them to' clause and no pending-release wording")
    lines[para[0]] = line
    rows = [i for i, row in enumerate(lines) if row.startswith(_ROW_ANCHOR)]
    if len(rows) != 1 or any(row.startswith("| 0.6.163 |") for row in lines):
        _refuse("docs/REFERENCE.md: expected one 0.6.162 row and no 0.6.163 row")
    lines.insert(rows[0] + 1, _ROW)
    out = "\n".join(lines)
    if out.count("**Version:** 0.6.162") != 2:
        _refuse("docs/REFERENCE.md: expected two '**Version:** 0.6.162' lines")
    return out.replace("**Version:** 0.6.162", "**Version:** 0.6.163")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("checkout", type=Path, help="checkout of release/juniper-ml-v0.12.1")
    args = ap.parse_args()
    edited = {}
    for name, edit in (("CHANGELOG.md", _changelog), ("docs/REFERENCE.md", _reference)):
        path = args.checkout / name
        edited[path] = edit(path.read_text(encoding="utf-8"))
    for path, text in edited.items():
        path.write_text(text, encoding="utf-8")
        print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

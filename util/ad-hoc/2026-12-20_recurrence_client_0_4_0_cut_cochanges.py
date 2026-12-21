"""Apply the juniper-recurrence-client 0.4.0 co-changes that ``propose.py`` does not carry, to a checkout of the proposal branch.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-20
Status: ad-hoc -- one-off (the juniper-recurrence-client 0.4.0 release proposal)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-20_recurrence_releases_manifest_override.py; util/push_signed_commit.py

Why this exists
---------------
``propose.py`` bumps ``_version.py``, the CHANGELOG heading and the root ``AGENTS.md``, but not
``juniper-recurrence-client/AGENTS.md``'s own ``**Version**`` / ``**Last Updated**`` header, which said 0.3.1.

The ``[0.4.0]`` section becomes the Release body, which cannot be re-cut. On release day juniper-ml 0.11.6, the latest
juniper-ml release, caps the client at ``<0.4.0`` under ``[recurrence]`` (and so ``[all]``), so no juniper-ml install
reaches 0.4.0 until a juniper-ml release moves the cap. The entry says so.

Each edit is exact text: its old text must occur once and its new text not at all ("applied" exits 1 under
``--check``, an anchor that is neither owed nor applied exits 2).

Usage
-----
    python3 util/ad-hoc/2026-12-20_recurrence_client_0_4_0_cut_cochanges.py <checkout> <outdir>   # writes the edited files under <outdir>
    python3 util/ad-hoc/2026-12-20_recurrence_client_0_4_0_cut_cochanges.py --check <checkout>    # 0 owed, 1 already applied

Exit status: 0 done / owed; 1 already applied (``--check``); 2 refused.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import NoReturn

_EDITS = [
    (
        "juniper-recurrence-client/AGENTS.md",
        "**Version**: 0.3.1\n**Last Updated**: 2026-11-26\n",
        "**Version**: 0.4.0\n**Last Updated**: 2026-12-20\n",
    ),
    (
        "juniper-recurrence-client/CHANGELOG.md",
        "  `diagnostics[\"alignment\"]` (each fold's, on `crossval`) reports the alignment used, so a caller can check it.\n"
        + "\n"
        + "## [0.3.1]",
        "  `diagnostics[\"alignment\"]` (each fold's, on `crossval`) reports the alignment used, so a caller can check it.\n"
        + "  juniper-ml 0.11.6, the latest juniper-ml release, caps this package at `<0.4.0` under its `[recurrence]` extra\n"
        + "  (and so `[all]`), so `pip install -U \"juniper-ml[recurrence]\"` keeps 0.3.1; install `juniper-recurrence-client`\n"
        + "  directly for 0.4.0 until a juniper-ml release moves the cap.\n"
        + "\n"
        + "## [0.3.1]",
    ),
]


def _refuse(message: str) -> NoReturn:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(2)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="report owed (0) or applied (1); write nothing")
    ap.add_argument("checkout", type=Path)
    ap.add_argument("outdir", type=Path, nargs="?")
    args = ap.parse_args()
    if not args.check and args.outdir is None:
        _refuse("outdir is required without --check")
    states = []
    results = {}
    for rel, old, new in _EDITS:
        text = (args.checkout / rel).read_text(encoding="utf-8")
        n_old, n_new = text.count(old), text.count(new)
        if n_old == 1 and n_new == 0:
            states.append("owed")
            results[rel] = text.replace(old, new)
        elif n_old == 0 and n_new == 1:
            states.append("applied")
        else:
            _refuse(f"{rel}: old text {n_old}x, new text {n_new}x -- neither owed nor applied")
    if len(set(states)) != 1:
        _refuse(f"edits disagree: {states}")
    if args.check:
        print(states[0])
        return 0 if states[0] == "owed" else 1
    if states[0] == "applied":
        _refuse("already applied")
    for rel, text in results.items():
        out = args.outdir / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
        print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Write the juniper-ml 0.11.7 release notes with their Overview, Primary focus and Known Issues filled in.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-21
Status: ad-hoc -- one-off (the juniper-ml 0.11.7 cut)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-11_juniper_ml_0_11_6_known_issues_notes.py (the precedent this follows);
    util/ad-hoc/2026-12-21_juniper_ml_0_11_7_cut_cochanges.py (the cut's co-changes);
    util/release_train/notes_render.py (its standard template hard-codes the three blocks this replaces).

Why this exists
---------------
The 0.11.7 notes are the CHANGELOG's ``[0.11.7]`` section inside a fixed template. The release-day review (findings
C-01, C-03 and C-05 in the primary checkout's ``tmp/lmu-followups-20261204/s-amp-T-01a2954b/ml0117/review-r1/c/``)
found three template blocks wrong for this release:

* the Overview never says what 0.11.7 changes for an install: one ``[recurrence]`` pin, while the other entries
  change repository tooling the wheel does not ship;
* "Primary focus" is the template's generic list;
* "None known at time of release." contradicts entries that name open work.

The renderer has no input for these, so the ceremony's body is rewritten after the cut in the two places that hold
it: the Release (``gh release edit --notes-file``) and the archive branch's ``notes/releases/RELEASE_NOTES_v0.11.7.md``.

The input must be the body the ceremony rendered: each block is replaced exactly once, the rest is asserted unchanged,
and a body already filled is refused.

Usage: python3 util/ad-hoc/2026-12-21_juniper_ml_0_11_7_known_issues_notes.py RENDERED.md FILLED.md
Exit status: 0 written; 2 refused.
"""

import sys
from pathlib import Path

HEADER = "# Juniper ML v0.11.7 Release Notes\n"

OVERVIEW_OLD = "release-train from this package's CHANGELOG.\n\n---\n"
OVERVIEW_NEW = (
    "release-train from this package's CHANGELOG.\n"
    + "\n"
    + "Its one change to what `pip install juniper-ml[...]` installs: `[recurrence]`, and so `[all]`, admits"
    + " juniper-recurrence-client 0.4.0 (`juniper-recurrence-client>=0.3.0,<0.5.0`, was `<0.4.0`; juniper-ml#3037). A"
    + " new install resolves 0.4.0, which can send `alignment`; an environment that already holds 0.3.1 keeps it under a"
    + " plain `pip install -U` (see Known Issues). Every other entry below changes this repository's tooling, tests or"
    + " documentation, none of which the wheel ships.\n"
    + "\n"
    + "---\n"
)

FOCUS_OLD = "- **Primary focus:** new features, behavioural changes, bug fixes\n"
FOCUS_NEW = (
    "- **Primary focus:** `[recurrence]` admits juniper-recurrence-client 0.4.0; otherwise repository tooling (the"
    + " `juniper-orch` orchestrator, local models through Ollama), tests and documentation, none of which the wheel"
    + " ships\n"
)

KNOWN_OLD = "## Known Issues\n\nNone known at time of release.\n"
KNOWN_NEW = (
    "## Known Issues\n"
    + "\n"
    + "Each of these is open on the release date.\n"
    + "\n"
    + "- **An environment that already holds juniper-recurrence-client 0.3.1 keeps it.** `[recurrence]` keeps its floor"
    + ' at 0.3.0, so `pip install -U "juniper-ml[recurrence]"` (or `[all]`), under pip\'s default'
    + " `--upgrade-strategy only-if-needed`, leaves 0.3.1 installed, and 0.3.1 cannot send `alignment`. A new install"
    + " resolves 0.4.0. To move an existing environment, run `pip install -U juniper-recurrence-client`, or add"
    + " `--upgrade-strategy eager`.\n"
    + "- **juniper-service-core's R53-F1 change, and the shared worker pool's four behaviors from stage 2's first part"
    + " (under Changed), reach no install of this release.** Each ships first in juniper-service-core 0.8.0, which is"
    + " unreleased, and `[tools]` (and so `[all]`) caps"
    + " `juniper-service-core` at `<0.8.0`, as juniper-recurrence 0.9.1 does, so an install gets 0.7.2. The"
    + " service-core changes listed in 0.11.6's Known Issues are still unreleased for the same reason.\n"
    + "- **juniper-doc-tools' GitHub heading-id rules (under Changed) reach no install and no doc-links lane.** The"
    + " change is in juniper-doc-tools' `[Unreleased]`; the latest release is 0.1.2, and the lanes install"
    + " juniper-doc-tools from PyPI.\n"
    + "- **juniper-recurrence-model's variable-step LMU memory loses accuracy as `d` grows** (juniper-recurrence#248):"
    + " exact to about 1e-9 at `d = 16`, but wrong by about 1e-4 at `d = 24`, 4-5% at `d = 32` and 19-36% at"
    + " `d = 64` (measured on model 0.6.0). The 0.8.1 that `[recurrence]` installs uses the same route.\n"
    + "- **The LMU study harness's prototype configurations fail on juniper-recurrence-model 0.8.x** (juniper-ml#2831):"
    + " `util/ad-hoc/2026-12-01_lmu_equities_harness.py`'s `ProtoLMU` assigns `alignment`, which the model has made a"
    + " read-only property since 0.8.0, and `[recurrence]` floors the model at 0.8.0.\n"
    + "- **The pull-request secret scan cannot see a commit that a force-push removed before any run scanned it**"
    + " (juniper-data#536, also listed in 0.11.6's Known Issues).\n"
    + "- **The agent guard, `util/claude_agent_guard.py` 1.4.0, still passes the spellings 0.11.6's Fixed entry lists"
    + ' as "Still open".** The guard is unchanged since 0.11.6.\n'
)

BLOCKS = ((OVERVIEW_OLD, OVERVIEW_NEW), (FOCUS_OLD, FOCUS_NEW), (KNOWN_OLD, KNOWN_NEW))


def main(argv) -> int:
    if len(argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    rendered = Path(argv[1]).read_text(encoding="utf-8")
    if not rendered.startswith(HEADER):
        print(f"REFUSED: {argv[1]} does not start with {HEADER.strip()!r}", file=sys.stderr)
        return 2
    filled = rendered
    for old, new in BLOCKS:
        if filled.count(new) or filled.count(old) != 1:
            print(f"REFUSED: block {old[:40]!r} x{filled.count(old)}, filled x{filled.count(new)} (expected 1 and 0)", file=sys.stderr)
            return 2
        filled = filled.replace(old, new)
    undone = filled
    for old, new in BLOCKS:
        undone = undone.replace(new, old)
    if undone != rendered:
        print("REFUSED: undoing the fill does not give the rendered body back", file=sys.stderr)
        return 2
    out = Path(argv[2])
    if out.exists():
        print(f"REFUSED: {out} exists", file=sys.stderr)
        return 2
    out.write_text(filled, encoding="utf-8")
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

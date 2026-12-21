#!/usr/bin/env python3
"""
Move the parent ``Juniper/AGENTS.md`` RELEASED paragraph's meta-package bullet to juniper-ml 0.11.7, and say what it has not re-probed.

Project: juniper-ml
Sub-Project: ad-hoc tooling (LMU follow-ups arc)
Author: Paul Calnon
Created: 2026-12-21
Status: ad-hoc -- one-off (one edit of the unversioned parent AGENTS.md, after juniper-ml 0.11.7's publish)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-11_parent_agents_released_paragraph_0_11_6.py (the pattern: the same bullet, moved to
         0.11.6); util/ad-hoc/2026-12-21_verify_juniper_ml_0_11_7_published.py (the measurements the new bullet
         states); util/ad-hoc/2026-11-07_parent_agents_released_paragraph_reprobe.py (run 2026-12-21, exit 0: what has
         moved since the paragraph's date); notes/releases/RELEASE_NOTES_v0.11.7.md; publish run 50733051882;
         prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-21_lmu-followups-rec-releases-verified-juniper-ml-0-11-7-at-pypi-gate.md
         (remaining work item 3)

Why this exists
---------------
The parent ``Juniper/AGENTS.md`` is not in any repository, so an edit to it has no PR, no CI and no history. This
script is that history: it makes exactly four replacements, each of which must match once (or already be at its
target), and it refuses to write anything otherwise.

The paragraph's date ("re-probed against PyPI on 2026-11-15 UTC") still does NOT move: every package released since
then and not written up stays unwritten. The re-probe of 2026-12-21 found three more since 2026-12-12 (juniper-recurrence-model
0.8.1, juniper-recurrence-client 0.4.0 and juniper-recurrence 0.9.1, all 2026-12-21), besides juniper-ml 0.11.7. So:

1. ``**Last Updated**`` becomes 2026-12-21 (UTC; the file changes that day);
2. the parenthesis under the paragraph's date moves its juniper-ml re-probe to 2026-12-21 and names those three
   releases;
3. the meta-package bullet names 0.11.7 as the latest, with what it changes and what was measured, and 0.11.6
   joins its predecessors;
4. its ``[recurrence]`` sub-bullet names 0.11.7's client cap and keeps the history.

    python3 util/ad-hoc/2026-12-21_parent_agents_released_paragraph_0_11_7.py [--path FILE] [--check]

Exit status: 0 when written (or, with --check, when every edit is already at target), 1 when an anchor is missing
or ambiguous (nothing is written) or --check finds an edit still to make.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def default_parent_agents() -> Path:
    """The ecosystem root's AGENTS.md: the nearest ancestor of this script holding both ``juniper-ml/`` and ``AGENTS.md``.

    It is found, not written down, so the script holds no home-directory literal (pre-commit's G5) and works from the
    primary checkout and from a ``.claude/worktrees/`` checkout alike.
    """
    for parent in Path(__file__).resolve().parents:
        if (parent / "juniper-ml").is_dir() and (parent / "AGENTS.md").is_file():
            return parent / "AGENTS.md"
    raise SystemExit("no ancestor holds both juniper-ml/ and AGENTS.md; pass --path")


EDITS = [
    (
        "**Last Updated**: 2026-12-12\n",
        "**Last Updated**: 2026-12-21\n",
    ),
    (
        """    (The juniper-ml bullet alone was re-probed since, on 2026-12-12 UTC. Released after
    2026-11-15 and not yet written up here: juniper-observability 0.4.3 and 0.4.4
    (2026-11-27 and 11-30), juniper-recurrence-model 0.7.0 and 0.8.0 (12-04 and 12-07),
    juniper-data 0.18.0 (12-07) and juniper-recurrence 0.9.0 (12-08).)
""",
        """    (The juniper-ml bullet alone was re-probed since, on 2026-12-21 UTC. Released after
    2026-11-15 and not yet written up here: juniper-observability 0.4.3 and 0.4.4
    (2026-11-27 and 11-30), juniper-recurrence-model 0.7.0, 0.8.0 and 0.8.1 (12-04, 12-07
    and 12-21), juniper-data 0.18.0 (12-07), juniper-recurrence 0.9.0 and 0.9.1 (12-08 and
    12-21) and juniper-recurrence-client 0.4.0 (12-21).)
""",
    ),
    (
        """    - **The meta-package: juniper-ml 0.11.6** (PyPI 2026-12-12 00:36Z, publish run
      48831088708; Release `v0.11.6` 2026-12-11 16:59Z, tag at juniper-ml `bd15d75e`, held
      at its `pypi` gate until then) is the latest on PyPI. Its one change to what it
      installs: `[recurrence]` floors `juniper-recurrence>=0.9.0,<0.10.0` and
""",
        """    - **The meta-package: juniper-ml 0.11.7** (PyPI 2026-12-21 07:04Z, publish run
      50733051882; Release `v0.11.7` 05:09Z, tag at juniper-ml `fd18f3d0`, held at its
      `pypi` gate until then) is the latest on PyPI. Its one change to what it installs:
      `[recurrence]` (and so `[all]`) caps `juniper-recurrence-client<0.5.0`, was `<0.4.0`
      (juniper-ml#3037), so a new install resolves client 0.4.0. The floor stays `>=0.3.0`,
      so an environment that already holds 0.3.1 keeps it under a plain `pip install -U`
      (the release notes' Known Issues). Its PyPI files are the ones TestPyPI took, and its
      sdist is the tag's tree; `[recurrence]` and `[all]` resolve client 0.4.0 with
      recurrence 0.9.1 and model 0.8.1 on Python 3.12, 3.13 and 3.14. Measured on
      2026-12-21 by `juniper-ml/util/ad-hoc/2026-12-21_verify_juniper_ml_0_11_7_published.py`.
      It followed 0.11.6 (PyPI 2026-12-12 00:36Z, publish run 48831088708; tag at
      `bd15d75e`), whose `[recurrence]` floors `juniper-recurrence>=0.9.0,<0.10.0` and
""",
    ),
    (
        """      - `[recurrence]` is `juniper-recurrence>=0.9.0,<0.10.0` and
        `juniper-recurrence-model>=0.8.0,<0.9.0` since 0.11.6. 0.11.4 and 0.11.5 floor
""",
        """      - `[recurrence]` is `juniper-recurrence>=0.9.0,<0.10.0` and
        `juniper-recurrence-model>=0.8.0,<0.9.0` since 0.11.6, and
        `juniper-recurrence-client>=0.3.0,<0.5.0` since 0.11.7 (`<0.4.0` before). 0.11.4 and 0.11.5 floor
""",
    ),
]


def main() -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").strip().split("\n\n")[0])
    ap.add_argument("--path", type=Path, default=None, help="the parent AGENTS.md (default: found from this script, see default_parent_agents)")
    ap.add_argument("--check", action="store_true", help="report what is still to do; write nothing")
    args = ap.parse_args()
    if args.path is None:
        args.path = default_parent_agents()
    text = args.path.read_text(encoding="utf-8")
    pending = 0
    for old, new in EDITS:
        n_old, n_new = text.count(old), text.count(new)
        label = old.strip().splitlines()[0][:72]
        if n_old == 1 and n_new == 0:
            text = text.replace(old, new, 1)
            pending += 1
            print(f"{'to apply' if args.check else 'applied'}: {label}")
        elif n_new == 1 and n_old == (1 if old in new else 0):  # an old text inside its own new text counts once
            print(f"already at target: {label}")
        else:
            print(f"REFUSED: {label!r}: old x{n_old}, new x{n_new}; nothing written", file=sys.stderr)
            return 1
    if args.check:
        print(f"--check: {pending} edit(s) still to make" if pending else "--check: every edit is at target")
        return 1 if pending else 0
    if pending:
        args.path.write_text(text, encoding="utf-8")
    print(f"{pending} edit(s) written to {args.path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

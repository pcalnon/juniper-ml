#!/usr/bin/env python3
"""
Move the parent ``Juniper/AGENTS.md`` RELEASED paragraph's meta-package bullet to juniper-ml 0.12.1, writing up 0.12.0 on the way.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-30
Status: ad-hoc -- one-off (one edit of the unversioned parent AGENTS.md, after juniper-ml 0.12.1's publish)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-21_parent_agents_released_paragraph_0_11_7.py (the pattern: the same bullet, moved to
         0.11.7); util/ad-hoc/2026-12-30_juniper_ml_0_12_1_resolution_check.py (the method behind the resolutions
         the new bullet states); notes/releases/RELEASE_NOTES_v0.12.1.md; notes/releases/RELEASE_NOTES_v0.12.0.md;
         publish runs 52669701757 (0.12.1) and 51806015294 (0.12.0)

Why this exists
---------------
The parent ``Juniper/AGENTS.md`` is not in any repository, so an edit to it has no PR, no CI and no history. This
script is that history: it makes exactly five replacements, each of which must match once (or already be at its
target), and it refuses to write anything otherwise.

Until this edit the meta-package bullet named 0.11.7 as the latest juniper-ml on PyPI. Two releases followed it:
0.12.0 (2026-12-25), which the paragraph mentions only inside its juniper-cascor 0.15.2 bullet, and 0.12.1
(2026-12-30). So:

1. ``**Last Updated**`` becomes 2026-12-30 (UTC; the file changes that day);
2. the meta-package bullet names 0.12.1 as the latest, with what it changes and what was measured; 0.12.0 follows
   it with its four pin changes, and 0.11.7 joins the predecessors;
3. the ``[tools]`` sub-bullet gains the juniper-service-core caps of 0.12.0 and 0.12.1 and the juniper-doc-tools cap;
4. the ``[servers]`` sub-bullet gains 0.12.0's floors;
5. the ``[recurrence]`` sub-bullet leads with the pin as 0.12.1 publishes it and keeps the history.

The paragraph's date ("re-probed against PyPI on 2026-12-25 UTC") does NOT move: only the juniper-ml bullet was
re-probed. What the bullet states was read from PyPI's JSON for 0.11.7, 0.12.0 and 0.12.1 and measured with
``pip install --dry-run --ignore-installed --report`` of the published 0.12.0 and 0.12.1 on Python 3.14.7, on
2026-12-30 after the publish run finished.

    python3 util/ad-hoc/2026-12-30_parent_agents_released_paragraph_0_12_1.py [--path FILE] [--check]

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
    primary checkout and from a worktree alike.
    """
    for parent in Path(__file__).resolve().parents:
        if (parent / "juniper-ml").is_dir() and (parent / "AGENTS.md").is_file():
            return parent / "AGENTS.md"
    raise SystemExit("no ancestor holds both juniper-ml/ and AGENTS.md; pass --path")


EDITS = [
    (
        "**Last Updated**: 2026-12-29\n",
        "**Last Updated**: 2026-12-30\n",
    ),
    (
        """    - **The meta-package: juniper-ml 0.11.7** (PyPI 2026-12-21 07:04Z, publish run
      50733051882; Release `v0.11.7` 05:09Z, tag at juniper-ml `fd18f3d0`, held at its
      `pypi` gate until then) is the latest on PyPI. Its one change to what it installs:
""",
        """    - **The meta-package: juniper-ml 0.12.1** (PyPI 2026-12-30 09:38Z, publish run
      52669701757; Release `v0.12.1` 03:17Z, tag at juniper-ml `6207094d`, held at its
      `pypi` gate until then) is the latest on PyPI, a patch. It widens three caps and moves
      no floor: `[tools]` and `[doc-tools]` admit juniper-doc-tools 0.2.0 (`<0.3.0`, was
      `<0.2.0`; juniper-ml#3203), `[tools]` admits juniper-service-core 0.9.0 (`<0.10.0`,
      was `<0.9.0`; juniper-ml#3166) and `[recurrence]` admits juniper-recurrence 0.10.0
      (`<0.11.0`, was `<0.10.0`). A new `[doc-tools]`, `[tools]` or `[all]` install resolves
      doc-tools 0.2.0 (was 0.1.2), `[tools]` alone resolves service-core 0.9.0 (was 0.8.2),
      and `[recurrence]` or `[all]` resolves recurrence 0.10.0 (was 0.9.2). `[servers]`,
      `[recurrence]` and `[all]` keep service-core 0.8.2, because juniper-canopy 0.11.0,
      juniper-cascor 0.17.0, juniper-data 0.18.1 and juniper-recurrence 0.10.0 each cap it
      `<0.9.0`; `[clients]`, `[worker]` and `[servers]` resolve what they did under 0.12.0.
      No floor moved, so a plain `pip install -U` keeps what an environment holds;
      `--upgrade-strategy eager` moves it. juniper-recurrence 0.10.0 ranks environment
      variables above the experiment YAML's `service:` block (juniper-recurrence#282; the
      release notes' Known Issues). Its PyPI files are the ones TestPyPI took, its sdist is
      the tag's tree, and `juniper-ml[tools,doc-tools]==0.12.1` installs with `pip check`
      clean. Measured on 2026-12-30 with pip dry-runs of the published 0.12.0 and 0.12.1 on
      Python 3.14.7, the method of
      `juniper-ml/util/ad-hoc/2026-12-30_juniper_ml_0_12_1_resolution_check.py`. Notes:
      `juniper-ml/notes/releases/RELEASE_NOTES_v0.12.1.md`. It followed 0.12.0 (PyPI
      2026-12-25 20:51Z, publish run 51806015294; tag at `7f4a331f`), a minor that changed
      four pins: `[servers]` floors `juniper-canopy>=0.11.0` (was `>=0.9.0`) and
      `juniper-data>=0.18.1` (was `>=0.17.1`), `[recurrence]` floors
      `juniper-recurrence>=0.9.2` (was `>=0.9.0`), and `[tools]` caps
      `juniper-service-core<0.9.0` (was `<0.8.0`), which is what let `[all]` leave
      juniper-cascor 0.14.0 (the juniper-cascor 0.15.2 bullet above). Before that came
      0.11.7 (PyPI 2026-12-21 07:04Z, publish run 50733051882; Release `v0.11.7` 05:09Z,
      tag at juniper-ml `fd18f3d0`). Its one change to what it installs:
""",
    ),
    (
        """      - `[tools]` floors the security patches: `juniper-observability>=0.4.2` and
        `juniper-service-core>=0.7.2,<0.8.0` since 0.11.5 (juniper-ml#2555). 0.11.1 to
""",
        """      - `[tools]` floors the security patches: `juniper-observability>=0.4.2` and
        `juniper-service-core>=0.7.2,<0.8.0` since 0.11.5 (juniper-ml#2555). The
        service-core cap is `<0.9.0` in 0.12.0 and `<0.10.0` since 0.12.1; the floor stays
        0.7.2. `juniper-doc-tools` is `>=0.1.0,<0.3.0` since 0.12.1 (`<0.2.0` before), in
        `[doc-tools]` too. 0.11.1 to
""",
    ),
    (
        """        §5), and `juniper-canopy>=0.9.0` since 0.11.0. 0.11.0 and 0.11.1 floor
""",
        """        §5), and `juniper-canopy>=0.9.0` since 0.11.0. Since 0.12.0 the floors are
        `juniper-canopy>=0.11.0` and `juniper-data>=0.18.1`; `juniper-cascor>=0.12.0`
        stays. 0.11.0 and 0.11.1 floor
""",
    ),
    (
        """      - `[recurrence]` is `juniper-recurrence>=0.9.0,<0.10.0` and
        `juniper-recurrence-model>=0.8.0,<0.9.0` since 0.11.6, and
""",
        """      - `[recurrence]` is `juniper-recurrence>=0.9.2,<0.11.0` since 0.12.1
        (`>=0.9.2,<0.10.0` in 0.12.0, `>=0.9.0,<0.10.0` in 0.11.6 and 0.11.7),
        `juniper-recurrence-model>=0.8.0,<0.9.0` since 0.11.6, and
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

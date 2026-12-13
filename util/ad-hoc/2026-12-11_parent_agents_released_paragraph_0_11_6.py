#!/usr/bin/env python3
"""
Move the parent ``Juniper/AGENTS.md`` RELEASED paragraph's meta-package bullet to juniper-ml 0.11.6, and say what it has not re-probed.

Project: juniper-ml
Sub-Project: ad-hoc tooling (LMU follow-ups arc)
Author: Paul Calnon
Created: 2026-12-11
Status: ad-hoc -- one-off (one edit of the unversioned parent AGENTS.md, after juniper-ml 0.11.6's publish)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-14_parent_agents_released_paragraph_0_11_5.py (the pattern: the same bullet, moved to
         0.11.5); util/ad-hoc/2026-12-11_verify_juniper_ml_0_11_6_published.py and
         util/ad-hoc/2026-12-11_measure_juniper_ml_0_11_6_upgrade_claims.py (the measurements the new bullet states);
         util/ad-hoc/2026-11-07_parent_agents_released_paragraph_reprobe.py (run 2026-12-12 ~01:10Z, exit 0: what has
         moved since the paragraph's date); notes/releases/RELEASE_NOTES_v0.11.6.md; publish run 48831088708;
         prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-11_lmu-followups-juniper-ml-0-11-6-at-pypi-gate-verify-next.md
         (remaining work item 4; round-1 review finding B-09)

Why this exists
---------------
The parent ``Juniper/AGENTS.md`` is not in any repository, so an edit to it has no PR, no CI and no history. This
script is that history: it makes exactly four replacements, each of which must match once (or already be at its
target), and it refuses to write anything otherwise.

The paragraph's date ("re-probed against PyPI on 2026-11-15 UTC") does NOT move. It may move only when every package
the paragraph names has been re-read and written up, and the re-probe of 2026-12-12 found four packages released
since that this edit does not write up (juniper-observability 0.4.3 and 0.4.4, juniper-recurrence-model 0.7.0 and
0.8.0, juniper-data 0.18.0 and juniper-recurrence 0.9.0). So:

1. ``**Last Updated**`` becomes 2026-12-12 (UTC; the file changes that day);
2. a parenthesis under the paragraph's date says which bullet was re-probed since, and names those releases;
3. the meta-package bullet names 0.11.6 as the latest, with what it changes and what was measured, and 0.11.5
   joins its predecessors;
4. its ``[recurrence]`` sub-bullet names 0.11.6's pins and keeps the history.

    python3 util/ad-hoc/2026-12-11_parent_agents_released_paragraph_0_11_6.py [--path FILE] [--check]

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
        "**Last Updated**: 2026-11-15\n",
        "**Last Updated**: 2026-12-12\n",
    ),
    (
        "    **What has moved since (re-probed against PyPI on 2026-11-15 UTC):**\n",
        """    **What has moved since (re-probed against PyPI on 2026-11-15 UTC):**
    (The juniper-ml bullet alone was re-probed since, on 2026-12-12 UTC. Released after
    2026-11-15 and not yet written up here: juniper-observability 0.4.3 and 0.4.4
    (2026-11-27 and 11-30), juniper-recurrence-model 0.7.0 and 0.8.0 (12-04 and 12-07),
    juniper-data 0.18.0 (12-07) and juniper-recurrence 0.9.0 (12-08).)
""",
    ),
    (
        """    - **The meta-package: juniper-ml 0.11.5** (2026-11-14 00:16Z, publish run
      43408809021; Release `v0.11.5`, tag at juniper-ml `48b66130`) is the latest on PyPI.
      It is a security patch: `[tools]` floors `juniper-observability>=0.4.2` and
      `juniper-service-core>=0.7.2,<0.8.0` (juniper-ml#2555), so
      `pip install -U juniper-ml[tools]` moves an environment off 0.4.1 and 0.7.1. It
      followed 0.11.4 (2026-11-07 22:59Z, publish run 42230617125; tag at `957f0e94`), a
      patch with no security content: its `[recurrence]` floors `juniper-recurrence>=0.8.1`
      (juniper-ml#2473), so `pip install -U juniper-ml[recurrence]` moves an environment off
      recurrence 0.8.0, and with it off model-core 0.2.0. Before that came 0.11.3
""",
        """    - **The meta-package: juniper-ml 0.11.6** (PyPI 2026-12-12 00:36Z, publish run
      48831088708; Release `v0.11.6` 2026-12-11 16:59Z, tag at juniper-ml `bd15d75e`, held
      at its `pypi` gate until then) is the latest on PyPI. Its one change to what it
      installs: `[recurrence]` floors `juniper-recurrence>=0.9.0,<0.10.0` and
      `juniper-recurrence-model>=0.8.0,<0.9.0` (juniper-ml#2935; owner ruling of
      2026-12-09), so `pip install -U juniper-ml[recurrence]` (or `[all]`) moves an
      environment off app 0.8.1 and model 0.6.0, and a `[recurrence]`-only one off
      service-core 0.7.1 too (app 0.9.0 floors 0.7.2). `pip install -U juniper-ml` alone
      moves none of them. Its PyPI files are the ones TestPyPI took, and its sdist is the
      tag's tree. Measured on 2026-12-12 by
      `juniper-ml/util/ad-hoc/2026-12-11_verify_juniper_ml_0_11_6_published.py` and
      `juniper-ml/util/ad-hoc/2026-12-11_measure_juniper_ml_0_11_6_upgrade_claims.py`. It
      followed 0.11.5 (2026-11-14 00:16Z, publish run 43408809021; tag at `48b66130`), a
      security patch: `[tools]` floors `juniper-observability>=0.4.2` and
      `juniper-service-core>=0.7.2,<0.8.0` (juniper-ml#2555), so
      `pip install -U juniper-ml[tools]` moves an environment off 0.4.1 and 0.7.1. Before
      that came 0.11.4 (2026-11-07 22:59Z, publish run 42230617125; tag at `957f0e94`), a
      patch with no security content: its `[recurrence]` floors `juniper-recurrence>=0.8.1`
      (juniper-ml#2473), so `pip install -U juniper-ml[recurrence]` moves an environment off
      recurrence 0.8.0, and with it off model-core 0.2.0. Earlier still came 0.11.3
""",
    ),
    (
        """      - `[recurrence]` is `juniper-recurrence>=0.8.1,<0.9.0` (since 0.11.4; 0.11.0 to
        0.11.3 floor `>=0.8.0`) and `juniper-recurrence-model>=0.6.0,<0.7.0`. 0.10.0
        capped them at `<0.6.0` and `<0.4.0`, which held `[all]` at recurrence 0.5.0.
""",
        """      - `[recurrence]` is `juniper-recurrence>=0.9.0,<0.10.0` and
        `juniper-recurrence-model>=0.8.0,<0.9.0` since 0.11.6. 0.11.4 and 0.11.5 floor
        `juniper-recurrence>=0.8.1,<0.9.0` (0.11.0 to 0.11.3 `>=0.8.0`) and
        `juniper-recurrence-model>=0.6.0,<0.7.0`. 0.10.0 capped them at `<0.6.0` and
        `<0.4.0`, which held `[all]` at recurrence 0.5.0.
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

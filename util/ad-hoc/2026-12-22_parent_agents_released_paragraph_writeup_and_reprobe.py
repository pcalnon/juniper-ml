#!/usr/bin/env python3
"""
Write up, in the parent ``Juniper/AGENTS.md`` RELEASED paragraph, the ten releases since 2026-11-15, and move its re-probe date.

Project: juniper-ml
Sub-Project: ad-hoc tooling (LMU follow-ups arc)
Author: Paul Calnon
Created: 2026-12-22
Status: ad-hoc -- one-off (one edit of the unversioned parent AGENTS.md)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-21_parent_agents_released_paragraph_0_11_7.py (the pattern, and the parenthesis this
         removes); util/ad-hoc/2026-11-07_parent_agents_released_paragraph_reprobe.py (run 2026-12-22, exit 0: the
         newest release of every package the paragraph names);
         prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-21_lmu-followups-juniper-ml-0-11-7-verified-post-release-docs-landed.md
         (remaining work item 6); juniper-deploy#298 (the recurrence 0.9.1 pin)

Why this exists
---------------
The parent ``Juniper/AGENTS.md`` is not in any repository, so an edit to it has no PR, no CI and no history. This
script is that history: it makes exactly three replacements, each of which must match once (or already be at its
target), and it refuses to write anything otherwise.

The paragraph's date ("re-probed against PyPI on 2026-11-15 UTC") could not move while releases after it were
unwritten. Its parenthesis named nine. The re-probe of 2026-12-22 found a tenth, juniper-service-core 0.8.0 (PyPI
2026-12-21 07:25Z, after the 0.11.7 arc's re-probe), and no other. So:

1. ``**Last Updated**`` becomes 2026-12-22 (UTC; the file changes that day);
2. the paragraph's date becomes 2026-12-22 and the "not yet written up" parenthesis goes;
3. four bullets, inserted before the meta-package bullet, write up all ten: juniper-observability 0.4.3 and 0.4.4,
   juniper-data 0.18.0, the recurrence family (model 0.7.0, 0.8.0 and 0.8.1, app 0.9.0 and 0.9.1, client 0.4.0)
   and juniper-service-core 0.8.0.

Sources of what the bullets state, read 2026-12-22: PyPI's JSON API (first-file upload times, each release's
``requires_dist`` against its predecessor's); juniper-ml ``notes/releases/RELEASE_NOTES_juniper-observability_v0.4.3.md``,
``..._v0.4.4.md`` and ``RELEASE_NOTES_juniper-service-core_v0.8.0.md``; juniper-recurrence's GitHub Releases for
model 0.7.0 / 0.8.0 / 0.8.1, client 0.4.0 and app 0.9.1; juniper-deploy's CHANGELOG entries for its data 0.18.0
(#291) and recurrence 0.9.0 (#290) / 0.9.1 (#298) pins; ``git diff v0.17.1 v0.18.0`` in juniper-data (no generator
``VERSION`` changed); and ``pip show juniper-data`` in the ``JuniperData`` environment (0.18.0).

    python3 util/ad-hoc/2026-12-22_parent_agents_released_paragraph_writeup_and_reprobe.py [--path FILE] [--check]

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


META_BULLET = "    - **The meta-package: juniper-ml 0.11.7** (PyPI 2026-12-21 07:04Z, publish run\n"

NEW_BULLETS = """    - **juniper-observability 0.4.3** (PyPI 2026-11-27 21:34Z) and **0.4.4** (2026-11-30
      09:46Z). sentry-sdk 3.0.0 removed four of the options 0.4.2's `configure_sentry`
      passes, so 0.4.2 beside sentry-sdk 3 raises `TypeError` at startup once a DSN is set.
      0.4.3 passes options by the installed SDK's major and caps its `[sentry]` extra at
      `sentry-sdk[fastapi]>=2.35.0,<4`. 0.4.4 adds two keyword-only profiling options; a
      call without them passes 0.4.3's options. Of the published consumers only
      juniper-data 0.18.0 floors 0.4.3 (under `[api]`). juniper-cascor 0.14.0,
      juniper-canopy 0.10.0, juniper-recurrence 0.9.x and juniper-ml's `[tools]` floor
      `>=0.4.2`, so a fresh install resolves 0.4.4, but `pip install -U` of one of them
      keeps an environment's 0.4.2.
    - **juniper-data 0.18.0** (PyPI 2026-12-07 17:11Z; Release `v0.18.0` 2026-12-05 08:38Z).
      - **BREAKING by default (W5.7)**: an equities request that loses a symbol it named
        gets 422, where 0.17.1 minted a silently partial dataset. A request that gets no
        usable data for any symbol still gets 400.
        `JUNIPER_DATA_EQUITIES_ALLOW_TRUNCATION` restores the old behavior.
      - `equities_seq` takes an opt-in `feature_set` (juniper-data#560); a request that
        omits it keeps its `dataset_id`. **No `generator_version` moved**: `equities` stays
        at `5.0.0`, `equities_seq` at `6.0.0` and `arc_agi` at `4.0.0`.
      - It raises the floors the R-OBS-SC-2 bullet above left to its next release:
        `juniper-observability>=0.4.3` and `juniper-service-core>=0.7.2,<0.8.0` under
        `[api]`. Its `[observability]` extra caps `sentry-sdk[fastapi]<4`, and its image
        runs sentry-sdk 3.0.2 with observability 0.4.4. juniper-deploy pins the image since
        juniper-deploy#291 (2026-12-11), and the `JuniperData` environment holds 0.18.0
        (checked 2026-12-22).
    - **The recurrence family**, in two waves.
      - **juniper-recurrence-model 0.7.0** (PyPI 2026-12-04 21:25Z) changes fits. When
        GCV's intercept-only fit beats every grid point, the readout now returns that fit
        (juniper-recurrence#246), and a memory column whose train spread is tiny against
        its feature's scale is held at its train mean (#245). A request can fit
        differently from 0.6.0.
      - **model 0.8.0** (2026-12-07 17:11Z) adds the opt-in `alignment` (#247).
        `"previous"`, the default, is every earlier release's drive; `"current"` reads a
        window's last row. A model saved with `"current"` loads under 0.7.0 and earlier
        without an error, as a `"previous"` model that predicts differently.
      - **juniper-recurrence 0.9.0** (2026-12-08 08:09Z) takes `alignment` on
        `POST /v1/train`, `POST /v1/crossval` and the `train` CLI, and reports it in every
        `diagnostics` block. It floors model `>=0.8.0,<0.9.0`,
        `juniper-service-core>=0.7.2,<0.8.0` and, under `[observability]`,
        `juniper-observability>=0.4.2`: the floors the R-OBS-SC-2 bullet above left to it.
      - **juniper-recurrence-client 0.4.0**, **model 0.8.1** and **juniper-recurrence
        0.9.1** (all 2026-12-21 03:41Z to 03:42Z). Client 0.4.0 sends `alignment` on
        `train` and `crossval` only when given; a service older than 0.9.0 drops it and
        fits `"previous"`. juniper-ml 0.11.7 (next bullet) lets `[recurrence]` resolve it.
        Model 0.8.1 fixes a 1-D `y` on the `ridge="gcv"` path, which `LMURegressor`, and so
        the service, never passes. App 0.9.1 changes only its README, and its
        `requires_dist` equals 0.9.0's.
      - The 0.9.1 image runs the same packages as 0.9.0's: its lock still pins model 0.8.0.
        juniper-deploy pins it since juniper-deploy#298 (2026-12-22); it pinned 0.9.0 from
        juniper-deploy#290 (2026-12-10).
    - **juniper-service-core 0.8.0** (PyPI 2026-12-21 07:25Z), a minor. It adds public API
      for juniper-cascor's move to the shared worker pool (`attach_worker_pool`'s
      `admission`, `endpoint` and `max_total_binary_size`, and
      `WorkerCoordinator.collect_round_results`), `WebSocketManager.promote_to_active`'s
      `replayed_through`, and `PendingTask.fast_reclaims` with
      `WorkerCoordinator.release_refused_result`. **No published consumer admits it**:
      juniper-cascor 0.14.0, juniper-canopy 0.10.0, juniper-data 0.18.0, juniper-recurrence
      0.9.1 and juniper-ml 0.11.7's `[tools]` all cap `<0.8.0`, so none of their installs
      resolves it.
"""

EDITS = [
    (
        "**Last Updated**: 2026-12-21\n",
        "**Last Updated**: 2026-12-22\n",
    ),
    (
        """    **What has moved since (re-probed against PyPI on 2026-11-15 UTC):**
    (The juniper-ml bullet alone was re-probed since, on 2026-12-21 UTC. Released after
    2026-11-15 and not yet written up here: juniper-observability 0.4.3 and 0.4.4
    (2026-11-27 and 11-30), juniper-recurrence-model 0.7.0, 0.8.0 and 0.8.1 (12-04, 12-07
    and 12-21), juniper-data 0.18.0 (12-07), juniper-recurrence 0.9.0 and 0.9.1 (12-08 and
    12-21) and juniper-recurrence-client 0.4.0 (12-21).)
""",
        """    **What has moved since (re-probed against PyPI on 2026-12-22 UTC):**
""",
    ),
    (
        META_BULLET,
        NEW_BULLETS + META_BULLET,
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

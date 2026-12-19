#!/usr/bin/env python
# ---------------------------------------------------------------------------
# Project     : Juniper
# Sub-Project : juniper-ml (ad-hoc)
# Application : canopy E2E validation arc
# Author      : Paul Calnon
# License     : MIT License
# Created     : 2026-10-25
# Status      : ad-hoc — one review round's correction pass; RETAINED as provenance (owner policy 2026-08-25)
# ---------------------------------------------------------------------------
"""Round 1's corrections to the canopy E2E ledger's Phase 16 (the port), replayable from the frozen commit ``3050eaec``.

Each substitution is an exact string that must occur exactly once in its file, both before the pass and at its own
turn, or the pass stops before writing anything. The lane that raised each change is named beside it (round 1's
reports: ``reports/e2e-canopy-2026-09-02/consensus/2026-10-24_validator_reports_phase16_port_round1.md``). Every
figure, quote and source line was re-derived by the orchestrator before use: Phase 12's text at ``3050eaec``; §5.6.1
of the selection design; canopy at ``afed03f0`` (the restart dialog's swap, baseline and Confirm, the manual's ``:235``,
the hunks of canopy#760 and #761), at ``v0.5.0`` to ``v0.9.0`` (the manual) and between ``25c5c887`` and ``bd001153``
(the lock); the failure-injection evidence; and canopy#514's containing tags. Run from the juniper-ml worktree root on a
tree whose files equal ``3050eaec``'s:

    python3 util/ad-hoc/2026-10-25_phase16_ledger_round1_corrections.py [--check]

``--check`` reports whether every substitution matches once, in order, and writes nothing.
"""

import argparse
import sys
from pathlib import Path

LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
H_R11 = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-10_canopy-phase12-round11-next.md"
H_R8 = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-10_canopy-phase12-round8-next.md"
H_1021 = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md"
H_PARENT = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md"
H_INDEX = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_INDEX_consolidated-development-paths.md"
EV_README = "reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md"
PR_DRAFT = "reports/e2e-canopy-2026-09-02/drafts/phase12_pr_body_draft.md"
PORT_README = "reports/e2e-canopy-2026-09-02/phase16-port/README.md"
NEW_HANDOFF = "HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md"

PORTED = (
    "> **PORTED 2026-10-23.** Never landed as written. Its Phase 12 is Phase 16 of\n"
    "> `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md` on `main` (the owner's ruling), and the\n"
    "> numbering moved: F-CANOPY-069 to -072 here are that ledger's F-CANOPY-070 to -073 (its F-CANOPY-069 is a different\n"
    "> finding, Phase 14), and items 27, 28 and 29 here are done (canopy 0.9.0), item 35 and item 36 there. Do not act on\n"
    f"> this file: do not run round 11, land this Phase 12, or create `docs/canopy-e2e-phase12` (juniper-ml#2263's head,\n"
    f"> merged 2026-10-19). Lane A continues from `{NEW_HANDOFF}`.\n"
)

SUBS = [
    # ==== Summary. Lane 16P-A, MINOR 10; Lanes 16P-B MAJOR 1, 16P-C M2: the phase main's handoff owed is Phase 17.
    (
        LEDGER,
        """it. This phase records what the 2026-10-10 work found that `main` lacks. Every claim is re-derived against
  `main`'s ledger (Phases 12–15) and canopy `main` `afed03f0`, under this phase's own consensus rounds. The owner
  ruled the port, and its number, on 2026-10-23.""",
        """it. This phase records what the 2026-10-10 work found that `main` lacks. Every claim is re-derived against
  `main`'s ledger (Phases 12–15) and canopy `main` `afed03f0`, under this phase's own consensus rounds; the renderer's
  lines (dash 4.2.0's) and the 2026-10-10 lanes' own re-runs are carried as recorded. The owner ruled the port, and
  its number, on 2026-10-23, so the phase `main`'s Lane A handoff owed as "Phase 16" (items 34 and 20) is Phase 17.""",
    ),
    # Lane 16P-B, MINOR 5; Lane 16P-A, NIT 8; Lane 16P-C, NIT: what differs between the merge and v0.9.0.
    (
        LEDGER,
        """  `src/` differs in two version strings only (`src/__init__.py`, `canopy_constants.py`'s fallback); `pyproject.toml`
  and `conf/requirements_ci.txt` differ in dependency pins. So the checks below ran the pacer, the feeders and the
  model-selection path that 0.9.0 ships. They did not run the wheel itself, or its lock's dash 4.4.1: every page
  ran dash 4.2.0.""",
        """  `src/` differs in two version strings only (`src/__init__.py`, `canopy_constants.py`'s fallback), and
  `juniper_canopy/__init__.py` holds a third. `pyproject.toml` (its version and dependency floors),
  `conf/requirements_ci.txt` (test tooling) and `requirements.lock` differ too: the lock moves 12 server-side pins,
  among them fastapi, starlette, pydantic, juniper-service-core, juniper-observability and juniper-data-client, and
  keeps dash at 4.4.1. CI workflows, `AGENTS.md` and the CHANGELOG differ; no asset or packaged data does. So the
  pacer and the feeders these checks exercised are the lines 0.9.0 ships, and so is the model-selection path
  F-CANOPY-072 and -073 read from the source (no check made a selection). They did not run the wheel itself, or its
  lock's dash 4.4.1: every page ran dash 4.2.0, served from `JuniperCanopy1`, whose stale editable install reported
  `version` `0.6.0`.""",
    ),
    # Lane 16P-A, NIT 4; Lanes 16P-A MINOR 7, 16P-B MAJOR 2: the Summary's selection findings.
    (
        LEDGER,
        """  - **F-CANOPY-072:** a model selection on a page whose metrics stream is live drops the Training Metrics view's
    history. P2 pending a drive.
  - **F-CANOPY-073:** on the pacer, a model selection made during a metrics fetch, on a page without a live stream,
    leaves that view empty for the rest of the stale bound. P2 pending a drive.""",
        """  - **F-CANOPY-072:** a successful model selection on a page whose metrics stream is live drops the Training Metrics
    view's history. P2 pending a drive.
  - **F-CANOPY-073:** on the pacer, a successful model selection made during a metrics fetch, on a page without a live
    stream, leaves that view empty for the rest of the stale bound. P2 pending a drive. It overturns Phase 12's reading
    of that path as one lost response.""",
    ),
    # Lane 16P-A, MINOR 9; Lane 16P-B, NIT 17: F-CANOPY-019 by the source; F-CANOPY-016 a re-count.
    (
        LEDGER,
        """- **Two Phase 1 findings no count had included.** F-CANOPY-016's header now parses, recorded FIXED by canopy#658 and
  canopy#670. F-CANOPY-019 had no header and gets one, as an open P1: its two arms stand at `afed03f0`.""",
        """- **Two Phase 1 findings no count had included.** F-CANOPY-016's header now parses, recorded FIXED by canopy#658 and
  canopy#670; it is F-CANOPY-048's defect, filed first, so the total's +1 is a re-count, not a new defect.
  F-CANOPY-019 had no header and gets one, as an open P1: by the source both arms stand at `afed03f0`, and neither has
  been driven since Phase 1's segment 10.""",
    ),
    # ==== Who, and from what. Lane 16P-C, m6; Lane 16P-A, NIT 10: census run 1's prediction.
    (
        LEDGER,
        """    holds each run's predicted outcome, written before the run;
  - thirteen instruments""",
        """    holds each run's predicted outcome, written before the run, except census run 1's (Instruments);
  - thirteen instruments""",
    ),
    # Lanes 16P-A NIT 1, 16P-B NIT 15, 16P-C NIT: the glob caught round 1's claim checks.
    (
        LEDGER,
        """    `util/ad-hoc/2026-10-10_phase12_r*_*.py`; and four review tools""",
        """    `util/ad-hoc/2026-10-10_phase12_r[0-9]*_*.py`; and four review tools""",
    ),
    # Lanes 16P-A MAJOR 1, 16P-B MAJOR 4, 16P-C M1: the banners; Lane 16P-C B1: the G5 rewrite.
    (
        LEDGER,
        """  This phase's PR lands all of it unchanged, apart from the banners on the two handoffs.""",
        """  This phase's PR lands all of it unchanged, with two recorded exceptions: dated banners on the two handoffs, the
  evidence README and the PR body draft, naming the numbering they use; and the home-directory path constants of 70
  of the archived probes, rewritten to derive from `Path.home()` for the turing bring-up's gate G5 (decision D12, in
  pre-commit and CI since 2026-10-20) by `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py`, whose
  `--reverse` prints each probe as the lane ran it (Instruments).""",
    ),
    # Lane 16P-C, NIT: the mapping table's lead-in.
    (
        LEDGER,
        """- **The local names, mapped.** The 2026-10-10 records keep their own numbering, and this phase cites them by it:""",
        """- **The local names, mapped.** The 2026-10-10 records keep their own numbering. This phase uses the ledger's, and
  gives an old number only where it quotes or cites those records:""",
    ),
    # Lane 16P-A, MINOR 1 (with Lane 16P-C, m1): the relocator's dropped references; Lanes 16P-A MINOR 2, 16P-B NIT 13,
    # 16P-C m3: canopy#762 never touched the manual.
    (
        LEDGER,
        """  - **canopy source:** every canopy line the 2026-10-10 text cites for current behaviour was mapped to `afed03f0`
    through the diff from `25c5c887` by `util/ad-hoc/2026-10-23_phase16_canopy_line_relocator.py`
    (`reports/e2e-canopy-2026-09-02/phase16-port/`).
    - Of 121 references, 60 are unchanged, 41 moved and 20 were read at another commit or in the renderer, and none
      lies in a changed hunk. Its file attribution is heuristic, so a reference read at the parent or at a tag was
      checked by hand.
    - `dashboard_manager.py`'s cited sites moved by +2 to +16 lines (canopy#760, #761), and the manual's by +4 past
      line 500 (canopy#761, #762).""",
        """  - **canopy source:** the canopy lines the 2026-10-10 text cites were mapped to `afed03f0` through the diff from
    `25c5c887` by `util/ad-hoc/2026-10-23_phase16_canopy_line_relocator.py` (`reports/e2e-canopy-2026-09-02/phase16-port/`).
    - The relocator emits 133 rows for canopy line references: 41 MOVED, 60 UNCHANGED, 20 SKIPPED (read at another
      revision, or the renderer's) and 12 NOFILE (a bare reference whose paragraph names no file before it); 15 more
      rows are the legs' and the trio's ports. Its first version wrote no row for a NOFILE reference (round 1, Lane
      16P-A).
    - Its file attribution is heuristic, so the rows were read by hand. By that reading the 133 are 99 at the merge
      (37 moved, 62 unchanged), 19 read at another commit or tag, and 15 in the renderer (round 1, Lane 16P-A), and
      none lies in a changed hunk.
    - `dashboard_manager.py`'s cited sites moved by +2 to +16 lines (canopy#760, #761), and the manual's by +4 past
      line 500 (canopy#761).""",
    ),
    # ==== The live checks. Lane 16P-A, NIT 12: two runs fell outside 06:01-07:38.
    (
        LEDGER,
        """All ran on 2026-10-10 between 06:01 and 07:38 CDT on the Linux host (16 cores).""",
        """The merge's checks ran on 2026-10-10 between 06:01 and 07:38 CDT on the Linux host (16 cores); the two runs the
review added ran at 08:32–09:04 (below).""",
    ),
    # Lane 16P-C, NIT; Lane 16P-A, MINOR 8: name the 2026-09-23 drive.
    (
        LEDGER,
        """  on the demo legs). It imports the 2026-09-23 drive's procedure and verdict rule, with Chromium's network latency
  emulation set at 2,500 ms before the first navigation.""",
        """  on the demo legs). It imports the procedure and verdict rule of Phase 9's 2026-09-23 drive
  (`util/ad-hoc/2026-09-23_f055_f025_allow_arm_demo_drive.py`), with Chromium's network latency emulation set at
  2,500 ms before the first navigation.""",
    ),
    # Lanes 16P-A MINOR 4, 16P-B MINOR 6: 0.9.0 under dash 4.x; releases before 0.7.0.
    (
        LEDGER,
        """    - 0.9.0, whose `dashboard_manager.py` is the merge's, does not, for round trips under the stale bound.""",
        """    - 0.9.0, whose `dashboard_manager.py` is the merge's, does not, for round trips under the stale bound and under
      dash 4.x: 0.9.0's floor, `dash>=3.0.0`, admits dash 3.x, under which canopy was inert until canopy#760
      (F-CANOPY-069). Releases before 0.7.0 never enable the switch at all (F-CANOPY-025's own gate defect).""",
    ),
    # ==== The cost. Lane 16P-C, M4: the merge's non-OK gaps are 31.1-37.1 s.
    (
        LEDGER,
        """  - **Non-OK reply:** the merge waits 30–37 s where the parent retried in 1–4 s, about ten times as long on the""",
        """  - **Non-OK reply:** the merge waits 31–37 s where the parent retried in 1–4 s, about ten times as long on the""",
    ),
    # ==== F-CANOPY-070. Lane 16P-B, MINOR 12: item 36 removes the P1 branch's sentence.
    (
        LEDGER,
        """  - **What is owed.** Item 35 owes the drive of both harms.""",
        """  - **What is owed.** Item 35 owes the drive of both harms. Item 36's correction of the manual's `:173-176` would remove
    the sentence the first harm's P1 branch rests on, so drive the bar harm first, or rate it afterwards on the
    contract and item 3 alone.""",
    ),
    # Lane 16P-B, MAJOR 2 (second half): Phase 12 recorded this cost beside the fix.
    (
        LEDGER,
        """  - **Why it is filed rather than recorded beside the fix.** canopy#613's cost and F-CANOPY-055's first fix were
    recorded beside their fixes. This one is filed because it is slower than the code it replaced on a non-OK reply,
    where those fixes replaced lanes that applied nothing on the pages they were measured on.""",
        """  - **Why it is filed rather than recorded beside the fix.** canopy#613's cost and F-CANOPY-055's first fix were
    recorded beside their fixes, and Phase 12 recorded this cost beside canopy#731 (its Summary), unmeasured. It is
    filed now that it is measured, because it is slower than the code it replaced on a non-OK reply, where those
    fixes replaced lanes that applied nothing on the pages they were measured on. Phase 12's "recovered from a network
    failure by the watchdog's 30 s" for `main` was 7.1–40.5 s on the parent, the watchdog's clock having started
    before the failure (The cost).""",
    ),
    # ==== F-CANOPY-071. Lane 16P-C, NIT: the two latency quotes differ.
    (
        LEDGER,
        """  - **The latency.** The manual and the demo quick start claim "<100ms latency" for WebSocket updates
    (`docs/USER_MANUAL.md:39`, `:1449`; `docs/demo/DEMO_MODE_QUICK_START.md:59`).""",
        """  - **The latency.** The manual and the demo quick start claim "<100ms latency" for WebSocket updates
    (`docs/USER_MANUAL.md:39`; `docs/demo/DEMO_MODE_QUICK_START.md:59`), and the manual "<100ms for metric updates"
    (`:1449`).""",
    ),
    # Lanes 16P-B MINOR 8, 16P-A MINOR 6; Lane 16P-B NIT 14: Phase 13 states no "manual rule".
    (
        LEDGER,
        """- **Phase 13's reading.** Phase 13's manual sweep read § Status Indicators and § Update Intervals (`:155-176`) for
  F-CANOPY-049's reach and filed nothing on them. Its manual rule files a finding only if a wrong sentence ships
  unfixed, and these have shipped in every release since 0.7.0.""",
        """- **Phase 13's reading.** Phase 13's manual sweep read § Status Indicators and § Update Intervals (`:155-176`) for
  F-CANOPY-049's reach and filed nothing on them: it re-rated open findings and filed none. By its reach rule ("the
  manual states, as the product's behaviour, the thing the finding measured to be otherwise") these sentences are
  reached here. Its five P1s were all code that was itself wrong, which plan §11 excepts from drift; this code is not
  wrong, so §11 rates it (Rating, below). The sentences have shipped in every release since at least 0.5.0.""",
    ),
    (
        LEDGER,
        """- **Rating: P2.**
  - **The rule.** Plan §11 makes the code the truth, and a manual that differs from it is drift: P2, unless it would
    mislead an operator into a destructive action, which a cadence or a dot's colour does not.""",
        """- **Rating: P2.**
  - **The rule.** Plan §11 (`notes/JUNIPER_2026-08-08_JUNIPER-CANOPY_E2E-FRONTEND-VALIDATION-PLAN.md`): "code is truth.
    A control that behaves differently from the manual is a *documentation* finding unless the code behaviour is
    itself wrong", and drift is P2 unless it would mislead an operator into a destructive action, which a cadence or
    a dot's colour does not. The cadence is canopy#731's self-clocked design, which the owner's contract leaves
    without a freshness guarantee during a run, and the dot is coloured by latency by design, so neither code is
    wrong.""",
    ),
    # Lane 16P-A, NIT 3.
    (
        LEDGER,
        """  - **The contrast.** F-CANOPY-070 is rated as a behaviour instead: a hold canopy#731 introduced, which the owner has
    not accepted.""",
        """  - **The contrast.** F-CANOPY-070 is rated as a behaviour instead, pending a drive: a hold canopy#731 introduced,
    which the owner has not accepted.""",
    ),
    # ==== Two Phase 1 findings. Lane 16P-B, NIT 17.
    (
        LEDGER,
        """  - **The header now parses, as FIXED** by canopy#658 and canopy#670, keeping the P1 it was filed with (F-CANOPY-048
    rated the same defect P2).""",
        """  - **The header now parses, as FIXED** by canopy#658 and canopy#670, keeping the P1 it was filed with (F-CANOPY-048
    rated the same defect P2). It is F-CANOPY-048's defect, filed first, so it adds one to the total as a re-count, not
    as a new defect.""",
    ),
    # Lane 16P-A, NIT 9 (canopy#761's hunks moved the sites too); Lane 16P-B, MINOR 9 (the manual check).
    (
        LEDGER,
        """    - These are the lines the 10-10 review read at `25c5c887` (`:6404-6412`, `:6590-6635`, `:6855`), moved by
      canopy#760's hunks between them and unchanged in content. canopy#760 rewrote the restart flow's progress alerts
      (F-CANOPY-069, Phase 15), not its dataset logic.""",
        """    - These are the lines the 10-10 review read at `25c5c887` (`:6404-6412`, `:6590-6635`, `:6855`), moved by
      canopy#760's and canopy#761's hunks and unchanged in content. canopy#760 rewrote the restart flow's progress
      alerts (F-CANOPY-069, Phase 15), not its dataset logic.
    - **Checked against canopy's manual**, as Phase 13 checked every open finding: step 5 of "A wider dataset needs
      Start fresh" says Confirm "starts on the staged dataset" (`docs/USER_MANUAL.md:235` at `afed03f0`), which the
      second arm breaks, so the P1 stands on the manual too.""",
    ),
    # ==== What this phase adds. Lanes 16P-A NIT 2, 16P-C NIT: nine calendar days.
    (
        LEDGER,
        """Runs on the merge had been made eight days before it was written,""",
        """Runs on the merge had been made nine days before it was written,""",
    ),
    # Lanes 16P-B MINOR 7, 16P-A MINOR 5: the stream was read live on separate pages.
    (
        LEDGER,
        """- **The limit "a run that trained."** The demo legs trained, with their metrics stream live, under three of the
  checks: the census, the full-history cadence and the allow arm. cascor training has still not been run (item 35).""",
        """- **The limit "a run that trained."** The demo legs trained under three of the checks: the census, the full-history
  cadence and the allow arm. Their metrics stream was read live on a fresh page on each leg (07:11–07:12), not on
  those checks' pages. cascor training has still not been run (item 35).""",
    ),
    # Lane 16P-B, MAJOR 2; Lane 16P-A, MINOR 7: the two dispositions this phase reverses; Lane 16P-B, NIT 16.
    (
        LEDGER,
        """- **F-CANOPY-058 on the parent, the same day.** Phase 12's control row for that mechanism is Phase 11's `main` census.""",
        """- **"Two paths still re-request a feeder, each costing at most one response and no chain … Neither is filed as a
  finding: one lost response, replaced by the initial call's own answer, with no chain"** ("The design, as merged").
  For the first path, the renderer's initial call when a live/one-shot model switch rebuilds the tab container, the
  source says otherwise on the pacer: while a metrics request is unacknowledged the call is dropped as the pacer
  answers `no_update` (`dash_renderer.dev.js:3113-3136`, dash 4.2.0), so a selection made during a fetch costs the
  rest of the stale bound, with the Training Metrics view empty until then on a page without a live stream. That is
  F-CANOPY-073, read from the source and pending item 35's drive. The second path, a pacer write during that call, is
  not re-examined.
- **The cost** (Summary), recorded beside the fix and not filed, is filed as F-CANOPY-070 on its measurement. Its
  "recovered from a network failure by the watchdog's 30 s" for `main` was 7.1–40.5 s on the parent, the watchdog's
  clock having started before the failure (The cost).
- **F-CANOPY-058 on the parent, the same day.** Phase 12's control for that mechanism is Phase 11's `main` census
  ("against 29 of 611 on `main` in Phase 11").""",
    ),
    # ==== The statuses. Lanes 16P-A MINOR 4, 16P-B MINOR 6.
    (
        LEDGER,
        """  fails, and driven failing on the parent, whose feeder 0.8.1 and earlier ship.""",
        """  fails, and driven failing on the parent, whose status-bar feeder canopy 0.7.0 to 0.8.1 ship.""",
    ),
    # ==== Instruments. Lane 16P-C, NIT: the full path.
    (
        LEDGER,
        """  - On the branch's four runs it reproduces `…/pacer-live/README.md`: 912 answered, 0 evicted, 845 in the scored
    windows.""",
        """  - On the branch's four runs it reproduces `reports/e2e-canopy-2026-09-02/pacer-live/README.md`: 912 answered, 0
    evicted, 845 in the scored windows.""",
    ),
    # The new tools, the G5 decision (Lane 16P-C, B1), and a "What this phase cannot support" section (Lane 16P-C, m5).
    (
        LEDGER,
        """- **New in this phase:** `util/ad-hoc/2026-10-23_phase16_canopy_line_relocator.py`, with nine known answers for its
  hunk arithmetic under `--self-test`. Its output and the zero-context diff it read are in
  `reports/e2e-canopy-2026-09-02/phase16-port/`.""",
        """- **New in this phase:**
  - `util/ad-hoc/2026-10-23_phase16_canopy_line_relocator.py`, with ten known answers under `--self-test`: nine for its
    hunk arithmetic and one for its scan. Round 1 (Lane 16P-A) found the scan writing no row for a bare reference
    whose paragraph names no file; such a row now reads NOFILE, and a bare service port PORT. Its output and the
    zero-context diff it read are in `reports/e2e-canopy-2026-09-02/phase16-port/`.
  - `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py`, which rewrote the 77 home-directory path
    assignments in 70 archived 2026-10-10 probes to derive from `Path.home()`, for gate G5 (decision D12;
    `util/home_path_literal_check.py`). On this host every rewritten constant keeps its value, and `--reverse` prints
    a probe as the lane ran it; `--self-test` checks both forms, the added import, a refusal and the round trip.
    Round 1 (Lane 16P-C) offered baselining the 70 files instead, which keeps them byte-identical, as the gate's
    baseline keeps Phases 10 and 11's probes. It was not taken: those were on `main` when the gate landed and these
    were not, so baselining them would raise the bound for new files, where D12 rewrites them.
  - `util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py`, which copies a round's lane probes out of tmpfs, leaving
    out by git blob id every copy of a juniper-ml or canopy file, and
    `util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py`, which fixes the CodeQL alerts the prescreen predicts on
    them by rule (an `open()` closed through a `with` helper, an unused import dropped, an unread global renamed),
    refusing to write unless every touched file compiles and the prescreen is then silent.

### What this phase cannot support

- **A renderer, a browser or an install other than the legs'.** Every page was headless Chromium on dash 4.2.0.
  Nothing ran on dash 4.4.1, which canopy's lock ships, and no other browser was used. The canopy 0.9.0 wheel was not
  run: the legs served its source from `JuniperCanopy1`, whose stale editable install reported `version` `0.6.0`. The
  trio's canopy `:8051` has not been restarted on 0.9.0 (O13).
- **cascor training.** Only demo training ran.
- **A trigger fired and scored mid-request on a live leg** (item 25). T-apply tested no mid-request release.
- **A history that grows while the stream is stale or the view is full**, the only state in which F-CANOPY-058's loss
  shows.
- **A page whose round trips stay above the stale bound.** By the source, no answer applies there (item 35).
- **A model selection.** No check made one. F-CANOPY-072 and -073 are read from the source.
- **F-CANOPY-070's two harms.** Both are from the source. The measured hold came on legs where the parent's bar
  applied nothing.
- **The first applied answer after a failure.** The failures were routed in the browser, and no leg was stopped. The
  route adds 12–686 ms to each request it holds, and the answer is bracketed between the stale re-issue (30.1–37.1 s)
  and the next tick (34.9–42.0 s), not measured.
- **A concurrent control.** The parent's census on the trio's legs ran an hour after the merge's second run, under a
  higher load.
- **canopy#731's own effect on the full views' period.** There was one window per leg, run one after the other, so
  this does not separate it from the page's.
- **The allow arm beyond its window.** ALLOW LANDS is a 90-second result on a page whose round trips were still
  rising; the 31.7 s between the bar applying and the button enabling is not explained; nothing was clicked through.
- **F-CANOPY-019 as it behaves.** Both arms are read from the source at `afed03f0`; neither has been driven since
  Phase 1's segment 10.
- **F-CANOPY-016's fix, re-driven.** Its disposition rests on the records of Phases 7 and 8.""",
    ),
    # ==== Consensus record: round 1.
    (
        LEDGER,
        """- **Round 1 of this phase:** _to be recorded by its pass._""",
        """- **Round 1** (2026-10-24): three lanes on the frozen local commit `3050eaec`, briefed separately with different
  entry points (`reports/e2e-canopy-2026-09-02/drafts/lane16P_common_brief.md` and
  `lane16P{A,B,C}_phase16_port_brief.md`). The reports, verbatim, are in
  `reports/e2e-canopy-2026-09-02/consensus/2026-10-24_validator_reports_phase16_port_round1.md`.
  - **Lane 16P-A** (replay and re-derivation): SOUND-WITH-FIXES, two MAJORs and ten MINORs. Every measurement and
    count re-derived; of the 220 numeric tokens in the phase and its edits, 210 trace to the port source and 10 to
    `main`'s ledger; the renumbering is clean.
  - **Lane 16P-B** (adversarial, on what the port adds and how it fits `main`): SOUND-WITH-FIXES, four MAJORs and eight
    MINORs. Every mechanism re-read at `afed03f0` holds, and its reading of the ratings against Phase 13's practice
    leaves every disposition as written.
  - **Lane 16P-C** (records, consistency, conventions and hygiene): SOUND-WITH-FIXES, one BLOCKER, four MAJORs and six
    MINORs. The 289 restored paths are blob-identical to `1c38266a`; the records reproduce byte for byte; gitleaks and
    the prescreen find nothing.
  - Their own probes are archived as `util/ad-hoc/2026-10-24_phase16_r1_{a,b,c}_*.py` (55 files: 26, 7 and 22) by
    `util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py --round 1`, which left out 2,250 copies, and the 45 CodeQL
    alerts the prescreen predicted on them are fixed by `util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py --round
    r1`.
  - **What round 1 changed** (`util/ad-hoc/2026-10-25_phase16_ledger_round1_corrections.py`; each re-derived by the
    orchestrator before it was applied):
    - the handoff chain: `main`'s Lane A handoff owed "Phase 16" for items 34 and 20, which is now Phase 17, with a
      dated note on `HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md`, O18 in the owner batch
      of `HANDOFF_2026-10-03_canopy-consolidated.md`, the P2 row of
      `HANDOFF_2026-10-03_INDEX_consolidated-development-paths.md` and this phase's Still owed (Lanes 16P-A, 16P-B and
      16P-C);
    - two Phase 12 dispositions this phase reverses, now stated: the model-switch initial call (F-CANOPY-073) and the
      cost recorded unfiled (F-CANOPY-070) (Lane 16P-B, with Lane 16P-A);
    - item 37: the owner's point-4 ruling rests on "Confirm re-stages exactly what the modal displays", which the
      source at `afed03f0` breaks for the swap too (Lane 16P-B);
    - banners on the two 2026-10-10 handoffs, the evidence README and the PR body draft (Lanes 16P-A, 16P-B and 16P-C);
    - the G5 gate: the 70 probes rewritten, and baselining declined (Lane 16P-C's BLOCKER; the rewrite was made before
      the lane reported);
    - the relocator's dropped references and its tallies (Lane 16P-A, with Lane 16P-C);
    - "0.7.0 to 0.8.1" where the text said "0.8.1 and earlier", and 0.9.0's clause limited to dash 4.x (Lanes 16P-A
      and 16P-B); the non-OK wait, 31–37 s, not 30–37 s (Lane 16P-C); plan §11's clause and Phase 13's reach rule in
      F-CANOPY-071's rating (Lanes 16P-A and 16P-B); F-CANOPY-019 checked against the manual (Lane 16P-B); items 27,
      28, 29, 35 and 36 (all three lanes); a "What this phase cannot support" section (Lane 16P-C); and wording.
    - Not taken: Lane 16P-C's option (a), baselining the 70 probes (Instruments), and Lane 16P-B's alternative readings
      of the ratings, which its own analysis leaves as written.
  - **Round 1 changed owed actions** (the handoff chain, item 37, items 27–29 and 35–36), so §4 of the consensus
    procedure requires round 2.""",
    ),
    # ==== Matrix effect and counts. Lane 16P-C, NIT; Lane 16P-B, NIT 17.
    (
        LEDGER,
        """    P1. Every earlier count left out F-CANOPY-019, an open finding throughout, and F-CANOPY-016, an open P1 until
    canopy#658 and a fix after it.""",
        """    P1. Every earlier count left out F-CANOPY-019, an open finding throughout, and F-CANOPY-016, an open P1 until
    canopy#658 and canopy#670 fixed it, a re-count of F-CANOPY-048's defect.""",
    ),
    # Lane 16P-B, MAJOR 1(b); Lane 16P-A, MAJOR 2.
    (
        LEDGER,
        """    if a shipped CHANGELOG or design-plan promise counts as documented (O17's first limb). canopy#763 fixed it on
    2026-10-21, and Phase 17 records that.""",
        """    if a shipped CHANGELOG or design-plan promise counts as documented (O17's first limb). canopy#763 (`e30010c9`,
    2026-10-21) is its fix, verified live on turing that day (juniper-ml#2308,
    `reports/e2e-canopy-2026-09-02/item20-turing/`). Phase 17 records it; with it FIXED, the triage reads
    86 / 65 / 1 / 2 / 18, 4 open P1.""",
    ),
    (
        LEDGER,
        """  - F-CANOPY-065 (fixed in code; Phase 17);""",
        """  - F-CANOPY-065 (item 20: fixed by canopy#763 and verified live, juniper-ml#2308; Phase 17 records it; P1 only by
    O17's first limb);""",
    ),
    (
        LEDGER,
        """  trips under the stale bound. It was driven failing on the parent, whose feeder canopy 0.8.1 and earlier ship.""",
        """  trips under the stale bound. It was driven failing on the parent, whose status-bar feeder canopy 0.7.0 to 0.8.1
  ship.""",
    ),
    # ==== Still owed. Lanes 16P-B MAJOR 1(a), 16P-C M2.
    (
        LEDGER,
        """Phase 15's list stands, items 0 to 34, with these changes:

- **Item 3**""",
        """Phase 15's list stands, items 0 to 34, with these changes. Items 34 and 20 are done in canopy since Phase 15, and
juniper-ml#2308 records them (`HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md`): item 34 by
canopy#762 (`11e8de90`), item 20 by canopy#763 (`e30010c9`, F-CANOPY-065), verified live on turing
(`reports/e2e-canopy-2026-09-02/item20-turing/`). That handoff owed their record as "Phase 16"; this phase took the
number (the owner, 2026-10-23), so they are Phase 17's to record. After this phase the triage prints
86 / 64 / 1 / 2 / 19 (open P1 5, open P2 14).

- **Item 3**""",
    ),
    # Lanes 16P-A MAJOR 2, 16P-C M3: O18 is defined in the owner batch.
    (
        LEDGER,
        """    36). O18 asks this with F-CANOPY-070's ACCEPT.""",
        """    36). O18, added to the owner batch in `HANDOFF_2026-10-03_canopy-consolidated.md`, asks this with
    F-CANOPY-070's ACCEPT.""",
    ),
    # Lane 16P-B, MINOR 10; Lane 16P-A, NIT 11: item 27 needs no latency emulation.
    (
        LEDGER,
        """  - **What stays.** Phase 15's extension stays: on a leg serving canopy `main`, click the enabled switch, Accept, and
    read `live-switch-progress-alert`, and drive the restart confirm likewise. A demo leg whose round trips are under
    1 s still serves it, both commits being able to reach the paced bar there.""",
        """  - **What stays.** Phase 15's extension stays: on a leg serving canopy `main` (`aeeaf29b` or later), click the enabled
    switch, Accept, and read `live-switch-progress-alert`, and drive the restart confirm likewise (item 37's dialog).
    It needs no latency emulation: on a fast demo leg canopy `main`'s paced bar enables the switch, which is all the
    click-through needs.""",
    ),
    # Lane 16P-B, MINOR 10: item 28's venues are met; its first applied answer is bracketed, not measured.
    (
        LEDGER,
        """  - **Still owed:**
    - the leg-stop recipe (stop the leg for 10 s with a page open, against the stale bound), which a failure of every
      request tests and a routed one does not;
    - the same checks on the trio's canopy once restarted on 0.9.0 (O13), or on a leg serving the 0.9.0 wheel and its
      dash 4.4.1.""",
        """  - **Not measured:** the lane's wait before its first applied answer, which item 28 asks for. The routed failures
    bracket it between the stale re-issue (30.1–37.1 s) and the next tick (34.9–42.0 s).
  - **Still owed:** the leg-stop recipe (stop the leg for 10 s with a page open, against the stale bound), which a
    failure of every request tests and a routed one does not, with the first applied answer timed. Item 28's venue,
    "any leg serving the merged tree", is met; a run on the trio's canopy once restarted on 0.9.0 (O13), or under dash
    4.4.1, adds a renderer, which item 35 owes.""",
    ),
    # Lane 16P-C, NIT and M1; Lane 16P-A, MAJOR 1: item 29's worktree is gone; the local branch.
    (
        LEDGER,
        """- **Item 29**, on the Linux host, also covers:""",
        """- **Item 29**, on the Linux host. Its canopy worktree
  `juniper-canopy--fix--f055-f058-f068-request-ack-pacer--20261008-1713--3029d07d` is already gone from disk and from
  `git worktree list` (2026-10-24), with no record of who removed it; its juniper-ml worktree `agile-napping-popcorn`
  remains. It also covers:""",
    ),
    (
        LEDGER,
        """  - this phase's juniper-ml worktree `distributed-giggling-clarke`, after the merge, keeping the local provenance
    branch.""",
        """  - this phase's juniper-ml worktree `distributed-giggling-clarke`, after the merge, keeping the local provenance
    branch;
  - the local branch `docs/canopy-e2e-phase12`, at `1c38266a` like the provenance branch, and named like juniper-ml#2263's
    head.""",
    ),
    # Lane 16P-B, MINOR 11: item 35's legs on dash 4.x; what a slow-page positive does.
    (
        LEDGER,
        """    asked: the merge and its parent, or `main` and a pre-#731 tree.""",
        """    asked: the merge and its parent, or `main` and a pre-#731 tree, every leg on dash 4.x (a pre-#731 tree's floor,
    `dash>=3.0.0`, admits dash 3.x, under which canopy is inert: F-CANOPY-069).""",
    ),
    (
        LEDGER,
        """      apply nothing (F-CANOPY-055's and F-CANOPY-058's Phase 16 Status).""",
        """      apply nothing (F-CANOPY-055's and F-CANOPY-058's Phase 16 Status). By Phase 12's rule, a response evicted or a
      lane stalled by the mechanism an entry describes reopens that entry; anything else found there is a new finding.""",
    ),
    # Lane 16P-B, NITs 18 and 19: what shipped in 0.9.0; Phase 9's item 13 beside it.
    (
        LEDGER,
        """36. **canopy's text owed by the pacer's measurements** (the 10-10 records' item 29). These shipped in canopy 0.9.0, so
    each correction belongs in the next release, its CHANGELOG correcting the `[0.9.0]` entry.""",
        """36. **canopy's text owed by the pacer's measurements** (the 10-10 records' item 29). canopy#731's texts shipped in
    canopy 0.9.0, so their corrections belong in the next release, its CHANGELOG correcting the `[0.9.0]` entry; the
    manual's sentences are older (every release since at least 0.5.0). Phase 9's item 13 owes a neighbouring correction
    of the manual, its stale refresh-rate configuration.""",
    ),
    # Lane 16P-B, MAJOR 3: point 4's premise, which the source breaks for the swap too.
    (
        LEDGER,
        """    - **Read first:** §5.6.1 of `notes/JUNIPER_2026-06-17_JUNIPER-CANOPY_MODEL-DATASET-SELECTION-DESIGN.md`. Its point
      4 (2026-09-22) deliberately kept this dialog's dataset fallback, a neighbouring rule its code comment says not
      to "reconcile" without reading.""",
        """    - **Read first:** §5.6.1 of `notes/JUNIPER_2026-06-17_JUNIPER-CANOPY_MODEL-DATASET-SELECTION-DESIGN.md`. Its point
      4 (owner ruling, 2026-09-22) kept the dialog's swap of a stranded dataset because "Confirm re-stages exactly what
      the modal displays". That is the property this finding breaks, and by the source at `afed03f0` it fails for the
      swap too: the Confirm-time baseline is copied after the swap (`dashboard_manager.py:6639-6643`), so an untouched
      Confirm re-stages nothing (`:6864`) and the restart starts the staged dataset (`:6881-6882`). A fix must take
      that baseline from what an untouched Confirm would apply; an owner ruling that accepts this finding withdraws
      point 4's stated reason, so both go to the owner together (O18). The code comment above the swap says not to
      "reconcile" the two sites without reading point 4. Not driven.""",
    ),
    # ==== The edits outside Phase 16. E1: Lane 16P-C, NIT (prose after the header's closing **).
    (
        LEDGER,
        """header made parseable in Phase 16).** Filed with "(new, P1)" before its dash, this header escaped `e2e_finding_triage.py` until Phase 16, so every count before it left the finding out (Phase 16, "Two Phase 1 findings no count had included"). F-CANOPY-048 met the same controls again on 2026-09-08, and Phase 7 located the mechanism, a two-callback cycle that holds `update_replay_ui` and the controls' callback in `requested`, which is this finding's zero requests; canopy#658 merged the two, and Phase 7's live check found every control reaching the wire and M-METRICS-11, -12, -14, -15, -16 and -18 passing. Play advanced only once canopy#670 fixed F-CANOPY-054, M-METRICS-13 passing in Phase 8. F-CANOPY-048 rated the same defect P2; this entry keeps the P1 it was filed with. The evidence is on""",
        """header made parseable in Phase 16).**
Filed with "(new, P1)" before its dash, this header escaped `e2e_finding_triage.py` until Phase 16, so every count
before it left the finding out (Phase 16, "Two Phase 1 findings no count had included"); it is F-CANOPY-048's defect,
filed first, so counting it is a re-count. F-CANOPY-048 met the same controls again on 2026-09-08, and Phase 7 located
the mechanism, a two-callback cycle that holds `update_replay_ui` and the controls' callback in `requested`, which is
this finding's zero requests; canopy#658 merged the two, and Phase 7's live check found every control reaching the wire
and M-METRICS-11, -12, -14, -15, -16 and -18 passing. Play advanced only once canopy#670 fixed F-CANOPY-054,
M-METRICS-13 passing in Phase 8. F-CANOPY-048 rated the same defect P2; this entry keeps the P1 it was filed with. The
evidence is on""",
    ),
    # E2: Lane 16P-C, NIT (prose after the header); Lane 16P-B, MINOR 9 (the manual check).
    (
        LEDGER,
        """having had none, so no count before it included it; OPEN).** By the source at canopy `main` `afed03f0` both arms stand: the dialog still seeds its dataset fields and its Confirm-time baseline from the sidebar's fields (`src/frontend/dashboard_manager.py:6420-6428`, `:6599-6644`), and Confirm still re-stages only when a field differs from that baseline (`:6864`), the lines the 10-10 review read at `25c5c887` (`:6404-6412`, `:6590-6635`, `:6855`), moved and unchanged. Not driven since segment 10. Its disposition is item 37 (Phase 16).""",
        """having had none, so no count before it included it; OPEN).**
By the source at canopy `main` `afed03f0` both arms stand: the dialog still seeds its dataset fields and its
Confirm-time baseline from the sidebar's fields (`src/frontend/dashboard_manager.py:6420-6428`, `:6599-6644`), and
Confirm still re-stages only when a field differs from that baseline (`:6864`), the lines the 10-10 review read at
`25c5c887` (`:6404-6412`, `:6590-6635`, `:6855`), moved and unchanged. Checked against canopy's manual as Phase 13
checked every open finding: Confirm "starts on the staged dataset" (`docs/USER_MANUAL.md:235` at `afed03f0`), which the
second arm breaks, so the P1 stands on the manual. Not driven since segment 10. Its disposition is item 37 (Phase 16).""",
    ),
    # E3: Lanes 16P-C NIT, 16P-A MINOR 8 (the drive's name), 16P-A MINOR 4 and 16P-B MINOR 6 (0.7.0 to 0.8.1; dash 4.x);
    # wrapped.
    (
        LEDGER,
        """**Phase 16 (2026-10-23): the allow arm on canopy#731's pacer, where the old lane fails.** On 2026-10-10, on demo legs of canopy#731's merge `25c5c887` and its parent `4f69524b`, under 2,500 ms of emulated network latency (`util/ad-hoc/2026-10-10_pacer_allow_arm_latency_drive.py`, which imports this entry's 2026-09-23 procedure and verdict rule): the merge ALLOW LANDS (the switch enabled 35.0 s into the window and at 54 of its 84 samples, through the window's end), DENY RETURNS (disabled again 10.5 s after the stop) and BAR APPLIES; the parent ALLOW NEVER (disabled at all 85 samples while the run was live and the flag on) and BAR FROZEN. No status-bar round trip was under the old 1 s tick, which is why the parent cannot land there. So on a page that slow canopy 0.8.1 and earlier, whose status-bar feeder is the parent's, leave the switch disabled, and 0.9.0, whose `dashboard_manager.py` is the merge's, does not, for round trips under the pacer's stale bound (Phase 16, "F-CANOPY-055's census, and F-CANOPY-025's allow arm"). The drive does not click the enabled switch, which Phase 15's extension of item 27 asks for.""",
        """**Phase 16 (2026-10-23): the allow arm on canopy#731's pacer, where the old lane fails.** On 2026-10-10, on demo
legs of canopy#731's merge `25c5c887` and its parent `4f69524b`, under 2,500 ms of emulated network latency
(`util/ad-hoc/2026-10-10_pacer_allow_arm_latency_drive.py`, which imports the procedure and verdict rule of Phase 9's
2026-09-23 drive, `util/ad-hoc/2026-09-23_f055_f025_allow_arm_demo_drive.py`): the merge ALLOW LANDS (the switch
enabled 35.0 s into the window and at 54 of its 84 samples, through the window's end), DENY RETURNS (disabled again
10.5 s after the stop) and BAR APPLIES; the parent ALLOW NEVER (disabled at all 85 samples while the run was live and
the flag on) and BAR FROZEN. No status-bar round trip was under the old 1 s tick, which is why the parent cannot land
there. So on a page that slow canopy 0.7.0 to 0.8.1, whose status-bar feeder is the parent's, leave the switch
disabled (releases before 0.7.0 never enable it, by this entry's own gate defect), and 0.9.0, whose
`dashboard_manager.py` is the merge's, does not, for round trips under the pacer's stale bound and under dash 4.x
(F-CANOPY-069) (Phase 16, "F-CANOPY-055's census, and F-CANOPY-025's allow arm"). The drive does not click the
enabled switch, which Phase 15's extension of item 27 asks for.""",
    ),
    # E4: Lanes 16P-A NIT 5, 16P-C NIT: the abort and the 500 paired.
    (
        LEDGER,
        """  F-CANOPY-070: a request that fails outside the feeder's `try` holds the bar for the page's stale bound, 36.9 s and
  37.1 s to the next request on the merge's page and 41.8 s and 42.0 s to the next tick, where the parent retried on
  its next tick.""",
        """  F-CANOPY-070: a request that fails outside the feeder's `try` holds the bar for the page's stale bound, 36.9 s (an
  abort) and 37.1 s (a 500) to the next request on the merge's page, and 42.0 s and 41.8 s to the next tick, where the
  parent retried on its next tick.""",
    ),
    # E5: Lane 16P-A, MINOR 3: the regression's scope, and "by the source".
    (
        LEDGER,
        """  source and not driven, is no limit of the fix but a regression, F-CANOPY-073: on the pacer a successful model""",
        """  source and not driven, is no limit of the fix but, on a page whose round trips are under the parent's 1 s tick, a
  regression, F-CANOPY-073: on the pacer a successful model""",
    ),
    (
        LEDGER,
        """  page without a live metrics stream, as canopy says; on a page with one, it drops the view's history whatever the
  pacer's state (F-CANOPY-072).""",
        """  page without a live metrics stream, as canopy says; on a page with one, by the source, it drops the view's history
  whatever the pacer's state (F-CANOPY-072).""",
    ),
    # E7: Lane 16P-A, NIT 6 (medians); Lane 16P-C, NIT (the orphaned line).
    (
        LEDGER,
        """      page fetches once every ~27-37 s (`canopy_constants.py:476-491`; on the pacer, since canopy#731, every five
      of the lane's cycles, 24.0 s on the trio's idle legs and 9.5 s on a training demo leg, Phase 16), during a
      run as well, so its store
      can miss the run's last rows if W8 starts within that cycle.""",
        """      page fetches once every ~27-37 s (`canopy_constants.py:476-491`; on the pacer, since canopy#731, every five
      of the lane's cycles, medians of 24.0 s on the trio's idle legs and 9.5 s on a training demo leg, Phase 16),
      during a run as well, so its store can miss the run's last rows if W8 starts within that cycle.""",
    ),
    # E8: Lanes 16P-B MAJOR 2, 16P-A MINOR 7 and NIT 7: the note names every statement Phase 16 corrects.
    (
        LEDGER,
        """> this phase was written and not available to it: F-CANOPY-055's and F-CANOPY-058's censuses on the merge with a
> same-morning parent control, nine injected failures, F-CANOPY-025's allow arm under emulated latency, and the full
> views' refetch period, with F-CANOPY-070 to -073 filed. Where this phase says that no run was made on the merged
> tree, that no failure was injected, that item 24's reader change was dropped, or that item 27's demo drive cannot
> discriminate, read Phase 16's "What this phase adds to Phase 12's record".""",
        """> this phase was written and not available to it: F-CANOPY-055's and F-CANOPY-058's censuses on the merge with a
> same-morning parent control, nine injected failures on each commit, F-CANOPY-025's allow arm under emulated latency,
> and the full views' refetch period, with F-CANOPY-070 to -073 filed. Where this phase says that no run was made on
> the merged tree, that no failure was injected, that no run trained, that item 24's reader change was dropped, that
> item 27's demo drive cannot discriminate, that the full views' period was not measured, that the model-switch
> initial call costs one response and is not filed, or how the cost compares with `main`'s, read Phase 16's "What this
> phase adds to Phase 12's record".""",
    ),
    # ==== The 2026-10-10 handoffs. Lanes 16P-A MAJOR 1, 16P-B MAJOR 4, 16P-C M1.
    (
        H_R11,
        """**Written**: 2026-10-10 by the session that entered juniper-ml worktree `.claude/worktrees/distributed-giggling-clarke`""",
        PORTED + """
**Written**: 2026-10-10 by the session that entered juniper-ml worktree `.claude/worktrees/distributed-giggling-clarke`""",
    ),
    (
        H_R8,
        """> 9 and 10 after it, frozen locally as `2c7fdd57`, `80b059b7` and `a0c731e2`; round 11 is briefed, not launched.""",
        """> 9 and 10 after it, frozen locally as `2c7fdd57`, `80b059b7` and `a0c731e2`; round 11 is briefed, not launched.

""" + PORTED.rstrip("\n"),
    ),
    # ==== The evidence README and the PR body draft. Lanes 16P-A MAJOR 1, 16P-C m4.
    (
        EV_README,
        """# Live checks of canopy#731 on its merge (F-CANOPY-055, -058, -068) — 2026-10-10
""",
        """# Live checks of canopy#731 on its merge (F-CANOPY-055, -058, -068) — 2026-10-10

> **2026-10-23:** this README was written for the Linux host's local Phase 12, which never landed. On `main` these
> files are the evidence of Phase 16 of `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`, and the
> numbering moved: "the ledger's Phase 12" below is that ledger's Phase 16, its F-CANOPY-069 to -072 are F-CANOPY-070
> to -073 there (that ledger's F-CANOPY-069 is a different finding), and its items 27, 28 and 29 are done (canopy
> 0.9.0), item 35 and item 36. Phase 16's "The local names, mapped" has the table.
""",
    ),
    (
        PR_DRAFT,
        """## Summary

The canopy E2E evidence ledger's **Phase 12**""",
        """> **2026-10-23: never opened.** This was the body drafted for the Linux host's local Phase 12, which was ported onto
> `main` as Phase 16 of `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md` instead. Its F-CANOPY-069
> to -072 are that ledger's F-CANOPY-070 to -073, and its items 27, 28 and 29 are done (canopy 0.9.0), item 35 and item
> 36. Kept as a record of the review; do not open it.

## Summary

The canopy E2E evidence ledger's **Phase 12**""",
    ),
    # ==== The port README. Lane 16P-A, MINOR 1; Lane 16P-C, m2 and NIT (the census command).
    (
        PORT_README,
        """| `relocation_25c5c887_to_afed03f0.jsonl` | One line per canopy line reference in the port source: its old range, its status (MOVED, UNCHANGED, SKIPPED) and its range at `afed03f0`. The tally is 41 MOVED, 60 UNCHANGED, 20 SKIPPED and 0 TOUCHED. | `util/ad-hoc/2026-10-23_phase16_canopy_line_relocator.py --diff canopy_diff_U0_25c5c887_afed03f0.txt --text port_source_2026-10-10_text.md` |""",
        """| `relocation_25c5c887_to_afed03f0.jsonl` | One line per canopy line reference in the port source: its old range, its status (MOVED, UNCHANGED, SKIPPED, NOFILE, or PORT for a bare service port) and its range at `afed03f0`. The tally is 41 MOVED, 60 UNCHANGED, 20 SKIPPED, 12 NOFILE and 15 PORT, and 0 TOUCHED. The first version wrote no row for a NOFILE reference (round 1, Lane 16P-A) and was re-run. | `util/ad-hoc/2026-10-23_phase16_canopy_line_relocator.py --diff canopy_diff_U0_25c5c887_afed03f0.txt --text port_source_2026-10-10_text.md` |""",
    ),
    (
        PORT_README,
        """| `census_totals_rerun.jsonl` | The five 2026-10-10 census transcripts' totals, re-read with the archived reader. They reproduce the 2026-10-10 figures. It was first run on 2026-10-23, and re-run for this file at 00:00 CDT on 2026-10-24 with the same output. | `util/ad-hoc/2026-10-10_pacer_census_totals.py ../pacer-merged-live/f058-census-*.json` (the five files named in its rows) |""",
        """| `census_totals_rerun.jsonl` | The five 2026-10-10 census transcripts' totals, re-read with the archived reader. They reproduce the 2026-10-10 figures. It was first run on 2026-10-23, and re-run for this file at 00:00 CDT on 2026-10-24 with the same output. Its last line, `TOTAL …`, is the reader's summary, not JSON. | from the repository root, `python3 util/ad-hoc/2026-10-10_pacer_census_totals.py` with the five files named in its rows, each as `reports/e2e-canopy-2026-09-02/pacer-merged-live/f058-census-….json` |""",
    ),
    (
        PORT_README,
        """- **Known misattributions.** These rows describe the parent's code at `4f69524b`, not `CHANGELOG.md` or the tags, and
  Phase 16 did not move them:
  - three MOVED rows attributed to `CHANGELOG.md` (`:474`, `:2500`, `:4747-4750`), which are `dashboard_manager.py`
    at `4f69524b`;
  - two `dashboard_manager.py` rows (`:3527-3529`, `:3748-3750`) read at the 0.7.0 and 0.8.0 tags.""",
        """- **Known misattributions**, which Phase 16 did not move, and which its text cites correctly (round 1, Lanes 16P-A
  and 16P-C):
  - three MOVED rows attributed to `CHANGELOG.md` (`:474`, `:2500`, `:4747-4750`), and one SKIPPED row there
    (`:4761`), which are `dashboard_manager.py` at `4f69524b`;
  - four UNCHANGED rows attributed to `metrics_panel.py` (`:474`, `:2500`, `:4747-4750`, `:4761`), the same parent
    lines in F-CANOPY-073's paragraph;
  - two `dashboard_manager.py` rows (`:3527-3529`, `:3748-3750`) read at the 0.7.0 and 0.8.0 tags;
  - the manual's `:175` attributed to `dashboard_manager.py`, and its `:157-162` to `DEMO_MODE_QUICK_START.md`;
  - `canopy_constants.py:476-491`, F-CANOPY-067's Phase 10 citation, made before canopy#731;
  - one row whose `rev` reads `:966`, the qualifier pattern having read "called at `:966`" as a revision.
- **NOFILE rows** (12) are bare references whose paragraph names no file before them. By hand, seven are lines of the
  merge (`dashboard_manager.py:588` and `:2893-2900`, both unchanged in content at `afed03f0`, the second moved +2; the
  manual's `:175`, `:176`, `:321` twice and `:168`, unchanged), and five were read elsewhere (`:474`, `:2491` and
  `:4762` at `4f69524b`; the 0.8.1 manual's `:171-172` and `:276`).
- **PORT rows** (15) are the legs' and the trio's ports, not line references.""",
    ),
    # ==== The handoff chain. Lanes 16P-A MAJOR 2, 16P-B MAJOR 1(c), 16P-C M2: the 2026-10-21 handoff.
    (
        H_1021,
        """**Written**: 2026-10-21 by the session in juniper-ml worktree `.claude/worktrees/serene-splashing-wozniak` on host""",
        f"""> **RENUMBERED 2026-10-23.** The ledger's Phase 16 is the port of the Linux host's 2026-10-10 checks of canopy#731's
> merge (the owner's ruling, 2026-10-23; `{NEW_HANDOFF}`). Read "Phase 16" below as **Phase 17**. After Phase 16 the
> triage prints 86 / 64 / 1 / 2 / 19 (open P1 5, open P2 14), and item 20 recorded FIXED makes it 86 / 65 / 1 / 2 / 18
> (open P1 4). The owner batch gains O18. Phase 16 adds items 35 to 37, so a new item here is numbered from 38.

**Written**: 2026-10-21 by the session in juniper-ml worktree `.claude/worktrees/serene-splashing-wozniak` on host""",
    ),
    # Lanes 16P-A MAJOR 2, 16P-C M3: O18 in the parent's owner batch; the Lane A pointer.
    (
        H_PARENT,
        """   Phase 16, recording both, is owed.
   Current Lane A handoff:
   `HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md`. The status as of 2026-10-08
   follows, for context.""",
        f"""   recording both is Phase 17 (the owner, 2026-10-23), not Phase 16 as first planned.
   Phase 16 (2026-10-23, on the Linux host) records the live checks made on canopy#731's merge `25c5c887` on
   2026-10-10, whose ten-round local review had never landed: F-CANOPY-055, -058 and -068 verified on the merge, the
   pacer's cost measured and filed as F-CANOPY-070, F-CANOPY-025's allow arm driven where the old lane fails,
   F-CANOPY-071 to -073 filed, F-CANOPY-016 and -019 counted (triage 86/64/1/2/19, 0 open P0, 5 open P1, 14 open P2);
   new items 35 to 37 and O18.
   Current Lane A handoffs: `{NEW_HANDOFF}` (the Linux host) and
   `HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md` (turing; its "Phase 16" is Phase 17).
   The status as of 2026-10-08 follows, for context.""",
    ),
    (
        H_PARENT,
        """### Owner batch (one message) — O1–O17""",
        """### Owner batch (one message) — O1–O18""",
    ),
    (
        H_PARENT,
        """move it one either way).

---""",
        """move it one either way). O18 (added 2026-10-23, ledger Phase 16) asks about F-CANOPY-070, the failure hold canopy
0.9.0 shipped: ACCEPT it as the design's price (the entry then reads ACCEPTED), or ask canopy for a faster recovery
from a failed request; and, through item 3, whether F-CANOPY-004's during-run steady-state row reaches idle pages, or
a lag carried past a run's end (either makes its bar harm P2). It also asks F-CANOPY-019's disposition (item 37): a
canopy fix, or a ruling that accepts the restart dialog's behaviour, which withdraws §5.6.1 point 4's stated reason in
`notes/JUNIPER_2026-06-17_JUNIPER-CANOPY_MODEL-DATASET-SELECTION-DESIGN.md`.

---""",
    ),
    # The INDEX's P2 row.
    (
        H_INDEX,
        """(Lane A's current one: `HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md`)""",
        f"""(Lane A's current ones: `{NEW_HANDOFF}` on the Linux host, and `HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md` on turing, whose "Phase 16" is Phase 17)""",
    ),
    (
        H_INDEX,
        """recording both is Phase 16, owed (triage is unchanged until then). Next: Phase 16, items 18, 19 and 21""",
        """recording both is Phase 17 (the owner, 2026-10-23). Phase 16 (2026-10-23, on the Linux host) records the live checks made on canopy#731's merge on 2026-10-10, whose ten-round local review never landed: F-CANOPY-055, -058 and -068 verified on the merge; the pacer's cost measured, 30–37 s a failure, and filed as F-CANOPY-070; F-CANOPY-025's allow arm driven where the old lane fails; F-CANOPY-071 to -073 filed; F-CANOPY-016 and -019 counted; 86/64/1/2/19, 0 open P0, 5 open P1, 14 open P2; new items 35 (the pacer's unrun regimes and the new findings' drives), 36 (canopy's text) and 37 (F-CANOPY-019), and O18. Next: Phase 17 (items 34 and 20), items 18, 19 and 21""",
    ),
]

# The record states nothing about the pass's own size, so no count is filled in.


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    texts = {}
    # Each substitution must match exactly once in its file both before the pass and at its own turn, so one that
    # an earlier substitution overlapped stops the pass instead of silently changing nothing.
    for path, old, _new in SUBS:
        texts.setdefault(path, Path(path).read_text(encoding="utf-8"))
        n = texts[path].count(old)
        if n != 1:
            raise SystemExit(f"{path}: expected one match in the original, found {n}: {old[:100]!r}")
    for k, (path, old, new) in enumerate(SUBS):
        n = texts[path].count(old)
        if n != 1:
            raise SystemExit(f"{path}: substitution {k} expected one match at its turn, found {n}: {old[:100]!r}")
        texts[path] = texts[path].replace(old, new, 1)
    per = {}
    for path, _o, _n in SUBS:
        per[path] = per.get(path, 0) + 1
    if args.check:
        print(f"all {len(SUBS)} substitutions match once, in order: " + ", ".join(f"{Path(p).name} {n}" for p, n in per.items()))
        return 0
    for path, text in texts.items():
        Path(path).write_text(text, encoding="utf-8")
    print(f"applied {len(SUBS)} substitutions to {len(texts)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())

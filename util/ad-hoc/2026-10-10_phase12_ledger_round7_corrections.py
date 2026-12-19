#!/usr/bin/env python
# ---------------------------------------------------------------------------
# Project     : Juniper
# Sub-Project : juniper-ml (ad-hoc)
# Application : canopy E2E validation arc
# Author      : Paul Calnon
# License     : MIT License
# Created     : 2026-10-10
# Status      : ad-hoc — one review round's correction pass; RETAINED as provenance (owner policy 2026-08-25)
# ---------------------------------------------------------------------------
"""Round 7's corrections to the canopy E2E ledger's Phase 12, replayable from the frozen commit ``edf8984a``.

Each substitution is an exact string that must occur exactly once in its file, both before the pass and at its own
turn, or the pass stops before writing anything. The lane that raised each change is named beside it; every figure
and source line was re-derived by the orchestrator before use (the ledger's F-CANOPY-004, M-CANDIDATES-07 and
F-CANOPY-067 entries; canopy at ``25c5c887``). Run from the juniper-ml worktree root on a tree whose two files
equal ``edf8984a``'s:

    python3 util/ad-hoc/2026-10-10_phase12_ledger_round7_corrections.py [--check]

``--check`` reports whether every substitution matches once, in order, and writes nothing.
"""

import argparse
import sys
from pathlib import Path

LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
README = "reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md"

SUBS = [
    # ---- The Summary. Lane 12-R7B, finding 1: F-CANOPY-069 rated as F-CANOPY-067 was.
    (
        LEDGER,
        """- **The cost canopy#731 discloses, measured, and filed as F-CANOPY-069 (OPEN; P1 on canopy's manual, which
  F-CANOPY-004's during-run freshness row does not reach on the idle legs measured, P2 if the owner extends that
  row to idle pages; round 1, Lane 12-B1; rounds 3 to 6, Lanes 12-R3B, 12-R4B, 12-R5B, 12-R6A and 12-R6B).** One""",
        """- **The cost canopy#731 discloses, measured, and filed as F-CANOPY-069 (OPEN; P2 pending a live drive, though by
  the source two harms would make it P1; round 1, Lane 12-B1; rounds 3 to 7, Lanes 12-R3B, 12-R4B, 12-R5B,
  12-R6A, 12-R6B and 12-R7B).** One""",
    ),
    # Lanes 12-R7A (finding 2) and 12-R7B (finding 4): F-CANOPY-071's loss is bounded.
    (
        LEDGER,
        """  live drops the Training Metrics view's history until the stream goes stale, the view goes full or the page
  reloads (New findings; item 28).""",
        """  live drops the Training Metrics view's history, for up to the 500 new points the window holds, or until the
  stream goes stale, the view goes full or the page reloads (New findings; item 28).""",
    ),
    (
        LEDGER,
        """- **Counts** (`e2e_finding_triage.py`): 82 findings, **56 fixed**, 1 accepted, 2 withdrawn, **23 open**; no open
  P0, **5 open P1** and 18 open P2, F-CANOPY-069, -070 and -071 the new ones: F-CANOPY-069 P1 on canopy's manual,
  P2 if the owner extends F-CANOPY-004's during-run freshness row to idle pages (item 3), and F-CANOPY-070 and
  -071 P2 (their Ratings). F-CANOPY-068 no longer moves an open count by the owner's ruling (Matrix effect and
  counts).""",
        """- **Counts** (`e2e_finding_triage.py`): 82 findings, **56 fixed**, 1 accepted, 2 withdrawn, **23 open**; no open
  P0, **4 open P1** and 19 open P2, F-CANOPY-069, -070 and -071 the new ones, all P2: F-CANOPY-069 pending a live
  drive, which by the source would make it P1, and F-CANOPY-070 and -071 as their Ratings say. F-CANOPY-068 no
  longer moves an open count by the owner's ruling (Matrix effect and counts).""",
    ),
    # ---- New findings. Lane 12-R7B, finding 1: F-CANOPY-069's header.
    (
        LEDGER,
        """(P1 on canopy's manual, which the during-run freshness row of F-CANOPY-004's contract does not reach on the idle legs measured, P2 if the owner extends that row to idle pages; canopy repo; the cost canopy#731 discloses, measured in Phase 12, filed in round 1 of its review, Lane 12-B1, scoped in round 2, Lane 12-R2B, and re-rated in rounds 3 to 6, Lanes 12-R3B, 12-R4B, 12-R5B, 12-R6A and 12-R6B; OPEN).**""",
        """(P2 pending a live drive, though by the source a page where the parent's bar applied, and an interaction made during the hold, would make it P1; canopy repo; the cost canopy#731 discloses, measured in Phase 12, filed in round 1 of its review, Lane 12-B1, scoped in round 2, Lane 12-R2B, and re-rated in rounds 3 to 7, Lanes 12-R3B, 12-R4B, 12-R5B, 12-R6A, 12-R6B and 12-R7B; OPEN).**""",
    ),
    # Lane 12-R7B, finding 6(d): the live-stream case, wherever the limit is stated.
    (
        LEDGER,
        """  (`dash_renderer.dev.js:3113-3136`), and, on a page without a live metrics stream, leaves the Training Metrics
  view empty until the bound (round 1, Lane 12-B2; round 3, Lane 12-R3A, refuting round 2's reading that the
  rebuild recovers the lane; rounds 4 and 5, Lanes 12-R4B and 12-R5A).""",
        """  (`dash_renderer.dev.js:3113-3136`), and, on a page without a live metrics stream, leaves the Training Metrics
  view empty until the bound; on a page with one, by the source, a selection drops the view's history whatever the
  pacer's state (F-CANOPY-071) (round 1, Lane 12-B2; round 3, Lane 12-R3A, refuting round 2's reading that the
  rebuild recovers the lane; rounds 4 to 7, Lanes 12-R4B, 12-R5A and 12-R7B).""",
    ),
    # Lanes 12-R7A (finding 1) and 12-R7B (findings 1 to 3): the rating, rated as F-CANOPY-067 was; the contract's
    # reach; M-CANDIDATES-07 as it was handled; one rule for the contract's standing.
    (
        LEDGER,
        """- **Rating: P1, on canopy's manual, which F-CANOPY-004's during-run freshness row does not reach on the idle legs
  measured; P2 if the owner extends that row to idle pages** (plan §6.3,
  `notes/JUNIPER_2026-08-08_JUNIPER-CANOPY_E2E-FRONTEND-VALIDATION-PLAN.md`: P1 breaks a documented behaviour, P2
  is cosmetic or drift). The owner accepted F-CANOPY-004 on 2026-08-26 under a freshness contract "as it must be
  stated in user-facing docs", whose row for during-run steady-state polling surfaces is "best-effort; no
  freshness guarantee"; the ledger applied that row to refresh in rating F-CANOPY-053, during a live phase. Both
  injection runs were on the trio's idle legs, which no row of the contract reaches, so canopy's manual governs
  them, read with no ruling as item 26 reads it: status indicators and training metrics update every second
  (`docs/USER_MANUAL.md:175`, `:321` at `25c5c887`), and a 30–37 s hold after one failure breaks that. It is
  counted at P1, as the ledger counts F-CANOPY-065's and -068's open questions; if the owner's re-evaluation of the
  contract (item 3) extends the row to idle pages, it is P2. Round 5 rated it P2 under that row, which reaches none
  of these measurements (Lanes 12-R6A and 12-R6B). Beside item 3 too, from the source and not driven: during the
  hold a display-mode change waits behind the bound (`:588`) and a model selection leaves the lane to wait it out,
  so interaction-triggered renders, which the contract gives 16 s, can take 30 s or more. The ledger recorded such
  a breach for the owner's re-evaluation without filing it (M-CANDIDATES-07, Phase 7), and does the same here, the
  contract being in none of canopy's docs, against which §6.3 rates (item 28 owes the timed drive; round 6, Lane
  12-R6B). That canopy#731 discloses the cost (`:504-506`, and its unshipped `[Unreleased]` CHANGELOG entry)
  settles nothing, a CHANGELOG's standing being Phase 10's open question to the owner. It is filed, not recorded
  beside the fix as canopy#613's cost and F-CANOPY-055's first fix were, because it is slower than the code it
  replaced on a non-OK reply, where those fixes replaced lanes that applied nothing on the pages they were measured
  on (rounds 3 and 4, Lanes 12-R3B and 12-R4B).""",
        """- **Rating: P2 pending a live drive, as F-CANOPY-067 was rated, though by the source two harms would make it P1**
  (plan §6.3, `notes/JUNIPER_2026-08-08_JUNIPER-CANOPY_E2E-FRONTEND-VALIDATION-PLAN.md`: P1 breaks a documented
  behaviour, P2 is cosmetic or drift). What was measured changed nothing a user would see: the regression, the
  metrics store's non-OK retry (31.1–34.1 s against 3.1–3.9 s), came on idle legs whose store the feeder wrote
  only at mount, and the status bar's 36.9 s and 37.1 s came against a parent whose bar applied none of 118 there
  (round 7, Lane 12-R7B). The two harms, both from the source and not driven:
  - on a page where the parent's bar applied, as on Phase 9's demo legs, the bar's recovery goes from a tick to at
    least 30 s. On an idle page, canopy's manual governs it, read with no ruling as item 26 reads it (status
    indicators update every second, `docs/USER_MANUAL.md:175` at `25c5c887`), since the only steady-state row of
    the freshness contract the owner accepted with F-CANOPY-004, "best-effort; no freshness guarantee", reads
    "during-run"; if the owner's re-evaluation of the contract (item 3) extends that row to idle pages, this harm
    is P2;
  - an interaction made during the hold, a display-mode change, which waits behind the bound (`:588`), or a model
    selection, which leaves the lane to wait it out, can take 30 s or more, where the contract's row for
    interaction-triggered renders, which no run state limits, gives 16 s. The ledger scored M-CANDIDATES-07, a
    driven 3-of-3 breach of that row, FAIL against it, and left it unfiled only as F-CANOPY-004's own envelope
    (Phase 7); this breach would be canopy#731's, so the extension in item 3 does not reach it.
  The ledger rates against the owner's contract as against canopy's docs, which the owner ruled it must be in, and
  against canopy's manual where the contract is silent; item 28 owes the drive of both harms. Rounds 3 to 6 rated it
  P1, conditionally or on the manual, or P2 under the contract's during-run row, each on the idle legs alone
  (Lanes 12-R3B, 12-R4B, 12-R5B, 12-R6A and 12-R6B; corrected in round 7, Lane 12-R7B). That canopy#731 discloses
  the cost (`:504-506`, and its unshipped `[Unreleased]` CHANGELOG entry) settles nothing, a CHANGELOG's standing
  being Phase 10's open question to the owner. It is filed, not recorded beside the fix as canopy#613's cost and
  F-CANOPY-055's first fix were, because it is slower than the code it replaced on a non-OK reply, where those
  fixes replaced lanes that applied nothing on the pages they were measured on (rounds 3 and 4, Lanes 12-R3B and
  12-R4B).""",
    ),
    (
        LEDGER,
        """- **Owner questions:** first, item 3's re-evaluation of F-CANOPY-004's contract: whether its during-run row
  extends to idle pages, which would make this P2, and how a hold that keeps interaction-triggered renders past the
  contract's 16 s sits with it (Rating, above); then, ACCEPT the cost as the design's price, and the entry reads
  ACCEPTED, or ask canopy for a faster recovery from a failed request. Best answered before the release that ships
  canopy#731 (item 27).""",
        """- **Owner questions:** first, item 3's re-evaluation of F-CANOPY-004's contract, whether its during-run row
  extends to idle pages, which would make the bar's harm P2 and leave the interaction harm under the 16 s row
  (Rating, above); then, ACCEPT the cost as the design's price, and the entry reads ACCEPTED, or ask canopy for a
  faster recovery from a failed request. Best answered before the release that ships canopy#731 (item 27).""",
    ),
    # F-CANOPY-070. Lanes 12-R7A (finding 1) and 12-R7B (findings 1, 2 and 6(e)).
    (
        LEDGER,
        """(P2, drift, plan §11; canopy repo; long-standing, not a regression of canopy#731; filed in round 4 of Phase 12's review, Lane 12-R4B, after Lane 12-R3B raised it in round 3, and rescoped in rounds 5 and 6, Lanes 12-R5A, 12-R5B, 12-R6A and 12-R6B; OPEN).**""",
        """(P2, drift, plan §11; canopy repo; the manual's text older than canopy#731, which does not regress it; filed in round 4 of Phase 12's review, Lane 12-R4B, after Lane 12-R3B raised it in round 3, and rescoped in rounds 5 to 7, Lanes 12-R5A, 12-R5B, 12-R6A, 12-R6B, 12-R7A and 12-R7B; OPEN).**""",
    ),
    (
        LEDGER,
        """  finds nothing (round 5, Lane 12-R5B). Its rows say nothing of idle pages (item 3).""",
        """  finds nothing (round 5, Lane 12-R5B). Only its steady-state row is limited to a run; the other three hold on
  any page (item 3; round 7, Lanes 12-R7A and 12-R7B). The WebSocket status badge, which the manual counts among
  the status indicators (`:168`), is clientside, the contract's "immediate" class (Lane 12-R5B, recorded in round
  7).""",
    ),
    (
        LEDGER,
        """- **Rating: P2.** Plan §11 makes the code the truth and a manual that differs from it drift, P2 unless it would
  mislead an operator into a destructive action, which a cadence does not; the steady-state cadence is the page's
  own and long-standing. F-CANOPY-069 is rated as a behaviour instead: a hold canopy#731 introduced, slower than the
  code it replaced, which the owner has not accepted. Round 4 rated this P1 on the manual read at its word, and
  round 5 gave it a P1 branch, both against §11 (round 6, Lane 12-R6B).
- **Fixed when** canopy's manual states the contract for a run and, for idle pages, what item 3 rules or a cadence
  measured there (item 29).""",
        """- **Rating: P2.** Plan §11 makes the code the truth and a manual that differs from it drift, P2 unless it would
  mislead an operator into a destructive action, which a cadence does not. The measured cadence is the page's own
  under the pacer, and the parent's bar gave none on these legs. F-CANOPY-069 is rated as a behaviour instead,
  pending a drive: a hold canopy#731 introduced, which the owner has not accepted. Round 4 rated this P1 on the
  manual read at its word, and round 5 gave it a P1 branch, both against §11 (round 6, Lane 12-R6B).
- **Fixed when** canopy's manual states the contract, its first three rows for any page and its steady-state row
  for a run, and, for steady-state polling on an idle page, what item 3 rules or a cadence measured there (item
  29).""",
    ),
    # F-CANOPY-071. Lanes 12-R7A (finding 2) and 12-R7B (finding 4).
    (
        LEDGER,
        """**F-CANOPY-071 — on a page whose metrics stream is live, as it is while training, a successful model selection drops the Training Metrics view's history: it rebuilds the tab container over an empty metrics store, the REST fetch stays skipped while the stream is live, and the stream appends only the points after the selection, so the earlier history comes back only when the stream goes stale, the view is switched to full or the page reloads (P2 pending a live drive; canopy repo; read from the source, on canopy#731 and its parent alike; found in round 6 of Phase 12's review, Lane 12-R6B, after Lanes 12-R5A and 12-R5B read the path in round 5; OPEN).**""",
        """**F-CANOPY-071 — on a page whose metrics stream is live, as it was on the demo legs while they trained, a successful model selection drops the Training Metrics view's history: it rebuilds the tab container over an empty metrics store, the REST fetch stays skipped while the stream is live, and the stream appends only the points after the selection, so the earlier history is missing until 500 new points fill the window, the stream goes stale, the view is switched to full or Between Hidden Units, or the page reloads (P2 pending a live drive; canopy repo; read from the source, on canopy#731 and its parent alike; found in round 6 of Phase 12's review, Lane 12-R6B, after Lanes 12-R5A and 12-R5B read the path in round 5, and bounded in round 7, Lanes 12-R7A and 12-R7B; OPEN).**""",
    ),
    (
        LEDGER,
        """    `4f69524b`), here only the new ones; the charts, redrawn from the empty store, are then extended clientside
    from the same buffer (`metrics_panel.py:1003-1143`).
- **Not driven.** Item 28 owes a selection with nothing unacknowledged on a training page, on both commits.
- **Rating: P2 pending the drive**, as F-CANOPY-067 was filed from the source: a user-visible loss of the view's
  history, which a stale stream, the full view or a reload restores.""",
        """    `4f69524b`), here only the new ones, trimmed to the window's 500 (`:8045-8047`; `canopy_constants.py:526`).
  - the charts are redrawn from the empty store with no traces (`base_component.py:55`), which the clientside
    extension skips (`metrics_panel.py:1075`, `:1092`), so the new points reach them through the append and the
    display callback, not clientside (round 7, Lanes 12-R7A and 12-R7B).
- **Bounded.** After 500 new frames the window is what it would have been, about 500 s at the demo stream's 1 s
  (`settings.py:275`); the full and Between Hidden Units views fetch the whole history (`dashboard_manager.py:8102`);
  and a 5 s gap in frames (`canopy_constants.py:522`) re-engages the REST window fetch.
- **Not driven.** Item 28 owes a selection with nothing unacknowledged on a training page, on both commits, demo
  and cascor, timing the refill.
- **Rating: P2 pending the drive**: a user-visible loss of the view's history, transient, since the window refills
  itself. Unlike F-CANOPY-067, whose mechanism was executed and only its effect unobserved, this one is read from
  the source alone (round 7, Lane 12-R7B).""",
    ),
    # ---- F-CANOPY-058's Status. Lane 12-R7B, NIT 7.
    (
        LEDGER,
        """  unacknowledged, a selection costs about one round trip on a page without a live metrics stream, as canopy says;
  with one, it drops the view's history whatever the pacer's state (F-CANOPY-071; round 6, Lane 12-R6B). What
  follows describes `main` before canopy#731.""",
        """  unacknowledged, a selection costs about one round trip on a page without a live metrics stream, as canopy says;
  on a page with a live metrics stream, by the source, it drops the view's history whatever the pacer's state
  (F-CANOPY-071; rounds 6 and 7, Lanes 12-R6B and 12-R7B). What follows describes `main` before canopy#731.""",
    ),
    # ---- The Consensus record. Lane 12-R6B's finding 1, as Lane 12-R7B records it: round 5's record, "during-run".
    (
        LEDGER,
        """    2026-08-26, whose steady-state polling row is "best-effort; no freshness guarantee" and which the ledger""",
        """    2026-08-26, whose during-run steady-state polling row is "best-effort; no freshness guarantee" and which the
    ledger""",
    ),
    # Lane 12-R7B, finding 3: round 6's record, M-CANDIDATES-07's handling.
    (
        LEDGER,
        """    interaction-triggered renders past the contract's 16 s, which goes beside item 3 unfiled, as M-CANDIDATES-07
    did, with a timed drive owed in item 28 (Lane 12-R6B, finding 2);""",
        """    interaction-triggered renders past the contract's 16 s, which goes beside item 3 unfiled, as M-CANDIDATES-07
    did, with a timed drive owed in item 28 (Lane 12-R6B, finding 2; a precedent mis-described, corrected in round
    7, Lane 12-R7B);""",
    ),
    # Lanes 12-R7A (finding 3) and 12-R7B (finding 6): round 6's record, what was not taken.
    (
        LEDGER,
        """  - Not taken: Lane 12-R6B's NIT (d), that F-CANOPY-058's Status keeps "during a fetch" where other places say "while
    a metrics request is unacknowledged": its limit is the eviction, which needs a request in flight. Its NIT (c),
    the Summary's missing P1 branch for F-CANOPY-070, falls away with that branch.""",
        """  - Not taken: Lane 12-R6B's NIT (d), that F-CANOPY-058's Status keeps "during a fetch" where other places say "while
    a metrics request is unacknowledged": its limit is the eviction, which needs a request in flight. Its NIT (c),
    the Summary's missing P1 branch for F-CANOPY-070, falls away with that branch. Left out of this list until round
    7 (Lanes 12-R7A, finding 3, and 12-R7B, finding 6): Lane 12-R6A's finding 1(a), F-CANOPY-070 P1 pending item 3
    too (6 open P1 and 16 open P2), not taken for Lane 12-R6B's finding 4 and kept as dissent; Lane 12-R6B's finding
    4, carrying an idle shortfall as a behaviour with F-CANOPY-069, not taken, the shortfall being the page's
    cadence and drift (dissent); its finding 1's "during-run" in round 5's record, its finding 3's live-stream case
    wherever the limit is stated, and its finding 5's WebSocket badge, none of them done in round 6 and all done in
    round 7.""",
    ),
    # The Consensus record's round 7, after round 6's.
    (
        LEDGER,
        """- **What the evidence cannot support, added:** F-CANOPY-071 and the 16 s reading, until driven (item 28).

### Matrix effect and counts""",
        """- **What the evidence cannot support, added:** F-CANOPY-071 and the 16 s reading, until driven (item 28).

- **Round 7**: two lanes on the frozen `edf8984a`, briefed on round 6's pass only. Briefs are in
  `reports/e2e-canopy-2026-09-02/drafts/lane12R7{A,B}_phase12_ledger_brief.md`, and the reports, verbatim, in
  `reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round7.md`.
  - Lane 12-R7A replayed round 6's pass byte for byte, re-derived its figures, lines and counts with its own
    readers, traced F-CANOPY-071 through the renderer and canopy's charts, rebuilt the 12 round-6 probes and ran each
    CodeQL-edited probe against its verbatim copy, with identical output, and matched both round-6 reports against
    the lanes' transcripts.
  - Lane 12-R7B was adversarial on the pass, replayed it too, and read what each of F-CANOPY-069's measured limbs
    showed a user.
  - Their own probes are archived as `util/ad-hoc/2026-10-10_phase12_r7_{a,b}_*.py` (22 files) by
    `util/ad-hoc/2026-10-10_archive_phase12_lane_probes.py --round 7`, and the 13 CodeQL alerts the prescreen
    predicted on them fixed by `util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py --round r7`.
- **Verdicts.** Both returned SOUND-WITH-FIXES. Lane 12-R7A's three MINORs change an owed action; Lane 12-R7B's MAJOR
  changes a rating and the counts, so §4 of `JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md`
  requires round 8.
- **What round 7 changed:**
  - F-CANOPY-069's rating, P2 pending a live drive, as F-CANOPY-067 was rated, though by the source two harms would
    make it P1: on a page where the parent's bar applied, the bar's recovery from a tick to 30 s or more; and an
    interaction during the hold past the contract's 16 s. What was measured on the idle legs showed a user nothing
    worse: the store's slower retry came where the store was written only at mount, and the bar's hold against a
    parent whose bar never applied there (Lane 12-R7B, finding 1, its fix (a)). The counts move to 4 open P1 and 19
    open P2; with F-CANOPY-065 P2, 3 and 20; if item 28's drive makes F-CANOPY-069 P1, 5 and 18;
  - the contract's reach: only its steady-state row is limited to a run, so the 16 s row holds on idle pages too;
    one rule now governs its standing, applied both ways (Lanes 12-R7A, finding 1, and 12-R7B, findings 2 and 3);
    M-CANDIDATES-07 is described as it was handled, driven and scored FAIL, and left unfiled as F-CANOPY-004's own
    envelope (Lane 12-R7B, finding 3); and item 29 asks the manual for the first three rows on any page and the
    steady-state row for a run (Lanes 12-R7A, finding 1, and 12-R7B, finding 2);
  - F-CANOPY-070: "long-standing" struck from its measured surface, the merge's bar cadence being the pacer's (Lane
    12-R7B, finding 1); and the WebSocket badge placed under the contract's clientside row (Lane 12-R7B, finding
    6(e));
  - F-CANOPY-071: its loss bounded by the 500-point window, the Between Hidden Units view and a stale stream; its
    chart path corrected; and its precedent, read from the source alone unlike F-CANOPY-067 (Lanes 12-R7A, finding
    2, and 12-R7B, finding 4);
  - the live-stream case added wherever the model-selection limit is stated (Lane 12-R7B, finding 6(d)), and
    F-CANOPY-058's clause made unambiguous (Lane 12-R7B, NIT 7);
  - the records: round 5's, "during-run" (Lane 12-R7B, finding 6(c)); and round 6's, its precedent and its full list
    of what was not taken, with the two lanes' dissent (Lanes 12-R7A, finding 3, and 12-R7B, finding 6).
  - Recorded rather than filed: Lane 12-R7B's finding 5, that a successful model selection during a fetch on a page
    without a live stream, by the source canopy#731's own case, stays a limit while F-CANOPY-071 is filed. The
    ledger records the pacer's undisclosed, source-only limits in the Status of the finding it fixed, as round 2
    did the page whose round trips stay above the bound; F-CANOPY-071 is no limit of a fix, the parent sharing it.
    That case is owed its drive before the release (items 27 and 28).
  - Lane 12-R7A's NIT 4, the archiver's docstring for round 6's directories, is corrected in that script.
  - The pass is replayable, this record included: `util/ad-hoc/2026-10-10_phase12_ledger_round7_corrections.py`,
    __N_LEDGER__ substitutions in the ledger and __N_README__ in the evidence README.
- **Re-derived by the orchestrator before applying:** the census answers that wrote the metrics store (Lane
  12-R7B's "only at mount"); M-CANDIDATES-07's handling (Phase 7) and F-CANOPY-067's (Phase 10); the contract's
  four rows, only the fourth scoped "during-run"; and in canopy at `25c5c887`, the 5 s liveness window
  (`canopy_constants.py:522`), the demo stream's 1 s (`settings.py:275`), the Between Hidden Units full fetch
  (`dashboard_manager.py:8102`), the empty plot (`base_component.py:55`) and the extension's skip of a figure with no
  traces (`metrics_panel.py:1075`, `:1092`).
- **Slips.** Neither lane exported `TMPDIR` in every plain shell; Lane 12-R7B reports that the shell guard refused
  the compound that would have, and one read-only `git grep` of juniper-cascor the brief did not list. Every script
  of both lanes ran with it set.
- **What the evidence cannot support, added:** F-CANOPY-069's two harms, until driven (item 28); and the refill time
  of F-CANOPY-071 on a cascor page, which cascor's frame rate sets.

### Matrix effect and counts""",
    ),
    # ---- Matrix effect and counts.
    (
        LEDGER,
        """  - **5 open P1:** F-CANOPY-064, F-CANOPY-065, F-CANOPY-069, F-CASCOR-001 and F-CASCOR-002. F-CANOPY-065 is P1
    only if a shipped CHANGELOG or design-plan promise counts as documented, and F-CANOPY-069 only while
    F-CANOPY-004's during-run freshness row does not reach idle pages (item 3): with one of them P2, 4 open P1 and
    19 open P2, and with both, 3 and 20.
  - **18 open P2**, F-CANOPY-070 and -071 among them. F-CANOPY-069 was filed in round 1 of this phase's review as
    P2, rated conditionally in round 3, P1 in round 4, P2 under the contract in round 5 and P1 again in round 6,
    the row it rested on reaching none of its measurements (Lanes 12-R3B, 12-R4B, 12-R5B, 12-R6A and 12-R6B).
    F-CANOPY-070, filed in round 4, is P2 as drift from round 6, and F-CANOPY-071 is filed in round 6 (Lane
    12-R6B).""",
        """  - **4 open P1:** F-CANOPY-064, F-CANOPY-065, F-CASCOR-001 and F-CASCOR-002. F-CANOPY-065 is P1 only if a shipped
    CHANGELOG or design-plan promise counts as documented; if it does not, 3 open P1 and 20 open P2.
  - **19 open P2**, F-CANOPY-069, -070 and -071 among them. F-CANOPY-069 is P2 pending a live drive, which by the
    source would make it P1 (5 open P1 and 18 open P2, or 4 and 19 with F-CANOPY-065 P2). It was filed in round 1
    of this phase's review as P2, rated conditionally in round 3, P1 in round 4, P2 under the contract in round 5,
    P1 in round 6 on the manual, and P2 pending a drive in round 7, the idle legs it was measured on showing a user
    nothing worse (Lanes 12-R3B, 12-R4B, 12-R5B, 12-R6A, 12-R6B and 12-R7B). F-CANOPY-070, filed in round 4, is P2
    as drift from round 6, and F-CANOPY-071 is filed in round 6 (Lane 12-R6B).""",
    ),
    # ---- Still owed. Item 3.
    (
        LEDGER,
        """- **Item 3**, the owner's re-evaluation of F-CANOPY-004's contract, now also decides whether its row for
  steady-state polling surfaces, which reads "during-run", reaches idle pages, where F-CANOPY-069 was measured:
  until it does, F-CANOPY-069 is P1 on canopy's manual, and if it is extended, P2 (4 open P1 and 19 open P2).
  Beside it, from the source and not driven: during F-CANOPY-069's hold a display-mode change or a model selection
  keeps an interaction-triggered render past the contract's 16 s, recorded for this re-evaluation and not filed, as
  M-CANDIDATES-07 was (item 28 owes the timed drive). The contract was to be stated in user-facing docs and is in
  none of canopy's, which F-CANOPY-070 records and item 29 owes (rounds 5 and 6, Lanes 12-R5B, 12-R6A and 12-R6B).""",
        """- **Item 3**, the owner's re-evaluation of F-CANOPY-004's contract, now also decides whether its row for
  steady-state polling surfaces, the only one that reads "during-run", reaches idle pages: if it does, the bar's
  harm F-CANOPY-069 is rated on is P2; if not, canopy's manual governs it (F-CANOPY-069's Rating). Its 16 s row for
  interactions reaches idle pages as it is, so a hold that keeps an interaction past it is canopy#731's, not the
  envelope's. The contract was to be stated in user-facing docs and is in none of canopy's, which F-CANOPY-070
  records and item 29 owes (rounds 5 to 7, Lanes 12-R5B, 12-R6A, 12-R6B, 12-R7A and 12-R7B).""",
    ),
    # Item 15.
    (
        LEDGER,
        """  count (Matrix effect and counts). F-CANOPY-069 and -070 do not add to it: item 3 is the question that can move
  F-CANOPY-069, and F-CANOPY-070 is drift (their Ratings; rounds 5 and 6, Lanes 12-R5B and 12-R6B).""",
        """  count (Matrix effect and counts). F-CANOPY-069 and -070 do not add to it: F-CANOPY-069 waits on a drive (item
  28) and, for its bar's harm, on item 3, and F-CANOPY-070 is drift (their Ratings; rounds 5 to 7, Lanes 12-R5B,
  12-R6B and 12-R7B).""",
    ),
    # Item 28. Lane 12-R7B, findings 1 and 4.
    (
        LEDGER,
        """    4, Lane 12-R4B); a successful model selection with nothing unacknowledged on a training page, on both commits,
    which by the source drops the view's history (F-CANOPY-071; round 6, Lane 12-R6B); a display-mode change, with
    a history longer than the window, and a model selection, each during a hold after a failure and timed from the
    interaction against F-CANOPY-004's 16 s (item 3; round 6, Lane 12-R6B);""",
        """    4, Lane 12-R4B); a successful model selection with nothing unacknowledged on a training page, on both commits,
    demo and cascor, which by the source drops the view's history, timing the refill (F-CANOPY-071; rounds 6 and 7,
    Lanes 12-R6B and 12-R7B); a failure injected on a page where the parent's bar applies, timing the bar's recovery
    on both commits, and a display-mode change, with a history longer than the window, and a model selection, each
    during the hold and timed from the interaction against F-CANOPY-004's 16 s: F-CANOPY-069's two harms, whose
    drive rates it (rounds 6 and 7, Lanes 12-R6B and 12-R7B);""",
    ),
    # Item 29. Lanes 12-R7A (finding 1) and 12-R7B (findings 2 and 6(d)).
    (
        LEDGER,
        """    surfaces none and clientside ones "immediate". Stating its table there, for a run, needs no measurement; for
    idle pages, which its rows do not reach, the manual waits on item 3, or on a cadence measured there. That fixes
    F-CANOPY-070 (round 3, Lane 12-R3B; owed outright from round 4, Lane 12-R4B; to the contract from round 5,
    Lanes 12-R5A and 12-R5B; its reach and its idle half from round 6, Lanes 12-R6A and 12-R6B).""",
        """    surfaces none and clientside ones "immediate". Stating its first three rows, which hold on any page, and its
    steady-state row for a run needs no measurement; only steady-state polling on an idle page, which no row reaches,
    waits on item 3 or on a cadence measured there. That fixes F-CANOPY-070 (round 3, Lane 12-R3B; owed outright from
    round 4, Lane 12-R4B; to the contract from round 5, Lanes 12-R5A and 12-R5B; its reach and its idle half from
    rounds 6 and 7, Lanes 12-R6A, 12-R6B, 12-R7A and 12-R7B).""",
    ),
    (
        LEDGER,
        """    `:4895-4898`): a successful selection made while a metrics request is unacknowledged costs the rest of the
    bound, with the Training Metrics view empty until then on a page without a live metrics stream, not one
    response (rounds 4 and 5, Lanes 12-R4B and 12-R5B).""",
        """    `:4895-4898`): a successful selection made while a metrics request is unacknowledged costs the rest of the
    bound, with the Training Metrics view empty until then on a page without a live metrics stream, not one
    response; on a page with one, any successful selection drops the view's history, on either commit
    (F-CANOPY-071) (rounds 4 to 7, Lanes 12-R4B, 12-R5B and 12-R7B).""",
    ),
    # ---- The evidence README. Lane 12-R7B, findings 1 and 6(d).
    (
        README,
        """  without a live metrics stream, leaves the Training Metrics view empty until the bound (by the source, not
  driven; round 1 of the ledger's review, Lane 12-B2; round 3, Lane 12-R3A; rounds 4 and 5, Lanes 12-R4B and
  12-R5A).""",
        """  without a live metrics stream, leaves the Training Metrics view empty until the bound; on a page with one, a
  selection drops the view's history whatever the pacer's state, which the ledger files as F-CANOPY-071 (by the
  source, not driven; round 1 of the ledger's review, Lane 12-B2; round 3, Lane 12-R3A; rounds 4 to 7, Lanes
  12-R4B, 12-R5A and 12-R7B).""",
    ),
    (
        README,
        """  The ledger files the merge's cost as F-CANOPY-069 (OPEN; P1 on canopy's manual, which F-CANOPY-004's during-run
  freshness row does not reach on these idle legs; P2 if the owner extends that row to idle pages), and the""",
        """  The ledger files the merge's cost as F-CANOPY-069 (OPEN; P2 pending a live drive, though by the source a page
  where the parent's bar applied, and an interaction made during the hold, would make it P1), and the""",
    ),
]

# The record states the pass's own size; fill it in from SUBS, so the number cannot drift from the list.
_COUNTS = {"__N_LEDGER__": str(sum(1 for p, _o, _n in SUBS if p == LEDGER)), "__N_README__": str(sum(1 for p, _o, _n in SUBS if p == README))}
SUBS = [(p, o, n.replace("__N_LEDGER__", _COUNTS["__N_LEDGER__"]).replace("__N_README__", _COUNTS["__N_README__"])) for p, o, n in SUBS]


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
    if args.check:
        print(f"all {len(SUBS)} substitutions match once, in order ({_COUNTS['__N_LEDGER__']} in the ledger, {_COUNTS['__N_README__']} in the README)")
        return 0
    for path, text in texts.items():
        Path(path).write_text(text, encoding="utf-8")
    print(f"applied {len(SUBS)} substitutions to {len(texts)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())

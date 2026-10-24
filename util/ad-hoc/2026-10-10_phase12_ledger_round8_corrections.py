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
"""Round 8's corrections to the canopy E2E ledger's Phase 12, replayable from the frozen commit ``2df398ec``.

Each substitution is an exact string that must occur exactly once in its file, both before the pass and at its own
turn, or the pass stops before writing anything. The lane that raised each change is named beside it; every figure
and source line was re-derived by the orchestrator before use (Phase 9's demo drive transcript; round 2's record;
canopy at ``25c5c887`` and ``4f69524b``; dash 4.2.0's renderer; the latency drive's and the status-bar census's
transcripts; F-CANOPY-067's entry; plan §11). Run from the juniper-ml worktree root on a tree whose two files equal
``2df398ec``'s:

    python3 util/ad-hoc/2026-10-10_phase12_ledger_round8_corrections.py [--check]

``--check`` reports whether every substitution matches once, in order, and writes nothing.
"""

import argparse
import sys
from pathlib import Path

LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
README = "reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md"

SUBS = [
    # ---- F-CANOPY-058's Status. Lane 12-R8B, finding 1: the no-stream selection case is a regression, not a limit.
    (
        LEDGER,
        """A second, also from the source and
  not driven: a successful model selection during a fetch,""",
        """A second, also from the source and
  not driven, now rated with F-CANOPY-069's second harm as a regression against the parent, whose rebuilt feeder
  keeps its initial call (round 8, Lane 12-R8B): a successful model selection during a fetch,""",
    ),
    # ---- The Summary.
    (
        LEDGER,
        """  the source two harms would make it P1; round 1, Lane 12-B1; rounds 3 to 7, Lanes 12-R3B, 12-R4B, 12-R5B,
  12-R6A, 12-R6B and 12-R7B).** One""",
        """  the source two harms would make it P1; round 1, Lane 12-B1; rounds 3 to 8, Lanes 12-R3B, 12-R4B, 12-R5B,
  12-R6A, 12-R6B, 12-R7B, 12-R8A and 12-R8B).** One""",
    ),
    # Lane 12-R8B, finding 3 and NIT (b): F-CANOPY-071's refill time, Between Hidden Units and its rounds.
    (
        LEDGER,
        """- **A model selection on a training page, filed as F-CANOPY-071 (OPEN; P2 pending a drive; round 6, Lane
  12-R6B).** By the source, on canopy#731 and its parent alike, a successful selection while the metrics stream is
  live drops the Training Metrics view's history, for up to the 500 new points the window holds, or until the
  stream goes stale, the view goes full or the page reloads (New findings; item 28).""",
        """- **A model selection on a training page, filed as F-CANOPY-071 (OPEN; P2 pending a drive; round 6, Lane
  12-R6B; bounded in rounds 7 and 8, Lanes 12-R7A, 12-R7B and 12-R8B).** By the source, on canopy#731 and its
  parent alike, a successful selection while the metrics stream is live drops the Training Metrics view's history,
  for up to the 500 new points the window holds, about 3.5–4 minutes on the demo legs, or until the stream goes
  stale, the view goes full or to Between Hidden Units, or the page reloads (New findings; item 28).""",
    ),
    # Lane 12-R8A, finding 1: the idle-page regime, not verified live.
    (
        LEDGER,
        """a display-mode change or a model selection
  during a hold after a failure, timed against the 16 s F-CANOPY-004's contract gives interaction-triggered renders
  (round 6, Lane 12-R6B);""",
        """a failure injected on an idle page
  where the parent's bar applies, timing the bar's recovery (round 8, Lanes 12-R8A and 12-R8B); a display-mode
  change or a model selection during a hold after a failure, timed against the 16 s F-CANOPY-004's contract gives
  interaction-triggered renders (round 6, Lane 12-R6B);""",
    ),
    # ---- New findings. Lanes 12-R8A (finding 1) and 12-R8B (findings 1 and 2): F-CANOPY-069's header.
    (
        LEDGER,
        """(P2 pending a live drive, though by the source a page where the parent's bar applied, and an interaction made during the hold, would make it P1; canopy repo; the cost canopy#731 discloses, measured in Phase 12, filed in round 1 of its review, Lane 12-B1, scoped in round 2, Lane 12-R2B, and re-rated in rounds 3 to 7, Lanes 12-R3B, 12-R4B, 12-R5B, 12-R6A, 12-R6B and 12-R7B; OPEN).**""",
        """(P2 pending a live drive, though by the source an idle page where the parent's bar applied, and an interaction made during a hold or a model selection that starts one, would make it P1; canopy repo; the cost canopy#731 discloses, measured in Phase 12, filed in round 1 of its review, Lane 12-B1, scoped in round 2, Lane 12-R2B, re-rated in rounds 3 to 7, Lanes 12-R3B, 12-R4B, 12-R5B, 12-R6A, 12-R6B and 12-R7B, and limited and widened in round 8, Lanes 12-R8A and 12-R8B; OPEN).**""",
    ),
    # Lane 12-R8B, NIT (c): the merge's idle bar froze its latency readout.
    (
        LEDGER,
        """  behaviour, P2 is cosmetic or drift). What was measured changed nothing a user would see: the regression, the
  metrics store's non-OK retry (31.1–34.1 s against 3.1–3.9 s), came on idle legs whose store the feeder wrote
  only at mount, and the status bar's 36.9 s and 37.1 s came against a parent whose bar applied none of 118 there
  (round 7, Lane 12-R7B). The two harms, both from the source and not driven:""",
        """  behaviour, P2 is cosmetic or drift). What was measured showed a user nothing worse than the parent did: the
  regression, the metrics store's non-OK retry (31.1–34.1 s against 3.1–3.9 s), came on idle legs whose store the
  feeder wrote only at mount, and the status bar's 36.9 s and 37.1 s came against a parent whose bar applied none
  of 118 there, so the hold froze only the merge's latency readout, the one field its bar changed on those legs,
  which the parent's bar never changed (round 7, Lane 12-R7B; round 8, Lane 12-R8B). The two harms, both from the
  source and not driven:""",
    ),
    # Lanes 12-R8A (finding 1) and 12-R8B (finding 2): the bar's harm is P1 only on an idle page.
    (
        LEDGER,
        """  - on a page where the parent's bar applied, as on Phase 9's demo legs, the bar's recovery goes from a tick to at
    least 30 s. On an idle page, canopy's manual governs it, read with no ruling as item 26 reads it (status
    indicators update every second, `docs/USER_MANUAL.md:175` at `25c5c887`), since the only steady-state row of
    the freshness contract the owner accepted with F-CANOPY-004, "best-effort; no freshness guarantee", reads
    "during-run"; if the owner's re-evaluation of the contract (item 3) extends that row to idle pages, this harm
    is P2;""",
        """  - on an idle page where the parent's bar applied, as on Phase 9's demo legs once their runs stopped (the parent's
    bar read Stopped 2.7 s after the stop), the bar's recovery goes from a tick to at least 30 s. There canopy's
    manual governs it, read with no ruling as item 26 reads it (status indicators update every second,
    `docs/USER_MANUAL.md:175` at `25c5c887`), since the only steady-state row of the freshness contract the owner
    accepted with F-CANOPY-004, "best-effort; no freshness guarantee", reads "during-run". During a run that row
    governs the bar, so on a training page this harm is P2 at most, and if the owner's re-evaluation of the
    contract (item 3) extends the row to idle pages, it is P2 there too. No page this phase measured the bar on was
    such a page: the parent's bar applied none of 118 on the trio's idle legs, and every round trip of the demo
    legs' latency drive exceeded the old 1 s tick it needs (round 8, Lanes 12-R8A and 12-R8B);""",
    ),
    # Lane 12-R8B, finding 1, its first fix: a model selection that starts a hold, folded into the second harm.
    (
        LEDGER,
        """  - an interaction made during the hold, a display-mode change, which waits behind the bound (`:588`), or a model
    selection, which leaves the lane to wait it out, can take 30 s or more, where the contract's row for
    interaction-triggered renders, which no run state limits, gives 16 s. The ledger scored M-CANDIDATES-07, a
    driven 3-of-3 breach of that row, FAIL against it, and left it unfiled only as F-CANOPY-004's own envelope
    (Phase 7); this breach would be canopy#731's, so the extension in item 3 does not reach it.""",
        """  - an interaction made during the hold, a display-mode change, which waits behind the bound (`:588`), or a model
    selection, which leaves the lane to wait it out, can take 30 s or more, where the contract's row for
    interaction-triggered renders, which no run state limits, gives 16 s. A model selection needs no failure to
    start such a hold: made while a metrics request is unacknowledged, on a page without a live metrics stream, its
    rebuild evicts the request in flight and dash 4.2.0 then drops the rebuilt feeder's initial call, whose only
    Input is the pacer's request store (`:2681`, `:4911`), so the Training Metrics view stays empty for the rest of
    the bound (F-CANOPY-058's Status). canopy#731 does not disclose this; it says the path costs at most one
    response (`:494-498`, `:4895-4898`). The parent's rebuilt feeder keeps its initial call, its Interval Input
    being no callback's Output (`:4761` at `4f69524b`), so by the source the case is a regression, though the
    parent's guard, released by the evicted request, could start an F-CANOPY-058 chain there. On the trio's idle
    legs a request was in flight a median 3.5–3.7 s of each 4.3–5.4 s cycle (The live checks on the merge) (round
    8, Lane 12-R8B). The ledger scored M-CANDIDATES-07, a driven 3-of-3 breach of the 16 s row, FAIL against it,
    and left it unfiled only as F-CANOPY-004's own envelope (Phase 7); this breach would be canopy#731's, so the
    extension in item 3 does not reach it.""",
    ),
    # Lane 12-R8B, finding 4: the rule for the contract's standing, with plan §11's exception.
    (
        LEDGER,
        """  The ledger rates against the owner's contract as against canopy's docs, which the owner ruled it must be in, and
  against canopy's manual where the contract is silent; item 28 owes the drive of both harms. Rounds 3 to 6 rated it""",
        """  The ledger rates against the owner's contract as against canopy's docs, which the owner ruled it must be in, and,
  where the contract is silent, against canopy's manual for a behaviour the code itself gets wrong, here one slower
  than the code it replaced; a manual that only differs from the code is drift, P2, as F-CANOPY-070 is (plan §11;
  round 8, Lane 12-R8B). Item 28 owes the drive of both harms. Rounds 3 to 6 rated it""",
    ),
    # Lane 12-R8B, finding 3: F-CANOPY-071's header, its bound, its drive and its rating.
    (
        LEDGER,
        """and bounded in round 7, Lanes 12-R7A and 12-R7B; OPEN).**""",
        """and bounded in rounds 7 and 8, Lanes 12-R7A, 12-R7B and 12-R8B; OPEN).**""",
    ),
    (
        LEDGER,
        """- **Bounded.** After 500 new frames the window is what it would have been, about 500 s at the demo stream's 1 s
  (`settings.py:275`); the full and Between Hidden Units views fetch the whole history (`dashboard_manager.py:8102`);
  and a 5 s gap in frames (`canopy_constants.py:522`) re-engages the REST window fetch.""",
        """- **Bounded.** After 500 new frames the window is what it would have been, about 3.5–4 minutes on the demo legs,
  which streamed 2.1–2.4 frames a second while training (192 and 212 epochs in 89.8 s,
  `2026-10-10_allow_arm_latency_drive.json`), one per epoch, emitted on step counts as well as on the backend's 1 s
  interval (`demo_mode.py:1397-1400`, `:1533-1536`; the interval set by `src/backend/__init__.py:85`, `:115`, not by
  `settings.py:275`); the full and Between Hidden Units views fetch the whole history (`dashboard_manager.py:8102`);
  and a 5 s gap in frames (`canopy_constants.py:522`) re-engages the REST window fetch (round 8, Lane 12-R8B).""",
    ),
    (
        LEDGER,
        """- **Not driven.** Item 28 owes a selection with nothing unacknowledged on a training page, on both commits, demo
  and cascor, timing the refill.""",
        """- **Not driven.** Item 28 owes a selection with nothing unacknowledged on a training page, on both commits, demo
  and cascor, timing the refill. Nor was it read whether, during a run, the display callback redraws the charts at
  all: if it is starved they stay without traces, which the clientside extension skips (Lane 12-R7B's unchecked
  item, recorded in round 8, Lane 12-R8B).""",
    ),
    (
        LEDGER,
        """- **Rating: P2 pending the drive**: a user-visible loss of the view's history, transient, since the window refills
  itself. Unlike F-CANOPY-067, whose mechanism was executed and only its effect unobserved, this one is read from
  the source alone (round 7, Lane 12-R7B).""",
        """- **Rating: P2 pending the drive**: a user-visible loss of the view's earlier history, every value it shows still
  correct. F-CANOPY-067's rule, P1 if wrong values persist beyond a few seconds, does not reach a loss of correct
  values, and the window takes minutes to refill, which F-CANOPY-067 would not call bounded to a few seconds (round
  8, Lane 12-R8B). Unlike F-CANOPY-067, whose mechanism was executed and only its effect unobserved, this one is
  read from the source alone (round 7, Lane 12-R7B).""",
    ),
    # ---- The Consensus record. Lane 12-R8A, NIT 2: round 6's live-stream edit, done in part.
    (
        LEDGER,
        """its finding 5's WebSocket badge, none of them done in round 6 and all done in
    round 7.""",
        """its finding 5's WebSocket badge, none of them done in round 6 but the
    live-stream case, in F-CANOPY-058's Status, the Summary and item 28, and all done in round 7 (corrected in round
    8, Lane 12-R8A).""",
    ),
    # Lanes 12-R8A (NIT 2) and 12-R8B (NIT (a)): Lane 12-R7A's verdict.
    (
        LEDGER,
        """Lane 12-R7A's three MINORs change an owed action;""",
        """One of Lane 12-R7A's three MINORs changes an owed action;""",
    ),
    # Round 8's record.
    (
        LEDGER,
        """  of F-CANOPY-071 on a cascor page, which cascor's frame rate sets.

### Matrix effect and counts""",
        """  of F-CANOPY-071 on a cascor page, which cascor's frame rate sets.

- **Round 8**: two lanes on the frozen `2df398ec`, briefed on round 7's pass only. Briefs are in
  `reports/e2e-canopy-2026-09-02/drafts/lane12R8{A,B}_phase12_ledger_brief.md`, and the reports, verbatim, in
  `reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round8.md`.
  - Lane 12-R8A replayed round 7's pass byte for byte, re-derived its figures, lines, quotes and counts with its own
    readers, rebuilt the 22 round-7 probes and ran each CodeQL-edited probe against its verbatim copy, with
    identical output, and matched both round-7 reports against the lanes' transcripts.
  - Lane 12-R8B was adversarial on the pass, replayed it too, read the merge's and the parent's rebuilt metrics
    feeders against dash 4.2.0's prune, and measured the demo legs' frame rate from the latency drive.
  - Their own probes are archived as `util/ad-hoc/2026-10-10_phase12_r8_{a,b}_*.py` (14 files) by
    `util/ad-hoc/2026-10-10_archive_phase12_lane_probes.py --round 8`, and the 7 CodeQL alerts the prescreen
    predicted on them fixed by `util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py --round r8`.
- **Verdicts.** Both returned SOUND-WITH-FIXES. Both found, independently, that F-CANOPY-069's bar harm makes it P1
  only on an idle page, which changes the drive item 28 owes (Lane 12-R8A, finding 1, a MINOR; Lane 12-R8B, finding
  2, a MAJOR), and Lane 12-R8B's finding 1 changes a disposition, so §4 of
  `JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md` requires round 9. No count moves.
- **What round 8 changed:**
  - F-CANOPY-069's bar harm, limited to an idle page where the parent's bar applied, as on Phase 9's demo legs once
    their runs stopped: during a run the contract's steady-state row governs the bar, so on a training page the
    harm is P2 at most; this phase measured the bar on no such page, item 28's drive must find one, and the
    Summary lists it as not verified live (Lanes 12-R8A, finding 1, and 12-R8B, finding 2);
  - F-CANOPY-069's interaction harm, widened to a model selection made while a metrics request is unacknowledged
    on a page without a live stream, which starts a hold with no failure. Round 7 recorded that case as a limit of
    the fix by round 2's rule, but round 2's rule also required a limit to be no regression against the parent, and
    by the source the parent's rebuilt feeder keeps its initial call (Lane 12-R8B, finding 1, its first fix).
    F-CANOPY-058's Status says so, and item 28's drive of that selection, timed against the 16 s row, rates it. No
    count moves;
  - the rule for the contract's standing, with plan §11's exception: where the contract is silent, the manual
    governs only a behaviour the code itself gets wrong, here one slower than the code it replaced, so F-CANOPY-070
    stays drift (Lane 12-R8B, finding 4);
  - F-CANOPY-071: its refill about 3.5–4 minutes on the demo legs, at the 2.1–2.4 frames a second they streamed,
    one per epoch, not 500 s at a 1 s that `settings.py:275` does not set; its rating rested on a loss of correct
    values, which F-CANOPY-067's few-seconds rule for wrong values does not reach, in place of "transient"; the
    display callback's starvation, Lane 12-R7B's unchecked item, stated; and the Summary's bullet given Between
    Hidden Units and its rounds (Lane 12-R8B, finding 3 and NIT (b));
  - wording: what was measured showed a user nothing worse than the parent, the merge's idle bar freezing only its
    latency readout (Lane 12-R8B, NIT (c)); the evidence README's "that contract" given its antecedent (Lane
    12-R8A, NIT 3); and round 7's record, one of Lane 12-R7A's MINORs changing an owed action, not three, and round
    6's record, its live-stream edit made in part (Lanes 12-R8A, NIT 2, and 12-R8B, NIT (a)).
  - Not taken: Lane 12-R8B's other fixes for its finding 1, filing the case as its own finding or stating why the
    16 s row does not reach it, since the case shares F-CANOPY-069's hold and its drive; its finding 3's other
    fix, rating F-CANOPY-071 as F-CANOPY-067 was, since F-CANOPY-067's rule is for wrong values; and the change both
    lanes proposed to round 7's record of the bar's harm, since a round's record states what that round did.
  - Lane 12-R8A's NIT 4, the archiver's docstring for round 7's directories, is corrected in that script.
  - The pass is replayable, this record included: `util/ad-hoc/2026-10-10_phase12_ledger_round8_corrections.py`,
    __N_LEDGER__ substitutions in the ledger and __N_README__ in the evidence README.
- **Re-derived by the orchestrator before applying:** Phase 9's demo drive
  (`reports/e2e-canopy-2026-09-02/transcripts/2026-09-23_f055_f025_allow_arm_demo_drive.json`), both legs training
  during the bar's census and the parent leg's bar reading Stopped 2.7 s after the stop; the contract's four rows;
  round 2's record of its rule, with its third leg; in canopy at `25c5c887`, the feeder's only Input, the pacer's
  request store (`dashboard_manager.py:2681`, `:4911`), and at `4f69524b`, the parent's Interval Input (`:4761`),
  which no callback outputs; dash 4.2.0's prune rule (`dash_renderer.dev.js:3113-3136`); the demo's emits, one
  epoch each (`demo_mode.py:1397-1400`, `:1533-1536`), and its backend's interval (`src/backend/__init__.py:85`,
  `:115`); the latency drive's 192 and 212 epochs in 89.8 s; F-CANOPY-067's few-seconds rule; plan §11; and the
  merge's idle bar, 19 changes in 150 s, every one its latency readout.
- **Slips.** Neither lane exported `TMPDIR` in every plain shell, nor Lane 12-R8A in about ten inline checks; every
  script of both lanes ran with it set.
- **What the evidence cannot support, added:** F-CANOPY-069's bar harm on an idle page where the parent's bar
  applies, which this phase did not measure; the parent's own recovery from a selection during a fetch, which its
  guard's release could slow (Lane 12-R8B); F-CANOPY-071's refill time beyond one 90 s window per demo leg, under
  concurrent load (Lane 12-R8B), and whether, during a run, its charts are redrawn at all (Lane 12-R7B's unchecked
  item); and that the metrics store was written only at mount during the injection runs themselves, which rests on
  the census runs on the same legs (Lane 12-R8A).

### Matrix effect and counts""",
    ),
    # ---- Matrix effect and counts.
    (
        LEDGER,
        """    nothing worse (Lanes 12-R3B, 12-R4B, 12-R5B, 12-R6A, 12-R6B and 12-R7B). F-CANOPY-070, filed in round 4, is P2
    as drift from round 6, and F-CANOPY-071 is filed in round 6 (Lane 12-R6B).""",
        """    nothing worse (Lanes 12-R3B, 12-R4B, 12-R5B, 12-R6A, 12-R6B and 12-R7B); round 8 limited its bar's harm to an
    idle page and took into its interaction harm a model selection that starts a hold (Lanes 12-R8A and 12-R8B).
    F-CANOPY-070, filed in round 4, is P2 as drift from round 6, and F-CANOPY-071 is filed in round 6 (Lane 12-R6B).""",
    ),
    # ---- Still owed, item 28. Lane 12-R8B, finding 1: the selection drive rates the second harm.
    (
        LEDGER,
        """since that claim ships in it (round
    4, Lane 12-R4B); a successful model selection with nothing unacknowledged""",
        """since that claim ships in it (round
    4, Lane 12-R4B), timed from the selection against F-CANOPY-004's 16 s, which on a page without a live stream
    rates F-CANOPY-069's second harm (round 8, Lane 12-R8B); a successful model selection with nothing unacknowledged""",
    ),
    # Lanes 12-R8A (finding 1) and 12-R8B (finding 2): the bar's drive, on an idle page.
    (
        LEDGER,
        """a failure injected on a page where the parent's bar applies, timing the bar's recovery
    on both commits, and a display-mode change, with a history longer than the window, and a model selection, each
    during the hold and timed from the interaction against F-CANOPY-004's 16 s: F-CANOPY-069's two harms, whose
    drive rates it (rounds 6 and 7, Lanes 12-R6B and 12-R7B);""",
        """a failure injected on an idle page where the parent's bar applies, shown
    applying first, such as a demo leg after its run stops, whose round trips stay under the old 1 s tick, timing the
    bar's recovery on both commits, and a display-mode change, with a history longer than the window, and a model
    selection, each during the hold and timed from the interaction against F-CANOPY-004's 16 s: F-CANOPY-069's two
    harms, whose drive rates it, the bar's harm only on an idle page (rounds 6 to 8, Lanes 12-R6B, 12-R7B, 12-R8A
    and 12-R8B);""",
    ),
    # ---- The evidence README. Lanes 12-R8A (finding 1, NIT 3) and 12-R8B (findings 1 and 2).
    (
        README,
        """  The ledger files the merge's cost as F-CANOPY-069 (OPEN; P2 pending a live drive, though by the source a page
  where the parent's bar applied, and an interaction made during the hold, would make it P1), and the
  manual's fixed update cadences, which state none of that contract, as F-CANOPY-070 (OPEN, P2, drift; the status
  bar applied about every 4.8 s on the merge's trio leg).""",
        """  The ledger files the merge's cost as F-CANOPY-069 (OPEN; P2 pending a live drive, though by the source an idle
  page where the parent's bar applied, and an interaction made during a hold or a model selection that starts one,
  would make it P1), and the manual's fixed update cadences, which state none of F-CANOPY-004's freshness contract,
  as F-CANOPY-070 (OPEN, P2, drift; the status bar applied about every 4.8 s on the merge's trio leg).""",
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

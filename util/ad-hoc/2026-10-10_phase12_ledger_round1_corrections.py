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
"""Round 1's corrections to the canopy E2E ledger's Phase 12, replayable from the frozen commit ``9d514232``.

Each substitution is an exact string that must occur exactly once in its file, or the pass stops before writing
anything. The lane that raised each change is named beside it. Run from the juniper-ml worktree root on a tree whose
three files equal ``9d514232``'s:

    python3 util/ad-hoc/2026-10-10_phase12_ledger_round1_corrections.py [--check]

``--check`` reports whether every substitution matches once, and writes nothing.
"""

import argparse
import sys
from pathlib import Path

LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
README = "reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md"
INJECTOR = "util/ad-hoc/2026-10-10_pacer_failure_injection.py"

SUBS = [
    # Lane 12-A1, F1: "the apply clamp alone" survives in the test's retraction of it.
    (
        LEDGER,
        """- **The canopy text Phase 11 listed as contradicted is corrected** at `25c5c887`. "the harmless window",
  "Self-healing, bounded to one cycle" and "the apply clamp alone" occur nowhere in `dashboard_manager.py` or
  `test_poll_gating.py`.""",
        """- **The canopy text Phase 11 listed as contradicted is corrected** at `25c5c887`. "the harmless window" and
  "Self-healing, bounded to one cycle" occur nowhere in `dashboard_manager.py` or `test_poll_gating.py`, and "the
  apply clamp alone" survives only in `test_poll_gating.py:254-256`, in the docstring's retraction of it (Lane 12-A1).""",
    ),
    # Lane 12-A1, F2: canopy#730 was the branch's base, not brought in by a merge.
    (
        LEDGER,
        """Then three merges of `main` into the branch, `13dcc58a`, `d777a86e` and `13834945`, which
  brought in canopy#730, #732, #733 and #734.""",
        """Then three merges of `main` into the branch, `13dcc58a`, `d777a86e` and `13834945`, which
  brought in canopy#732, #733 and #734; canopy#730 (`be9085e7`) was the branch's base (Lane 12-A1).""",
    ),
    # Lane 12-A1, F3: :1038 and :1113 are the websocket transport's releases, which canopy never takes.
    (
        LEDGER,
        """- **On the parent, a network failure on the metrics store is recovered only by the watchdog.** dash 4.2.0 releases a
  `running=` guard only from `completeJob()` (`dash_renderer.dev.js:931`, `:1038`, `:1113`), which a rejected `fetch`
  never reaches (`handleError`, `:987-998`; the outer error path, `:1363-1449`, dispatches no release).""",
        """- **On the parent, a network failure on the metrics store is recovered, on a page left alone, only by the
  watchdog.** On the HTTP transport canopy uses, dash 4.2.0 releases a `running=` guard only from `completeJob()`
  (`dash_renderer.dev.js:925-937`, called at `:966`, `:970`, `:979` and `:983`), which a rejected `fetch` never
  reaches (`handleError`, `:987-998`; the outer error path, `:1363-1449`, dispatches no release). `:1038` and `:1113`
  are the websocket transport's releases, which canopy never takes (Lane 12-A1). A tab switch or a clamp release
  would also have re-enabled the lane through the gate; no one made one on these pages.""",
    ),
    # Lane 12-A1, F4: the pacer also writes on the stale re-issue.
    (
        LEDGER,
        """  (Phase 12).** The feeder is paced by request/ack: its only Input is `status-bar-request`, which a clientside
  pacer on `fast-update-interval` writes only once the feeder's ack has echoed the last request.""",
        """  (Phase 12).** The feeder is paced by request/ack: its only Input is `status-bar-request`, which a clientside
  pacer on `fast-update-interval` writes only once the feeder's ack has echoed the last request, or once that
  request is past its stale bound.""",
    ),
    # Lane 12-A1, F3 and F5, in the evidence README.
    (
        README,
        """- **The parent's network failures are recovered only by the watchdog, at a time its clock decides.** Each abort
  left the lane disabled, with no change of `disabled`, until the watchdog's fire. dash 4.2.0 releases a `running=`
  guard only from `completeJob()`, which a rejected `fetch` never reaches (the injector's docstring has the lines).""",
        """- **On a page left alone, the parent's network failures are recovered only by the watchdog, at a time its clock
  decides.** Each abort left the lane disabled, with no change of `disabled`, until the watchdog's fire. On the HTTP
  transport canopy uses, dash 4.2.0 releases a `running=` guard only from `completeJob()`, which a rejected `fetch`
  never reaches (the injector's docstring has the lines). A tab switch or a clamp release would also have
  re-enabled the lane through the gate; none was made.""",
    ),
    # Lane 12-A2, F2: on the demo merge leg T-apply's clamp WAS applied; it missed under the clamp, as on :8052.
    # Lane 12-B2, F9: the parent's "T-apply" set no clamp and released one anyway, a bare gate write.
    (
        README,
        """- **Triggers.** The merge: T-gate and T-apply MISSED (few requests stay in flight the 1.5 s a trigger waits for),
  T-tab and T-mode NO-EFFECT. The parent: T-gate, T-tab and T-mode NO-EFFECT, and T-apply CONTAINED (its release
  landed with a request in flight, and nothing was evicted).""",
        """- **Triggers.** The merge: T-gate MISSED (no request stayed in flight the 1.5 s it waits for, within its
  120 s); T-apply MISSED as on `:8052`: its clamp was applied (the 61.7 s episode), the pacer issued nothing under
  it, and after E-3's release the next requests were in flight under 1 s (Lane 12-A2); T-tab and T-mode
  NO-EFFECT. The parent: T-gate, T-tab and T-mode NO-EFFECT. Its "T-apply" was no Apply: the census's first wait
  found no request in flight 1.5 s, so it set no clamp (the page's gate log has no `true`), and it then released
  one anyway, a bare gate write that re-enabled the lane under request 211 and evicted nothing, scored CONTAINED:
  in effect a second T-gate (Lane 12-B2). Round 1 of the ledger's review repaired the census to score such a run
  MISSED.""",
    ),
    # Lane 12-A2, F3: the clock's start is deduced from the 30 s threshold, not recorded.
    (
        LEDGER,
        """  description. On the parent `4f69524b`, Phase 12 observed this predicate once more, at the write: a fire
  20.5 s after a network failure, from a clock that had started before the failure, on samples of healthy
  requests.""",
        """  description. On the parent `4f69524b`, Phase 12 recorded a fire of this watchdog 20.5 s after a network
  failure, which by its 30 s threshold must have come from a clock started before the failure, on samples of
  healthy requests (the clock's start is deduced, not recorded; Lane 12-A2). The parent's census on the trio's
  legs the same morning, run in round 1 of Phase 12's review, read this predicate at all 7 of its fires, the lane
  enabled 13.1–14.8 s of the 30 s before each, and 4 of them began eviction runs of up to 8 (F-CANOPY-058).
  Verified as an absence: the merge's wiring has no watchdog, so no census could fire one; on headless Chromium
  with dash 4.2.0 (Phase 12, item 28).""",
    ),
    (
        LEDGER,
        """  eviction. On the parent this phase observed its predicate at the write: a fire 20.5 s after a network failure,
  from a clock already running on samples of healthy requests (The cost).""",
        """  eviction. On the parent this phase recorded a fire at the write 20.5 s after a network failure, which by the
  watchdog's 30 s threshold came from a clock already running before the failure, on samples of healthy requests:
  its predicate, deduced, not recorded (The cost; Lane 12-A2). The parent's same-morning census read it at 7 of 7
  fires (round 1; The live checks on the merge).""",
    ),
    # Lane 12-B2, F3: the parent's same-morning control, in F-CANOPY-058's status.
    (
        LEDGER,
        """  census runs on the trio's legs and 381 on a training demo leg, and 912 on the branch, ended with none evicted,
  while the parent's training demo leg showed the mechanism once, a run of one.""",
        """  census runs on the trio's legs and 381 on a training demo leg, and 912 on the branch, ended with none evicted,
  while the parent's training demo leg showed the mechanism once, a run of one, and the parent's same-morning
  control on the trio's legs 20 times, in four runs of up to 8, each begun by a false watchdog fire (round 1,
  Lane 12-B2).""",
    ),
    # Lanes 12-A3 (F3), 12-B1 (F3, 8f, 8g) and 12-B2 (F2, F3): F-CANOPY-058's Status, its figures, control and limits.
    (
        LEDGER,
        """  feeder by request/ack, with the display mode an Input of the pacer and State of the feeder. On the merge,
  607 feeder requests in two 25-minute census runs on the trio's legs, and 381 in a census on a training demo
  leg with its metrics stream live, ended with none evicted, and the release trace found no `running=`
  release; the branch's four runs add 912. On the parent `4f69524b`'s training demo leg the release trace read
  this mechanism once, a run of one. The minutes below were reached only in synthetic repros of the guard and
  need no drive. Not tested live: a trigger fired and scored in mid-request (Phase 12, item 25). What follows
  describes `main` before canopy#731.""",
        """  feeder by request/ack, with the display mode an Input of the pacer and State of the feeder. On the merge,
  607 feeder requests that ended in two 25-minute census runs on the trio's legs and 381 in a census on a
  training demo leg (its stream read live on a fresh page afterwards, not on the census page), none evicted, and
  the release trace found no `running=` release; the branch's four runs add 912. On the parent `4f69524b` the
  release trace read this mechanism once on its training demo leg, a run of one, and 20 times on its trio leg the
  same morning, in four runs of up to 8, each begun by a watchdog fire (Phase 12, round 1). The minutes below
  were reached only in synthetic repros of the guard and need no drive. Not tested live: a trigger fired and
  scored in mid-request (item 25); a history that grows while the stream is stale or the view is full, the only
  state in which this loss shows (below); cascor training, dash 4.4.1 and any browser but headless Chromium
  (item 28). What follows describes `main` before canopy#731.""",
    ),
    # Lanes 12-B1 (F7) and 12-B2 (F1): item 24's instrument repair, done.
    (
        LEDGER,
        """- **Item 24 is DONE.** Two 25-minute census runs on the merge found no eviction, and the release trace found no
  `running=` release in either, the lane disabled only under the Apply clamp. The fix keeps no watchdog, so there is
  no watchdog rate to measure. The readers' push-order comparison that item 24 asked for before these runs was not
  added: with one disabled episode per run, there was no alternation to compare. It is owed again only if a
  guarded lane is traced (this phase traced one, the parent's training demo leg: 356 disabled episodes, no
  alternation break).""",
        """- **Item 24 is DONE**, its instrument repair in round 1 of this phase's review. Two 25-minute census runs on the
  merge found no eviction, and the release trace found no `running=` release in either, the lane disabled only
  under the Apply clamp. The fix keeps no watchdog, so there is no watchdog rate to measure. This phase's first
  version closed the item without the push-order comparison it asked for before these runs, though the phase
  traced a guarded lane (Lanes 12-B1 and 12-B2). It is now added: the release trace and the replay walk the lane
  records in push order, compare the walk's changes with their type selection and exit 2 on any difference, and
  the trace's `--self-test` refuses a transcript with an alternation break or a difference, with two new known
  answers: (f) a disable and its enable re-typed as non-thunk records, which only the walk sees, and (g) one
  innermost record dropped. On all eleven census v2 transcripts in the evidence tree the walk equals the
  selection, in order: 617 and 610 changes in the 2026-10-05 runs, 713 on the parent's training demo leg, 571 on
  its trio leg's control, and 3 in each pacer run. `--self-test` passes 7 of 7 on both 2026-10-05 runs and on the
  control; on the parent's demo leg (b) and (e) cannot be built (no disabled episode past 31 s, no eviction run)
  and the other five pass. `util/ad-hoc/2026-10-10_push_order_repair_known_answers.py` shows both readers and
  `--self-test` exiting 2 on a re-typed pair and on a dropped record, and 0 on the original. The control's
  transcript also exposed a crash in the trace, a fire with the run's last, still-open request in flight, now
  handled.""",
    ),
    # Lane 12-A2, F4: "later" pointed at the eviction; the 2.4 s is from entering watched. Lane 12-B2, F14: what made
    # request 110 is unidentified (re-derived by 2026-10-10_phase12_round1_claim_checks.py: 110 entered at 253.13 s,
    # not ~252.85 s, which is 109's eviction).
    (
        LEDGER,
        """    The one eviction is F-CANOPY-058's mechanism, read by the release trace: request 109 was evicted 0.2 s after
    it entered `watched`, in T-tab's window, and its discarded response landed 2.4 s later and released the lane
    under request 110, which was answered, ending the run at one.""",
        """    The one eviction is F-CANOPY-058's mechanism, read by the release trace: request 109 was evicted 0.2 s after
    it entered `watched`, in T-tab's window, and its discarded response landed 2.4 s after it entered and released
    the lane under request 110, which was answered, ending the run at one (Lane 12-A2). What made request 110 is not
    identified: it entered `watched` at 253.13 s, 0.48 s after 109, while the lane had been disabled since
    252.65 s with no enable, fire or gate write between, so it was no tick of the lane's Interval; T-tab's
    re-enabling gate write (250.27 s) came before 109's dispatch, and T-tab's TOOK read false (Lane 12-B2,
    re-derived by `util/ad-hoc/2026-10-10_phase12_round1_claim_checks.py`).""",
    ),
    # Lane 12-A2, F5 and Lane 12-A3, F4: run 1's 7.1 s has no recorded fire; the raw maximum is 40.5 s. Lane 12-B1,
    # F2 and F4: the cost is filed as F-CANOPY-069, and each figure runs to the next REQUEST, not the next applied
    # answer. Lane 12-B2, F5: on a page in use the parent recovers sooner; the merge does not.
    (
        LEDGER,
        """- **The cost canopy#731 discloses, measured.** One failed request, an HTTP 500 or a network abort answered in the
  browser, held the merge's lane for 30–37 s, the page's stale bound. On the parent a 500 was retried in 1–4 s
  (both lanes) and a network abort on the status bar in 0.9 s, while after a network abort the metrics store asked
  again only once the strand watchdog had fired, 7–41 s after the abort, as the watchdog's clock happened to stand
  (The cost).""",
        """- **The cost canopy#731 discloses, measured, and filed as F-CANOPY-069 (P2, OPEN; round 1, Lane 12-B1).** One
  failed request, an HTTP 500 or a network abort answered in the browser, held the merge's lane for 30–37 s, the
  page's stale bound, to its next request, a `stale` re-issue; the next `tick`, which the pacer writes only once
  that re-issue is acknowledged, came 35–42 s after the failure. On the parent a 500 was retried in 1–4 s (both
  lanes) and a network abort on the status bar in 0.9 s, each to the next request, while after a network abort
  the metrics store asked again 7.1–40.5 s later, after a strand-watchdog fire in each of the three cases the shim
  recorded (run 2; run 1 had no shim), as the watchdog's clock happened to stand. A page in use would recover the
  parent sooner, through a tab switch, an Apply's end or a display-mode change, and the merge only at the bound or
  on a reload (by the source, not driven; Lane 12-B2) (The cost).""",
    ),
    # Lane 12-A2, F6: the wait came before the second request was sent, on both legs.
    (
        README,
        """- **Why the button enabled 31.7 s after the bar did** is not measured. The gate reads the experimental flag as
  State from `experimental-flags-store`. A first response computed before that store had loaded would hold the
  button disabled until a later one, which at these round trips came tens of seconds later.""",
        """- **Why the button enabled 31.7 s after the bar did** is not measured. The gate reads the experimental flag as
  State from `experimental-flags-store`, and a first response computed before that store had loaded would hold the
  button disabled until a later one. The page sent its second status-bar request 30.6 s after its first, and the
  button enabled with that request's answer; the parent's page also sent none for 29.9 s at the same point. Why
  each page waited is not recorded (Lane 12-A2).""",
    ),
    (
        LEDGER,
        """  - Why the merge's button enabled 31.7 s after its bar did is not measured. The gate reads the experimental flag
    as State from `experimental-flags-store`, and a response computed before that store loaded would hold the
    button until a later one.""",
        """  - Why the merge's button enabled 31.7 s after its bar did is not measured. The gate reads the experimental flag
    as State from `experimental-flags-store`, and a response computed before that store loaded would hold the
    button until a later one. The page sent its second status-bar request 30.6 s after its first, and the button
    enabled with its answer; the parent's page also sent none for 29.9 s at the same point, for a reason not
    recorded (Lane 12-A2).""",
    ),
    # Lane 12-A2, could-not-check: the 6.5 reading has no file; say where it comes from.
    (
        README,
        """- A virus scan (`clamscan`) ran throughout. The 1-minute load averages read before and after the runs ranged
  2.1–5.6; readings taken during run 1 while the demo legs trained reached 6.5.""",
        """- A virus scan (`clamscan`) ran throughout. The 1-minute load averages read before and after the runs ranged
  2.1–5.6. Two readings taken by hand during run 1, at about 06:12 while the demo legs trained, were 6.14 and 6.45;
  they are in the orchestrating session's transcript, not in a file here (Lane 12-A2).""",
    ),
    # Lane 12-A1, F3, in the injector's docstring (a claim, not behaviour; the instrument's code is unchanged).
    (
        INJECTOR,
        """                  parent metrics/abort asked again after 7.1 s, not the 30-41 s predicted. dash 4.2.0 releases a
                  ``running=`` guard only from ``completeJob()`` (``dash_renderer.dev.js:931``, ``:1038``,
                  ``:1113``), which a rejected ``fetch`` never reaches (``handleError``, ``:987-998``; the outer
                  error path ``:1363-1449`` dispatches no release either).""",
        """                  parent metrics/abort asked again after 7.1 s, not the 30-41 s predicted. On the HTTP transport
                  canopy uses, dash 4.2.0 releases a ``running=`` guard only from ``completeJob()``
                  (``dash_renderer.dev.js:925-937``, called at ``:966``, ``:970``, ``:979`` and ``:983``), which a
                  rejected ``fetch`` never reaches (``handleError``, ``:987-998``; the outer error path
                  ``:1363-1449`` dispatches no release either). ``:1038`` and ``:1113`` are the websocket
                  transport's releases, which canopy never takes (corrected in round 1 of Phase 12's review, Lane
                  12-A1; the first version of this docstring cited them as ``completeJob()``'s).""",
    ),
    # ---- Lanes 12-A3, 12-B1 and 12-B2, in document order. Figures re-derived by
    # ---- util/ad-hoc/2026-10-10_phase12_round1_claim_checks.py before use.
    # Lane 12-B2, F3 (and table row 11): the F-058 census had no parent beside it; its control ran in round 1.
    # Lanes 12-A3 (F2) and 12-B2 (F4): census run 1's prediction came 17 minutes into it.
    (
        LEDGER,
        """  live checks before the merge served the branch, never the merge. This phase's checks ran on the merge, each
  beside its first parent `4f69524b`, so each pair differs by canopy#731 alone. The evidence is in
  `reports/e2e-canopy-2026-09-02/pacer-merged-live/`, indexed by its README, which also holds each run's
  prediction, written before the run.""",
        """  live checks before the merge served the branch, never the merge. This phase's checks ran on the merge against
  its first parent `4f69524b`, so each pair differs by canopy#731 alone. Each pair ran one leg after the other in
  one session, except F-CANOPY-058's census on the trio's legs, whose parent control ran only in round 1 of this
  phase's review, the same morning, 08:39–09:04, an hour after the merge's second run (Lane 12-B2). The evidence
  is in `reports/e2e-canopy-2026-09-02/pacer-merged-live/`, indexed by its README, which also holds each run's
  predicted outcome, written before the run, except census run 1's, written 17 minutes into it, after its
  T-apply had read MISSED; its evictions and its other triggers' outcomes were fixed before it, in the 2026-10-08
  wrapper's docstring (Lanes 12-A3 and 12-B2).""",
    ),
    # Lanes 12-A3 (F3) and 12-B1 (8f, 8g): 608 requests, one open; the stream's liveness was read on a fresh page.
    # Lane 12-B2, F3: the parent's same-day control, run in round 1.
    (
        LEDGER,
        """  - F-CANOPY-058: 607 feeder requests in two 25-minute census runs on the merge, and 381 in a census on a training
    demo leg with its metrics stream live, all ended with none evicted. The release trace finds no `running=`
    release in any of them; the merge's lane was disabled only under the census's Apply clamp. The branch's four
    runs add 912, none evicted.""",
        """  - F-CANOPY-058: 607 feeder requests that ended in two 25-minute census runs on the merge (a 608th was open at
    close) and 381 in a census on a training demo leg, none evicted; that leg's metrics stream read live on a fresh
    page afterwards, not on the census page (Lanes 12-A3 and 12-B1). The release trace finds no `running=` release
    in any of them; the merge's lane was disabled only under the census's Apply clamp. The branch's four runs add
    912, none evicted. The same census on the parent's trio leg, the same morning (round 1 of this phase's review),
    evicted 20 of 284, every one by this finding's mechanism, in four runs of up to 8 (Lane 12-B2).""",
    ),
    # Lane 12-B2, F3: the parent's control also read F-CANOPY-068's predicate at every fire.
    (
        LEDGER,
        """  - F-CANOPY-068: the watchdog is gone from the wiring the merge serves, so it cannot fire. The two census runs'
    10 idle minutes each, on a healthy ~5 s cycle, had no eviction.""",
        """  - F-CANOPY-068: the watchdog is gone from the wiring the merge serves, so it cannot fire. The two census runs'
    10 idle minutes each, on a healthy ~5 s cycle, had no eviction. On the parent's same-morning control the
    watchdog fired 7 times, each with the lane enabled for 13.1–14.8 s of the 30 s before it, and 4 of the fires
    began those four eviction runs.""",
    ),
    # Lane 12-B1, 8f: the demo legs trained, page-less, during census run 1; round 1's two runs, and their load.
    (
        LEDGER,
        """sessions' work. The census runs on the trio's legs and F-CANOPY-055's census ran with no other check driving a page;
the other checks ran two at a time on different legs, as the evidence README's timeline records.""",
        """sessions' work. The census runs on the trio's legs and F-CANOPY-055's census ran with no other check driving a page,
though the demo legs trained, with no page open, for census run 1's first nine minutes (Lane 12-B1); the other
checks ran two at a time on different legs, as the evidence README's timeline records. Round 1 of this phase's
review added two runs, each with no other check driving a page: the full-history cadence on the demo legs
(08:32–08:39) and the parent's F-058 census on `:8053` (08:39–09:04), under a higher load, 4.53 before and 6.61
after.""",
    ),
    # Lane 12-B2, F3 and Lane 12-B1, 8f: the census's legs, and the parent's control row.
    (
        LEDGER,
        """- **F-CANOPY-058's census v2, twice, on `:8052`**, unchanged through `2026-10-08_f058_census_v2_on_pacer_leg.py`,
  with its default windows, alone on the verify legs:

  | run | scored windows: evicted / resolved | whole transcript: answered / evicted | median cycle by window | in flight: median / max | release trace | 1-min load before / after |
  |---|---|---|---|---|---|---|
  | 1 | 0 / 287 | 304 / 0 (1 open at close) | 4.3–5.4 s | 3.7 / 5.3 s | no release; one disabled episode, 62.2 s, under the Apply clamp | 2.08 / 3.63 |
  | 2 | 0 / 286 | 303 / 0 | 4.4–4.9 s | 3.5 / 5.4 s | no release; one disabled episode, 61.2 s, under the Apply clamp | 4.71 / 4.05 |""",
        """- **F-CANOPY-058's census v2, twice, on `:8052`**, unchanged through `2026-10-08_f058_census_v2_on_pacer_leg.py`,
  with its default windows, the only page driven (the demo legs trained, with no page open, until 06:12:20, nine
  minutes into run 1; Lane 12-B1); and once on the parent's `:8053`, through the census itself, in round 1 of this
  phase's review, as their same-day control (`util/ad-hoc/2026-10-10_parent_census_control_run.bash`, its
  prediction its log's first line; Lane 12-B2):

  | run | scored windows: evicted / resolved | whole transcript: answered / evicted | median cycle by window | in flight: median / max | release trace | 1-min load before / after |
  |---|---|---|---|---|---|---|
  | 1 | 0 / 287 | 304 / 0 (1 open at close) | 4.3–5.4 s | 3.7 / 5.3 s | no release; one disabled episode, 62.2 s, under the Apply clamp | 2.08 / 3.63 |
  | 2 | 0 / 286 | 303 / 0 | 4.4–4.9 s | 3.5 / 5.4 s | no release; one disabled episode, 61.2 s, under the Apply clamp | 4.71 / 4.05 |
  | parent, `4f69524b` (round 1) | 20 / 269 | 263 / 20 (1 open at close) | 5.1–5.5 s | 3.0 / 4.7 s | 275 releases: 255 own, 20 late, each under its evicted request's successor; 285 disabled episodes, median 2.9 s; 7 watchdog fires | 4.53 / 6.61 |""",
    ),
    # Lane 12-B2, F3: the parent's control, scored as the merge's runs were.
    (
        LEDGER,
        """    near the old watchdog's 5 s period: run 1, 128 answered, none evicted, cycle 4.8 s; run 2, 124 answered, none evicted, cycle 4.8 s.
- **The same census on the demo legs while they trained**""",
        """    near the old watchdog's 5 s period: run 1, 128 answered, none evicted, cycle 4.8 s; run 2, 124 answered, none evicted, cycle 4.8 s.
  - **The parent's control, AS PREDICTED** (at least one eviction and at least one false fire). Baseline CLEAN;
    T-gate took, and its window's 8 evictions came in two runs begun by watchdog fires 15 s and 75 s after it;
    T-tab and T-mode NO-EFFECT; T-apply MISSED with its clamp set, as on the merge; the idle window had 108
    answered and 12 evicted, in two runs, each begun by a fire. The release trace reads all 20 evictions as
    F-CANOPY-058's mechanism, each a late release under its successor, none unassigned or ambiguous, and all 7
    fires as F-CANOPY-068's, the lane enabled 13.1–14.8 s of the 30 s before each; 4 of the fires began the four
    runs, of 2, 6, 4 and 8. Its `--self-test` passes 7 of 7, and its push-order walk equals its type selection (571
    changes). The replay finds a median of 8 fires over 500 sampling phases at 5,000 ms against 1 over 500 random
    ones (no fire in 90), against 7 observed. It ran an hour after the merge's second run, under a higher load, so
    it shows that these legs still reproduce both findings on the parent that morning; it is not a concurrent
    control.
- **The same census on the demo legs while they trained**""",
    ),
    # Lane 12-B2, F8: on a slow page every release leaves the switch disabled (the Summary's F-055 bullet).
    (
        LEDGER,
        """    NEVER-APPLIES on the parent, 0 of 118, in one session. F-CANOPY-025's allow arm, which rides the same feeder,
    lands on the merge and never on the parent, on demo legs whose every round trip exceeded the old 1 s tick.""",
        """    NEVER-APPLIES on the parent, 0 of 118, in one session. F-CANOPY-025's allow arm, which rides the same feeder,
    lands on the merge and never on the parent, on demo legs whose every round trip exceeded the old 1 s tick, so
    on a page that slow canopy's latest release, 0.8.1, whose feeder is the parent's, leaves the Live Dataset
    Switch disabled (item 27; Lane 12-B2).""",
    ),
    # Lane 12-B1, F1: the full-history period is five of the lane's cycles, which the page sets; measured on the demo
    # legs in round 1 (2026-10-10_pacer_demo_full_mode_cadence_pair.bash).
    (
        LEDGER,
        """- **canopy text contradicted by measurement.** canopy#731's expectation that a full view refetches the whole
  history "roughly every 5-10 s" does not hold: 24.0 s on the merge, against 26.8 s on the parent (Full-history
  refetches; item 29).""",
        """- **canopy text contradicted by measurement, on one page of two.** canopy#731 expects a full view to refetch
  the whole history "roughly every 5-10 s". The period is five of the lane's cycles, which the page sets: on the
  merge, 24.0 s on the trio's idle legs (26.8 s on the parent) and, measured in round 1 of this phase's review,
  9.5 s on a training demo leg (13.4 s on the parent) (Lane 12-B1; Full-history refetches; item 29).""",
    ),
    # Lane 12-B2, finding 13 and table row 23: "installed" is too broad; the JuniperCanopy1 editable install is main.
    (
        LEDGER,
        """- **Unreleased.** canopy's latest release is still 0.8.1 (2026-09-18), so every installed canopy still has the
  guard and the watchdog (item 27).""",
        """- **Unreleased.** canopy's latest release is still 0.8.1 (2026-09-18), so what installs from a release, the PyPI
  wheel or the published image, still has the guard and the watchdog, and on a slow page F-CANOPY-055's frozen bar
  and F-CANOPY-025's disabled switch (item 27; Lane 12-B2).""",
    ),
    # Lane 12-B1, F3 and Lane 12-B2, F2: the limits were not stated with each status; F-058's own regime was missing.
    (
        LEDGER,
        """- **Not verified live**, and stated with each status: a trigger fired and scored in mid-request on a live leg (item
  25), cascor training (only demo training was run), and dash 4.4.1, which canopy's lock ships (item 28).""",
        """- **Not verified live**, and now stated in each status (round 1, Lanes 12-B1 and 12-B2): a trigger fired and
  scored in mid-request on a live leg (item 25); cascor training (only demo training was run); a history that
  grows while the metrics stream is stale or the view is full, the only state in which F-CANOPY-058's loss shows
  (the trio's legs were idle, and the demo legs' stream was live); dash 4.4.1, which canopy's lock ships; and any
  browser but headless Chromium (item 28).""",
    ),
    # Lane 12-B1, F2: F-CANOPY-069 filed, P2, OPEN.
    (
        LEDGER,
        """- **Counts** (`e2e_finding_triage.py`): 79 findings, **56 fixed**, 1 accepted, 2 withdrawn, **20 open**; no open
  P0, **4 open P1** and 16 open P2. F-CANOPY-068 no longer moves an open count by the owner's ruling (Matrix effect
  and counts).""",
        """- **Counts** (`e2e_finding_triage.py`): 80 findings, **56 fixed**, 1 accepted, 2 withdrawn, **21 open**; no open
  P0, **4 open P1** and 17 open P2, F-CANOPY-069 the new one. F-CANOPY-068 no longer moves an open count by the
  owner's ruling (Matrix effect and counts).""",
    ),
    # Lane 12-B1, F5: only an acknowledged request raises the bound, so a page slower than its bound applies nothing.
    (
        LEDGER,
        """    (`Math.max`, `:585`), so a slow request raises the bound for the life of the page;""",
        """    (`Math.max`, `:585`), so a slow request raises the bound for the life of the page. Only an acknowledged
    request raises it (`:581-585`): one slower than the bound is re-issued over and evicted, so a page whose round
    trips rise above its bound, above 30 s before a slower one was answered, past three times the longest answered,
    or above 120 s, re-requests at the bound and applies nothing while they stay there, F-CANOPY-055's symptom at a
    30–120 s period (by the source, not driven; round 1, Lane 12-B1; F-CANOPY-069);""",
    ),
    # Lane 12-B2, F15: a display-mode change still issues an `extra` request under the clamp.
    (
        LEDGER,
        """  - the metrics feeder's display mode is State of the feeder and an Input of its pacer, compared by value;""",
        """  - the metrics feeder's display mode is State of the feeder and an Input of its pacer, compared by value, so a
    display-mode change issues an `extra` request even while the Apply clamp holds the lane's Interval, though never
    over an unanswered request younger than the bound, which the pacer checks first (`:588`, before `:593`; round 1,
    Lane 12-B2);""",
    ),
    # Lane 12-B2, finding 13 and table row 23, in the canopy#731 section.
    (
        LEDGER,
        """- **Unreleased.** canopy's latest release, on GitHub and on PyPI, is still 0.8.1 (2026-09-18). Every installed
  canopy, the PyPI wheel and the published image, still has the guard and the watchdog.""",
        """- **Unreleased.** canopy's latest release, on GitHub and on PyPI, is still 0.8.1 (2026-09-18). It has the guard and
  the watchdog, as 0.8.0 did, and so do its PyPI wheel and its published image; an editable install of `main`, as
  the `JuniperCanopy1` environment's is, does not (round 1, Lane 12-B2).""",
    ),
    # Lane 12-A3, table row "wiring": neither comparison tool can see a change inside a clientside function.
    (
        LEDGER,
        """    feeder with two Inputs, and the watchdog) and four added (the two paced feeders and the two pacers)
    (`util/ad-hoc/2026-10-10_dash_dependencies_diff.py`).""",
        """    feeder with two Inputs, and the watchdog) and four added (the two paced feeders and the two pacers)
    (`util/ad-hoc/2026-10-10_dash_dependencies_diff.py`). Both comparison tools reduce a clientside function to a
    flag and an output to its text before the first `@`, so neither can see a change inside a pacer; round 1 of
    this phase's review compared the 39 clientside functions' hashes directly, and all of `:8052`'s match the
    merge's tree (Lane 12-A3).""",
    ),
    # Lane 12-B2, F15 and F7: "issues nothing" holds for ticks only; the clamp's completion edge was seen live.
    (
        LEDGER,
        """    the pacer no longer does (a gate write onto a disabled lane, a second request while one is open). T-apply read
    MISSED in both runs: the pacer issues nothing under the clamp, and E-3's 60 s release came too late
    in the census's wait for a request to be in flight 1 s. It tests no mid-request release, as on the branch.""",
        """    the pacer no longer does (a gate write onto a disabled lane, a second request while one is open). T-apply read
    MISSED in both runs: the pacer issues no tick under the clamp, and E-3's 60 s release came too late
    in the census's wait for a request to be in flight 1 s. It tests no mid-request release, as on the branch.
    It did catch the clamp's other edge: in run 2 request 139, in flight when the clamp was set (659.86 s), was
    answered 0.58 s later, and the lane stayed disabled until the release 61.2 s after the set, so the completion
    did not defeat the clamp; on the training demo leg likewise, request 250 answered 0.30 s after the set (round 1,
    Lane 12-B2). Run 1 had no request in flight at its set.
  - On the merge the census's fire count is zero by construction, there being no watchdog to fire, and the release
    trace's "no release" says that nothing but the gate wrote the lane (Lane 12-B1).""",
    ),
    # Lane 12-A3, F3 and table: "while its history grew" is not in the transcript; the leg's training is.
    (
        LEDGER,
        """    (`util/ad-hoc/2026-10-10_ws_liveness_probe.py`). The census pages did not record the flag; the parent's every
    answer being `no_update` while its history grew fits its feeder skipping the fetch, as the window view does
    while the stream is live.""",
        """    (`util/ad-hoc/2026-10-10_ws_liveness_probe.py`). The census pages did not record the flag; the parent's every
    answer being `no_update` while its leg trained fits its feeder skipping the fetch, as the window view does
    while the stream is live (the wrapper read `is_running` before each census; the transcript does not record the
    history's length, Lane 12-A3).""",
    ),
    # Lane 12-A3, F1 and Lanes 12-A2/12-B1 (F6): the drive's counts and ranges are lower bounds; both legs' round
    # trips grew, and both waited ~30 s before their second status-bar request.
    (
        LEDGER,
        """  - The regime was harsher than its setting. The status bar's round trips, from the fetch's start to the
    response's end, were 4.5–29.5 s on the merge (7 requests) and 4.6–54.6 s on the parent (65, growing steadily
    with each 1 s tick, consistent with its requests queueing behind each other in the browser; queueing was not
    measured). No round trip was under the old lane's 1 s tick, which is why the parent cannot land here, as it
    did on the 2026-09-23 demo legs (Phase 9).""",
        """  - The regime was harsher than its setting. The status bar's round trips, from the fetch's start to the
    response's end, were 4.5–29.5 s on the merge (7 requests) and 4.6–54.6 s on the parent (65). Those are the
    requests that finished before the page closed: the drive records `requestfinished` only, so the parent's
    requests of its last ~50 s, about one a second, are missing, and both ranges and medians are lower bounds
    (round 1, Lane 12-A3). Both legs' round trips grew over the window, the merge's with one paced request
    outstanding at a time, so the growth was not the parent's requests queueing behind each other alone; and both
    pages sent their second status-bar request about 30 s after the first, 30.6 s and 29.9 s, a start-up wait
    common to both whose cause was not recorded (Lanes 12-A2 and 12-B1). No round trip was under the old lane's
    1 s tick, which is why the parent cannot land here, as it did on the 2026-09-23 demo legs (Phase 9). ALLOW
    LANDS is a 90-second result on a page whose round trips were still rising.""",
    ),
    # Lane 12-B1, F4 and F5; Lane 12-B2, F6: any acknowledged request raises the bound; run 1's raise coincided with
    # the latency drive; a failure that outlasts the bound waits another; the next tick came 4.7-6.0 s later.
    (
        LEDGER,
        """  half-minute; run 2's page stayed at the 30.0 s floor. The shim saw no change of the lane's `disabled` at any
  failure, and no fire. So "at least 30 s" is a floor, which a slow early request raises for the life of the page,
  up to 120 s.""",
        """  half-minute; run 2's page stayed at the 30.0 s floor. The shim saw no change of the lane's `disabled` at any
  failure, and no fire. So "at least 30 s" is a floor, which any acknowledged request slower than a third of the
  bound raises, at any time, for the life of the page, up to 120 s. Run 1's two raising requests came while the
  latency drive loaded its page and started training on `:8058`, so the 34–37 s top of the range is partly that
  concurrency (round 1, Lane 12-B1). A failure that outlasts the bound, such as a restart, fails the stale
  re-issue too, which then waits another bound (Lane 12-B2). The re-issue's answer was acknowledged before the
  next `tick`, which followed it by 4.7–6.0 s in all nine injections, 34.9–42.0 s after the failure (Lane 12-B1).""",
    ),
    # Lane 12-B1, F2 and Lane 12-B2, F5: filed as F-CANOPY-069; ten times as long on the metrics store; a page whose
    # bar applied; a page in use recovers the parent sooner and the merge not at all (lines re-read at both pins).
    (
        LEDGER,
        """- **So canopy#731's disclosed cost is as stated, with a moving floor.** For a non-OK reply the merge waits 30–37 s
  where the parent retried in 1–4 s. For a network failure on the metrics store the merge waits 30–35 s where the
  parent waited 7–41 s, on its watchdog's clock. On the status bar the parent retried a failure in about a second,
  though on these pages its bar applied nothing anyway (F-CANOPY-055's census).""",
        """- **So canopy#731's disclosed cost is as stated, with a moving floor, and is filed as F-CANOPY-069** (below). For
  a non-OK reply the merge waits 30–37 s where the parent retried in 1–4 s, about ten times as long on the
  metrics store. For a network failure on the metrics store the merge waits 30–35 s where the parent waited
  7–41 s, on its watchdog's clock. On the status bar the parent retried a failure in about a second, though on
  these pages its bar applied nothing anyway (F-CANOPY-055's census); on a page where the parent's bar applied,
  such as Phase 9's demo legs, the merge's bar now waits at least 30 s where the parent's waited a tick (by the
  source, not measured; round 1, Lane 12-B1). On a page in use the parent recovers sooner still: a tab switch or
  an Apply's end re-enables its metrics lane through the gate, which writes the never-tab-gated lane `clamped` on
  any change (`:474`, `:2491` at `4f69524b`), and a display-mode change re-requests through the feeder's second
  Input (`:4762`). On the merge none of these helps, since the pacer answers `no_update` while a request is
  unanswered and younger than the bound, before it considers a mode change (`:588` at `25c5c887`), so only the
  bound or a reload recovers it (by the source, not driven; Lane 12-B2).""",
    ),
    # Lane 12-B1, F2: the new finding's entry, ahead of the next section.
    (
        LEDGER,
        """### Full-history refetches

`util/ad-hoc/2026-10-10_pacer_full_mode_cadence.py`: after a 45 s settle""",
        """### New finding

**F-CANOPY-069 — on canopy#731's pacer, one failed feeder request holds its lane for the page's whole stale bound, at least 30 s and up to 120 s, where canopy#613's guard retried a non-OK reply on the next tick; and a page whose round trips rise above that bound applies nothing until they fall (P2, canopy repo; the cost canopy#731 discloses, measured in Phase 12 and filed in round 1 of its review, Lane 12-B1; OPEN).**

- **What was measured** (The cost): on `25c5c887`, an HTTP 500 or a network abort answered in the browser on one
  feeder request held its lane 30.1–37.1 s to the next request, a `stale` re-issue (nine injections; the bound at
  its 30 s floor, or at 34.0 s and 36.4 s, raised by early slow requests), and 34.9–42.0 s to the next `tick`. On
  the parent `4f69524b`, in the same session, a 500 was retried in 1.4–3.9 s and a network abort on the status bar
  in 0.9 s.
- **Derived from the source, not driven:** on a page where the parent's bar applied, the bar goes from a tick's
  retry to at least 30 s (Lane 12-B1). Only an acknowledged request raises the bound (`dashboard_manager.py:581-587`
  at `25c5c887`), so a request slower than the bound is re-issued over and never answered: a page whose round
  trips stay above its bound, above 30 s before a slower one is answered, past three times the longest answered,
  or above 120 s, applies nothing, re-requesting at the bound, which is F-CANOPY-055's symptom by another path. A
  page in use does not recover sooner: the pacer checks the bound before a display-mode change (`:588`), and a tab
  switch or an Apply's end only re-enables an Interval the pacer already waits on (Lane 12-B2).
- **Why P2** (plan §6.3, `notes/JUNIPER_2026-08-08_JUNIPER-CANOPY_E2E-FRONTEND-VALIDATION-PLAN.md`): canopy#731
  documents the cost, in the comment above `_METRICS_STORE_REQUEST` (`:464-506`) and in its `[Unreleased]`
  CHANGELOG entry, so it breaks no documented behaviour; it delays a page's recovery from a failed request by half
  a minute or more, and blocks no mandate-named workflow. The ledger files the regressions its fixes cause
  (F-CANOPY-059); a recorded cost is not an owner's acceptance (round 1, Lane 12-B1).
- **Owner question:** ACCEPT it as the design's price, and the entry reads ACCEPTED; or ask canopy for a faster
  recovery from a failed request. Best answered before the release that ships canopy#731 (item 27).

### Full-history refetches

`util/ad-hoc/2026-10-10_pacer_full_mode_cadence.py`: after a 45 s settle""",
    ),
    # Lane 12-B1, F1: the demo legs' measurement, and the scope of "does not hold".
    (
        LEDGER,
        """| merge | 4.98 s | 28.3–39.0 ms | 7.4–11.6 ms | **24.0 s** (22.5–27.7), 5 |
| parent | 5.22 s | 36.5–42.6 ms | 9.0–20.6 ms | 26.8 s (12.9–29.2), 5 |

- The two round-trip ranges do not overlap, which supports the classification.
- **canopy#731's expectation does not hold on this page.**""",
        """| merge, trio leg | 4.98 s | 28.3–39.0 ms | 7.4–11.6 ms | **24.0 s** (22.5–27.7), 5 |
| parent, trio leg | 5.22 s | 36.5–42.6 ms | 9.0–20.6 ms | 26.8 s (12.9–29.2), 5 |
| merge, demo leg training | 1.85 s | 0.18–3.57 s | 0.04–1.98 s | **9.5 s** (7.0–11.9), 15 |
| parent, demo leg training | 2.45 s | 0.23–5.80 s | 0.30–2.25 s | 13.4 s (12.0–17.1), 9 |

- On the trio's legs the two round-trip ranges do not overlap, which supports the classification. The demo legs
  were measured in round 1 of this phase's review (`util/ad-hoc/2026-10-10_pacer_demo_full_mode_cadence_pair.bash`,
  08:32–08:39, each leg training only during its own run): there the ranges overlap, so the classification rests
  on the handler's gate alone, which Lane 12-A3 checked against canopy's own handler.
- **On the training demo legs canopy's expectation holds.** The merge refetched every 9.5 s, inside "5-10 s", as
  predicted before the run (6–10 s); the parent every 13.4 s, against the 8–12 s predicted, which assumed its
  window-mode cycle (1.68–2.13 s) where full mode cycled every 2.45 s. The period is five of the lane's cycles, so
  canopy's figure holds where the lane cycles in about two seconds, and not where the page stretches it to ~5 s
  (Lane 12-B1).
- **canopy#731's expectation does not hold on the trio's page.**""",
    ),
    # Lanes 12-B1 (F3) and 12-B2 (F2): what "verified live" covers, said once here and in each Status bullet.
    (
        LEDGER,
        """All three are FIXED by canopy#731 and verified live on `25c5c887`. Verified live means what the checks above
measured, on those pages, and no more.""",
        """All three are FIXED by canopy#731 and verified live on `25c5c887`. Verified live means what the checks above
measured, on those pages, and no more: headless Chromium on dash 4.2.0, the trio's idle legs and demo legs, no
cascor training. Each Status bullet now says so (round 1, Lanes 12-B1 and 12-B2).""",
    ),
    # Lane 12-B2, F8: on pre-#731 code the allow arm is driven failing.
    (
        LEDGER,
        """  every response. F-CANOPY-025 stays FIXED, and Phase 9's question, whether a slow page regresses it, is answered
  on the merge. The fix direction the entry gives,""",
        """  every response. F-CANOPY-025 stays FIXED, and Phase 9's question, whether a slow page regresses it, is answered
  on the merge, and on the parent the other way: the switch never enabled (0 of 85 samples), as Phase 8 inferred
  and Phase 9 called not established. canopy 0.8.1's status-bar feeder has the same Input and the same Live
  Dataset Switch Output (`dashboard_manager.py:3743-3763` at `v0.8.1`), so on a page that slow the latest release
  leaves the switch disabled (item 27; round 1, Lane 12-B2). The fix direction the entry gives,""",
    ),
    # Lane 12-B2, F7 and F15; Lane 12-B1, F3: what F-058's status did not test.
    (
        LEDGER,
        """  - **Not tested live:** a trigger fired in mid-request and scored (item 25). The census's triggers land late, and
    T-apply cannot reach a request, since the pacer issues nothing under the clamp. The scratch-app check fired""",
        """  - **Not tested live:** a trigger fired in mid-request and scored (item 25). The census's triggers land late, and
    T-apply's release cannot reach a request in flight, since the pacer issues no tick under the clamp; the
    clamp's other edge, a completion under it, was seen twice with no clamp defeat (The live checks on the merge).
    Nor a history that grows while the stream is stale or the view is full, the only state in which this
    finding's loss shows (its entry): the trio's legs were idle, and the demo legs' stream was live (round 1,
    Lane 12-B1). The scratch-app check fired""",
    ),
    # Lanes 12-A3 (F2) and 12-B2 (F4): census run 1's prediction came after its start; the rules' timing rests on the
    # session's record.
    (
        LEDGER,
        """All new, under `util/ad-hoc/`, dated `2026-10-10_`. Each instrument's docstring held its verdict rule before its
first run, and the evidence README held each run's predicted outcome before the run.""",
        """All new, under `util/ad-hoc/`, dated `2026-10-10_`. Each instrument's docstring held its verdict rule before its
first run (one commit holds them all, so that rests on this session's record), and the evidence README held each
run's predicted outcome before the run, except census run 1's (Summary; round 1, Lanes 12-A3 and 12-B2).""",
    ),
    # Lane 12-A3, F5: not every prediction has a DIFFERS case.
    (
        LEDGER,
        """- `…_pacer_instruments_selftest.py`: 28 known answers for the pure parts of the injector and the cadence probe, each
  prediction with a case that must read DIFFERS; 28 of 28 pass.""",
        """- `…_pacer_instruments_selftest.py`: 28 known answers for the pure parts of the injector and the cadence probe,
  most predictions with a case that must read DIFFERS (the parent's status/500 has none, and the cadence probe's
  HOLDS rule is untested; round 1, Lane 12-A3, whose 11 added cases all read as expected); 28 of 28 pass.""",
    ),
    # Lane 12-B2, F1 and F9; Lane 12-B1, F7: what round 1 changed in the reused instruments, and what it added.
    (
        LEDGER,
        """- Reused unchanged: the F-058 census v2 and its shim, the release trace, the status-bar census and
  `2026-10-08_compare_canopy_wiring.py`.""",
        """- Reused, unchanged for the runs above: the F-058 census v2 and its shim, the release trace, the status-bar census
  and `2026-10-08_compare_canopy_wiring.py`. Round 1 of this phase's review changed three, after those runs:
  - the release trace and `2026-10-05_f058_watchdog_alias_replay.py` gained item 24's push-order comparison (Still
    owed), checked by `…_push_order_repair_known_answers.py`;
  - the census's T-apply no longer releases a clamp it never set. On the parent's training demo leg its first wait
    found no request in flight 1.5 s, so it set no clamp, and it released one anyway, a bare gate write scored as
    T-apply (Lane 12-B2). Its `clamp` field recorded `set_props`'s return, `undefined` whether or not the clamp
    was set; a gate write of `true` is the record of a clamp, and the field is now `clamp_applied`;
  - the shim's docstring. Its record of the watchdog's clock start at a fire is always null: the watchdog clears
    `__metricsStoreDisabledSince` inside its own clientside function (`dashboard_manager.py:2550` at `4f69524b`),
    before the dispatch the shim wraps, so no transcript holds a clock start (none of the 2026-10-05 runs' 28
    fires does), and a fire's clock is deduced from the 30 s threshold, never read. Lanes 12-A2 and 12-B1 had read
    the injector as discarding a recorded start; there was none to discard.
- New in round 1: `…_pacer_demo_full_mode_cadence_pair.bash` and `…_parent_census_control_run.bash`, run wrappers
  that write each run's prediction as its log's first line before the run; `…_phase12_round1_claim_checks.py`, which
  re-derives the figures the lanes cited before the ledger uses them; and this round's corrections pass,
  `…_phase12_ledger_round1_corrections.py`.""",
    ),
    # The Consensus record's round 1.
    (
        LEDGER,
        """### Consensus record (§7 of `JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md`)

_Recorded after each round._""",
        """### Consensus record (§7 of `JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md`)

- **Round 1**: five lanes on the frozen `9d514232`, briefed separately with different entry points. Briefs are in
  `reports/e2e-canopy-2026-09-02/drafts/lane12{A1,A2,A3,B1,B2}_phase12_ledger_brief.md`, and the reports,
  verbatim, in `reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round1.md`.
  - Lane 12-A1 re-derived every source and GitHub claim at the pins, and the renderer's release sites.
  - Lane 12-A2 wrote its own readers of the raw transcripts before running the repo's.
  - Lane 12-A3 tested the instruments by mutation and known-answer runs, re-ran the failure injection once on
    `:8052` and `:8053` with a copy instrumented further, and probed the latency emulation on `:8058`.
  - Lane 12-B1 argued that the phase closes too much.
  - Lane 12-B2 attacked every universal claim and searched the owed list for amputations.
  - The lanes' own probes are archived as `util/ad-hoc/2026-10-10_phase12_r1_{a1,a2,a3,b1,b2}_*.py` (39 files) by
    `util/ad-hoc/2026-10-10_archive_phase12_lane_probes.py`, without their copies of repo and canopy files. The
    prescreen predicted 39 CodeQL alerts on them, and `util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py`
    fixed all 39 without changing what any probe computes; each touched header says so.
- **Verdicts.** All five returned SOUND-WITH-FIXES. None found a status unsupported, and Lanes 12-A3, 12-B1 and
  12-B2 said in their verdicts that the evidence supports all three FIXED statuses. Lane 12-B1's two MAJORs
  (canopy's full-history figure contradicted on one page only; the disclosed cost a regression to file) and Lane
  12-B2's (item 24 closed against its own condition) change a count and two owed actions, so §4 of
  `JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md` requires round 2.
- **What round 1 changed:**
  - one new finding, F-CANOPY-069 (P2, OPEN), the cost canopy#731 discloses (Lane 12-B1). The counts move to 80
    findings and 21 open, 17 of them P2;
  - item 24, now done in full: the release trace and the replay compare a push-order walk with their type
    selection and exit 2 on any difference, and `--self-test` refuses a broken transcript (Lanes 12-B1 and
    12-B2). On all eleven census v2 transcripts the walk equals the selection;
  - two runs added in this round, each with its prediction written first in its log: the full-history cadence on
    the training demo legs, 9.5 s on the merge, inside canopy's "5-10 s", and 13.4 s on the parent, so canopy's
    figure is contradicted on the trio's page only (Lane 12-B1); and the F-058 census on the parent's trio leg,
    the same-day control the merge's two runs lacked (Lane 12-B2): 20 of 284 evicted, every one by
    F-CANOPY-058's mechanism, in four runs each begun by a watchdog fire, and all 7 fires false by
    F-CANOPY-068's predicate, as predicted;
  - three reused instruments: the census's T-apply, which scored a bare gate write when it had set no clamp (Lane
    12-B2); the release trace, which crashed on the control's transcript (a fire with the run's last, open request
    in flight); and the shim's docstring (Refuted, below);
  - the limits, now stated in each Status bullet, with F-CANOPY-058's own regime added: a history that grows while
    the stream is stale or the view is full (Lanes 12-B1 and 12-B2);
  - the cost's figures, now to the next request and to the next tick; the bound, raised by any acknowledged
    request, and the design limit that follows; the parent's faster recovery on a page in use (Lanes 12-B1 and
    12-B2); and the injector's route, which delays every request it passes (Lane 12-A3);
  - the latency drive's round trips, lower bounds (Lane 12-A3), and both legs' growth and start-up wait (Lanes
    12-A2 and 12-B1);
  - the timing of census run 1's prediction (Lanes 12-A3 and 12-B2); the stream's liveness, not recorded on the
    census pages (Lanes 12-A3 and 12-B1); item 0's order, and item 25's clamp defeat, whose completion half the
    merge's census saw twice (Lane 12-B2); F-CANOPY-025's allow arm driven failing on pre-#731 code, into item 27
    (Lane 12-B2); F-CANOPY-067's cadence, dated (Lane 12-B2);
  - wording: the renderer's release sites (Lanes 12-A1, 12-A2 and 12-B2); "the apply clamp alone" (Lanes 12-A1,
    12-B1 and 12-B2); canopy#730, the branch's base (Lanes 12-A1 and 12-B2); the pacer's stale re-issue (Lane
    12-A1); "recovered only by the watchdog", on a page left alone (Lanes 12-A1 and 12-B2); the watchdog's clock,
    deduced (Lanes 12-A2 and 12-B1); "2.4 s later", "7–41 s" and the demo merge's T-apply (Lane 12-A2); the
    release, not the installation, that keeps the guard, and the code gone from `main` only (Lane 12-B2); the
    self-test's DIFFERS cases and the wiring tools' blind spot (Lane 12-A3); the structural zeros (Lane 12-B1);
    and the parent eviction's unidentified trigger (Lane 12-B2).
  - The pass is replayable, this record included: `util/ad-hoc/2026-10-10_phase12_ledger_round1_corrections.py`,
    53 substitutions in the ledger, 21 in the evidence README and 1 in the injector's docstring.
- **Re-derived by the orchestrator before applying** (`util/ad-hoc/2026-10-10_phase12_round1_claim_checks.py`):
  - the two completions under the clamp, request 139 answered 0.58 s and request 250 0.30 s after the set, and
    none in flight at run 1's;
  - request 110's entry at 253.13 s, 0.48 s after 109's, the lane disabled from 252.65 s with nothing written
    between: Lane 12-B2 had it at about 252.85 s, which is 109's eviction;
  - the drive's second status-bar request, 30.6 s and 29.9 s after the first, and the parent's recorded starts
    ending 53 s before its last finish;
  - the next `tick`, 4.7–6.0 s after each of the nine stale re-issues;
  - the pacer's lines at `25c5c887` (`:581-588`, `:593`), the parent's gate and second Input at `4f69524b`
    (`:474`, `:2491`, `:4762`), the metrics lane's 1 s Interval (`canopy_constants.py:412`), and canopy 0.8.1's
    status-bar feeder (`dashboard_manager.py:3743-3763` at `v0.8.1`).
- **Not taken as proposed:** Lane 12-B2's "every released canopy" (finding 13), narrowed to the latest release,
  0.8.1, since releases before canopy#613 have no guard; and Lane 12-B1's item 29 (finding 1), "5 × the lane's
  cycle, set by the page", taken with the demo legs measured rather than derived.
- **Refuted:** Lanes 12-A2 (finding 3) and 12-B1 (8c) read the failure injector as discarding a watchdog clock
  start the shim had recorded. The shim records none: the watchdog clears `__metricsStoreDisabledSince` inside
  its own clientside function (`dashboard_manager.py:2550` at `4f69524b`), before the dispatch the shim wraps,
  so the field is null at all 28 fires of the 2026-10-05 runs, at the control's 7 and at both of Lane 12-A3's.
  Their conclusion stands: a fire's clock is deduced from the 30 s threshold. The shim's docstring, which said
  otherwise, is corrected.
- **Unresolved, for the owner:** F-CANOPY-069's question, ACCEPT it or ask canopy for a faster recovery from a
  failed request, best answered before the release that ships canopy#731 (item 27); and the two limbs of Phase
  10's question, unchanged (Matrix effect and counts).
- **Slips.** Lane 12-B1 ran the `JuniperCanopy1` interpreter once without `-B`, which may have written bytecode
  into that environment, not into a repository. Lanes 12-A1, 12-B1 and 12-B2 fetched PyPI's public JSON for
  juniper-canopy, which carries the package's author e-mail metadata; none printed or sent it.
- **What the evidence cannot support.** Headless Chromium on dash 4.2.0 only; demo training, never cascor's; no
  growing history with a stale stream or a full view while the census counted evictions; no trigger fired and
  scored in mid-request on a live leg; every census timing from a page running the shim; a parent control that
  ran an hour after the merge's runs, not beside them; and the merge's slower recovery on a page in use, read
  from the source, not driven.""",
    ),
    # Lane 12-B2, F8 and Lane 12-B1, F2: F-025 driven failing on the parent; F-069 in the counts.
    (
        LEDGER,
        """- **F-CANOPY-025** stays counted FIXED, now with its allow arm driven on the pacer where the old lane fails.
- **Counts**, from `e2e_finding_triage.py`: **79 findings**, **56 fixed**, 1 accepted, 2 withdrawn, **20 open**.
  - **No open P0.**
  - **4 open P1:** F-CANOPY-064, F-CANOPY-065, F-CASCOR-001 and F-CASCOR-002. F-CANOPY-065 is P1 only if a shipped
    CHANGELOG or design-plan promise counts as documented; if it does not, 3 open P1 and 17 open P2.
  - **16 open P2.**""",
        """- **F-CANOPY-025** stays counted FIXED, now with its allow arm driven on the pacer where the old lane fails, and
  driven failing on the parent, whose feeder canopy 0.8.1 ships, so on a slow page the latest release leaves the
  switch disabled (item 27).
- **Counts**, from `e2e_finding_triage.py`: **80 findings**, **56 fixed**, 1 accepted, 2 withdrawn, **21 open**.
  - **No open P0.**
  - **4 open P1:** F-CANOPY-064, F-CANOPY-065, F-CASCOR-001 and F-CASCOR-002. F-CANOPY-065 is P1 only if a shipped
    CHANGELOG or design-plan promise counts as documented; if it does not, 3 open P1 and 18 open P2.
  - **17 open P2**, F-CANOPY-069 the new one (filed in round 1 of this phase's review).""",
    ),
    # Lane 12-B2, F7: the order item 0 asked for was not kept.
    (
        LEDGER,
        """  What it asked for and did not get: a live trigger fired and scored in mid-request (item 25, below).""",
        """  What it asked for and did not get: a live trigger fired and scored in mid-request (item 25, below). Nor was its
  order kept: Phase 9's item 0 asked for the allow-arm drive before the fix's consensus rounds, PR and merge, and
  `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md` put item 25 with its tests;
  the drive came after the merge, on 2026-10-10, and item 25 is still owed (round 1, Lane 12-B2).""",
    ),
    # Lane 12-B2, F7 and F15: item 25's T-apply wording, and the clamp defeat kept in it.
    (
        LEDGER,
        """  answer. T-apply needs its own design, since the pacer issues nothing while the clamp holds: clamp and release
  inside one request's flight, as the scratch-app check did (the release 400 ms after the clamp).""",
        """  answer. T-apply needs its own design, since the pacer issues no tick while the clamp holds (a display-mode
  change still issues an `extra` request): clamp and release inside one request's flight, as the scratch-app check
  did (the release 400 ms after the clamp). Phase 11's item 25 also named the end of an Apply with the clamp
  defeat; it stays in the item, and its completion half was seen live twice on the merge with no defeat (The live
  checks on the merge; round 1, Lane 12-B2).""",
    ),
    # Lanes 12-B1 (F5) and 12-B2 (F6): item 18's bound, restated.
    (
        LEDGER,
        """  30 s …)" is, on `main` since canopy#731, the pacer's stale bound, set by the page's slowest early request:
  measured here at 30.1–35.2 s for a network failure on the metrics store.""",
        """  30 s …)" is, on `main` since canopy#731, the pacer's stale bound, `min(120 s, max(30 s, 3 × the longest
  acknowledged round trip))`, raised by any acknowledged request at any time for the life of the page: measured
  here at 30.1–35.2 s for a network failure on the metrics store. A restart that outlasts the bound fails the
  stale re-issue too, which then waits another bound (round 1, Lanes 12-B1 and 12-B2).""",
    ),
    # Lane 12-B1, F1: item 4's measurement, with the demo legs.
    (
        LEDGER,
        """- **Item 4** (`FULL_HISTORY_POLL_TICK_MODULUS` → 1, the owner's) has a new measurement: on the merge a full view
  refetched every 24.0 s (median of 5), on a lane cycling every ~5 s, against 26.8 s on the parent. canopy#731 did
  not shorten it materially.""",
        """- **Item 4** (`FULL_HISTORY_POLL_TICK_MODULUS` → 1, the owner's) has new measurements: on the merge a full view
  refetched every 24.0 s (median of 5) on the trio's idle legs, a lane cycling every ~5 s, against 26.8 s on the
  parent, and every 9.5 s (median of 15) on a training demo leg cycling every 1.85 s, against 13.4 s (round 1,
  Lane 12-B1). canopy#731 shortened it by about 10–30 %, and the page decides the rest.""",
    ),
    # Lane 12-B2, F8 and finding 13; Lane 12-B1, F2: item 27.
    (
        LEDGER,
        """27. **A canopy release carrying canopy#731** (the owner's). Until one ships, every installed canopy, from PyPI 0.8.1
    or the published image, has the guard and the watchdog, and F-CANOPY-055, -058 and -068 are fixed only on
    `main`.""",
        """27. **A canopy release carrying canopy#731** (the owner's). Until one ships, the latest release, PyPI 0.8.1 or its
    published image, has the guard and the watchdog, F-CANOPY-055, -058 and -068 are fixed only on `main`,
    and on a page whose round trips exceed 1 s the Live Dataset Switch never enables (F-CANOPY-025's allow arm,
    driven failing on the parent in this phase; round 1, Lane 12-B2). F-CANOPY-069's owner question is best
    answered before that release, which ships the cost.""",
    ),
    # Lane 12-B1, F3: item 28's regimes.
    (
        LEDGER,
        """28. **The regimes this arc has not run on the pacer**: cascor training, with cascor's live stream (this phase ran
    demo training only), and dash 4.4.1, which canopy's `requirements.lock` ships, while every page in this arc ran
    4.2.0.""",
        """28. **The regimes this arc has not run on the pacer**: cascor training, with cascor's live stream (this phase ran
    demo training only); a history that grows while the stream is stale or the view is full, with F-CANOPY-058's
    census running (round 1, Lane 12-B1); a browser other than headless Chromium; and dash 4.4.1, which canopy's
    `requirements.lock` ships, while every page in this arc ran 4.2.0.""",
    ),
    # Lane 12-B1, F1: item 29 scoped to what the period is.
    (
        LEDGER,
        """    canopy#731's, to the measured ~24 s, or re-tune the modulus with this measurement in hand (item 4). Before the
    next canopy release, since the CHANGELOG entry ships with it.""",
        """    canopy#731's, to what the period is, five of the lane's cycles, which the page sets: about 24 s on the trio's
    idle legs and 9.5 s on a training demo leg (this phase; round 1, Lane 12-B1). Or re-tune the modulus with
    these measurements in hand (item 4). Before the next canopy release, since the CHANGELOG entry ships with it.""",
    ),
    # Lane 12-B1, F2 and F4; Lanes 12-B1 (F3) and 12-B2 (F2): F-055's Status, its cost and its limits.
    (
        LEDGER,
        """  refuted in Phase 9 by F-CANOPY-058. The feeder's wiring described below is `main`'s before canopy#731. The
  fix's cost: a request that fails outside the feeder's `try` now holds the bar for the page's stale bound,
  36.9 s and 37.1 s on the merge's page in Phase 12, where the parent retried on its next tick.""",
        """  refuted in Phase 9 by F-CANOPY-058. The feeder's wiring described below is `main`'s before canopy#731. The
  fix's cost, filed as F-CANOPY-069: a request that fails outside the feeder's `try` now holds the bar for the
  page's stale bound, 36.9 s and 37.1 s to the next request on the merge's page in Phase 12 and 41.8 s and
  42.0 s to the next tick, where the parent retried on its next tick. Verified on headless Chromium with dash
  4.2.0, on the trio's idle legs and on demo legs, with no cascor training (Phase 12, item 28). On pre-#731 code,
  which the latest release, 0.8.1, ships, the allow arm stays unreachable on such a page (item 27).""",
    ),
    # Lane 12-B2, F16: F-CANOPY-067's cadence, dated.
    (
        LEDGER,
        """A Full History
      page fetches once every ~27-37 s (`canopy_constants.py:476-491`), during a run as well, so its store""",
        """A Full History
      page fetches once every ~27-37 s (`canopy_constants.py:476-491`; on `main` since canopy#731 every five
      of the lane's cycles, 24.0 s on the trio's idle legs and 9.5 s on a training demo leg, Phase 12), during a
      run as well, so its store""",
    ),
    # Lane 12-B2, finding 13: the guard is gone from main only.
    (
        LEDGER,
        """    Status), and a drive now would test code that is gone.""",
        """    Status), and a drive now would test code that is gone from `main`; the latest release still carries it until
    one ships canopy#731 (item 27; round 1, Lane 12-B2).""",
    ),
    # Lane 12-A3, table row "--shim time base": the route delays every callback POST.
    (
        LEDGER,
        """  injection, so each prediction carries the bound the page will use. After its first run it gained two opt-in
  options, `--shim` and `--schedule`, documented in its docstring; the first run's behaviour and the verdict rule
  are unchanged.""",
        """  injection, so each prediction carries the bound the page will use. After its first run it gained two opt-in
  options, `--shim` and `--schedule`, documented in its docstring; the first run's behaviour and the verdict rule
  are unchanged. Its route holds every callback POST until Python handles it, 12–686 ms after the page's `fetch()`
  in Lane 12-A3's re-run (median 102 ms on the merge and 412 ms on the parent), and a failure reached the page
  0.7–2.1 s after the route acted, so each gap carries that delay, which may have stretched the parent's
  3.1–3.9 s metrics/500 gaps; an unrouted comparison is not possible (round 1, Lane 12-A3).""",
    ),
    # ---- The evidence README.
    # Lane 12-B2, F3: the F-058 census had no parent beside it.
    (
        README,
        """`2689a207`. These run on the merge itself, and on its first parent `4f69524b` as the control, so each A/B pair
differs by canopy#731 alone. They are the ledger's Phase 12 evidence""",
        """`2689a207`. These run on the merge itself, and on its first parent `4f69524b` as the control, so each A/B pair
differs by canopy#731 alone. The F-058 census on `:8052` had no parent run beside it; its same-day control ran on
`:8053` in round 1 of the ledger's review, 08:39–09:04 (below). They are the ledger's Phase 12 evidence""",
    ),
    (
        README,
        """| the same | the controls of each |""",
        """| the same | the controls of each; the F-058 census's only in round 1 of the ledger's review |""",
    ),
    # Round 1's two runs, each with its prediction written first in its log.
    (
        README,
        """The verdict rule and its thresholds stay as they were; the shim's records are reported beside each verdict.

## Timeline and load""",
        """The verdict rule and its thresholds stay as they were; the shim's records are reported beside each verdict.

### Added in round 1 of the ledger's review, each before its run

Each prediction is the first line of its run's log, stamped in UTC when its wrapper wrote it, before the run.

- **The full-history cadence on the demo legs, each while it trains** (`util/ad-hoc/2026-10-10_pacer_demo_full_mode_cadence_pair.bash`;
  written 13:32:07Z and 13:35:32Z): the merge's period 6–10 s, inside canopy's 5–10 s (HOLDS); the parent's about
  five of its own cycles, 8–12 s.
- **The F-058 census on the parent `:8053`** (`util/ad-hoc/2026-10-10_parent_census_control_run.bash`; written
  13:39:20Z): at least one eviction in the run, and at least one watchdog fire that the release trace reads as
  false, as in both 2026-10-05 runs.

## Timeline and load""",
    ),
    (
        README,
        """- 07:12–07:38 F-058 census, run 2, on `:8052`, the only page driven.
""",
        """- 07:12–07:38 F-058 census, run 2, on `:8052`, the only page driven.
- 08:32–08:39 (round 1 of the ledger's review) the full-history cadence on `:8058`, then `:8059`, each leg
  training only during its own run.
- 08:39–09:04 (round 1) the F-058 census on `:8053`, the parent, the only page driven.
""",
    ),
    # Lane 12-B2, F3: the parent's control in the census table, and its reading.
    (
        README,
        """| 2 | `f058-census-25c5c887-run2.json` | `25c5c887` | 0 / 286 | 303 / 0 / 0 | 4.4–4.9 s | 3.5 / 5.4 s | 0 `running=` releases; the lane disabled once, 61.2 s, under the Apply clamp | 4.71 / 4.05 |""",
        """| 2 | `f058-census-25c5c887-run2.json` | `25c5c887` | 0 / 286 | 303 / 0 / 0 | 4.4–4.9 s | 3.5 / 5.4 s | 0 `running=` releases; the lane disabled once, 61.2 s, under the Apply clamp | 4.71 / 4.05 |
| parent control (round 1 of the ledger's review) | `f058-census-4f69524b-control.json` | `4f69524b` | 20 / 269 | 263 / 20 / 1 | 5.1–5.5 s | 3.0 / 4.7 s | 275 releases: 255 own, 20 late, each under its evicted request's successor; 285 disabled episodes, median 2.9 s; 7 watchdog fires | 4.53 / 6.61 |""",
    ),
    (
        README,
        """  item 24 asked for: 128 and 124 answered, 0 evicted, cycle 4.8 s in both runs, no fire.""",
        """  item 24 asked for: 128 and 124 answered, 0 evicted, cycle 4.8 s in both runs, no fire.
- **The parent's control**, through the census itself (after round 1's T-apply repair, which changed nothing here:
  its clamp was set), from `util/ad-hoc/2026-10-10_parent_census_control_run.bash`: AS PREDICTED. Baseline CLEAN;
  T-gate took, and its window's 8 evictions came in two runs begun by watchdog fires 15 s and 75 s after it; T-tab
  and T-mode NO-EFFECT; T-apply MISSED with its clamp set, as on the merge; idle 108 answered and 12 evicted, in
  two runs, each begun by a fire. The release trace reads all 20 evictions as F-CANOPY-058's mechanism (each a late
  release under its successor; none unassigned or ambiguous) and all 7 fires as F-CANOPY-068's (the lane enabled
  13.1–14.8 s of the 30 s before each); 4 of the fires began the four runs, of 2, 6, 4 and 8. The replay
  (`util/ad-hoc/2026-10-05_f058_watchdog_alias_replay.py --periods 5000`) finds a median of 8 fires over 500
  sampling phases against 1 over 500 random ones (none in 90), against 7 observed. It ran an hour after the merge's
  second run and under a higher load, so it shows these legs still reproduce both findings on the parent that
  morning; it is not a concurrent control.""",
    ),
    # Lane 12-A3, table row "wiring".
    (
        README,
        """  parent's (180, 0). The demo legs' captures are byte-identical to their service-mode twins'.""",
        """  parent's (180, 0). The demo legs' captures are byte-identical to their service-mode twins'. Both comparison
  tools reduce a clientside function to a flag and an output to its text before the first `@`, so neither can see a
  change inside a pacer; round 1 of the ledger's review (Lane 12-A3) compared the 39 clientside functions' hashes
  directly, and all of `:8052`'s match the merge's tree.""",
    ),
    # Lanes 12-A3 (F2) and 12-B2 (F4): census run 1's prediction.
    (
        README,
        """Written at 06:20 CDT, after census run 1 had started and before any other run below. Each instrument's own
docstring fixes its verdict rule; these are the outcomes expected of each run.""",
        """Written at 06:20 CDT, after census run 1 had started and before any other run below. Each instrument's own
docstring fixes its verdict rule; these are the outcomes expected of each run. Census run 1's were therefore
written 17 minutes into it, after its log showed `T-apply: MISSED` (06:15:18); its evictions and its T-gate, T-tab
and T-mode outcomes had been fixed before it, in `2026-10-08_f058_census_v2_on_pacer_leg.py`'s docstring (round 1 of
the ledger's review, Lanes 12-A3 and 12-B2).""",
    ),
    # Lane 12-B2, table row 29: "about a core" has no artifact.
    (
        README,
        """  until 06:12:20, when their runs were stopped to take that load off the host; each had used about a core.""",
        """  until 06:12:20, when their runs were stopped to take that load off the host (their CPU use was read by hand, not
  recorded).""",
    ),
    # Lanes 12-B2 (F15, F7): the census's T-apply on the merge, and the clamp's completion edge.
    (
        README,
        """  the clamp 4 s, then waited 60 s for a request in flight; the pacer issues nothing under the clamp, and E-3's
  60 s release came too late in that wait for a request to be in flight 1 s. On the branch the same trigger read
  NO-EFFECT, its wait catching the first request after E-3's release (`../pacer-live/`). Either way it tests no
  mid-request release.""",
        """  the clamp 4 s, then waited 60 s for a request in flight; the pacer issues no tick under the clamp, and E-3's
  60 s release came too late in that wait for a request to be in flight 1 s. On the branch the same trigger read
  NO-EFFECT, its wait catching the first request after E-3's release (`../pacer-live/`). Either way it tests no
  mid-request release. It did catch the clamp's other edge in run 2: request 139, in flight at the set (659.86 s),
  was answered 0.58 s later, and the lane stayed disabled until the release 61.2 s after the set, so no clamp
  defeat (round 1 of the ledger's review, Lane 12-B2).""",
    ),
    # Lane 12-A3, F1: the drive's counts are of finished requests.
    (
        README,
        """| leg | serves | ALLOW | DENY | BAR | status-bar round trips: n, median (range) |""",
        """| leg | serves | ALLOW | DENY | BAR | status-bar round trips finished before the page closed: n, median (range) |""",
    ),
    # Lane 12-A3, F1 and Lane 12-B1, F6.
    (
        README,
        """  adds. The parent's grew steadily, from 4.6 s to 54.6 s over its 65 requests, one per 1 s tick, consistent with
  its requests queueing behind each other in the browser; that queue was not measured. The merge's grew too, over
  only 7 requests, since the page's other polls still ran.""",
        """  adds. The drive records `requestfinished` only, so a request still in flight when the page closed is missing:
  the parent's recorded starts end about 53 s before its last recorded finish, though its lane issued about one a
  second throughout, so roughly 50 of its requests, the slowest, are missing, and the merge probably misses one.
  The counts, ranges and medians are lower bounds (round 1 of the ledger's review, Lane 12-A3). The parent's grew
  from 4.6 s to 54.6 s, and the merge's grew too, from 4.5 s to 29.5 s, with one paced request outstanding at a
  time, so the growth is not the parent's requests queueing behind each other alone (Lane 12-B1).""",
    ),
    # Lanes 12-B1 (F4, F5): the bound's raise, the concurrency, the next tick.
    (
        README,
        """  one failed request froze its lane for 34–37 s, and the "at least 30 s" canopy#731 discloses is a floor; a slow
  page load raises it for the life of the page, up to the 120 s cap.""",
        """  one failed request froze its lane for 34–37 s to its next request, and the "at least 30 s" canopy#731 discloses
  is a floor, which any acknowledged request slower than a third of the bound raises, at any time, for the life of
  the page, up to the 120 s cap. Here both raising requests came while the latency drive loaded its page and
  started training on `:8058`, so the top of the range is partly that concurrency (round 1 of the ledger's review,
  Lane 12-B1). The re-issue's answer was acknowledged before the next `tick`, which came 4.7–6.0 s after the
  re-issue in all nine merge injections of the two runs, 34.9–42.0 s after the failure.""",
    ),
    # Lane 12-B2, F5 and Lane 12-B1, F2.
    (
        README,
        """  each per leg: the merge 36.9 s and 37.1 s, the parent 0.9 s and 1.4 s; the parent's bar, though, applied
  nothing on this host anyway (F-CANOPY-055's census, above).""",
        """  each per leg: the merge 36.9 s and 37.1 s, the parent 0.9 s and 1.4 s; the parent's bar, though, applied
  nothing on this host anyway (F-CANOPY-055's census, above). Each figure runs to the next request. On a page in
  use the parent would recover sooner still, through a tab switch, an Apply's end or a display-mode change, and the
  merge only at the bound or on a reload (by the source, not driven; round 1 of the ledger's review, Lane 12-B2).
  The ledger files the merge's cost as F-CANOPY-069 (P2, OPEN).""",
    ),
    # Lane 12-B1, F1: the demo legs' full-history cadence, measured in round 1.
    (
        README,
        """| parent | 5.22 s (2.36–6.86), n 31 | 39.1 ms (36.5–42.6), n 7 | 11.0 ms (9.0–20.6), n 25 | 26.8 s (12.9–29.2), 5 | reported |

- **The round trips support the classification.** They are Chromium's own network timing. Every predicted
  fetch took 28–43 ms and every predicted skip 7–21 ms on the two legs, and the two ranges do not overlap.""",
        """| parent | 5.22 s (2.36–6.86), n 31 | 39.1 ms (36.5–42.6), n 7 | 11.0 ms (9.0–20.6), n 25 | 26.8 s (12.9–29.2), 5 | reported |
| merge, demo leg training (round 1) | 1.85 s (0.83–4.96), n 79 | 2.06 s (0.18–3.57), n 17 | 0.48 s (0.04–1.98), n 63 | **9.5 s** (7.0–11.9), 15 | canopy's "5–10 s" **HOLDS** |
| parent, demo leg training (round 1) | 2.45 s (1.37–7.05), n 54 | 3.23 s (0.23–5.80), n 11 | 0.84 s (0.30–2.25), n 44 | 13.4 s (12.0–17.1), 9 | reported |

- **The round trips support the classification on the trio's legs.** They are Chromium's own network timing.
  Every predicted fetch took 28–43 ms and every predicted skip 7–21 ms on the two legs, and the two ranges do not
  overlap. On the demo legs they overlap, so there the classification rests on the handler's gate alone, which
  round 1 of the ledger's review (Lane 12-A3) checked against canopy's own handler.
- **The demo legs, measured in round 1 of the ledger's review** (`2026-10-10_full_mode_cadence_demo_{merge-25c5c887,parent-4f69524b}.json`,
  from `util/ad-hoc/2026-10-10_pacer_demo_full_mode_cadence_pair.bash`, 08:32–08:39, each leg training only during
  its own run, prediction first in each log): the merge refetched every 9.5 s, as predicted (6–10 s), and the
  parent every 13.4 s, against the 8–12 s predicted, which assumed its window-mode cycle where full mode cycled
  every 2.45 s. The period is five of the lane's cycles, which the page sets (Lane 12-B1).""",
    ),
    # Lane 12-A3, F3.
    (
        README,
        """  record the flag. The parent's every answer being `no_update` while its history grew fits the feeder skipping its
  fetch, as the window view does while the stream is live.""",
        """  record the flag. The parent's every answer being `no_update` while its leg trained fits the feeder skipping its
  fetch, as the window view does while the stream is live (the wrapper read `is_running` before each census; the
  transcript does not record the history's length, round 1 of the ledger's review, Lane 12-A3).""",
    ),
    # Lane 12-B2, F14.
    (
        README,
        """  released the lane under request 110, which was then answered, ending the run at one. It sits in T-tab's window,
  4.5 s after that trigger fired.""",
        """  released the lane under request 110, which was then answered, ending the run at one. It sits in T-tab's window,
  4.5 s after that trigger fired. What made request 110 is not identified: it entered `watched` at 253.13 s while
  the lane had been disabled since 252.65 s, with no enable, fire or gate write between, so it was no tick of the
  lane's Interval; T-tab's re-enabling gate write (250.27 s) came before 109's dispatch, and T-tab's TOOK read false
  (round 1 of the ledger's review, Lane 12-B2).""",
    ),
]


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
        print(f"all {len(SUBS)} substitutions match once, in order")
        return 0
    for path, text in texts.items():
        Path(path).write_text(text, encoding="utf-8")
    print(f"applied {len(SUBS)} substitutions to {len(texts)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())

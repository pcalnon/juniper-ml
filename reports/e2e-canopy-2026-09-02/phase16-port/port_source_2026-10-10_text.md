## Phase 12 — 2026-10-10: canopy#731 merged — F-CANOPY-055, -058 and -068 FIXED by one request/ack pacer and verified live on the merge; its disclosed cost measured at 30–37 s a failure; F-CANOPY-025's allow arm driven where the old lane fails

**Summary.**

- **canopy#731 merged** on 2026-10-09 at 02:27:27Z as `25c5c887`. It paces the top status bar and the metrics
  store by request/ack, and removes canopy#613's `running=` guard and the strand watchdog (canopy#731, below). The
  live checks before the merge served the branch, never the merge. This phase's checks ran on the merge against
  its first parent `4f69524b`, so each pair differs by canopy#731 alone. Each pair ran one leg after the other in
  one session, except F-CANOPY-058's census on the trio's legs, whose parent control ran only in round 1 of this
  phase's review, the same morning, 08:39–09:04, an hour after the merge's second run (Lane 12-B2). The evidence
  is in `reports/e2e-canopy-2026-09-02/pacer-merged-live/`, indexed by its README, which also holds each run's
  predicted outcome, written before the run, except census run 1's, written 17 minutes into it, after its
  T-apply had read MISSED; its evictions and its other triggers' outcomes were fixed before it, in the 2026-10-08
  wrapper's docstring (Lanes 12-A3 and 12-B2).
- **F-CANOPY-055, F-CANOPY-058 and F-CANOPY-068 are FIXED**, verified live on `25c5c887` (The three statuses):
  - F-CANOPY-055: the status bar's census reads APPLIES on the merge, 31 of its 32 watched requests executed, and
    NEVER-APPLIES on the parent, 0 of 118, in one session. F-CANOPY-025's allow arm, which rides the same feeder,
    lands on the merge and never on the parent, on demo legs whose every round trip exceeded the old 1 s tick, so
    on a page that slow canopy's latest release, 0.8.1, whose feeder is the parent's, leaves the Live Dataset
    Switch disabled (item 27; Lane 12-B2).
  - F-CANOPY-058: 607 feeder requests that ended in two 25-minute census runs on the merge (a 608th was open at
    close) and 381 in a census on a training demo leg, none evicted; that leg's metrics stream read live on a fresh
    page afterwards, not on the census page (Lanes 12-A3 and 12-B1). The release trace finds no `running=` release
    in any of them; the merge's lane was disabled only under the census's Apply clamp. The branch's four runs add
    912, none evicted. The same census on the parent's trio leg, the same morning (round 1 of this phase's review),
    evicted 20 of 284, every one by this finding's mechanism, in four runs of up to 8 (Lane 12-B2).
  - F-CANOPY-068: the watchdog is gone from the wiring the merge serves, so it cannot fire. The two census runs'
    10 idle minutes each, on a healthy ~5 s cycle, had no eviction. On the parent's same-morning control the
    watchdog fired 7 times, each with the lane enabled for 13.1–14.8 s of the 30 s before it, and 4 of the fires
    began those four eviction runs.
- **The cost canopy#731 discloses, measured, and filed as F-CANOPY-069 (OPEN; P2 pending a live drive, though by
  the source two harms could make it P1; round 1, Lane 12-B1; rounds 3 to 10, Lanes 12-R3B, 12-R4B, 12-R5B,
  12-R6A, 12-R6B, 12-R7B, 12-R8A, 12-R8B, 12-R9B and 12-R10B).** One
  failed request, an HTTP 500 or a network abort answered in the browser, held the merge's lane for 30–37 s, the
  page's stale bound, to its next request, a `stale` re-issue; the next `tick`, which the pacer writes only once
  that re-issue is acknowledged, came 35–42 s after the failure. On the parent a 500 was retried in 1–4 s (both
  lanes) and a network abort on the status bar in 0.9 s, each to the next request, while after a network abort
  the metrics store asked again 7.1–40.5 s later, after a strand-watchdog fire in each of the three cases the shim
  recorded (run 2; run 1 had no shim), as the watchdog's clock happened to stand. A page in use would recover the
  parent sooner, through a tab switch, an Apply's end or a display-mode change, and the merge only at the bound or
  on a reload; a successful model selection's rebuild of the tab container does not help it and, on a page
  without a live metrics stream, empties the Training Metrics view until the bound (by the source, not driven;
  Lane 12-B2; round 3, Lane 12-R3A; rounds 4 and 5, Lanes 12-R4B, 12-R5A and 12-R5B) (The cost).
- **canopy text contradicted by measurement, on one page of two.** canopy#731 expects a full view to refetch
  the whole history "roughly every 5-10 s". The period is five of the lane's cycles, which the page sets: on the
  merge, 24.0 s on the trio's idle legs (26.8 s on the parent) and, measured in round 1 of this phase's review,
  9.5 s on a training demo leg (13.4 s on the parent) (Lane 12-B1; Full-history refetches; item 29).
- **canopy's manual, filed as F-CANOPY-070 (OPEN; P2, drift; rounds 4 to 6, Lanes 12-R4B, 12-R5A, 12-R5B and
  12-R6B).** The manual gives status indicators and training metrics a fixed 1 s cadence and states none of the
  freshness contract the owner accepted with F-CANOPY-004 to be stated in user-facing docs, under which, during a
  run, server-fed steady-state polling surfaces have no freshness guarantee. On the trio's idle legs the merge's
  status bar applied 31 times in 150 s, about every 4.8 s (New findings; items 3 and 29).
- **A model selection on a training page, filed as F-CANOPY-071 (OPEN; P2 pending a drive; round 6, Lane
  12-R6B; bounded in rounds 7 and 8, Lanes 12-R7A, 12-R7B and 12-R8B).** By the source, on canopy#731 and its
  parent alike, a successful selection while the metrics stream is live drops the Training Metrics view's history,
  for up to the 500 new points the window holds, about 3.5–4 minutes on the demo legs, or until the stream goes
  stale, the view goes full or to Between Hidden Units, or the page reloads (New findings; item 28).
- **A model selection during a fetch, filed as F-CANOPY-072 (OPEN; P2 pending a drive; round 10, Lane 12-R10B).**
  By the source, on canopy#731's pacer, a successful selection made while a metrics request is unacknowledged, on a
  page without a live metrics stream, leaves the Training Metrics view empty for the rest of the stale bound, where
  the parent's rebuilt feeder keeps its initial call and, on a page whose round trips are under its 1 s tick, refills
  the view in about a round trip; canopy#731 says the path costs at most one response (New findings; item 28).
- **Unreleased.** canopy's latest release is still 0.8.1 (2026-09-18), so what installs from a release, the PyPI
  wheel or the published image, still has the guard and the watchdog, and on a slow page F-CANOPY-055's frozen bar
  and F-CANOPY-025's disabled switch (item 27; Lane 12-B2).
- **Not verified live**, and now stated in each status, as they apply to it (round 1, Lanes 12-B1 and 12-B2): a
  trigger fired and scored in mid-request on a live leg (item 25); cascor training (only demo training was run); a
  history that grows while the metrics stream is stale or the view is full, the only state in which
  F-CANOPY-058's loss shows (the trio's legs were idle, and the demo legs' stream was live); a page whose round
  trips stay above the pacer's stale bound, where by the source the bar and the store apply nothing (round 2,
  Lane 12-R2B); a successful model selection made while a metrics request is unacknowledged, where by the source
  the lane waits out the bound and, without a live metrics stream, the Training Metrics view stays empty until
  then on the merge, filed as F-CANOPY-072, while by the source the parent's lane chains only where requests
  outlast its 1 s tick (round 3, Lane 12-R3A; rounds 4 and 5, Lanes 12-R4B, 12-R5A and 12-R5B; rounds 9 and 10,
  Lanes 12-R9B and 12-R10B), and one made while the stream is
  live, which by the source drops the view's history (F-CANOPY-071); a failure injected on the bar of a page
  where the parent's bar applies and the run stopped as soon as the failure is answered, timing the status line from
  the stop on both commits (rounds 8 to 10, Lanes 12-R8A, 12-R8B, 12-R9B and 12-R10B); a display-mode change or a model selection during a hold after a failure, timed against the 16 s F-CANOPY-004's contract gives
  interaction-triggered renders (round 6, Lane 12-R6B); the training metrics' own update cadence in the window view, which the stream feeds
  during training, on the store and on the charts it extends clientside (rounds 5 and 6, Lanes 12-R5A, 12-R5B and
  12-R6B); dash 4.4.1, which canopy's lock ships; and any browser but headless Chromium (item 28).
- **Counts** (`e2e_finding_triage.py`): 85 findings, **57 fixed**, 1 accepted, 2 withdrawn, **25 open**; no open
  P0, **5 open P1** and 20 open P2. The new ones are F-CANOPY-069 to -072, all P2: F-CANOPY-069, -071 and -072
  pending drives that by the source could make each P1, and F-CANOPY-070 drift. Two Phase 1 findings no count had
  included now are, F-CANOPY-016 as FIXED and F-CANOPY-019 as an open P1. F-CANOPY-068 no longer moves an open
  count by the owner's ruling (Matrix effect and counts).

### canopy#731

- **What merged.** canopy#731, "fix(poll): pace the status bar and metrics store by request/ack (F-CANOPY-055,
  -058, -068)", from branch `fix/f055-f058-f068-request-ack-pacer`, squash-merged on 2026-10-09 at 02:27:27Z as
  `25c5c887`, whose first parent is `4f69524b` (canopy#734). canopy `main` was still `25c5c887` through this
  phase's runs.
- **The design**, as merged (lines at `25c5c887`):
  - each paced feeder's only Input is a request store, `metrics-store-request` or `status-bar-request`, written by
    a clientside pacer on the poll's existing Interval (`_setup_poll_pacers`, `dashboard_manager.py:2657-2701`);
  - each feeder echoes the request's `seq` into an ack store, `metrics-store-ack` or `status-bar-ack`, on every
    return path, a raised handler included (`:4274-4291`, `:4917-4933`);
  - the pacer (`poll_pacer_js`, `:526-597`) writes the next request only when the ack has caught up, or when the
    outstanding request is older than its stale bound, `min(120 s, max(30 s, 3 × the longest round trip seen on
    that poll))`. Each round trip is a lower bound, timed with `performance.now()`, and the longest only grows
    (`Math.max`, `:585`), so a slow request raises the bound for the life of the page. Only an acknowledged
    request raises it (`:581-585`): one slower than the bound is re-issued over and evicted, so a page whose round
    trips rise above its bound, above 30 s before a slower one was answered, past three times the longest answered,
    or above 120 s, re-requests at the bound and applies nothing while they stay there, F-CANOPY-055's symptom at a
    30–120 s period (by the source, not driven; round 1, Lane 12-B1), a limit of the fix stated in F-CANOPY-055's
    and F-CANOPY-058's Status rather than part of F-CANOPY-069 (round 2, Lanes 12-R2A and 12-R2B);
  - the metrics feeder's display mode is State of the feeder and an Input of its pacer, compared by value, so a
    display-mode change issues an `extra` request even while the Apply clamp holds the lane's Interval, though never
    over an unanswered request younger than the bound, which the pacer checks first (`:588`, before `:593`; round 1,
    Lane 12-B2);
  - `_PACED_POLLS` (`:520-523`) registers both paced polls: the F-027 poller census counts them from it, and
    `_setup_poll_pacers` wires their lanes from it;
  - canopy#613's `running=` guard, the strand watchdog and `METRICS_STORE_STRAND_TIMEOUT_MS` are gone, and the
    tab/apply gate is again the only writer of `metrics-store-interval.disabled`. The comment above
    `_METRICS_STORE_REQUEST` (`:464-506`) records the design and its one disclosed cost.
- **The commits.** Five, each signed: `7aed1f2b` (the pacer), `b344ff97` (round 1's answers), `957176de` (round
  2's), `2689a207` (round 3's) and `65ead946` (CodeQL's "unused global" on `_PACED_POLLS`, answered by wiring the
  lanes from it). Then three merges of `main` into the branch, `13dcc58a`, `d777a86e` and `13834945`, which
  brought in canopy#732, #733 and #734; canopy#730 (`be9085e7`) was the branch's base (Lane 12-A1).
  - **What the merges changed in the PR's files** (`git diff 65ead946 25c5c887` over its ten files): only
    `CHANGELOG.md` (main's entries) and `dashboard_manager.py`, whose hunks are #733's recurrence request preview
    (W1.2) and #732's version line and `Unknown` status (W1.7, W1.5). None touches a pacer, a paced feeder's
    wiring or its ack. #732's `Unknown` branch sits in the status-bar handler's status mapping, which the paced
    feeder calls; no page in this arc made it fire.
  - **The pacer the merge serves is `2689a207`'s.** Between the two, `poll_pacer_js` and `canopy_constants.py`
    are unchanged, and the only pacer change is commit 5's: each pacer's lane is read from `_PACED_POLLS`, the same
    two Intervals.
  - **CI on the PR's last head**, `13834945`: 31 check runs, 25 successful, 5 neutral, 1 skipped, none failing.
    The PR's one review thread, CodeQL's on `_PACED_POLLS`, is resolved.
- **The review before the merge**: three rounds, six lanes, recorded (condensed) in
  `reports/e2e-canopy-2026-09-02/consensus/2026-10-08_validator_reports_canopy731_pacer_rounds1-3.md`, with the
  scratch-app renderer check (`…/pacer-renderer-check/`) and four census runs on the branch's verify leg
  (`…/pacer-live/`), landed by juniper-ml#2196 (`0174c3dd`). Of those four runs, two served an uncommitted tree
  recorded by no hash, one commit 2's tree, and one `2689a207`.
- **The canopy text Phase 11 listed as contradicted is corrected** at `25c5c887`. "the harmless window" and
  "Self-healing, bounded to one cycle" occur nowhere in `dashboard_manager.py` or `test_poll_gating.py`, and "the
  apply clamp alone" survives only in `test_poll_gating.py:254-256`, in the docstring's retraction of it (Lane 12-A1). `test_poll_gating.py`'s "continuously ``True``" went with the watchdog's tests, and the
  file now asserts that `METRICS_STORE_STRAND_TIMEOUT_MS` is gone (`:228-230`). The watchdog's comment is replaced
  by a note that it is gone (`dashboard_manager.py:2645`). The CHANGELOG's `[Unreleased]` `### Fixed` entry
  carries the correction to the `[0.8.0]` watchdog description (`CHANGELOG.md:244-252`).
- **Unreleased.** canopy's latest release, on GitHub and on PyPI, is still 0.8.1 (2026-09-18). It has the guard and
  the watchdog, as 0.8.0 did, and so do its PyPI wheel and its published image; an editable install of `main`, as
  the `JuniperCanopy1` environment's is, does not (round 1, Lane 12-B2).

### The live checks on the merge

All on 2026-10-10 between 06:01 and 07:38 CDT, on a host with 16 cores. Each run's `uptime` was read before and after
it, and those 1-minute load averages ranged 2.1–5.6. A virus scan (`clamscan`) ran throughout, beside other
sessions' work. The census runs on the trio's legs and F-CANOPY-055's census ran with no other check driving a page,
though the demo legs trained, with no page open, from 06:07 to 06:12:20, minutes 4 to 9 of census run 1 (Lanes
12-B1 and 12-R2A); the other
checks ran two at a time on different legs, as the evidence README's timeline records. Round 1 of this phase's
review added two runs, each with no other check driving a page: the full-history cadence on the demo legs
(08:32–08:39) and the parent's F-058 census on `:8053` (08:39–09:04), under a higher load, 4.53 before and 6.61
after.

- **The legs** were `util/ad-hoc/2026-09-04_canopy_verify_instance.bash`, each launched from a clean, detached
  canopy worktree, so each served exactly its HEAD, read back off `/v1/health`:
  - `:8052` the merge and `:8053` the parent, each reading the trio's cascor `:8202` and data `:8101` and writing
    neither;
  - `:8058` the merge and `:8059` the parent in demo mode, both service URLs pointed at nothing.
  - Each leg's served wiring was captured (`/dashboard/_dash-dependencies`). `:8052`'s equals the merge's tree,
    181 callbacks, and `:8053`'s the parent's, 180; each demo leg's is byte-identical to its twin's. The two differ
    by exactly canopy#731: three callbacks removed (the status bar on `fast-update-interval`, the guarded metrics
    feeder with two Inputs, and the watchdog) and four added (the two paced feeders and the two pacers)
    (`util/ad-hoc/2026-10-10_dash_dependencies_diff.py`). That tool reduces a clientside function to a flag,
    `2026-10-08_compare_canopy_wiring.py` keeps none of it, and both cut an output at its first `@`, so neither can
    see a change inside a pacer (round 2, Lane 12-R2A); round 1 of this phase's review compared the 39 clientside
    functions' hashes directly, and all of `:8052`'s match the merge's tree (Lane 12-A3).
  - The trio's three processes kept their pids and start times (2026-09-22) throughout.
  - Pages were headless Chromium (Playwright 1.59.0) on dash 4.2.0, the `JuniperCanopy1` environment's.
- **F-CANOPY-058's census v2, twice, on `:8052`**, unchanged through `2026-10-08_f058_census_v2_on_pacer_leg.py`,
  with its default windows, the only page driven (the demo legs trained, with no page open, until 06:12:20, nine
  minutes into run 1; Lane 12-B1); and once on the parent's `:8053`, through the census itself, in round 1 of this
  phase's review, as their same-day control (`util/ad-hoc/2026-10-10_parent_census_control_run.bash`, its
  prediction its log's first line; Lane 12-B2):

  | run | scored windows: evicted / resolved | whole transcript: answered / evicted | median cycle by window | in flight: median / max | release trace | 1-min load before / after |
  |---|---|---|---|---|---|---|
  | 1 | 0 / 287 | 304 / 0 (1 open at close) | 4.3–5.4 s | 3.7 / 5.3 s | no release; one disabled episode, 62.2 s, under the Apply clamp | 2.08 / 3.63 |
  | 2 | 0 / 286 | 303 / 0 | 4.4–4.9 s | 3.5 / 5.4 s | no release; one disabled episode, 61.2 s, under the Apply clamp | 4.71 / 4.05 |
  | parent, `4f69524b` (round 1) | 20 / 269 | 263 / 20 (1 open at close) | 5.1–5.5 s | 3.0 / 4.7 s | 275 releases: 255 own, 20 late, each under its evicted request's successor; 285 disabled episodes, median 2.9 s; 7 watchdog fires | 4.53 / 6.61 |

  - Baselines CLEAN; T-gate, T-tab and T-mode NO-EFFECT, as predicted, because their TOOK predicates look for what
    the pacer no longer does (a gate write onto a disabled lane, a second request while one is open). T-apply read
    MISSED in both runs: the pacer issues no tick under the clamp, and E-3's 60 s release came too late
    in the census's wait for a request to be in flight 1 s. It tests no mid-request release, as on the branch.
    It did reach the clamp's other edge: in run 2 request 139, in flight when the clamp was set (659.86 s), was
    answered 0.58 s later, and the lane stayed disabled until the release 61.2 s after the set; on the training
    demo leg likewise, request 250 answered 0.30 s after the set (round 1, Lane 12-B2). Run 1 had no request in
    flight at its set. On the merge that hold is structural, the gate being the lane's only writer, like the fire
    count's zero: it shows the edge was reached, not that a defeat which could have happened did not (round 2,
    Lane 12-R2B).
  - On the merge the census's fire count is zero by construction, there being no watchdog to fire, and the release
    trace's "no release" says that nothing but the gate wrote the lane (Lane 12-B1).
  - Each run's idle window is the test Phase 11's item 0 added, 10 idle minutes on a healthy lane whose cycle is
    near the old watchdog's 5 s period: run 1, 128 answered, none evicted, cycle 4.8 s; run 2, 124 answered, none evicted, cycle 4.8 s.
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
- **The same census on the demo legs while they trained**, with shortened windows (settle 45 s, baseline 120 s,
  each trigger 60 s, idle 120 s), the merge's through the wrapper and the parent's through the census itself:
  - the merge: 381 answered, none evicted, the lane cycling every 1.27–1.44 s; the release trace finds no release,
    and the lane disabled once, 61.7 s, under the Apply clamp;
  - the parent: 356 answered and 1 evicted, cycling every 1.68–2.13 s; its guard toggled the lane 356 times.
    The one eviction is F-CANOPY-058's mechanism, read by the release trace: request 109 was evicted 0.2 s after
    it entered `watched`, in T-tab's window, and its discarded response landed 2.4 s after it entered and released
    the lane under request 110, which was answered, ending the run at one (Lane 12-A2). What made request 110 is not
    identified: it entered `watched` at 253.13 s, 0.48 s after 109, while the lane had been disabled since
    252.65 s with no enable, fire or gate write between, so it was no tick of the lane's Interval; T-tab's
    re-enabling gate write (250.27 s) came before 109's dispatch, and T-tab's TOOK read false (Lane 12-B2,
    re-derived by `util/ad-hoc/2026-10-10_phase12_round1_claim_checks.py`).
  - **The metrics stream was live** on those legs: a probe on a fresh page on each, its training restarted, read
    `ws-liveness-store`'s `metrics_live` true at 17 of 17 and 16 of 16 readings
    (`util/ad-hoc/2026-10-10_ws_liveness_probe.py`). The census pages did not record the flag; the parent's every
    answer being `no_update` while its leg trained fits its feeder skipping the fetch, as the window view does
    while the stream is live (the wrapper read `is_running` before each census; the transcript does not record the
    history's length, Lane 12-A3).
- **F-CANOPY-055's census**, merge then parent, the rule unchanged (GPU, Training Metrics, a 45 s settle, and the
  150 s window its second fix run used, so a self-clocked lane can reach the rule's floor of 10 responses):
  - the merge **APPLIES**: 31 requests, 31 responses, 31 of 32 watched executed, 19 latency changes, the bar at
    the server's `Completed — early stopped`, epoch 76;
  - the parent **NEVER-APPLIES**: 116 requests, 116 responses, 0 of 118 watched executed, no latency change, the
    bar at its layout defaults, `Stopped` and `0`.
- **F-CANOPY-025's allow arm, where the old lane fails** (`util/ad-hoc/2026-10-10_pacer_allow_arm_latency_drive.py`
  on the demo legs: the 2026-09-23 drive's procedure and verdict rule, imported, with Chromium's network latency
  emulation set at 2,500 ms before the first navigation):
  - the merge: **ALLOW LANDS**, the Live Dataset Switch enabled 35.0 s into the window and at 54 of its 84
    samples, through the window's end; **DENY RETURNS**, disabled again 10.5 s after the stop; **BAR APPLIES**,
    `Running` from 3.3 s;
  - the parent: **ALLOW NEVER**, disabled at all 85 samples while the run was live and the flag on; **BAR FROZEN**
    at `Stopped`, step `0`.
  - The regime was harsher than its setting. The status bar's round trips, from the fetch's start to the
    response's end, were 4.5–29.5 s on the merge (7 requests) and 4.6–54.6 s on the parent (65). Those are the
    requests that finished before the page closed: the drive records `requestfinished` only, so the parent's
    requests of its last ~50 s, about one a second, are missing, and both ranges and medians are lower bounds
    (round 1, Lane 12-A3). Both legs' round trips grew over the window, the merge's with one paced request
    outstanding at a time, so the growth was not the parent's requests queueing behind each other alone; and both
    pages sent their second status-bar request about 30 s after the first, 30.6 s and 29.9 s, a start-up wait
    common to both whose cause was not recorded (Lanes 12-A2 and 12-B1). No round trip was under the old lane's
    1 s tick, which is why the parent cannot land here, as it did on the 2026-09-23 demo legs (Phase 9). ALLOW
    LANDS is a 90-second result on a page whose round trips were still rising.
  - Why the merge's button enabled 31.7 s after its bar did is not measured. The gate reads the experimental flag
    as State from `experimental-flags-store`, and a response computed before that store loaded would hold the
    button until a later one. The page sent its second status-bar request 30.6 s after its first, and the button
    enabled with its answer; the parent's page also sent none for 29.9 s at the same point, for a reason not
    recorded (Lane 12-A2).

### The cost: one failed request, injected

`util/ad-hoc/2026-10-10_pacer_failure_injection.py`: one page per leg, `page.route` answering exactly one feeder
request in the browser, with an HTTP 500 or a network abort, so the failure never reaches canopy. Run 1 made one
injection of each kind on each lane; run 2, with the census shim recording the watchdog's fires and the lane's
`disabled`, three aborts and two 500s on the metrics store.

| leg | metrics store, network abort | metrics store, HTTP 500 | status bar, abort / 500 |
|---|---|---|---|
| merge | 35.2, 31.4, 30.1, 30.1 s | 34.1, 31.7, 31.1 s | 36.9 / 37.1 s |
| parent | 7.1, 22.8, 37.5, 40.5 s | 3.3, 3.9, 3.1 s | 0.9 / 1.4 s |

(Each figure is the gap from the failed request to the lane's next request.)

- **On the merge every failure cost the page's stale bound**, and the next request was a `stale` re-issue followed
  by `tick`s, every one as predicted. The bounds, read off the page before each injection, were 34.0 s and 36.4 s
  in run 1, three times 11.3 s and 12.1 s, the longest round trips that page had measured, both set in its first
  half-minute; run 2's page stayed at the 30.0 s floor. The shim saw no change of the lane's `disabled` at any
  failure, and no fire. So "at least 30 s" is a floor, which any acknowledged request slower than a third of the
  bound raises, at any time, for the life of the page, up to 120 s. Run 1's two raising requests came while the
  latency drive loaded its page and started training on `:8058`, so the 34–37 s top of the range is partly that
  concurrency (round 1, Lane 12-B1). A failure that outlasts the bound, such as a restart, fails the stale
  re-issue too, which then waits another bound (Lane 12-B2). The re-issue's answer was acknowledged before the
  next `tick`, which followed it by 4.7–6.0 s in all nine injections, 34.9–42.0 s after the failure (Lane 12-B1).
- **On the parent, a 500 is retried within a cycle** on both lanes. In run 2 the shim saw the guard released 1.1 s
  and 1.3 s after the failure, when the page processed the 500 (`completeJob()`), and the next tick's request
  followed. The metrics store's 3.1–3.9 s missed the instrument's < 3 s threshold, set before the runs, on a page
  cycling about every 5 s; those three verdicts stand as DIFFERS.
- **On the parent, a network failure on the metrics store is recovered, on a page left alone, only by the
  watchdog.** On the HTTP transport canopy uses, dash 4.2.0 releases a `running=` guard only from `completeJob()`
  (`dash_renderer.dev.js:925-937`, called at `:966`, `:970`, `:979` and `:983`), which a rejected `fetch` never
  reaches (`handleError`, `:987-998`; the outer error path, `:1363-1449`, dispatches no release). `:1038` and `:1113`
  are the websocket transport's releases, which canopy never takes (Lane 12-A1). A tab switch or a clamp release
  would also have re-enabled the lane through the gate; no one made one on these pages. In run 2 each
  abort left the lane disabled until a watchdog fire, at 20.5 s, 35.1 s and 38.2 s, and the next request followed
  each fire by 2.3–2.4 s. The watchdog fires on the first 5 s sample at least 30 s after its clock started, and the
  clock starts at the first sample that finds the lane disabled, so the fire 20.5 s after an abort came from a clock
  that had started about 10–15 s before it, on samples that found the lane disabled during earlier, healthy
  requests: F-CANOPY-068's predicate, at work on the parent. The 30–41 s predicted for run 1 assumed a clock starting
  at the abort; run 1's 7.1 s fits the same reading, its fire unrecorded.
- **So canopy#731's disclosed cost is as stated, with a moving floor, and is filed as F-CANOPY-069** (below). For
  a non-OK reply the merge waits 30–37 s where the parent retried in 1–4 s, about ten times as long on the
  metrics store. For a network failure on the metrics store the merge waits 30–35 s where the parent waited
  7–41 s, on its watchdog's clock. On the status bar the parent retried a failure in about a second, though on
  this leg its bar applied nothing anyway (F-CANOPY-055's census on `:8053`; round 4, Lane 12-R4A); on a page
  where the parent's bar applied, such as Phase 9's demo legs, the merge's bar now waits at least 30 s where the
  parent's waited a tick (by the
  source, not measured; round 1, Lane 12-B1). On a page in use the parent recovers sooner still: a tab switch or
  an Apply's end re-enables its metrics lane through the gate, which writes the never-tab-gated lane `clamped` on
  any change (`:474`, `:2491` at `4f69524b`), and a display-mode change re-requests through the feeder's second
  Input (`:4762`). On the merge these do not help, since the pacer answers `no_update` while a request is
  unanswered and younger than the bound, before it considers a mode change (`:588` at `25c5c887`), so only the
  bound or a reload recovers it. A successful model selection, live/one-shot or a re-selection of the live model,
  rebuilds the tab container (`:2893-2900`); a same-backend selection is accepted even during training
  (`main.py:4180-4183`), a change of backend is refused then (`:4185-4190`), and a failed selection changes nothing
  (`dashboard_manager.py:3638-3644`). The rebuild re-requests the feeder (`:494-498`) and its pacer, in one
  execution group; while the pacer answers `no_update`, dash 4.2.0 drops the feeder's initial call
  (`dash_renderer.dev.js:3113-3136`), so the rebuild does not recover the lane either. The Training Metrics view is
  rebuilt over an empty store (`metrics_panel.py:751`): without a live metrics stream it stays empty until the
  bound; with one, the REST fetch is skipped whatever the pacer does (`dashboard_manager.py:8107-8108`), and the
  stream refills the view with only the points after the selection (`:4943-4952`), on either commit and whatever
  the pacer's state (F-CANOPY-071). With no
  request unacknowledged, the rebuilt pacer asks at once (`:575`, `:588-595`), and, without a live stream, the view
  refills within a round trip (by the source, not driven; Lane 12-B2; round 3, Lane 12-R3A, against round 2's
  reading; rounds 4 and 5, Lanes 12-R4B, 12-R5A and 12-R5B).

### New findings

**F-CANOPY-069 — on canopy#731's pacer, a feeder request that fails outside the feeder, with a non-OK reply or a network failure, holds its lane for the page's whole stale bound, at least 30 s, where canopy#613's guard retried a non-OK reply on the metrics store in 3.1–3.9 s (P2 pending a live drive, though by the source a stop or a backend error left unshown by the status bar during the hold, on a page where the parent's bar applied, and an interaction made during the hold could make it P1; canopy repo; the cost canopy#731 discloses, measured in Phase 12, filed in round 1 of its review, Lane 12-B1, scoped in round 2, Lane 12-R2B, re-rated in rounds 3 to 7, Lanes 12-R3B, 12-R4B, 12-R5B, 12-R6A, 12-R6B and 12-R7B, and its harms restated in rounds 8 to 10, Lanes 12-R8A, 12-R8B, 12-R9B and 12-R10B; OPEN).**

- **What was measured** (The cost), on `25c5c887` against its parent `4f69524b` in one session, each failure
  answered in the browser on one feeder request:
  - the merge held the lane 30.1–37.1 s to its next request, a `stale` re-issue (nine injections; the bound at
    its 30 s floor, or at 34.0 s and 36.4 s, raised by early slow requests), and 34.9–42.0 s to its next `tick`;
  - a non-OK reply on the metrics store, the measured regression: the merge 31.1–34.1 s, the parent 3.1–3.9 s,
    about ten times as long;
  - a network failure on the metrics store: the merge 30.1–35.2 s, the parent 7.1–40.5 s, as its watchdog's clock
    stood, so no measured regression;
  - the status bar: the merge 36.9 s and 37.1 s, the parent 0.9 s and 1.4 s, though on this leg the parent's bar
    applied nothing (F-CANOPY-055's census on `:8053`, 0 of 118; round 3, Lane 12-R3B).
- **Derived from the source, not driven:** the bound is at most 120 s (`dashboard_manager.py:587` at `25c5c887`), so
  a failure can hold a lane that long; on a page where the parent's bar applied, the bar's recovery goes from a
  tick to at least 30 s (Lane 12-B1). A page in use does not recover sooner: a display-mode change waits behind the
  bound (`:588`); a tab switch or an Apply's end only re-enables an Interval the pacer already waits on; and a
  successful model selection's rebuild of the tab container re-requests the feeder and its pacer in one execution
  group, where dash 4.2.0 drops the feeder's initial call while the pacer answers `no_update`
  (`dash_renderer.dev.js:3113-3136`), and, on a page without a live metrics stream, leaves the Training Metrics
  view empty until the bound; on a page with one, by the source, a selection drops the view's history whatever the
  pacer's state (F-CANOPY-071) (round 1, Lane 12-B2; round 3, Lane 12-R3A, refuting round 2's reading that the
  rebuild recovers the lane; rounds 4 to 7, Lanes 12-R4B, 12-R5A and 12-R7B).
- **Rating: P2 pending a live drive, as F-CANOPY-067 was rated, though by the source two harms would make it P1**
  (plan §6.3, `notes/JUNIPER_2026-08-08_JUNIPER-CANOPY_E2E-FRONTEND-VALIDATION-PLAN.md`: P1 breaks a documented
  behaviour, P2 is cosmetic or drift). What was measured showed a user nothing worse than the parent did: the
  regression, the metrics store's non-OK retry (31.1–34.1 s against 3.1–3.9 s), came on idle legs whose store the
  feeder wrote only at mount, and the status bar's 36.9 s and 37.1 s came against a parent whose bar applied none
  of 118 there, so the hold froze only the merge's latency readout, the one field its bar changed on those legs,
  which the parent's bar never changed (round 7, Lane 12-R7B; round 8, Lane 12-R8B). The two harms, both from the
  source and not driven:
  - on a page where the parent's bar applied, a change the bar should show, made during the hold by no interaction
    on that page, stays unshown for up to the rest of the bound: a run stopped by the API or from another page,
    which the training status line shows (`docs/USER_MANUAL.md:164-166` at `25c5c887`), or a backend error, which
    turns the dot red (`dashboard_manager.py:7431`). The parent's bar showed a stop within 2.7 s, still Running at
    1.1 s, on Phase 9's demo legs, where the drive stopped the run by the API. Being slower than the code it
    replaced, that is P1 on canopy's manual (status indicators update every second, `:175`), read with no ruling as
    item 26 reads it, where no row of the contract governs it: the only steady-state row of the freshness contract
    the owner accepted with F-CANOPY-004, "best-effort; no freshness guarantee", reads "during-run", so whether it
    covers a lag carried past the end of a run, as a stop's is, is the owner's (item 3), and if it does, or if item
    3 extends the row to idle pages, this harm is P2. With no such change an idle bar's hold freezes only its
    latency readout and its dot, which the code colours by latency, not by run state
    (`dashboard_manager.py:7713-7721`), and which read 4–8 ms, green, on the measured legs, so nothing a user could
    see changed; during a run the steady-state row governs the bar (rounds 8 to 10, Lanes 12-R8A, 12-R8B, 12-R9B
    and 12-R10B). No page this phase measured the bar on was one where the parent's bar applied: it applied none of
    118 on the trio's idle legs, and every round trip of the demo legs' latency drive exceeded the old 1 s tick it
    needs;
  - an interaction made during the hold, a display-mode change, which waits behind the bound (`:588`), or a model
    selection, which leaves the lane to wait it out, can take 30 s or more, where the contract's row for
    interaction-triggered renders, which no run state limits, gives 16 s. The ledger scored M-CANDIDATES-07, a
    driven 3-of-3 breach of that row, FAIL against it, and left it unfiled only as F-CANOPY-004's own envelope
    (Phase 7); this breach would be canopy#731's, so the extension in item 3 does not reach it. A model selection
    made with no failure, while a metrics request is unacknowledged on a page without a live metrics stream, starts
    a hold of its own, which canopy#731 does not disclose: that is F-CANOPY-072, filed apart from this finding,
    which an ACCEPT of the disclosed cost would close (rounds 8 to 10, Lanes 12-R8B, 12-R9B and 12-R10B).
  The ledger rates against the owner's contract as against canopy's docs, which the owner ruled it must be in, and,
  where the contract is silent, against canopy's manual for a behaviour the code itself gets wrong, here one slower
  than the code it replaced; a manual that only differs from the code is drift, P2, as F-CANOPY-070 is (plan §11;
  round 8, Lane 12-R8B). Item 28 owes the drive of both harms. Rounds 3 to 6 rated it
  P1, conditionally or on the manual, or P2 under the contract's during-run row, each on the idle legs alone
  (Lanes 12-R3B, 12-R4B, 12-R5B, 12-R6A and 12-R6B; corrected in round 7, Lane 12-R7B). That canopy#731 discloses
  the cost (`:504-506`, and its unshipped `[Unreleased]` CHANGELOG entry) settles nothing, a CHANGELOG's standing
  being Phase 10's open question to the owner. It is filed, not recorded beside the fix as canopy#613's cost and
  F-CANOPY-055's first fix were, because it is slower than the code it replaced on a non-OK reply, where those
  fixes replaced lanes that applied nothing on the pages they were measured on (rounds 3 and 4, Lanes 12-R3B and
  12-R4B).
- **Not part of this finding** (round 2, Lanes 12-R2A and 12-R2B): the pacer's other limit, a page whose round
  trips stay above its stale bound applying nothing, is neither disclosed by canopy#731 nor measured, and is about
  as bad as the parent: its status bar fails above 1 s, and its guarded metrics lane once its watchdog fires
  mid-request, about 30–35 s into a request (sooner by F-CANOPY-068's early clock), where the merge's fails above
  its bound, 30 s at the floor (round 3, Lane 12-R3B). It is stated as a limit of the fix in F-CANOPY-055's and
  F-CANOPY-058's Status, and owed as a regime in item 28.
- **Owner questions:** first, item 3's re-evaluation of F-CANOPY-004's contract, whether its during-run row
  extends to idle pages or to a lag carried past the end of a run, either of which would make the bar's harm P2,
  leaving the interaction harm under the 16 s row (Rating, above; round 10, Lane 12-R10B); then, ACCEPT the cost as the design's price, and the entry reads ACCEPTED, or ask canopy for a
  faster recovery from a failed request. Best answered before the release that ships canopy#731 (item 27).

**F-CANOPY-070 — canopy's manual gives status indicators and training metrics a fixed 1 s update cadence and topology, decision boundaries and dataset a fixed 5 s one, and states none of the freshness contract the owner accepted with F-CANOPY-004 to be stated in user-facing docs, under which, during a run, server-fed steady-state polling surfaces have no freshness guarantee and clientside ones are immediate; on the trio's idle legs the merge's status bar applied about every 4.8 s (P2, drift, plan §11; canopy repo; the manual's text older than canopy#731, which does not regress it; filed in round 4 of Phase 12's review, Lane 12-R4B, after Lane 12-R3B raised it in round 3, and rescoped in rounds 5 to 7, Lanes 12-R5A, 12-R5B, 12-R6A, 12-R6B, 12-R7A and 12-R7B; OPEN).**

- **The text** (`docs/USER_MANUAL.md` at `25c5c887`, unchanged by canopy#731, and the same text in 0.8.1 at
  `:171-172` and `:276`): under "Update Intervals", "**Fast Updates** (1 second): Status indicators, training
  metrics" (`:175`) and "**Slow Updates** (5 seconds): Network topology, decision boundaries, dataset" (`:176`);
  under the Training Metrics tab, "**Real-time Updates** - Store updated every second (REST + WebSocket-assisted
  buffering)" (`:321`). The manual and the demo quick start also claim "<100ms latency" for WebSocket updates
  (`docs/USER_MANUAL.md:39`, `:1445`; `docs/demo/DEMO_MODE_QUICK_START.md:59`). The manual also gives the System
  Status dot run-state colours, Active, Training, Standby and Error (`:157-162`), where the code colours it by
  latency, green under 100 ms, orange under 500 ms, and red above that or on a failed poll
  (`dashboard_manager.py:7713-7721`, `:7431`), and no code draws Standby (round 10, Lane 12-R10B).
- **The contract** (F-CANOPY-004's owner disposition, 2026-08-26): clientside callbacks immediate,
  interaction-triggered renders within 16 s, fresh-session population within 40 s, and during-run steady-state
  polling surfaces "best-effort; **no freshness guarantee**", "as it must be stated in user-facing docs and in any
  row that asserts freshness". No canopy doc at `25c5c887` states it: a `git grep` of its docs for its wording
  finds nothing (round 5, Lane 12-R5B). Only its steady-state row is limited to a run; the other three hold on
  any page (item 3; round 7, Lanes 12-R7A and 12-R7B). The WebSocket status badge, which the manual counts among
  the status indicators (`:168`), is clientside, the contract's "immediate" class (Lane 12-R5B, recorded in round
  7).
- **What was measured** (The live checks on the merge): the status bar on the trio's idle legs, 31 of the merge's
  32 watched requests executed in F-CANOPY-055's 150 s window, about one every 4.8 s. The parent's bar executed
  none of 118 there, which is F-CANOPY-055, a surface that never renders, not a cadence (round 6, Lane 12-R6B).
- **What was not** (rounds 5 and 6, Lanes 12-R5A, 12-R5B and 12-R6B):
  - the training metrics where the manual's cadence applies. On the trio's idle legs the metrics feeder wrote the
    store in 1 of 304 and 1 of 303 of its answers on the merge and in 1 of 263 on the parent, canopy suppressing
    an unchanged fetch, so their ~5 s request cycle is no update rate. The demo legs' 1.85 s and 2.45 s are the
    full view's request cycles; canopy calls that view non-real-time, and its store changes only on every fifth
    request, every 9.5 s and 13.4 s (Full-history refetches). During training the window view, the one `:321`
    describes, is fed by the stream, drained on the 1 s fast tick (`dashboard_manager.py:4597-4610`,
    `:4943-4952`), with the REST fetch skipped while the stream is live (`:8107-8108`), and its charts are
    extended clientside from the same buffer (`metrics_panel.py:1003-1143`), the contract's "immediate" class; no
    Phase 12 instrument read either (item 28);
  - the 5 s Slow Updates (item 28).
- **Not a regression of canopy#731**: the parent's bar never applied on these legs.
- **Rating: P2.** Plan §11 makes the code the truth and a manual that differs from it drift, P2 unless it would
  mislead an operator into a destructive action, which a cadence does not. The measured cadence is the page's own
  under the pacer, and the parent's bar gave none on these legs. F-CANOPY-069 is rated as a behaviour instead,
  pending a drive: a hold canopy#731 introduced, which the owner has not accepted. Round 4 rated this P1 on the
  manual read at its word, and round 5 gave it a P1 branch, both against §11 (round 6, Lane 12-R6B).
- **Fixed when** canopy's manual states the contract, its first three rows for any page and its steady-state row
  for a run, and, for steady-state polling on an idle page, what item 3 rules or a cadence measured there (item
  29).

**F-CANOPY-071 — on a page whose metrics stream is live, as it was on the demo legs while they trained, a successful model selection drops the Training Metrics view's history: it rebuilds the tab container over an empty metrics store, the REST fetch stays skipped while the stream is live, and the stream appends only the points after the selection, so the earlier history is missing until 500 new points fill the window, the stream goes stale, the view is switched to full or Between Hidden Units, or the page reloads (P2 pending a live drive; canopy repo; read from the source, on canopy#731 and its parent alike; found in round 6 of Phase 12's review, Lane 12-R6B, after Lanes 12-R5A and 12-R5B read the path in round 5, and bounded in rounds 7 to 10, Lanes 12-R7A, 12-R7B, 12-R8B, 12-R9B and 12-R10B; OPEN).**

- **The path, by the source** (canopy at `25c5c887`, and the same at `4f69524b`):
  - a successful selection writes `model-class-store` (`dashboard_manager.py:2952`, `:3640`), on which
    `suppress_cascade_tabs` rebuilds the tab container (`:2893-2900`); a same-backend selection, a re-selection of
    the live model included, is accepted even during training (`main.py:4180-4183`);
  - the rebuilt metrics store starts empty (`metrics_panel.py:751`) in the window view (`:642`), while the stream's
    buffer and live flag sit outside the container (`dashboard_manager.py:2149`, `:2161`) and survive it;
  - the REST fetch answers `no_update` while the stream is live (`:8107-8108`; `:7939-7940` at `4f69524b`), and
    the stream's append writes the store's contents plus the new frames (`:4943-4952`, `:8039-8047`; `:7895` at
    `4f69524b`), here only the new ones, trimmed to the window's 500 (`:8045-8047`; `canopy_constants.py:526`).
  - the charts are redrawn from the empty store with no traces (`base_component.py:55`), which the clientside
    extension skips (`metrics_panel.py:1075`, `:1092`), so the new points reach them through the append and the
    display callback, not clientside (round 7, Lanes 12-R7A and 12-R7B).
- **Bounded.** After 500 new frames the window is what it would have been, about 3.5–4 minutes on the demo legs,
  which streamed 2.1–2.4 frames a second while training (192 and 212 epochs in 89.8 s,
  `2026-10-10_allow_arm_latency_drive.json`), one per epoch, emitted on step counts as well as on the backend's 1 s
  interval (`demo_mode.py:1397-1400`, `:1533-1536`; the interval set by `src/backend/__init__.py:85`, `:115`, not by
  `settings.py:275`); the full and Between Hidden Units views fetch the whole history (`dashboard_manager.py:8102`);
  and a 5 s gap in frames (`canopy_constants.py:522`) re-engages the REST window fetch (round 8, Lane 12-R8B).
- **Not driven.** Item 28 owes a selection with nothing unacknowledged on a training page, on both commits, demo
  and cascor, timing the refill of the store and of the charts' traces: if the display callback is starved during a
  run the charts stay without traces, which the clientside extension skips (Lane 12-R7B's unchecked item, recorded
  in round 8, Lane 12-R8B, and owed in round 9, Lane 12-R9B).
- **Rating: P2 pending the drive**, if the charts redraw: a user-visible loss of the view's earlier history, every
  value it shows still correct. F-CANOPY-067's rule, P1 if wrong values persist beyond a few seconds, does not reach
  a loss of correct values, and the window takes minutes to refill, which F-CANOPY-067 would not call bounded to a
  few seconds (round 8, Lane 12-R8B). If the display callback is starved during a run, the charts keep no traces,
  an empty view rather than a shorter one. Empty until the stream goes stale or the page reloads, that is a surface
  that does not render, which F-CANOPY-004's contract does not cover (its scope note), as it did not cover
  F-CANOPY-037's absent topology, rated P0/P1, so by the source it could make this finding P1; empty only for a
  while during the run, the steady-state row governs it. The drive reads which (rounds 9 and 10, Lanes 12-R9B and
  12-R10B).
  Unlike F-CANOPY-067, whose mechanism was executed and only its effect unobserved, this one is read from the
  source alone (round 7, Lane 12-R7B).

**F-CANOPY-072 — on canopy#731's pacer, a successful model selection made while a metrics request is unacknowledged, on a page without a live metrics stream, leaves the Training Metrics view empty for the rest of the stale bound, where canopy#613's guarded feeder keeps its rebuilt initial call and, on a page whose round trips are under its 1 s tick, refills the view in about a round trip (P2 pending a live drive, though by the source the contract's 16 s row for interaction-triggered renders could make it P1; canopy repo; read from the source, not driven; recorded as a limit of F-CANOPY-058's fix from round 3 of Phase 12's review, folded into F-CANOPY-069 in round 8, returned in round 9, and filed in round 10, Lane 12-R10B; OPEN).**

- **The path, by the source** (canopy `25c5c887` against its parent `4f69524b`; F-CANOPY-058's Status):
  - on the merge, the selection's rebuild of the tab container requests the feeder's initial call, which evicts
    the request in flight (`dash_renderer.dev.js:3027`) and is then dropped, its only Input being the pacer's
    request store, while the pacer answers `no_update` (`dashboard_manager.py:2681`, `:4911`;
    `dash_renderer.dev.js:3113-3136`); the evicted request's ack never lands, so the lane waits out the stale bound,
    at least 30 s from the request, and the view stays empty until then (`metrics_panel.py:751`);
  - on the parent, the rebuilt feeder keeps its initial call, its Interval Input written by no callback (`:4761`);
    the rebuild also evicts the request in flight, whose completion releases the guard, and re-runs the tab/apply
    gate (`:474`, `:2500`, `:4747-4750`), so an F-CANOPY-058 chain can follow where requests outlast the 1 s tick;
    on a faster page the initial call lands first, as the parent's demo leg, cycling every 1.68–2.13 s, recovered
    from a mid-request eviction in a run of one (The live checks on the merge).
- **canopy#731 says otherwise**: its comments and its unreleased CHANGELOG entry give this path at most one response
  (`dashboard_manager.py:494-498`, `:4895-4898`; `CHANGELOG.md:225-227`), which item 29 corrects if the drive bears
  the source out.
- **Rating: P2 pending a live drive, as F-CANOPY-067 and -071 were rated from the source.** A model selection is an
  interaction and the view it empties its render, so the contract's 16 s row, which no run state limits, is breached
  by the rest of a bound of at least 30 s, about 25–30 s after a selection made mid-request on the trio's legs, and
  the breach is canopy#731's wherever the parent's lane would have refilled the view within 16 s.
- **Not driven.** Item 28 owes the drive on both commits, on a page whose round trips are under the parent's 1 s
  tick and on a slower one, at least 5 selections per commit, the measure (from the selection to the view's first
  applied answer) and the threshold fixed before the run.

### Full-history refetches

`util/ad-hoc/2026-10-10_pacer_full_mode_cadence.py`: after a 45 s settle the display mode set to `full` for 150 s,
each feeder request's round trip read from Chromium's own timing, and a request predicted to fetch by the handler's
gate (the modulus on `seq` or on `n_intervals`).

| leg | lane cycle, median | predicted fetches: round trip | predicted skips: round trip | full refetch every, median (range), n |
|---|---|---|---|---|
| merge, trio leg | 4.98 s | 28.3–39.0 ms | 7.4–11.6 ms | **24.0 s** (22.5–27.7), 5 |
| parent, trio leg | 5.22 s | 36.5–42.6 ms | 9.0–20.6 ms | 26.8 s (12.9–29.2), 5 |
| merge, demo leg training | 1.85 s | 0.18–3.57 s | 0.04–1.98 s | **9.5 s** (7.0–11.9), 15 |
| parent, demo leg training | 2.45 s | 0.23–5.80 s | 0.30–2.25 s | 13.4 s (12.0–17.1), 9 |

- On the trio's legs the two round-trip ranges do not overlap, which supports the classification. The demo legs
  were measured in round 1 of this phase's review (`util/ad-hoc/2026-10-10_pacer_demo_full_mode_cadence_pair.bash`,
  08:32–08:39, each leg training only during its own run): there the ranges overlap, so the classification rests
  on the handler's gate alone, which round 2's Lane 12-R2A checked against canopy's handler on these transcripts:
  none of the merge's 80 requests or the parent's 55 disagrees (Lane 12-A3 had checked the trio's).
- **On the training demo legs canopy's expectation holds, by its median.** The merge refetched every 9.5 s, inside
  "5-10 s", as predicted before the run (6–10 s), though five of its 15 periods were above 10 s, two of them by
  under 0.04 s; the parent every 13.4 s, against the 8–12 s predicted, which assumed its window-mode cycle
  (1.68–2.13 s) where full mode cycled every 2.45 s. Each leg had one 150 s window, run one after the other. The
  period is five of the lane's cycles, so canopy's figure holds where the lane cycles in about two seconds, and not
  where the page stretches it to ~5 s (Lane 12-B1; round 2, Lane 12-R2B).
- **canopy#731's expectation does not hold on the trio's page.** Its constants comment expects a full refetch "roughly
  every 5-10 s", because a skipped request "answers `no_update` without fetching, so its round trip is short and the
  next one follows about a period later" (`canopy_constants.py:500-506` at `25c5c887`); its `[Unreleased]`
  CHANGELOG entry says "expected every ~5–10 s; not measured". The network round trip was short, about 10 ms, but
  the lane still cycled every ~5 s: the pacer asks again only once the ack has been applied, and the rest of each
  cycle was the page's own, applying the answer and waiting for the next tick. So the modulus multiplied a ~5 s
  cycle into ~24 s, about the parent's 26.8 s. Phase 7 measured the
  parent's predecessor at 32.4 s on a page cycling every 6.5 s. Both of canopy's texts say the figure was not
  measured; item 29 owes their correction.

### The three statuses, and what each rests on

All three are FIXED by canopy#731 and verified live on `25c5c887`. Verified live means what the checks above
measured, on those pages, and no more: headless Chromium on dash 4.2.0, the trio's idle legs and demo legs, no
cascor training. Each Status bullet now states the limits that apply to it (round 1, Lanes 12-B1 and 12-B2;
round 2, Lane 12-R2B).

- **F-CANOPY-055** (P1): the status bar applies, on the merge and not on its parent, in one session. Its blast
  radius, F-CANOPY-025's allow arm, is now driven rather than inferred, on pages where the parent's lane evicted
  every response. F-CANOPY-025 stays FIXED, and Phase 9's question, whether a slow page regresses it, is answered
  on the merge for round trips under the pacer's bound (above it, by the source, the bar and the switch freeze
  again; F-CANOPY-055's Status; round 3, Lane 12-R3B), and on the parent the other way: the switch never enabled (0 of 85 samples), as Phase 8 inferred
  and Phase 9 called not established. canopy 0.8.1's status-bar feeder has the same Input and the same Live
  Dataset Switch Output (`dashboard_manager.py:3743-3763` at `v0.8.1`), as 0.7.0's and 0.8.0's do (`:3527-3529`
  and `:3748-3750` at their tags; round 2, Lane 12-R2B), so on a page that slow those releases leave the switch
  disabled (item 27; round 1, Lane 12-B2). The fix direction the entry gives, a guarded lane of its own, was not taken: it was the entry's
  first fix, refuted in Phase 9 by F-CANOPY-058.
- **F-CANOPY-058** (P1): no eviction. The wiring the merge serves has no `running=` guard, so the release of one by
  an evicted request's completion, the finding, has nothing to act on. On the merge, 607 feeder requests in the
  census runs on the trio's legs and 381 on a training demo leg, and 912 on the branch, ended with none evicted,
  while the parent's training demo leg showed the mechanism once, a run of one, and the parent's same-morning
  control on the trio's legs 20 times, in four runs of up to 8, each begun by a false watchdog fire (round 1,
  Lane 12-B2).
  - **The "minutes" need no drive.** The stall of minutes was reached only in synthetic repros of the guard (its
    Status), and a drive now would test code that is gone from `main`; the latest release still carries it until
    one ships canopy#731 (item 27; round 1, Lane 12-B2).
  - **Not tested live:** a trigger fired in mid-request and scored (item 25). The census's triggers land late, and
    T-apply's release cannot reach a request in flight, since the pacer issues no tick under the clamp; the
    clamp's other edge, a completion under it, was reached twice, and on the merge cannot defeat the clamp, the
    gate being the lane's only writer (The live checks on the merge; round 2, Lane 12-R2B).
    Nor a history that grows while the stream is stale or the view is full, the only state in which this
    finding's loss shows (its entry): the trio's legs were idle, and the demo legs' stream was live (round 1,
    Lane 12-B1). The scratch-app check fired
    every trigger in mid-request against canopy's own pacer source, `2689a207`'s, which the merge serves
    unchanged: 12 of 12 were followed by an applied answer, none evicted.
- **F-CANOPY-068** (P1 if a CHANGELOG's description of an internal mechanism counts as documented, else P2): the
  watchdog is gone from the wiring the merge serves, so it cannot fire, and no census window on the merge had an
  eviction. On the parent this phase recorded a fire at the write 20.5 s after a network failure, which by the
  watchdog's 30 s threshold came from a clock already running before the failure, on samples of healthy requests:
  its predicate, deduced, not recorded (The cost; Lane 12-A2). The parent's same-morning census read it at 7 of 7
  fires (round 1; The live checks on the merge).

### Instruments

All new, under `util/ad-hoc/`, dated `2026-10-10_`. Each instrument's docstring held its verdict rule before its
first run (one commit holds them all, so that rests on this session's record), and the evidence README held each
run's predicted outcome before the run, except census run 1's (Summary; round 1, Lanes 12-A3 and 12-B2).

- `…_pacer_failure_injection.py`: one page per leg; `page.route` passes every `_dash-update-component` POST and fails
  exactly one feeder request, browser-side. A request is a feeder's only when it writes the feeder's Output AND
  takes the feeder's own Input, so the WS append callback, which shares the metrics store's Output, is never
  counted. It reads each pacer's measured round trip off the page (`window.__junPollPacerMaxRtt`) before each
  injection, so each prediction carries the bound the page will use. After its first run it gained two opt-in
  options, `--shim` and `--schedule`, documented in its docstring; the first run's behaviour and the verdict rule
  are unchanged. Its route holds every callback POST until Python handles it, 12–686 ms after the page's `fetch()`
  in Lane 12-A3's re-run (median 102 ms on the merge and 412 ms on the parent), and a failure reached the page
  0.7–2.1 s after the route acted, so each gap carries that delay, which may have stretched the parent's
  3.1–3.9 s metrics/500 gaps; an unrouted comparison is not possible (round 1, Lane 12-A3).
- `…_pacer_allow_arm_latency_drive.py`: the 2026-09-23 drive's procedure and verdict rule, imported, with latency
  emulation set over CDP before the first navigation, and a REGIME condition: a leg counts only if its status-bar
  round trips had a median of at least 1 s.
- `…_pacer_full_mode_cadence.py`: sets the display mode to `full` and records each feeder request's round trip and
  count.
- `…_ws_liveness_probe.py`: reads `ws-liveness-store` off a page once a second.
- `…_pacer_instruments_selftest.py`: 28 known answers for the pure parts of the injector and the cadence probe,
  most predictions with a case that must read DIFFERS (the parent's status/500 has none, and the cadence probe's
  HOLDS rule is untested; round 1, Lane 12-A3, whose 11 added cases all read as expected); 28 of 28 pass.
- `…_pacer_census_totals.py`: totals for census transcripts, folded with the census's own `classify` and
  `window_stats`. On the branch's four runs it reproduces `…/pacer-live/README.md`: 912 answered, 0 evicted, 845
  in the scored windows.
- `…_dash_dependencies_diff.py`: the callback-by-callback difference between two legs' captured wiring.
- `…_pacer_merged_census_run.bash`, `…_pacer_merged_f055_census_pair.bash`, `…_pacer_demo_training_census_pair.bash`
  and `…_run_in_canopy_env.bash`: run wrappers, each bracketing a run with the host's `uptime`.
- Reused, unchanged for the runs above except the parent's control census, which ran after round 1's T-apply
  repair, to no effect there (its clamp was set; round 2, Lane 12-R2B): the F-058 census v2 and its shim, the
  release trace, the status-bar census and `2026-10-08_compare_canopy_wiring.py`. Round 1 of this phase's review
  changed three, after the merge's runs:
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
  `…_phase12_ledger_round1_corrections.py`.

### Matrix effect and counts

- No matrix row changes: this phase drove no matrix row.
- **F-CANOPY-025** stays counted FIXED, now with its allow arm driven on the pacer where the old lane fails (for
  round trips under the pacer's bound; F-CANOPY-055's Status), and
  driven failing on the parent, whose feeder canopy 0.8.1 ships, so on a slow page the latest release leaves the
  switch disabled (item 27).
- **Counts**, from `e2e_finding_triage.py`: **85 findings**, **57 fixed**, 1 accepted, 2 withdrawn, **25 open**.
  Two Phase 1 findings no count had included now are: F-CANOPY-016, whose header the tool could not parse, recorded
  in round 9 of this phase's review as FIXED by canopy#658 and canopy#670 (Lanes 12-R9A and 12-R10B), and
  F-CANOPY-019, which had no header, an open P1 given one in round 10 (Lane 12-R10A). Every earlier count left out
  F-CANOPY-019, an open finding throughout, and F-CANOPY-016, an open P1 until canopy#658 and a fix after it (Lanes
  12-R10A and 12-R10B).
  - **No open P0.**
  - **5 open P1:** F-CANOPY-019, F-CANOPY-064, F-CANOPY-065, F-CASCOR-001 and F-CASCOR-002. F-CANOPY-065 is P1 only
    if a shipped CHANGELOG or design-plan promise counts as documented; if it does not, 4 open P1 and 21 open P2.
  - **20 open P2**, F-CANOPY-069, -070, -071 and -072 among them. F-CANOPY-069, -071 and -072 are each P2 pending a
    live drive that by the source could make it P1, and each that does moves one from P2 to P1 (6 open P1 and 19
    open P2 for one of them, or 5 and 20 with F-CANOPY-065 P2). F-CANOPY-069 was filed in round 1
    of this phase's review as P2, rated conditionally in round 3, P1 in round 4, P2 under the contract in round 5,
    P1 in round 6 on the manual, and P2 pending a drive in round 7, the idle legs it was measured on showing a user
    nothing worse (Lanes 12-R3B, 12-R4B, 12-R5B, 12-R6A, 12-R6B and 12-R7B); round 8 limited its bar's harm to an
    idle page and took into its interaction harm a model selection that starts a hold (Lanes 12-R8A and 12-R8B),
    and round 9 restated the bar's harm as a status indicator left stale past a change of the server's state and
    returned the selection to F-CANOPY-058's Status until a drive on both commits (Lane 12-R9B); round 10 put the
    bar's harm on a stop or a backend error, P1 only if the owner leaves a lag past a run's end to the manual, and
    filed the selection as F-CANOPY-072 (Lane 12-R10B). F-CANOPY-070, filed in round 4, is P2 as drift from round 6,
    F-CANOPY-071 is filed in round 6 (Lane 12-R6B), and F-CANOPY-072 in round 10 (Lane 12-R10B).
  - F-CANOPY-068 is FIXED, so the second limb of the owner's question (O17) no longer moves an open count. It still
    decides whether F-CANOPY-068 is recorded as P1 or P2. Phase 11's reach of the first limb (F-CANOPY-057, -018,
    -012 and -013) is unchanged.

### Still owed after this phase

Phase 11's list, items 0 to 26, stands, with these changes:

- **Item 0 is DONE.** Its design shipped as canopy#731, and F-CANOPY-055, F-CANOPY-058 and F-CANOPY-068 are FIXED.
  Its parts, and where each was done:
  - the real-renderer tests of every trigger in mid-request (a tab switch, an Apply spanning a request, a
    second-Input change) and of 10 idle minutes: the scratch-app check of canopy#731's pacer source
    (`reports/e2e-canopy-2026-09-02/pacer-renderer-check/`);
  - the census and its triggers on the fix's leg: four runs on the branch (`…/pacer-live/`) and three on the merge
    (this phase);
  - F-CANOPY-025's allow arm, re-driven on a leg where the old code fails and whose training may be started: this
    phase's latency drive, on demo legs;
  - the canopy text F-CANOPY-058 and F-CANOPY-068 contradict, and the CHANGELOG's correcting entry: canopy#731.
  What it asked for and did not get: a live trigger fired and scored in mid-request (item 25, below). Nor was its
  order kept: Phase 9's item 0 asked for the allow-arm drive before the fix's consensus rounds, PR and merge, and
  `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md` put item 25 with its tests;
  the drive came after the merge, on 2026-10-10, and item 25 is still owed (round 1, Lane 12-B2).
- **Item 3**, the owner's re-evaluation of F-CANOPY-004's contract, now also decides whether its row for
  steady-state polling surfaces, the only one that reads "during-run", reaches idle pages, and whether it covers a
  lag carried past the end of a run, as the bar's after a stop is: if either, the bar's harm F-CANOPY-069 is rated on
  is P2; if neither, canopy's manual governs it (F-CANOPY-069's Rating; round 10, Lane 12-R10B). Its 16 s row for
  interactions reaches idle pages as it is, so a hold after a failure that keeps an interaction past it is
  canopy#731's, not the envelope's, and so is one a model selection starts with no failure wherever the parent's lane
  would have refilled the view in time (F-CANOPY-072; rounds 9 and 10, Lanes 12-R9B and 12-R10B). The contract was to be stated in user-facing docs and is in none of canopy's, which F-CANOPY-070
  records and item 29 owes (rounds 5 to 7, Lanes 12-R5B, 12-R6A, 12-R6B, 12-R7A and 12-R7B).
- **Item 5**, canopy#613's guard, is closed with item 0: the guard is gone.
- **Item 24 is DONE**, its instrument repair in round 1 of this phase's review. Two 25-minute census runs on the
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
  control; on the parent's demo leg (b) and (e) cannot be built (no disabled episode past 31 s, no eviction run),
  so `--self-test` reports FAIL there, by its rule that a case it cannot build fails, though the other five pass;
  and on the seven pacer transcripts it reports FAIL too: (a) and (c)–(e) need a late release, and they have
  none; (b), (f) and (g) pass (round 3, Lane 12-R3B). `util/ad-hoc/2026-10-10_push_order_repair_known_answers.py` shows both readers and
  `--self-test` exiting 2 on a re-typed pair and on a dropped record, and 0 on the original. The control's
  transcript also exposed a crash in the trace, a fire with the run's last, still-open request in flight, now
  handled.
- **Item 25** stands, re-aimed at the pacer. Its method is unchanged: fire each trigger from the page when the shim
  sees a request enter `watched`, as its own task, validated on the synthetic check first. On `main` since
  canopy#731 it scores the fix's claim: a trigger in mid-request is followed by no eviction and by an applied
  answer. T-apply needs its own design, since the pacer issues no tick while the clamp holds (a display-mode
  change still issues an `extra` request): clamp and release inside one request's flight, as the scratch-app check
  did (the release 400 ms after the clamp). Phase 11's item 25 also named the end of an Apply with the clamp
  defeat; it stays in the item. Its completion half was reached live twice on the merge, where it cannot defeat
  the clamp, the gate being the lane's only writer (The live checks on the merge; round 1, Lane 12-B2; round 2,
  Lane 12-R2B).
- **Item 18**'s restart drives: "a restart can also strand a page's metrics poll for about 30 s (the watchdog's
  30 s …)" is, on `main` since canopy#731, the pacer's stale bound, `min(120 s, max(30 s, 3 × the longest
  acknowledged round trip))`, raised by any acknowledged request at any time for the life of the page: measured
  here at 30.1–35.2 s for a network failure on the metrics store. A restart that outlasts the bound fails the
  stale re-issue too, which then waits another bound (round 1, Lanes 12-B1 and 12-B2). It now holds the top status bar too
  (36.9 s here), which the parent retried on its next tick. A page that holds the burst's rows that long after a
  restart does so for that reason.
- **Item 4** (`FULL_HISTORY_POLL_TICK_MODULUS` → 1, the owner's) has new measurements: on the merge a full view
  refetched every 24.0 s (median of 5) on the trio's idle legs, a lane cycling every ~5 s, against 26.8 s on the
  parent, and every 9.5 s (median of 15) on a training demo leg cycling every 1.85 s, against 13.4 s (round 1,
  Lane 12-B1). The merge's medians were 10 % and 29 % below the parent's, from one window per leg, run one after
  the other, the demo pair under different loads and the trio pair with load read only before and after, which
  does not separate canopy#731's effect from the page's (round 2, Lane 12-R2B; round 3, Lane 12-R3B).
- **Item 11** stands: `dashboard_manager.py:446` at `25c5c887` still says "the lowest-priority callbacks".
- **Item 15**'s ratings question: F-CANOPY-068 is FIXED, so the second limb of the owner's question moves no open
  count (Matrix effect and counts). F-CANOPY-069 and -070 do not add to it: F-CANOPY-069 waits on a drive (item
  28) and, for its bar's harm, on item 3, and F-CANOPY-070 is drift (their Ratings; rounds 5 to 7, Lanes 12-R5B,
  12-R6B and 12-R7B).

New items:

27. **A canopy release carrying canopy#731** (the owner's). Until one ships, the latest release, PyPI 0.8.1 or its
    published image, has the guard and the watchdog, F-CANOPY-055, -058 and -068 are fixed only on `main`,
    and on a page whose round trips exceed 1 s the Live Dataset Switch never enables (F-CANOPY-025's allow arm,
    driven failing on the parent in this phase; round 1, Lane 12-B2). F-CANOPY-069's owner questions are best
    answered before that release, which ships the cost. Before it too: item 28's model-selection drive and, if it
    bears the source reading out, item 29's correction of canopy#731's account of that path, since the release's
    CHANGELOG carries the claim; if the release is cut first, the claim ships, and the correction is owed in the
    next release's CHANGELOG (round 5, Lane 12-R5B).
28. **The regimes this arc has not run on the pacer**: cascor training, with cascor's live stream (this phase ran
    demo training only); a history that grows while the stream is stale or the view is full, with F-CANOPY-058's
    census running (round 1, Lane 12-B1); a page whose round trips stay above the pacer's stale bound, where by
    the source the bar and the store apply nothing (F-CANOPY-055's and F-CANOPY-058's Status; round 2, Lane
    12-R2B); a successful model selection made while a metrics request is unacknowledged, on an idle or a training
    page (a same-backend selection is accepted during training, `main.py:4180-4183`), which by the source evicts
    any request in flight and, on the merge, drops the rebuilt feeder's initial call, so the lane waits out the
    bound, the Training
    Metrics view empty until then without a live metrics stream and, with one, refilled from the stream with only
    the points after the selection, on either commit, where canopy#731's comments and its unreleased CHANGELOG
    entry say that path costs at most one response (`dashboard_manager.py:494-498`, `:4895-4898`;
    `CHANGELOG.md:225-227`; F-CANOPY-058's Status; round 3, Lane 12-R3A; rounds 4 and 5, Lanes 12-R4B, 12-R5A and
    12-R5B), to be driven before the release that ships canopy#731 (item 27), since that claim ships in it (round
    4, Lane 12-R4B), on both commits, on a page whose round trips are under the parent's 1 s tick and on a slower
    one, at least 5 selections per commit, timed from the selection to the view's first applied answer against
    F-CANOPY-004's 16 s, the measure and the threshold fixed before the run: F-CANOPY-072's drive (rounds 8 to 10,
    Lanes 12-R8B, 12-R9B and 12-R10B); a
    successful model selection with nothing unacknowledged on a training page, on both commits,
    demo and cascor, which by the source drops the view's history, timing the refill of the store and of the
    charts' traces (F-CANOPY-071; rounds 6, 7 and 9, Lanes 12-R6B, 12-R7B and 12-R9B); a failure injected on the bar of a training demo leg whose round trips stay
    under the old 1 s tick, where the parent's bar is shown applying first, and the run stopped by the API as soon as
    the failure is answered, the offset recorded, timing the training status line's Stopped from the stop on both
    commits, and a display-mode change, with a history
    longer than the window, and a model selection, each during the hold and timed from the interaction against
    F-CANOPY-004's 16 s: F-CANOPY-069's two harms, whose drive rates it (rounds 6 to 9, Lanes 12-R6B, 12-R7B,
    12-R8A, 12-R8B and 12-R9B); the window view's update cadence during
    training, which the stream feeds and no Phase 12 instrument read, on the store and on the charts the stream
    extends clientside (`metrics_panel.py:1003-1143`), and the manual's 5 s Slow Updates (F-CANOPY-070; rounds 5
    and 6, Lanes 12-R5A, 12-R5B and 12-R6B); a browser other than headless Chromium; and dash 4.4.1, which
    canopy's
    `requirements.lock` ships, while every page in this arc ran 4.2.0. Round 1 of canopy#731's review compared the renderer sites the pacer relies on between the two versions;
    nothing ran on 4.4.1.
29. **canopy's full-history expectation**: correct "roughly every 5-10 s" in `canopy_constants.py`'s comment on
    `FULL_HISTORY_POLL_TICK_MODULUS` and "expected every ~5–10 s" in the `[Unreleased]` CHANGELOG entry, both
    canopy#731's, to what the period is, five of the lane's cycles, which the page sets: about 24 s on the trio's
    idle legs and 9.5 s on a training demo leg (this phase; round 1, Lane 12-B1). Or re-tune the modulus with
    these measurements in hand (item 4). Before the next canopy release, since the CHANGELOG entry ships with it.
    A correction is owed in canopy's manual too: its "Update Intervals", "Store updated every second" and "<100ms
    latency" claims (`docs/USER_MANUAL.md:39`, `:173-176`, `:321`, `:1445` at `25c5c887`, the manual unchanged by
    canopy#731; `docs/demo/DEMO_MODE_QUICK_START.md:59`) give fixed cadences and latencies, where F-CANOPY-004's
    contract, which the owner ruled must be stated in user-facing docs, gives during-run steady-state polling
    surfaces none and clientside ones "immediate". Stating its first three rows, which hold on any page, and its
    steady-state row for a run needs no measurement; only steady-state polling on an idle page, which no row reaches,
    waits on item 3 or on a cadence measured there. That fixes F-CANOPY-070 (round 3, Lane 12-R3B; owed outright from
    round 4, Lane 12-R4B; to the contract from round 5, Lanes 12-R5A and 12-R5B; its reach and its idle half from
    rounds 6 and 7, Lanes 12-R6A, 12-R6B, 12-R7A and 12-R7B). The manual's System Status dot is drift too, recorded in
    F-CANOPY-070's text: it gives run-state colours where the code colours the dot by latency (round 10, Lane
    12-R10B). If item 28's drive bears out the source reading of a model selection, a correction is
    owed too in canopy#731's account of that path (`CHANGELOG.md:225-227`; `dashboard_manager.py:494-498`,
    `:4895-4898`): a successful selection made while a metrics request is unacknowledged costs the rest of the
    bound, with the Training Metrics view empty until then on a page without a live metrics stream, not one
    response (F-CANOPY-072); on a page with one, any successful selection drops the view's history, on either commit
    (F-CANOPY-071) (rounds 4 to 7, Lanes 12-R4B, 12-R5B and 12-R7B).
**F-CANOPY-016 — the in-metrics replay control cluster never dispatches (P1, canopy repo; found in Phase 1, segment 7; dispositioned in rounds 9 and 10 of Phase 12's review, Lanes 12-R9A and 12-R10B, as FIXED by canopy#658, merged as `9fbd697a`, the fix of F-CANOPY-048, and canopy#670, verified live in Phases 7 and 8).** Filed with "(new, P1)" before its dash, this header escaped `e2e_finding_triage.py` until then, so every count before that round left the finding out. F-CANOPY-048 met the same controls again on 2026-09-08, and Phase 7 located the mechanism, a two-callback cycle that holds `update_replay_ui` and the controls' callback in `requested`, which is this finding's zero requests; canopy#658 merged the two, and Phase 7's live check found every control reaching the wire and M-METRICS-11, -12, -14, -15, -16 and -18 passing. Play advanced only once canopy#670 fixed F-CANOPY-054, M-METRICS-13 passing in Phase 8. F-CANOPY-048 rated the same defect P2; this entry keeps the P1 it was filed with. The evidence is on
**F-CANOPY-019 — the restart confirmation dialog describes the sidebar's dataset while Confirm applies the staged one, and an edit to any of its dataset fields silently discards the staged dataset (P1, canopy repo; found in Phase 1, its open question settled in segment 9 and upgraded P2 → P1 in segment 10; given this header in round 10 of Phase 12's review, Lane 12-R10A, having had none, so no count before that round included it; OPEN).** By the source at canopy `25c5c887` both arms stand: the dialog still seeds its dataset fields and its Confirm-time baseline from the sidebar's fields (`src/frontend/dashboard_manager.py:6404-6412`, `:6590-6635`), and Confirm still re-stages only when a field differs from that baseline (`:6855`). Not driven since segment 10.

**F-CANOPY-055 — the top status bar never applies a periodic response, so status, phase, step, hidden units and latency hold their layout defaults for the life of the page, and the Live Dataset Switch gate computed inside it never lands (P1, canopy repo; found 2026-09-23 by the one-browser census Phase 7 owed; FIXED by canopy#731, merged 2026-10-09 as `25c5c887`, verified live on `25c5c887` 2026-10-10, Phase 12).**

- **Status 2026-10-10: FIXED by canopy#731, merged 2026-10-09 as `25c5c887`, and verified live on the merge
  (Phase 12).** The feeder is paced by request/ack: its only Input is `status-bar-request`, which a clientside
  pacer on `fast-update-interval` writes only once the feeder's ack has echoed the last request, or once that
  request is past its stale bound. On the merge
  this entry's census, its rule unchanged, read APPLIES (31 of 32 watched requests executed), and on its parent
  `4f69524b` NEVER-APPLIES (0 of 118), in one session. The Live Dataset Switch's allow arm, inferred
  unreachable below, landed on the merge and never on the parent, on demo legs where every round trip exceeded
  the old 1 s tick. The fix direction at the end of this entry was not taken: it was this entry's first fix,
  refuted in Phase 9 by F-CANOPY-058. The feeder's wiring described below is `main`'s before canopy#731. The
  fix's cost, filed as F-CANOPY-069: a request that fails outside the feeder's `try` now holds the bar for the
  page's stale bound, 36.9 s and 37.1 s to the next request on the merge's page in Phase 12 and 41.8 s and
  42.0 s to the next tick, where the parent retried on its next tick. Verified on headless Chromium with dash
  4.2.0, on the trio's idle legs and on demo legs, with no cascor training (Phase 12, item 28). On pre-#731 code,
  which the latest release, 0.8.1, ships, the allow arm stays unreachable on such a page (item 27). A limit read
  from the source and not driven: the pacer's stale bound rises only with an answered request
  (`dashboard_manager.py:581-587` at `25c5c887`), so a page whose round trips stay above it, above 30 s before a
  slower one is answered, past three times the longest answered, or above 120 s, re-requests at the bound and
  applies nothing, this entry's symptom at a 30–120 s threshold where the old lane's was 1 s (Phase 12, item 28;
  round 2, Lanes 12-R2A and 12-R2B).
**F-CANOPY-058 — a `running=` guard is released by an evicted request's completion too, so a mid-request re-request, or a re-enable that lets the next request be made before the in-flight response lands, can start an eviction cascade, and the lane's responses can stop applying for minutes (P1, canopy repo; found 2026-09-23 by F-CANOPY-055's round-1 adversarial lane; mechanism observed live on canopy `main` 2026-10-05, Phase 11, in runs of up to 11 evictions and 34.8 s, the minutes only in synthetic repros; FIXED by canopy#731, merged 2026-10-09 as `25c5c887`, verified live on `25c5c887` 2026-10-10, Phase 12).**
- **Status 2026-10-10: FIXED by canopy#731, merged 2026-10-09 as `25c5c887`, and verified live on the merge
  (Phase 12).** canopy#731 removes the `running=` guard, so a completion has nothing to release, and paces the
  feeder by request/ack, with the display mode an Input of the pacer and State of the feeder. On the merge,
  607 feeder requests that ended in two 25-minute census runs on the trio's legs and 381 in a census on a
  training demo leg (its stream read live on a fresh page afterwards, not on the census page), none evicted, and
  the release trace found no `running=` release; the branch's four runs add 912. On the parent `4f69524b` the
  release trace read this mechanism once on its training demo leg, a run of one, and 20 times on its trio leg the
  same morning, in four runs of up to 8, each begun by a watchdog fire (Phase 12, round 1). The minutes below
  were reached only in synthetic repros of the guard and need no drive. Not tested live: a trigger fired and
  scored in mid-request (item 25); a history that grows while the stream is stale or the view is full, the only
  state in which this loss shows (below); cascor training, dash 4.4.1 and any browser but headless Chromium
  (item 28). A limit read from the source and not driven: the pacer's stale re-issue evicts, deliberately, a
  request older than its bound, so on a page whose round trips stay above the bound every request is evicted
  and none applies until they fall (Phase 12, item 28; round 2, Lane 12-R2B). A second, also from the source and
  not driven, is no limit of the fix but F-CANOPY-072, filed in round 10 of Phase 12's review (Lane 12-R10B), a
  regression on a page whose round trips are under the parent's 1 s tick: a successful model selection during a fetch, which a same-backend selection can make even during
  training (`main.py:4180-4183`), rebuilds the tab container, whose feeder initial call evicts the request in
  flight (`dash_renderer.dev.js:3027`) and is then dropped while the pacer answers `no_update` (`:3113-3136`), so
  the lane waits out the bound, with the Training Metrics view empty until then on a page without a live metrics
  stream (`metrics_panel.py:751`), where canopy#731's comments and its unreleased CHANGELOG entry say that path
  costs at most one response (`dashboard_manager.py:494-498`, `:4895-4898`; `CHANGELOG.md:225-227`; Phase 12,
  items 28 and 29; round 3, Lane 12-R3A; rounds 4 and 5, Lanes 12-R4B, 12-R5A and 12-R5B). The
  parent's rebuilt feeder keeps its initial call, its Interval Input written by no callback (`:4761` at
  `4f69524b`); the rebuild also evicts the request in flight, whose completion releases the guard, this finding's
  own trigger, and re-runs the tab/apply gate, which writes the lane mid-fetch (`:474`, `:2500`, `:4747-4750`), so a
  chain is likely only where requests outlast the 1 s tick, and on a faster page the initial call lands first, as
  the parent's demo leg recovered from a mid-request eviction in a run of one (by the source, not driven; rounds 9
  and 10, Lanes 12-R9B and 12-R10B). With nothing
  unacknowledged, a selection costs about one round trip on a page without a live metrics stream, as canopy says;
  on a page with a live metrics stream, by the source, it drops the view's history whatever the pacer's state
  (F-CANOPY-071; rounds 6 and 7, Lanes 12-R6B and 12-R7B). What follows describes `main` before canopy#731.
      page fetches once every ~27-37 s (`canopy_constants.py:476-491`; on `main` since canopy#731 every five
      of the lane's cycles, 24.0 s on the trio's idle legs and 9.5 s on a training demo leg, Phase 12), during a
      run as well, so its store
**F-CANOPY-068 — canopy's metrics-store strand watchdog re-enables a lane that has not stranded: it samples the lane's `disabled` on the 5 s slow lane and restarts its 30 s clock only on a sample that finds the lane enabled, so when the feeder's cycle is close to 5 s its samples keep landing on requests in flight; on canopy `main` it fired 13 and 15 times in two 25-minute runs, each time during a fetch, which its own comment says it must never do, and 7 of the 28 fires evicted a response, 6 of them starting F-CANOPY-058 cascades (P1 if a CHANGELOG's description of an internal mechanism counts as documented, else P2, the second limb of the owner's question; canopy repo; found 2026-10-05 by the F-CANOPY-058 census; re-rated P1 in round 1 of Phase 11's validation; FIXED by canopy#731, merged 2026-10-09 as `25c5c887`, verified live on `25c5c887` 2026-10-10, Phase 12).**
- **Status 2026-10-10: FIXED by canopy#731, merged 2026-10-09 as `25c5c887`, and verified live on the merge
  (Phase 12).** The watchdog and `METRICS_STORE_STRAND_TIMEOUT_MS` are gone; a request that never gets a
  response is re-issued by its own age, the pacer's stale bound. The wiring the merge serves has no writer of
  `metrics-store-interval.disabled` but the tab/apply gate, and its census idle windows, 10 minutes each on a
  healthy ~5 s cycle, had no eviction. canopy's CHANGELOG `[Unreleased]` entry corrects the `[0.8.0]`
  description. On the parent `4f69524b`, Phase 12 recorded a fire of this watchdog 20.5 s after a network
  failure, which by its 30 s threshold must have come from a clock started before the failure, on samples of
  healthy requests (the clock's start is deduced, not recorded; Lane 12-A2). The parent's census on the trio's
  legs the same morning, run in round 1 of Phase 12's review, read this predicate at all 7 of its fires, the lane
  enabled 13.1–14.8 s of the 30 s before each, and 4 of them began eviction runs of up to 8 (F-CANOPY-058).
  Verified as an absence: the merge's wiring has no watchdog, so no census could fire one; on headless Chromium
  with dash 4.2.0 (Phase 12, item 28). Its rating no longer moves an open count. What follows describes `main` before canopy#731.


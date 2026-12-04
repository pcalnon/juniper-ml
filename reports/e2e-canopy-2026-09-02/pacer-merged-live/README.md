# Live checks of canopy#731 on its merge (F-CANOPY-055, -058, -068) — 2026-10-10

> **2026-10-23:** this README was written for the Linux host's local Phase 12, which never landed. On `main` these
> files are the evidence of Phase 16 of `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`, and the
> numbering moved: "the ledger's Phase 12" below is that ledger's Phase 16, its F-CANOPY-069 to -072 are F-CANOPY-070
> to -073 there (that ledger's F-CANOPY-069 is a different finding). Phase 16's "The local names, mapped" has the
> table.

canopy#731 merged on 2026-10-09 as `25c5c887`. The live checks before the merge (`../pacer-live/`) served the
branch, never the merge: two runs on an uncommitted tree recorded by no hash, one on commit 2's tree and one on
`2689a207`. These run on the merge itself, and on its first parent `4f69524b` as the control, so each A/B pair
differs by canopy#731 alone. The F-058 census on `:8052` had no parent run beside it; its same-day control ran on
`:8053` in round 1 of the ledger's review, 08:39–09:04 (below). They are the ledger's Phase 12 evidence
(`notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`).

## The legs

Each leg is `util/ad-hoc/2026-09-04_canopy_verify_instance.bash`, launched from a clean, detached canopy worktree,
so the commit it stamps and serves on `/v1/health` is the worktree's HEAD with no uncommitted change.

| port    | serves                  | worktree                                                            | backends                                               | used for                                                                        |
|---------|-------------------------|---------------------------------------------------------------------|--------------------------------------------------------|---------------------------------------------------------------------------------|
| `:8052` | `25c5c887` (the merge)  | `juniper-canopy--verify--pacer-731-merged--20261010-0600--25c5c887` | the trio's cascor `:8202` and data `:8101`, read only  | the F-058 census twice, the F-055 census, failure injection, full-mode cadence  |
| `:8053` | `4f69524b` (its parent) | `juniper-canopy--control--pre-731-main--20261010-0600--4f69524b`    | the same                                               | the controls of each; the F-058 census's only in round 1 of the ledger's review |
| `:8058` | `25c5c887`              | the merge's worktree                                                | demo mode; both service URLs pointed at nothing (`:9`) | the allow-arm drive                                                             |
| `:8059` | `4f69524b`              | the parent's worktree                                               | the same                                               | its control                                                                     |

- **What each leg serves, by its wiring.** Each leg's `_dash-dependencies` was captured from the leg itself
  (`2026-10-10_leg*_dash_dependencies_*.json`). `util/ad-hoc/2026-10-08_compare_canopy_wiring.py` finds `:8052`'s
  capture identical to the merge's tree (181 callbacks, symmetric difference 0) and `:8053`'s identical to the
  parent's (180, 0). The demo legs' captures are byte-identical to their service-mode twins'.
  `2026-10-10_dash_dependencies_diff.py` reduces a clientside function to a flag, `2026-10-08_compare_canopy_wiring.py`
  keeps none of it, and both cut an output at its first `@`, so neither can see a change inside a pacer (round 2 of
  the ledger's review, Lane 12-R2A); round 1 (Lane 12-A3) compared the 39 clientside functions' hashes directly,
  and all of `:8052`'s match the merge's tree.
- **What separates the two commits' wiring**, `util/ad-hoc/2026-10-10_dash_dependencies_diff.py` on the two
  captures: exactly canopy#731. Removed: the status bar fed by `fast-update-interval`, the metrics feeder with its
  `running=` guard and two Inputs, and the strand watchdog (clientside, on `slow-update-interval`, writing
  `metrics-store-interval.disabled`). Added: the two paced feeders, each with its request store as its only Input
  and an ack Output, and the two clientside pacers.
- **Against the branch's last leg.** The merge's capture differs from `../pacer-live/`'s `2689a207` capture by
  two callbacks only, both canopy#733's recurrence request preview.
- **The trio was not touched.** Its three processes kept their pids and start times through every run (data
  2856834, cascor 2857489, canopy 2858037, all started on 2026-09-22). No leg posts to cascor or data. cascor's
  origin allowlist refused the legs' control streams, as the leg script documents.
- **Renderer**: dash 4.2.0 (`JuniperCanopy1`), headless Chromium (Playwright 1.59.0). canopy's
  `requirements.lock` ships 4.4.1.

## Predictions, fixed before the runs

Written at 06:20 CDT, after census run 1 had started and before any other run below. Each instrument's own
docstring fixes its verdict rule; these are the outcomes expected of each run. Census run 1's were therefore
written 17 minutes into it, after its log showed `T-apply: MISSED` (06:15:18); its evictions and its T-gate, T-tab
and T-mode outcomes had been fixed before it, in `2026-10-08_f058_census_v2_on_pacer_leg.py`'s docstring (round 1 of
the ledger's review, Lanes 12-A3 and 12-B2).

- **F-058 census v2, runs 1 and 2 on `:8052`** (`util/ad-hoc/2026-10-10_pacer_merged_census_run.bash`, the census
  unchanged through `2026-10-08_f058_census_v2_on_pacer_leg.py`, default windows): 0 evicted in every window and
  in the whole transcript; no fire (there is no watchdog); T-gate, T-tab and T-mode NO-EFFECT; T-apply MISSED or
  NO-EFFECT, as on the branch (the pacer issues nothing under the clamp).
- **The release trace** (`2026-10-05_f058_census_v2_release_trace.py`) on each run: no `running=` release, and the
  lane disabled only while the census holds the Apply clamp.
- **F-055's census** (`2026-09-23_status_bar_apply_census.py`, rule unchanged; GPU; 45 s settle; the 150 s window its
  second fix run used, so a self-clocked lane can deliver the rule's 10): `:8052` APPLIES; `:8053` NEVER-APPLIES
  or RARELY-APPLIES.
- **Failure injection** (`util/ad-hoc/2026-10-10_pacer_failure_injection.py`): its docstring's predictions. On the
  merge, every lane waits out its stale bound, ~30 s, and the re-issue is `stale`. On the parent, a 500 is retried
  on the next tick on both lanes; a network abort is retried on the next tick on the status bar and only by the
  strand watchdog, 30–41 s, on the metrics store.
- **F-CANOPY-025's allow arm under 2.5 s of emulated latency** (`util/ad-hoc/2026-10-10_pacer_allow_arm_latency_drive.py`):
  REGIME HELD on both legs; `:8058` ALLOW LANDS, DENY RETURNS, BAR APPLIES; `:8059` ALLOW NEVER, BAR FROZEN.
- **Full-mode cadence** (`util/ad-hoc/2026-10-10_pacer_full_mode_cadence.py`): the merge's full-refetch period
  within canopy's "5-10 s"; the parent's about five of its own cycles.
- **A short census on each demo leg while it trains** (the census with windows settle 45 s, baseline 120 s, each
  trigger 60 s, idle 120 s; the pacer leg through the wrapper, the parent leg through the census itself): the
  metrics stream is live, so the window view's feeder answers without fetching and the lane cycles near its 1 s
  period. `:8058` 0 evicted; `:8059` not predicted (its short answers leave a re-enable little time to evict).

### Added at 06:48 CDT, after the first failure-injection run and before the second

The first run's parent metrics/abort asked again after 7.1 s, where 30–41 s was predicted. The second run adds the
census shim (`--shim`) to see why, and repeats the network failure (`--schedule`), on both legs, the merge first:
`metrics/abort` three times, then `metrics/500` twice.

- **The parent**: after each abort the lane stays disabled until a strand-watchdog fire re-enables it, and its next
  request follows that fire; the fire comes anywhere from 0 to ~41 s after the abort, by how long the watchdog's
  clock had already run (F-CANOPY-068's aliasing). After each 500 the lane is re-enabled at the failure, with no
  fire before its next request.
- **The merge**: no lane change at any failure and no fire (it has no watchdog); each next request is a `stale`
  re-issue at the page's stale bound, as in the first run.

The verdict rule and its thresholds stay as they were; the shim's records are reported beside each verdict.

### Added in round 1 of the ledger's review, each before its run

Each prediction is the first line of its run's log, stamped in UTC when its wrapper wrote it, before the run.

- **The full-history cadence on the demo legs, each while it trains** (`util/ad-hoc/2026-10-10_pacer_demo_full_mode_cadence_pair.bash`;
  written 13:32:07Z and 13:35:32Z): the merge's period 6–10 s, inside canopy's 5–10 s (HOLDS); the parent's about
  five of its own cycles, 8–12 s.
- **The F-058 census on the parent `:8053`** (`util/ad-hoc/2026-10-10_parent_census_control_run.bash`; written
  13:39:20Z): at least one eviction in the run, and at least one watchdog fire that the release trace reads as
  false, as in both 2026-10-05 runs.

## Timeline and load

Every time is CDT on 2026-10-10. Each run's `uptime` before and after is in its `*.load.txt` or at the head and
tail of its `*.log.txt`.

- 06:01:52 `:8052` up. 06:07 `:8053`, `:8058` and `:8059` up.
- 06:03–06:28 F-058 census, run 1, on `:8052`, the only page driven. The two demo legs trained from their start
  until 06:12:20, when their runs were stopped to take that load off the host (their CPU use was read by hand, not
  recorded).
- 06:28–06:36 F-055's census on `:8052`, then on `:8053`, one page at a time.
- 06:35–06:46 failure injection, run 1 (`:8052`, then `:8053`), beside the latency drive (`:8058`, then `:8059`,
  06:36–06:42), which started and stopped those legs' demo training.
- 06:48–07:00 failure injection, run 2 (`:8052`, then `:8053`), beside the demo-training census on `:8058`
  (06:48–06:59).
- 06:59–07:11 the demo-training census on `:8059`, beside the full-mode cadence probe (`:8052`, then `:8053`,
  07:02–07:08).
- 07:11–07:12 the liveness probe, `:8058` then `:8059`, each with its demo training restarted for the probe and
  stopped after it.
- 07:12–07:38 F-058 census, run 2, on `:8052`, the only page driven.
- 08:32–08:39 (round 1 of the ledger's review) the full-history cadence on `:8058`, then `:8059`, each leg
  training only during its own run.
- 08:39–09:04 (round 1) the F-058 census on `:8053`, the parent, the only page driven.
- A virus scan (`clamscan`) ran throughout. The 1-minute load averages read before and after the runs ranged
  2.1–5.6. Two readings taken by hand during run 1, at about 06:12 while the demo legs trained, were 6.14 and 6.45;
  they are in the orchestrating session's transcript, not in a file here (Lane 12-A2).

## F-058 census v2 on the merge

Read with `util/ad-hoc/2026-10-10_pacer_census_totals.py` (the census's own fold) and the release trace,
`util/ad-hoc/2026-10-05_f058_census_v2_release_trace.py`.

| run                                             | file                                | served (`/v1/health`) | scored windows: evicted / resolved | whole transcript: answered / evicted / open at close | median cycle by window | in flight from `watched`: median / max | release trace                                                                                                                     | 1-min load before / after |
|-------------------------------------------------|-------------------------------------|-----------------------|------------------------------------|------------------------------------------------------|------------------------|----------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------|---------------------------|
| 1                                               | `f058-census-25c5c887-run1.json`    | `25c5c887`            | 0 / 287                            | 304 / 0 / 1                                          | 4.3–5.4 s              | 3.7 / 5.3 s                            | 0 `running=` releases; the lane disabled once, 62.2 s, under the Apply clamp                                                      | 2.08 / 3.63               |
| 2                                               | `f058-census-25c5c887-run2.json`    | `25c5c887`            | 0 / 286                            | 303 / 0 / 0                                          | 4.4–4.9 s              | 3.5 / 5.4 s                            | 0 `running=` releases; the lane disabled once, 61.2 s, under the Apply clamp                                                      | 4.71 / 4.05               |
| parent control (round 1 of the ledger's review) | `f058-census-4f69524b-control.json` | `4f69524b`            | 20 / 269                           | 263 / 20 / 1                                         | 5.1–5.5 s              | 3.0 / 4.7 s                            | 275 releases: 255 own, 20 late, each under its evicted request's successor; 285 disabled episodes, median 2.9 s; 7 watchdog fires | 4.53 / 6.61               |

- **Verdicts, by the census's fixed rule**, the same in both runs: baseline CLEAN; T-gate, T-tab and T-mode NO-EFFECT, as
  predicted, since their TOOK predicates look for what the pacer no longer does; T-apply MISSED. The census held
  the clamp 4 s, then waited 60 s for a request in flight; the pacer issues no tick under the clamp, and E-3's
  60 s release came too late in that wait for a request to be in flight 1 s. On the branch the same trigger read
  NO-EFFECT, its wait catching the first request after E-3's release (`../pacer-live/`). Either way it tests no
  mid-request release. It did reach the clamp's other edge in run 2: request 139, in flight at the set
  (659.86 s), was answered 0.58 s later, and the lane stayed disabled until the release 61.2 s after the set (round
  1 of the ledger's review, Lane 12-B2). On the merge that hold is structural, the gate being the lane's only
  writer (round 2, Lane 12-R2B).
- **Idle**, the 10 minutes on a healthy lane whose cycle is near the old watchdog's 5 s period that Phase 11's
  item 24 asked for: 128 and 124 answered, 0 evicted, cycle 4.8 s in both runs, no fire.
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
  morning; it is not a concurrent control.

## F-CANOPY-055's census, merge against parent

`util/ad-hoc/2026-10-10_pacer_merged_f055_census_pair.bash`: the census unchanged, GPU, Training Metrics, a 45 s
settle and a 150 s window, one browser at a time, the merge first.

| file                                                      | serves     | verdict           | requests / responses | watched / executed | latency changes | wire latency median (range) | the bar                                                   |
|-----------------------------------------------------------|------------|-------------------|----------------------|--------------------|-----------------|-----------------------------|-----------------------------------------------------------|
| `2026-10-10_status_bar_apply_census_merge_25c5c887.json`  | `25c5c887` | **APPLIES**       | 31 / 31              | 32 / 31            | 19              | 1.71 s (0.49–3.22)          | the server's state: `Completed — early stopped`, epoch 76 |
| `2026-10-10_status_bar_apply_census_parent_4f69524b.json` | `4f69524b` | **NEVER-APPLIES** | 116 / 116            | 118 / 0            | 0               | 1.10 s (0.21–2.15)          | its layout defaults: `Stopped`, `0`, no latency           |

The parent's 1 s lane made almost four times the requests and applied none, as on canopy `main` in Phase 8 and
on the branch's control leg (`../pacer-live/`, where `main` was asserted, not stamped). Here the control is stamped
`4f69524b` on `/v1/health`, and its served wiring is that commit's (The legs).

## F-CANOPY-025's allow arm under emulated latency, merge against parent

`2026-10-10_allow_arm_latency_drive.json`, from `util/ad-hoc/2026-10-10_pacer_allow_arm_latency_drive.py` at
`--latency-ms 2500`, 90 s with the flag on and the demo run live, then 60 s after the stop. The merge's leg ran
06:36–06:39 and the parent's 06:39–06:42, while the first failure-injection run drove `:8052` and `:8053`.

| leg     | serves     | ALLOW                                                                                         | DENY                               | BAR                                                              | status-bar round trips finished before the page closed: n, median (range) |
|---------|------------|-----------------------------------------------------------------------------------------------|------------------------------------|------------------------------------------------------------------|---------------------------------------------------------------------------|
| `:8058` | `25c5c887` | **LANDS**, first enabled 35.0 s into the window, enabled at 54 of 84 samples, through its end | **RETURNS**, 10.5 s after the stop | **APPLIES**: `Running` from 3.3 s, then `Stopped` after the stop | 7, 12.9 s (4.5–29.5)                                                      |
| `:8059` | `4f69524b` | **NEVER**: disabled at all 85 samples, the run live and the flag on at each                   | N/A                                | **FROZEN** at its layout default, `Stopped`, step `0`            | 65, 29.6 s (4.6–54.6)                                                     |

- **The regime held on both legs, and was harsher than the setting.** Each round trip is Playwright's
  `responseEnd`, from the fetch's start to the response's end. Every one was far above the 2.5 s the emulation
  adds. The drive records `requestfinished` only, so a request still in flight when the page closed is missing:
  the parent's recorded starts end about 53 s before its last recorded finish, though its lane issued about one a
  second throughout, so roughly 50 of its requests, the slowest, are missing, and the merge probably misses one.
  The counts, ranges and medians are lower bounds (round 1 of the ledger's review, Lane 12-A3). The parent's grew
  from 4.6 s to 54.6 s, and the merge's grew too, from 4.5 s to 29.5 s, with one paced request outstanding at a
  time, so the growth is not the parent's requests queueing behind each other alone (Lane 12-B1).
- **So the drive discriminates.** The parent's lane evicted every response and its bar never left its default;
  the merge's bar applied and its Live Dataset Switch enabled while a run trained, then disabled after the stop.
  On the 2026-09-23 demo legs the old lane also landed (Phase 9). Here it cannot, because no round trip was under
  its 1 s tick.
- **Why the button enabled 31.7 s after the bar did** is not measured. The gate reads the experimental flag as
  State from `experimental-flags-store`, and a first response computed before that store had loaded would hold the
  button disabled until a later one. The page sent its second status-bar request 30.6 s after its first, and the
  button enabled with that request's answer; the parent's page also sent none for 29.9 s at the same point. Why
  each page waited is not recorded (Lane 12-A2).

## The disclosed cost: one failed request, injected

`2026-10-10_failure_injection.json`, from `util/ad-hoc/2026-10-10_pacer_failure_injection.py`, run 1: the default
schedule, the merge 06:35–06:41 and the parent 06:41–06:46.

| leg    | lane / failure  | verdict                         | gap to the lane's next request | that request               | stale bound read off the page |
|--------|-----------------|---------------------------------|--------------------------------|----------------------------|-------------------------------|
| merge  | metrics / 500   | AS-PREDICTED                    | 34.1 s                         | `stale`, then `tick`s      | 34.0 s (3 × 11.3 s)           |
| merge  | status / 500    | AS-PREDICTED                    | 37.1 s                         | `stale`, then `tick`s      | 36.4 s (3 × 12.1 s)           |
| merge  | metrics / abort | AS-PREDICTED                    | 35.2 s                         | `stale`, then `tick`s      | 34.0 s                        |
| merge  | status / abort  | AS-PREDICTED                    | 36.9 s                         | `stale`, then `tick`s      | 36.4 s                        |
| parent | metrics / 500   | DIFFERS (3.3 s against < 3 s)   | 3.3 s                          | `n_intervals` 12, the next | —                             |
| parent | status / 500    | AS-PREDICTED                    | 1.4 s                          | the next tick              | —                             |
| parent | metrics / abort | DIFFERS (7.1 s against 30–41 s) | 7.1 s                          | `n_intervals` 35, the next | —                             |
| parent | status / abort  | AS-PREDICTED                    | 0.9 s                          | the next tick              | —                             |

- **On the merge every failure cost the stale bound**, and the bound was above its 30 s floor. It is three times
  the longest round trip the page had measured on that poll since it loaded: 11.3 s and 12.1 s here, both set in
  the page's first half-minute. On each poll the request with `seq` 2 was followed by a gap of 12.2 s (metrics)
  and 12.5 s (status) to the next, where every later gap before the first injection was 3.5–6.5 s. So on this page
  one failed request froze its lane for 34–37 s to its next request, and the "at least 30 s" canopy#731 discloses
  is a floor, which any acknowledged request slower than a third of the bound raises, at any time, for the life of
  the page, up to the 120 s cap. Here both raising requests came while the latency drive loaded its page and
  started training on `:8058`, so the top of the range is partly that concurrency (round 1 of the ledger's review,
  Lane 12-B1). The re-issue's answer was acknowledged before the next `tick`, which came 4.7–6.0 s after the
  re-issue in all nine merge injections of the two runs, 34.9–42.0 s after the failure.
- **On the parent**, a 500 was retried within a cycle on both lanes. The metrics store's 3.3 s missed the
  instrument's < 3 s threshold, set before the run, by 0.3 s; the lane's cycle on this page was about 5 s. The
  verdict stands as recorded. The network abort on the metrics store was retried after 7.1 s, not after the
  30–41 s predicted. That prediction assumed the watchdog's clock starts at the abort. The second run observes
  the mechanism (below).

### Run 2, with the census shim: three aborts and two 500s on the metrics store per leg

`2026-10-10_failure_injection_run2_shim.json` (`--shim --schedule metrics/abort,metrics/abort,metrics/abort,metrics/500,metrics/500`),
the merge 06:48–06:54 and the parent 06:54–07:00, while the demo legs' short censuses ran (below).

| leg    | failure  | verdict                                    | gap                | what the shim recorded between the failure and the next request                                                                  |
|--------|----------|--------------------------------------------|--------------------|----------------------------------------------------------------------------------------------------------------------------------|
| merge  | abort ×3 | AS-PREDICTED ×3                            | 31.4, 30.1, 30.1 s | nothing: no change of the lane's `disabled`, no fire; each next request a `stale` re-issue, the page's bound at its 30.0 s floor |
| merge  | 500 ×2   | AS-PREDICTED ×2                            | 31.7, 31.1 s       | the same                                                                                                                         |
| parent | abort 1  | DIFFERS (22.8 s against 30–41 s)           | 22.8 s             | the lane held disabled from the request's dispatch until a watchdog fire at 20.5 s; the next request 2.3 s after the fire        |
| parent | abort 2  | AS-PREDICTED                               | 37.5 s             | held disabled until a fire at 35.1 s; next request 2.4 s after it                                                                |
| parent | abort 3  | AS-PREDICTED                               | 40.5 s             | held disabled until a fire at 38.2 s; next request 2.3 s after it                                                                |
| parent | 500 ×2   | DIFFERS ×2 (3.9 s and 3.1 s against < 3 s) | 3.9, 3.1 s         | the guard released 1.1 s and 1.3 s after the failure, when the page processed the 500 (`completeJob()`); no fire                 |

- **On a page left alone, the parent's network failures are recovered only by the watchdog, at a time its clock
  decides.** Each abort left the lane disabled, with no change of `disabled`, until the watchdog's fire. On the HTTP
  transport canopy uses, dash 4.2.0 releases a `running=` guard only from `completeJob()`, which a rejected `fetch`
  never reaches (the injector's docstring has the lines). A tab switch or a clamp release would also have
  re-enabled the lane through the gate; none was made.
  The fires came 20.5 s, 35.1 s and 38.2 s after the aborts. The watchdog fires on the first 5 s sample at least
  30 s after its clock started, and its clock starts at the first sample that finds the lane disabled. So a fire
  20.5 s after an abort had a clock that started about 10–15 s before the abort, from samples that found the lane
  disabled during earlier, healthy requests: F-CANOPY-068's predicate, at work on the parent. Run 1's 7.1 s fits
  the same reading; its fire was not recorded.
- **So the cost compares as follows**, from the two runs on this host. A network failure on the metrics store:
  the merge 30.1–35.2 s (four aborts), the parent 7.1–40.5 s (four), set by the watchdog's clock. A non-OK reply on
  the metrics store: the merge 31.1–34.1 s (three 500s), the parent 3.1–3.9 s (three). On the status bar, one of
  each per leg: the merge 36.9 s and 37.1 s, the parent 0.9 s and 1.4 s; the parent's bar, though, applied
  nothing on this host anyway (F-CANOPY-055's census, above). Each figure runs to the next request. On a page in
  use the parent would recover sooner still, through a tab switch, an Apply's end or a display-mode change, and the
  merge only at the bound or on a reload; a successful model selection's rebuild of the tab container does not
  help, dash 4.2.0 dropping the rebuilt feeder's initial call while the pacer answers `no_update`, and, on a page
  without a live metrics stream, leaves the Training Metrics view empty until the bound; on a page with one, a
  selection drops the view's history whatever the pacer's state, which the ledger files as F-CANOPY-071 (by the
  source, not driven; round 1 of the ledger's review, Lane 12-B2; round 3, Lane 12-R3A; rounds 4 to 7, Lanes
  12-R4B, 12-R5A and 12-R7B).
  The ledger files the merge's cost as F-CANOPY-069 (OPEN; P2 pending a live drive, though by the source a stop or
  a backend error left unshown by the status bar during the hold, on a page where the parent's bar applied, and an
  interaction made during the hold could make it P1), the manual's fixed update cadences, which state none of
  F-CANOPY-004's freshness contract, as F-CANOPY-070 (OPEN, P2, drift; the status bar applied about every 4.8 s on
  the merge's trio leg), and, from the source, a model selection made during a fetch as F-CANOPY-072 (OPEN, P2
  pending a drive).

## Full-history refetches, merge against parent

`2026-10-10_full_mode_cadence.json`, from `util/ad-hoc/2026-10-10_pacer_full_mode_cadence.py`: a 45 s settle, then the
display mode set to `full` for 150 s; the merge 07:02–07:05 and the parent 07:05–07:08, while the parent's demo
census ran. A request is predicted to fetch by the handler's own gate (the modulus on `seq` or `n_intervals`).

| leg                                 | lane cycle, median (range) | round trip, predicted fetches: median (range) | round trip, predicted skips | full refetch every, median (range), n | verdict                             |
|-------------------------------------|----------------------------|-----------------------------------------------|-----------------------------|---------------------------------------|-------------------------------------|
| merge                               | 4.98 s (3.41–6.50), n 29   | 29.4 ms (28.3–39.0), n 7                      | 10.2 ms (7.4–11.6), n 23    | **24.0 s** (22.5–27.7), 5             | canopy's "5–10 s" **DOES-NOT-HOLD** |
| parent                              | 5.22 s (2.36–6.86), n 31   | 39.1 ms (36.5–42.6), n 7                      | 11.0 ms (9.0–20.6), n 25    | 26.8 s (12.9–29.2), 5                 | reported                            |
| merge, demo leg training (round 1)  | 1.85 s (0.83–4.96), n 79   | 2.06 s (0.18–3.57), n 17                      | 0.48 s (0.04–1.98), n 63    | **9.5 s** (7.0–11.9), 15              | canopy's "5–10 s" **HOLDS**         |
| parent, demo leg training (round 1) | 2.45 s (1.37–7.05), n 54   | 3.23 s (0.23–5.80), n 11                      | 0.84 s (0.30–2.25), n 44    | 13.4 s (12.0–17.1), 9                 | reported                            |

- **The round trips support the classification on the trio's legs.** They are Chromium's own network timing.
  Every predicted fetch took 28–43 ms and every predicted skip 7–21 ms on the two legs, and the two ranges do not
  overlap. On the demo legs they overlap, so there the classification rests on the handler's gate alone, which
  round 2 of the ledger's review checked against canopy's handler on these transcripts: none of the merge's 80
  requests or the parent's 55 disagrees (Lane 12-R2A; Lane 12-A3 had checked the trio's).
- **The demo legs, measured in round 1 of the ledger's review** (`2026-10-10_full_mode_cadence_demo_{merge-25c5c887,parent-4f69524b}.json`,
  from `util/ad-hoc/2026-10-10_pacer_demo_full_mode_cadence_pair.bash`, 08:32–08:39, each leg training only during
  its own run, prediction first in each log): the merge refetched every 9.5 s by its median, as predicted
  (6–10 s), though five of its 15 periods were above 10 s, two of them by under 0.04 s (round 2, Lane 12-R2B); and the
  parent every 13.4 s, against the 8–12 s predicted, which assumed its window-mode cycle where full mode cycled
  every 2.45 s. The period is five of the lane's cycles, which the page sets (Lane 12-B1).
- **canopy's expectation does not hold on this page.** canopy#731's constants comment and its `[Unreleased]`
  CHANGELOG entry expect a full refetch "roughly every 5-10 s", because a skipped request "answers `no_update`
  without fetching, so its round trip is short and the next one follows about a period later"
  (`canopy_constants.py:500-506` at `25c5c887`). The network round trip was short, about 10 ms. The lane still
  cycled every ~5 s, because the pacer asks again only once the ack has been applied, and the page took that long.
  So the modulus multiplied a ~5 s cycle into ~24 s, about the parent's 26.8 s. Both texts say "not measured".
- Phase 7 measured the parent's predecessor at 32.4 s on a page cycling every 6.5 s.

## Demo training, with the metrics stream live

`f058-census-demo-training-{merge-25c5c887,parent-4f69524b}.json`, from
`util/ad-hoc/2026-10-10_pacer_demo_training_census_pair.bash`: the census with windows settle 45 s, baseline 120 s,
each trigger 60 s and idle 120 s, on each demo leg while it trained, the merge 06:48–06:59 and the parent
06:59–07:11.

| leg    | scored windows: evicted / resolved | whole transcript: answered / evicted | median cycle by window | in flight: median / max | release trace                                                                 | answers with props              |
|--------|------------------------------------|--------------------------------------|------------------------|-------------------------|-------------------------------------------------------------------------------|---------------------------------|
| merge  | 0 / 246                            | 381 / 0                              | 1.27–1.44 s            | 0.64 / 2.86 s           | no release; one disabled episode, 61.7 s, the Apply clamp                     | all (each carries its ack)      |
| parent | 1 / 241                            | 356 / 1                              | 1.68–2.13 s            | 0.58 / 2.10 s           | 354 releases, 353 own; one late (below); 356 disabled episodes, median 569 ms | none (every answer `no_update`) |

- **The stream was live.** `util/ad-hoc/2026-10-10_ws_liveness_probe.py`, on a fresh page on each demo leg with its
  training restarted (07:11–07:12), read `ws-liveness-store`'s `metrics_live` true at 17 of 17 and 16 of 16 readings
  (`2026-10-10_ws_liveness_demo_{merge-25c5c887,parent-4f69524b}.json`). The census pages themselves did not
  record the flag. The parent's every answer being `no_update` while its leg trained fits the feeder skipping its
  fetch, as the window view does while the stream is live (the wrapper read `is_running` before each census; the
  transcript does not record the history's length, round 1 of the ledger's review, Lane 12-A3).
- **Triggers.** The merge: T-gate MISSED (its poll, every ~100 ms, caught no request past 1.5 s in flight within
  its 120 s; request 166 was past it for 97 ms; round 2 of the ledger's review, Lane 12-R2A); T-apply MISSED as on `:8052`: its clamp was applied (the 61.7 s episode), the pacer issued nothing under
  it, and after E-3's release the next requests were in flight under 1 s (Lane 12-A2); T-tab and T-mode
  NO-EFFECT. The parent: T-gate, T-tab and T-mode NO-EFFECT. Its "T-apply" was no Apply: the census's first wait
  found no request in flight 1.5 s, so it set no clamp (the page's gate log has no `true`), and it then released
  one anyway, a bare gate write that re-enabled the lane under request 211 and evicted nothing, scored CONTAINED:
  in effect a second T-gate (Lane 12-B2). Round 1 of the ledger's review repaired the census to score such a run
  MISSED.
- **The parent's one eviction is F-CANOPY-058's mechanism, read by the release trace.** Request 109 entered
  `watched` at 252.65 s and was evicted 0.2 s later; its discarded response landed 2.4 s after it entered and
  released the lane under request 110, which was then answered, ending the run at one. It sits in T-tab's window,
  4.5 s after that trigger fired. What made request 110 is not identified: it entered `watched` at 253.13 s while
  the lane had been disabled since 252.65 s, with no enable, fire or gate write between, so it was no tick of the
  lane's Interval; T-tab's re-enabling gate write (250.27 s) came before 109's dispatch, and T-tab's TOOK read false
  (round 1 of the ledger's review, Lane 12-B2).

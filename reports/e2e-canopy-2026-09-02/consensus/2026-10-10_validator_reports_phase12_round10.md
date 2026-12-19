<!-- markdownlint-disable -->

# Phase 12 ledger validation, round 10 — validator reports (verbatim)

Round 10 of the consensus review of the canopy E2E ledger's Phase 12 (notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md), on the frozen 80b059b7 (round 9's pass applied to 2c7fdd57), 2026-10-10. Two lanes, briefed on round 9's corrections only, from reports/e2e-canopy-2026-09-02/drafts/lane12R10{A,B}_phase12_ledger_brief.md. Each report below is the lane's final message, verbatim (each lane ran once, so the archiver's round-1 mode applies). The orchestrator's dispositions are in the ledger's Phase 12 Consensus record; the correction pass is util/ad-hoc/2026-10-10_phase12_ledger_round10_corrections.py.

## Lane 12-R10A (measurement re-creation, on round 9's corrections)

*agent `a8f7a765c161b52a2` · round 1 · last-assistant-text (not resumed) · 12622 chars*

**VERDICT: SOUND-WITH-FIXES.** Round 9's pass replays byte for byte. Every figure, line, quote and count it introduced re-derives. The 16 archived round-9 probes rebuild exactly, and none of the CodeQL edits changes what a probe computes. There is one MINOR finding, which predates the pass and changes a count, and three NITs. Because Finding 1 changes a count, it would require round 11 under §4.

**TABLE**

| Claim | Re-derived | Result | Evidence |
|---|---|---|---|
| Replay of the round-9 pass on `2c7fdd57`'s two files | `--check`: "all 21 substitutions match once, in order (20 in the ledger, 1 in the README)". After applying, both files equal `80b059b7`'s (ledger sha256 `48793a7b…`, README `f0af1f5d…`) | MATCH | `cmp` exit 0 on both |
| The record's "20 substitutions in the ledger and 1 in the evidence README" (L:12466) | 20 and 1 | MATCH | `--check` output |
| Counts: 83 / 57 / 1 / 2 / 23; 4 open P1; 19 open P2; F-CANOPY-016 FIXED P1; F-CANOPY-069, -070 and -071 OPEN P2 | The repo triage on my copy gives exactly this. Lane 12-R9A's archived own-counts reader, which allows an aside before the dash, gives the same. Open P1: F-CANOPY-064, F-CANOPY-065, F-CASCOR-001, F-CASCOR-002 | MATCH | `e2e_finding_triage.py --note <copy>` |
| The triage skipped F-CANOPY-016's header, and no other header | At `2c7fdd57` the triage gives 82/56. My own reader finds 83 bold line-start ids; the one missed is L:4343 ("(new, P1) —"). At `80b059b7` it is 83 = 83. But F-CANOPY-019 has no header at all (Finding 1) | MATCH as to headers | `own_reader.py` |
| F-CANOPY-016: found in Phase 1, segment 7 | L:4343 lies inside the segment 7 section (L:4022–4376) | MATCH | ledger |
| F-CANOPY-048 met the same controls on 2026-09-08 | F-CANOPY-048's header says "found 2026-09-08". Its rows M-METRICS-11..16 and -18 are the same in-metrics replay cluster | MATCH | L:6534 |
| Phase 7's two-callback cycle explains this finding's zero requests | L:7575-7594: `update_replay_ui` held in `requested` in 6471 of 6471 samples, `handle_replay_controls` in 4030 of 6471. The same cycle already exists at canopy `d11bfcd6` (segment 10's commit): `update_replay_ui` outputs `replay-slider.value` and reads `replay-state`; `handle_replay_controls` does the reverse | MATCH (an inference, consistent with the code) | `metrics_panel.py` at `d11bfcd6` |
| canopy#658 merged as `9fbd697a` and merged the two callbacks | The canopy log shows `9fbd697a …(F-CANOPY-048) (#658)`. At that commit `update_replay_ui` is gone and `handle_replay_controls` outputs both `replay-state` and `replay-slider.value`. `metrics_panel.py` is identical to the verified head `2f2f5040` | MATCH | canopy object store |
| Every control reaches the wire; M-METRICS-11, -12, -14, -15, -16 and -18 pass; play's remaining fault is F-CANOPY-054 | As stated | MATCH | L:7645-7654 |
| Parent `4f69524b` lines `:4761`, `:4765`, `:474`, `:2500`, `:4747-4750` | Respectively: the feeder's Interval Input; its `running=` guard; the gate's entry for the lane; the gate's `prevent_initial_call=False`; the comment on the gate's mid-fetch write. `METRICS_STORE_POLL_INTERVAL_MS` is 1000 (`canopy_constants.py:410`). The feeder also has a second Input (`:4762`), so "its Input an Interval" is loose, but the conclusion holds | MATCH | canopy |
| dash 4.2.0 `:3027`, `:6976-6978`, `:3113-3136` | Eviction of the watched duplicate; initial call for a callback found by output in a new layout chunk unless `prevent_initial_call`; the execution-group prune. Installed dist-info is dash-4.2.0 | MATCH | renderer |
| Merge `25c5c887` lines `:2681`, `:4911`, `:494-498`, `:4895-4898`, `:588` | As cited | MATCH | canopy |
| Manual `:155-171` and `:175` at `25c5c887`; the latency readout is not listed | `:155-171` lists the System Status dot, the training status line and WebSocket Status. `:175` reads "Fast Updates (1 second): Status indicators…". The only "latency" tile (`:840`) is on the Redis tab | MATCH | manual (but see NIT 3) |
| Phase 9: the parent's bar read Stopped 2.7 s after a stop the drive made by the API | The probe stops the run with `POST /api/train/stop`, then starts the clock. Parent leg `:8059`: t=1.1 "Running" while the server already reports not running; t=2.7 "Stopped" | MATCH | probe and transcript |
| "where the parent's bar showed it within a tick" | The measurement bounds the parent's lag at 2.7 s, not 1 s | UNTRACEABLE | same |
| PR body: the parent retried a non-OK reply in 1.4–3.9 s, and a network abort on the status bar in 0.9 s | Parent 500 gaps: 1.381 s (status bar); 3.277, 3.941 and 3.136 s (metrics store). Status-bar abort: 0.908 s. The merge's nine injections: 30.1–37.1 s | MATCH | both injection runs' JSON files |
| No "82 findings" or "56 fixed" outside a historical record | Only L:12128 (round 4's record) and L:12268 (round 6's record) | MATCH | grep |
| No remaining fold of the selection case into F-CANOPY-069 | F-CANOPY-069's header, interaction harm, owner questions, README :270-274 and the PR body are all clean. Summary L:11336 concerns a selection made during a hold after a failure, which is in scope | MATCH | grep |
| No remaining rating of the bar harm on an idle page with no change of server state | L:11653-11655 says that case is not P1. L:12415 is round 8's record | MATCH | grep |
| F-CANOPY-058's Status, item 3 and item 28 (both commits); F-CANOPY-071's rating and drive | Faithful to Lane 12-R9B's findings 1, 3 and 4 | MATCH | round-9 report |
| Round 8's record corrected: Lane 12-R8A ran 11 of the 12 edited round-7 probes, `r7_a_pair_runs` checked statically | As stated | MATCH | round-8 report, rows 46-49 and line 98 |
| Round 9's record: verdicts, Lane 12-R9A's checks (14 probes rebuilt, 5 of 7 edited ones run, 2 static, reports matched to transcripts), slips, items not taken, items the evidence cannot support | All match the round-9 reports, except "three MAJORs change a disposition and two owed actions" | MATCH, except NIT 4 | round-9 report |
| Slip: Lane 12-R9A "read canopy once with `git archive`" | Lane 12-R9A's `canopy_tree/` holds two tar files, `4f69524b.tar` and `25c5c887.tar`, written 2.1 s apart. Whether that was one command is not recorded | UNTRACEABLE | `stat` |
| The 16 archived `r9_*` probes are the lanes' own | Archiver `--round 9`, run into my scratch, writes 16 files. Prescreen on them: 6 alerts. Fixer `--round r9`: "6 edits in 5 files". Result: 16 of 16 byte-identical to `80b059b7` | MATCH | `cmp_archive.py` |
| No script was left out | 1391 files in the two lane directories: 16 archived; 1342 are blobs in juniper-ml's or canopy's object store. The 19 unknown scripts are all archiver output: 12 in `rebuild7/` and 7 in `verbatim_r8/`, matching my own `--round 7` and `--round 8` rebuilds 22 of 22 and 14 of 14. The rest are outputs (.diff, .tar, .txt) | MATCH | `lane_census.py` |
| The CodeQL edits change nothing computed | All 5 edited probes were run, verbatim and fixed, on identical inputs. Exit codes, stdout, stderr and written files are identical; none was left to a static check | MATCH | `pair_runs.py` |
| Prescreen on `git diff --name-only 2a69b817 80b059b7` | 271 paths, none deleted, 193 `.py`: "0 predicted alert(s) in 193 file(s)". The instrument can fire: it found 6 on the verbatim round-9 probes | MATCH | `prescreen_changed.py` |
| Archiver note on Lane 12-R8A's `pairs/` corrected (Lane 12-R9A, NIT 2) | Corrected | MATCH | archiver docstring lines 65-71 |
| "Re-derived by the orchestrator before applying" | No artifact records it; every fact it cites re-derives | UNTRACEABLE | — |

**FINDINGS**

1. **MINOR. F-CANOPY-019, a P1 finding, has no header and no disposition, so every count still leaves it out. This predates the pass, but round 9 says the gap was one finding.**
   - **Text:**
     - L:12489-12492: "**83 findings** … so every count before it, Phase 12's own included, was one finding and one fix short".
     - PR body line 9: "so every earlier count was one finding short".
     - L:12472: "the one header it misses".
   - **Evidence:**
     - L:4405-4407: "That moves F-CANOPY-019 … to **the confirmation dialog misdescribes the action it then performs**".
     - L:4522; L:4549: "**Upgraded P2 → P1.**"
     - `reports/e2e/20260811T010700Z/statuses.tsv:112`: "NEW FINDING P2 → UPGRADE P1".
     - There is no bold header for it, and no disposition, anywhere in the ledger, and no canopy commit names it.
     - My reader finds 86 distinct F-ids, of which 83 have headers. The other two without headers are a "withdrawn as new" row (F-CANOPY-020, L:4496) and an "OPEN QUESTION" (F-CASCOR-003b, L:4497).
   - **Fix:** give F-CANOPY-019 a header in the triage's form, with its status (OPEN unless a canopy fix the ledger does not record closed it), and recount; or state why it is not counted. Drop "one finding short".
   - **Changes a number/disposition/action?** Yes: 84 findings, and either 5 open P1 (24 open) or 58 fixed.

2. **NIT. "One finding and one fix short" is false for the counts made before canopy#658.**
   - **Text** (L:12492): "every count before it … was one finding and one fix short".
   - **Evidence:** F-CANOPY-016 was open until Phase 7. For example, L:6028, "40 findings / 25 fixed / 15 open (… 2 P1 …)", was one finding and one open P1 short.
   - **Fix:** say "one finding and one fix short from Phase 7 on; before canopy#658, one finding and one open P1".
   - **Changes a number/disposition/action?** No current number.

3. **NIT. A stop cannot leave the System Status dot stale.**
   - **Text** (L:11646-11647): "a run stopped by the API … leaves a status indicator the manual lists, the training status line or the System Status dot … stale".
   - **Evidence:** in both commits the dot (`status-indicator`) is coloured by `latency_ms`, not by run state (`dashboard_manager.py:7713-7721`, returned at `:7832`, at `25c5c887`; `:7562-7570` and `:7681` at `4f69524b`). It turns red only on an error.
     - So a stop changes only `top-status-display`, the training status line.
     - An idle hold also freezes the dot's latency colour, not only the latency readout.
   - **Fix:** name the training status line for a stop, and the dot only for an error or a change of latency band.
   - **Changes a number/disposition/action?** No. Item 28 already times the status line.

4. **NIT. The record undercounts the owed actions in Lane 12-R9B's MAJORs.**
   - **Text** (L:12435): "Lane 12-R9B's three MAJORs change a disposition and two owed actions".
   - **Evidence:** the lane's own labels are F1 "an owed action and a disposition", F2 "an owed action (the owner question)" and F3 "an owed action": three owed actions.
   - **Fix:** "a disposition and three owed actions".
   - **Changes a number/disposition/action?** No.

**WHAT YOU COULD NOT CHECK**
- **The parent's gate on a rebuild.** By the renderer source it re-runs. canopy's docstring at `4f69524b:2472-2477` says the rebuild only resets the intervals and "the next active_tab change re-arms the gate". Nothing was driven. F-CANOPY-058's chain reading also holds on the evicted request's release alone.
- **"Within a tick":** whether the parent's bar lags the server by under 1 s.
- **F-CANOPY-019's current state in canopy.** I did not trace `_restart_dataset_changed`'s baseline.
- **F-CANOPY-021 and -030** appear nowhere in the repository.
- **Whether Lane 12-R9A's two `git archive` reads were one command.**
- **Not checked at all:** dash 4.4.1, rounds 1–8's passes, and the lanes' transcripts.

**SECRETS/PII:**
- **Not done:** I printed, requested or sent no environment variables, tokens, credentials or email fields, and made no `gh` or PyPI call.
- **Git commands used:**
  - Worktree: `show <rev>:<path>`, `diff`, `diff --stat`, `diff --name-only`, `log --format='%h %s'` (once as `git -C <worktree>`), `ls-tree`, `grep <rev>` and `status --short`; plus `hash-object --no-filters` and `cat-file --batch-check` inside my census script.
  - canopy: `show <sha>:<path>`, `log --all --format='%h %s' --grep`, `diff --stat 2f2f5040 9fbd697a -- <path>`, `grep <rev>` and `cat-file --batch-check`. These are read-only reads of the object store, but all except `show` are outside the brief's `git show` form.
- **Changed:** I wrote only under `…/scratchpad/lane12R10A.q2NCDN`. The round-9 lanes' directories were only read, and the worktree's status is unchanged.
- **Slips:**
  - Plain shell commands (git, grep, sed, awk, cmp, ls, stat) ran without `TMPDIR`; every Python run had it set.
  - The shell guard refused three commands before they ran (a compound `git -C`, a `python3` call with a shell variable, a `sed` loop).

---

## Lane 12-R10B (analysis review, adversarial, on round 9's corrections)

*agent `a74df9a3680ad19b0` · round 1 · last-assistant-text (not resumed) · 15390 chars*

**VERDICT: SOUND-WITH-FIXES, with one MAJOR.** Round 9's pass replays byte for byte, and its counts and its canopy line citations check out against the source. But the premise it used to reverse round 8's fold is wider than both Lane 12-R9B's argument and the ledger's own evidence, and that changes a disposition and a count. The document should not land as a document of record until Finding 1 is fixed, and §4 requires round 11.

Short names used below:
- **L** is `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md` at `80b059b7`.
- **R9** is `reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round9.md`.
- **PR** is `reports/e2e-canopy-2026-09-02/drafts/phase12_pr_body_draft.md`.
- **dm** is canopy's `dashboard_manager.py` at `25c5c887` (the merge); **dmP** is the same file at `4f69524b` (the parent).
- **dr** is dash 4.2.0's `dash_renderer.dev.js`.

**TABLE**

| Claim | Re-derived | Result | Evidence |
|---|---|---|---|
| The pass replays from `2c7fdd57`: 20 substitutions in the ledger and 1 in the README | `--check` prints "all 21 substitutions match once, in order (20 in the ledger, 1 in the README)". Both applied files are byte-identical to `80b059b7`'s. | MATCH | scratch replay, `cmp` |
| Counts 83 / 57 / 1 / 2 / 23; 4 open P1; 19 open P2 | The triage tool gives the same on L, with F-CANOPY-016 read as FIXED P1. | MATCH | `e2e_finding_triage.py` on L |
| F-CANOPY-016 is F-CANOPY-048's defect | The two-callback cycle already existed at `d11bfcd^`: `update_replay_ui` (Input `replay-state`, Output `replay-slider.value`) and `handle_replay_controls` (Input `replay-slider.value`, Output `replay-state`). | MATCH | canopy `metrics_panel.py` |
| Phase 7 verified the readout, step, both jumps, speed and slider | Run 2 starts at `0 / 115` on a 116-row store; M-METRICS-11, -12, -14, -15, -16 and -18 PASS. | MATCH | `…_pr658_verify_replay_block_settle16_run2.json` |
| …and nothing beyond Phase 7 supports the fix | Play did not advance in Phase 7. It advanced only on canopy#670, and M-METRICS-13 PASSed twice in Phase 8 (L:8427). | MISMATCH | Finding 6 |
| "every count before it … one finding and one fix short" | At `3e566cd1` the tool printed exactly the ledger's "40/10/30 (… 11 P1 …)", while F-CANOPY-016 was still unfixed. That count was one finding and one open P1 short, not one fix short. | MISMATCH | Finding 5 |
| dmP `:4761`, `:4765`, `:474`, `:2500`, `:4747-4750`; a 1 s tick | All as cited; `METRICS_STORE_POLL_INTERVAL_MS = 1000` at `canopy_constants.py:410`. | MATCH | canopy |
| "on a lane that ticks every 1 s a chain is likely there too" | True only where requests last longer than the 1 s tick. | MISMATCH | Finding 1 |
| Parent: a non-OK reply retried in 1.4–3.9 s; an abort on the bar in 0.9 s | Measured 1.381, 3.277, 3.941 and 3.136 s; abort 0.908 s. | MATCH | both injection JSONs |
| A stop leaves "the System Status dot" stale | The dot is canopy's latency indicator, not a run-state indicator. | MISMATCH | Finding 2 |
| "the parent's bar showed it within a tick" | 1.1–2.7 s after the stop, not within 1 s. | MISMATCH | Finding 3 |
| "stale 30 s or more past a change" | About (bound − t) plus one round trip, for a change made t seconds into the hold. | MISMATCH | Finding 3 |
| No text still folds the no-failure selection into F-CANOPY-069 or calls it a regression | None, outside the dated round records. | MATCH | grep of L, README, PR |
| Record: R9B's three MAJORs "change a disposition and two owed actions" | R9B's own lines give one disposition and three owed actions. | MISMATCH | NIT 9 |
| 16 round-9 probes archived; 6 CodeQL edits | 10 + 6 files; `--round r9` holds 6 edits in 5 files. | MATCH | diffs |
| "Re-derived by the orchestrator before applying" | No artifact records it. | UNTRACEABLE | — |

**FINDINGS**

1. **MAJOR. The reversal's premise does not hold on pages whose metrics round trips are under the 1 s tick.**
   - **Text:**
     - L:9174-9179: "Whether the parent fares better the source does not settle … so on a lane that ticks every 1 s a chain is likely there too".
     - L:12440: "so a chain is likely there and the source does not settle that the merge is worse".
     - Item 28 (L:12603-12605) and the PR body: "the parent's lane may chain".
   - **Evidence:**
     - R9B's argument assumed slow requests: "requests took a median 3.0 s (L:11465). So the chain is the expected course" (R9:141). The pass dropped that condition.
     - The ledger's own rule (L:9187-9188): "a re-enable evicts only if the in-flight response has not landed by the time the renderer makes the next request". All 8 recorded evictions came 1.2–2.4 s after their re-enables.
     - The parent keeps its rebuilt feeder's initial call (dmP:4761; the Interval is declared outside `visualization-tabs`, dmP:1966). When round trips are under the tick, that call lands before the next tick, so no chain starts and the view refills in about one round trip.
     - Live on the parent in this phase:
       - its demo leg cycled every 1.68–2.13 s and had 1 eviction in 356, a run of one (L:11503);
       - on its trio control, the one mid-request gate write (T-gate) started no chain; all four chains began with watchdog fires (L:11489).
     - The merge waits out the ≥30 s bound at any page speed (dr:3027, `:3113-3136`).
     - So on fast pages the source already shows the merge is worse, which is round 9's own condition for filing it as a separate finding.
     - Item 28 as owed sets no page speed, no number of selections, no measure and no meaning for "about as badly". The parent's result depends on page speed and timing and the merge's does not, so one selection per commit cannot decide the case.
   - **Fix:**
     - Limit "likely" to pages whose requests outlast the tick.
     - Either:
       - file the case now as its own finding, outside F-CANOPY-069 (as Lane 12-R9B's finding 2 says), P2 pending item 28's drive, the way F-CANOPY-071 was filed from the source. Counts become 84 findings, 57 fixed, 24 open, 4 open P1, 20 open P2 (3/21 if F-CANOPY-065 is ruled P2; 5/19 if the drive makes F-CANOPY-069 P1);
       - or, at minimum, owe the drive on one page under the tick and one slower page, with at least 5 selections per commit, and with the measure and the decision threshold fixed before the run.
     - Bring F-CANOPY-058's Status, the Summary, items 3 and 28, the record and the PR body into line.
   - **Changes a number/disposition/action?** Yes: a disposition and a count, or at least an owed action.

2. **MINOR. The "System Status dot" does not show a stop.**
   - **Text:**
     - L:11646-11647: "the training status line or the System Status dot … stale".
     - L:11653-11654: "an idle bar's hold freezes only its latency readout, which the manual does not list".
     - The record's not-taken reason (L:12462-12463).
   - **Evidence:**
     - The manual's only dot is canopy's `status-indicator`, commented "Latency indicator (colored circle)" (dm:1018-1021).
     - Its colour comes from latency: green under 100 ms, orange under 500 ms, red above (dm:4249, `:7715-7721`, `:7832`). It turns red only on a failed poll (dm:7431). The parent's code is the same (dmP:882, `:4109`, `:7570`).
     - Nothing in canopy's source draws the manual's Active/Training/Standby colours; "Standby" appears nowhere in `src`.
     - The arc's own plan and matrix say the same: plan §7.3 (line 447) and matrix row C2.3-01 ("style driven by latency/health").
     - So a stop leaves only the status line stale.
     - The hold also freezes the dot, which the manual does list (as System Status). On the measured legs the latency read 4–8 ms, so the dot stayed green and nothing visible changed. That, not the manual's list, is why the idle case is not P1.
   - **Fix:**
     - Name only the status line for a stop; the dot belongs only to a backend error.
     - Restate the idle-case reason and the not-taken reason.
     - Record the manual's dot colours as drift, alongside F-CANOPY-070.
   - **Changes a number/disposition/action?** No. It changes the wording of a P1 path.

3. **MINOR. The restated harm's numbers are wrong, and the drive no longer fixes when the run is stopped.**
   - **Text:**
     - L:11647-11648: "stale for the rest of the bound, 30 s or more, where the parent's bar showed it within a tick".
     - The record (L:12445) and the PR body: "stale 30 s or more past a change".
     - Item 28 (L:12609-12610): "the run stopped by the API during the hold".
   - **Evidence:**
     - A change made t seconds into a hold stays stale for about (bound − t) plus one round trip. That reaches 30 s only if the change comes at the very start of the hold.
     - Phase 9's parent, deny arm: at 1.1 s after the stop the server already read idle (epoch 357), but the bar still showed `Running`, step 353. It first showed `Stopped` at 2.7 s.
     - Lane 12-R9B's fix said to inject on the bar "just before an API stop". The pass dropped that, which leaves the stop's offset (the very thing the drive measures) unspecified.
   - **Fix:**
     - Say "up to the rest of the bound" and "within 2.7 s (still Running at 1.1 s)".
     - In item 28, stop the run as soon as the injected failure is answered, record the offset, and time the parent from the same offset.
   - **Changes a number/disposition/action?** Yes: two numbers and an item's wording. No count.

4. **MINOR. The stop case's P1 depends on a reading the owner has not been asked about.**
   - **Text:**
     - L:11649-11652: "Once the run has stopped the page is idle, so canopy's manual governs it".
     - Item 3 (L:12526-12529) and the owner questions (L:11687) ask only whether the during-run row "reaches idle pages".
     - The header, Summary, README and PR body: "a change of the server's state during the hold … would make it P1".
   - **Evidence:**
     - A run can only be stopped during a hold that began while it was running.
     - What the status line shows stale is the run's own state, carried past the run's end.
     - The finding the owner accepted with F-CANOPY-004 recorded exactly that kind of catch-up: "run-1 tiles caught up minutes post-run" (L:199).
     - A run started during a hold on an idle page is also "a change of the server's state", but by the Rating's own logic that page becomes a training page, so P2 at most.
   - **Fix:**
     - Ask the owner, as part of item 3, whether the during-run row covers a lag carried past the end of a run.
     - Make the stop case's P1 conditional on that ruling.
     - Narrow the header's condition to a stop or a backend error.
   - **Changes a number/disposition/action?** Yes: the wording of an owner question. No count.

5. **MINOR. The history given for earlier counts is wrong before Phase 7.**
   - **Text:** L:12490-12492: "every count before it, Phase 12's own included, was one finding and one fix short".
   - **Evidence:**
     - F-CANOPY-016's defect was fixed only by canopy#658, in Phase 7 (2026-09-22). Before that it was an open P1 the tool could not see.
     - L:5728's count at `3e566cd1` is exactly that commit's tool output. With F-CANOPY-016 counted it would have been 41 findings and 31 open, with 12 open P1 rather than 11.
     - Phase 6's "4 P1" (L:6814) and its "canopy has zero open P1" (L:7282, at `eeb315b4`, where F-CANOPY-048 was still OPEN) missed it too.
     - The PR body's "one finding short" is correct.
   - **Fix:** Say "from Phase 7 on, one finding and one fix short; before that, one finding and one open P1 short".
   - **Changes a number/disposition/action?** Yes: the stated history of counts. Current counts are unchanged.

6. **MINOR. F-CANOPY-016 is correctly FIXED, but credited to the wrong change and phase.**
   - **Text:**
     - L:4343: "FIXED by canopy#658 … verified live in Phase 7".
     - L:12480, under what the evidence cannot support: "F-CANOPY-016's fix beyond Phase 7's live check".
   - **Evidence:**
     - FIXED is the right status. The triage tool treats WITHDRAWN as meaning the finding was wrong, which this one was not.
     - Phase 7 did not verify play (row W11-03, "no position advance"). In both settle-16 runs the tick responses carried index 1, and the readout stayed `0 / 115` in run 2.
     - Playback first advanced with canopy#670: 0 → 8 → 15 at `85415f3c`, and M-METRICS-13 PASSed at `c0530279` and `85415f3c`.
     - The header keeps P1, while F-CANOPY-048 (the same defect) is P2; the split is not explained.
   - **Fix:** Credit canopy#658 and canopy#670, verified live in Phases 7 and 8. Correct the cannot-support line. Note the P1/P2 difference.
   - **Changes a number/disposition/action?** No.

7. **MINOR. F-CANOPY-071's empty-view case is left unrated, though the ledger has a rule for it.**
   - **Text:**
     - L:11756-11761: "an empty view … the drive must read and rate on its own".
     - The conditional counts (L:12496-12497 and the PR body) name only F-CANOPY-069 as a possible P1.
   - **Evidence:** F-CANOPY-004's scope note (L:190-193) excludes "a surface that never renders at all … that is F-037" from the accepted contract, and F-CANOPY-037 was rated P0/P1.
   - **Fix:**
     - Say that a view empty until the stream goes stale or the page reloads falls outside the contract, while one that is only late during the run falls under the during-run row.
     - Carry F-CANOPY-071's possible P1 in the conditional counts.
   - **Changes a number/disposition/action?** Yes: the conditional counts. No current count.

8. **NIT.** Item 28 (L:12596-12599) still says, without naming a commit, that the selection "drops the rebuilt feeder's initial call, so the lane waits out the bound … on either commit". The parent keeps that call. Fix: limit the clause to the merge. **Changes a number/disposition/action?** No.

9. **NIT.** The record (L:12435) says R9B's MAJORs change "a disposition and two owed actions". R9B's own lines give one disposition and three owed actions (findings 1, 2 and 3), plus a count if the case is filed. **Changes a number/disposition/action?** No.

**WHAT YOU COULD NOT CHECK**
- Nothing was driven. Finding 1's fast-page reading rests on the source plus the ledger's measured eviction rule and rates. I did not read dcc.Interval's re-enable timing; the evidence that the next request comes at least a tick later is the 8 evictions recorded at 1.2–2.4 s.
- Whether the latency dot changes colour on an unemulated demo leg.
- I did not compare round 9's lanes' transcripts with the verbatim reports.
- I did not check the archived round-9 probes' byte identity or run them.
- The PR body's edits are outside the replayable pass.
- Also not checked: dash 4.4.1, and the passes of rounds 1–8.

**SECRETS/PII:**
- I printed, requested and sent no environment variables, tokens, credentials or email fields. I made no `gh` or PyPI call.
- Git commands used:
  - juniper-ml worktree: `log --format='%h %s'`, `log -S… --format='%h %s' -- <path>`, `diff --stat`, `diff <a> <b> -- <path>`, `show <rev>:<path>`, `ls-tree -r --name-only` and `grep <rev>`.
  - canopy: `show <rev>:<path>`, `ls-tree` and `grep <rev>`.
- I wrote only under `…/scratchpad/lane12R10B.BoAldf`.
- **Slips:**
  - Plain git, grep, sed, cmp, mkdir and cp commands ran without `TMPDIR`; every Python script had it set.
  - The shell guard refused two commands before they ran (a compound `git`, and a heredoc that wrote a script).

---

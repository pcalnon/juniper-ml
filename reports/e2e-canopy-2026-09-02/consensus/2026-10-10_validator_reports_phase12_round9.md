<!-- markdownlint-disable -->

# Phase 12 ledger validation, round 9 — validator reports (verbatim)

Round 9 of the consensus review of the canopy E2E ledger's Phase 12 (notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md), on the frozen 2c7fdd57 (round 8's pass applied to 2df398ec), 2026-10-10. Two lanes, briefed on round 8's corrections only, from reports/e2e-canopy-2026-09-02/drafts/lane12R9{A,B}_phase12_ledger_brief.md. Each report below is the lane's final message, verbatim (each lane ran once, so the archiver's round-1 mode applies). The orchestrator's dispositions are in the ledger's Phase 12 Consensus record; the correction pass is util/ad-hoc/2026-10-10_phase12_ledger_round9_corrections.py.

## Lane 12-R9A (measurement re-creation, on round 8's corrections)

*agent `ab7b5178f025beefd` · round 1 · last-assistant-text (not resumed) · 11689 chars*

**VERDICT: SOUND-WITH-FIXES.** Round 8's pass replays byte for byte. Every figure, line, quote and count it added re-derives. The 14 archived round-8 probes rebuild exactly, and the CodeQL edits change nothing a probe computes. My two findings on the pass are NITs that change no number, disposition or action, so this lane gives no reason for a round 10. One older miscount (Finding 3) predates round 8 and is outside the pass.

**TABLE**

| Claim | Re-derived | Result | Evidence |
|---|---|---|---|
| Replay of the pass on `2df398ec`'s two files | `--check`: "all 20 substitutions match once, in order (19 in the ledger, 1 in the README)". Applied: both files identical to `2c7fdd57`'s (ledger sha256 `78716617…`, README `8dbb4ee0…`) | MATCH | `cmp` gives exit 0 on both |
| `cb8f792c` changed neither file; the record says "19 … and 1" | That commit's diff lists 5 other files; the count is 19 and 1 | MATCH | `git diff --stat 2df398ec cb8f792c` |
| Phase 9: both legs training during the bar's census | The probe's `_verdicts` computes BAR only over running samples. Allow arms: 28 of 28 and 33 of 33 samples `is_running` | MATCH | `2026-09-23_f055_f025_allow_arm_demo_drive.json` and its probe |
| Phase 9 parent's bar read Stopped 2.7 s after the stop | Parent deny arm: t=1.1 "Running" step 353; t=2.7 "Stopped" step 357, phase idle; `deny_first_disabled_t_s` 2.7. t1 is taken right after the stop POST | MATCH | same transcript |
| Phase 9's parent wires the bar as `4f69524b` does | `78c057e2:src` = `ce78e0de:src` (`4938f685`). The bar registrations (`ce78e0de` dm:4033-4055 vs `4f69524b` dm:4105-4127) diff empty: same 11 Outputs, Input `fast-update-interval.n_intervals`, no guard. `FAST_UPDATE_INTERVAL_MS` is 1000 at both | MATCH | canopy object store |
| "No page this phase measured the bar on was such a page" | Only three transcripts record the bar: latency drive, injection, census. Parent census: 118 watched, 0 executed. Latency drive: every status-bar round trip > 1 s (merge n=7, min 4516.9 ms; parent n=65, min 4582.3 ms), under its 2.5 s emulated latency (L:11518) | MATCH | `git grep` of pacer-merged-live; the JSONs |
| `:2681`, `:4911` at `25c5c887` | `:2681` is the pacer's `Output(_METRICS_STORE_REQUEST,"data")`; `:4911` is the feeder's only Input, that store (the rest is State). The request store sits outside `visualization-tabs` (dm:2105) | MATCH | canopy |
| `:494-498`, `:4895-4898` | Both say the path "costs at most one response" | MATCH | canopy |
| `:4761` at `4f69524b`; no callback outputs that Interval's `n_intervals` | `Input(_METRICS_STORE_INTERVAL,"n_intervals")`. AST census: 458 `Output` calls in 72 non-test files, none with `n_intervals`; no keyword form, `set_props` or JS writer. `metrics-store-interval` is output only as `disabled` (:2554, :4765) | MATCH | `bin/outputs_census.py` |
| dash 4.2.0 prune `:3113-3136` | dist-info 4.2.0. The prune drops a ready callback only when every Input is in its group's `allProps`, none updated, none multi-valued. `:3027` evicts the watched duplicate. Layout callbacks join by output unless `prevent_initial_call` (`:6976`), and by input regardless (`:6983-6995`) | MATCH | renderer |
| A request in flight a median 3.5–3.7 s of each 4.3–5.4 s cycle | My reader on merge census runs 1 and 2: in flight median 3.71 / 3.54 s; window medians 4.3–5.4 / 4.4–4.9 s. These are the merge's runs; the parent's control was 3.0 s of 5.1–5.5 s | MATCH | `bin/census_inflight.py` |
| 192 and 212 epochs in 89.8 s; about 3.5–4 min | Epochs 826→1018 and 839→1051 over t 0.0–89.8 s, i.e. 2.138 and 2.361 per second. 500 frames take 233.9 / 211.8 s (3.90 / 3.53 min). Lane 12-R8B's archived probe also gives 2.14 / 2.36 | MATCH | latency-drive JSON |
| "one per epoch"; `demo_mode.py:1397-1400`, `:1533-1536` | `_emit_training_metrics` (:1553) adds one epoch and broadcasts one frame. The cited lines emit on a step count (every 50 of 1000), the final step, or `>= update_interval` | MATCH | canopy |
| `backend/__init__.py:85`, `:115`; not `settings.py:275` | Both lines pass `get_demo_mode(update_interval=1.0)`. `settings.py:275` (1.0) is used only when the interval is None (`demo_mode.py:544`), and only the backend builds the singleton. These files are identical at `4f69524b` | MATCH | canopy |
| F-CANOPY-067's few-seconds rule | L:10277-10284: "Not bounded to a few seconds by source … 500 newer rows"; "P1 if the zeros persist beyond a few seconds" | MATCH | ledger |
| Merge's idle bar: 19 changes in 150 s, every one its latency readout | Elapsed 150.8 s; 19 `store_changes`, all `latency-display` (4–8 ms, gaps 4.0–23.1 s). The parent had 0 changes and an empty latency readout. Caveat: the census watches 3 of the bar's 11 non-ack outputs | MATCH | census JSONs |
| Plan §11 | plan:699-701: "code is truth … unless the code behaviour is itself wrong … P2 unless … destructive action" | MATCH | plan |
| `USER_MANUAL.md:175`; the "during-run" row | :175 "Fast Updates (1 second): Status indicators…"; the row is at L:188 | MATCH | canopy, ledger |
| Counts 82/56/1/2/23, 4 open P1, 19 open P2, 069/070/071 OPEN P2 | Repo triage gives exactly this. My own reader gives the same except one extra header, F-CANOPY-016 (Finding 3) | MATCH | `e2e_finding_triage.py --note <copy>` |
| No rating of the bar harm on a page where the parent's bar applied, and no "only a limit" for the no-stream case, outside a record | L:11585 and :11621 state the mechanism without a rating; L:12307 and :12327-12331 are round 7's record. F-CANOPY-058's Status (L:9166-9168) says "now rated … as a regression". The README's :270-273 is qualified | MATCH | grep |
| Archived probes are the lanes' own | Archiver `--round 8` into my scratch writes 14 files. Prescreen on them verbatim: 7 alerts. Fixer `--round r8`: "7 edits in 7 files". Result: 14 of 14 byte-identical to `2c7fdd57` | MATCH | `bin/cmp_archive.py` |
| No script left out | Of 367 script files in the two lane directories, all are known blobs (juniper-ml at 6 commits, canopy at 4 including v0.8.1, archiver output) except the 14 archived ones and 4 path-patched copies in Lane 12-R8A's `pairs/`. Lane 12-R8B's `pass_r7.py` and `bin/triage_r7.py` are byte-identical to repo files | MATCH | `bin/lane_census_v2.py` |
| The edits change nothing computed | 5 of 7 edited probes run verbatim and edited on identical inputs: identical exit codes, stdout and stderr. `pair_r7` (it rmtree()s Lane 12-R8A's `pairs/`) and `b_extract` (drops an unused `sys`) checked statically. Both "open-named" files already use `fh`; `rep_fh` and `src_fh` are new names | MATCH | `bin/pair_r8.py`: "ALL IDENTICAL" |
| Prescreen on `git diff --name-only 2a69b817 2c7fdd57` | 251 paths, none deleted, 176 `.py`: "0 predicted alert(s) in 176 file(s)". The instrument can fire: it predicted 7 on the verbatim probes | MATCH | `bin/prescreen_changed.py` |
| Round-8 reports are verbatim | Each lane body equals its transcript's last assistant text (11777 and 11117 chars) | MATCH | length-only comparison |
| Round 8's Consensus record | Verdicts, which lane found what, slips, not-taken list, 14 files, 7 alerts and cannot-support all match the round-8 reports, with one exception | MATCH except Finding 1 | round-8 reports |
| Round 6's record correction | Round 6's pass put the live-stream case in F-CANOPY-058's Status, the Summary and item 28. Round 7 did item 29, F-CANOPY-069 and the README | MATCH | `git diff 3e755469 edf8984a` |
| Round 7's record correction | R7:11: "One MINOR changes what item 29 asks" | MATCH | round-7 reports |
| Archiver docstring fix (Lane 12-R8A NIT 4); round 8's directory list | Round 7's directories are now listed. Round 8's list matches Lane 12-R8A's 10 directories and Lane 12-R8B's 4 | MATCH | `git diff 2df398ec 2c7fdd57` |
| "Re-derived by the orchestrator before applying" | No artifact records it; every fact it cites re-derives | UNTRACEABLE | — |

**FINDINGS**

1. **NIT. Round 8's record overstates one Lane 12-R8A check.**
   - **Text** (L:12351): "rebuilt the 22 round-7 probes and ran each CodeQL-edited probe against its verbatim copy, with identical output".
   - **Evidence:** The round-7 fixer edits 12 files. Lane 12-R8A's report says "11 edited probes run … `r7_a_pair_runs` is static only", and under could-not-check: "`r7_a_pair_runs` was not executed".
   - **Fix:** "ran 11 of the 12 … and checked the twelfth, `r7_a_pair_runs`, statically".
   - **Changes a number, disposition or action?** No.
2. **NIT. The archiver's round-8 "not copied" note says too much.**
   - **Text** (`util/ad-hoc/2026-10-10_archive_phase12_lane_probes.py:65-69`): the trees "hold only copies of this repo's or canopy's files, the archiver's output and the probes' outputs".
   - **Evidence:** Lane 12-R8A's `pairs/a_cmp_transcripts/{verbatim,fixed}/` and `pairs/a_extract/{verbatim,fixed}/` hold round-7 probes with one path constant re-pointed (`T` and `S` respectively), so they are not plain copies.
   - **Fix:** say "copies, two round-7 probes with one path re-pointed".
   - **Changes a number, disposition or action?** No.
3. **MINOR. A pre-existing finding that the count tool cannot see (not introduced by round 8).**
   - **Text:** "82 findings … 4 open P1" (Summary, Matrix).
   - **Evidence:**
     - L:4343 has a finding header in a different shape: "**F-CANOPY-016 (new, P1) — the in-metrics replay control cluster never dispatches.**". It has no disposition anywhere in the ledger.
     - The triage tool's pattern only matches a header with " — " straight after the id, so it skips this one. Lane 12-R8A's "own reader" used the same pattern, so that check was not independent on this point.
     - Its substance looks superseded by F-CANOPY-048 (FIXED, canopy#658), but the ledger never says so.
   - **Fix:** record F-CANOPY-016's disposition, or reshape its header so the tool sees it.
   - **Changes a number, disposition or action?** Yes, a count: 83 findings in total, plus either 57 fixed or 5 open P1, depending on that disposition.

**WHAT YOU COULD NOT CHECK**
- **Nothing was driven:** F-CANOPY-069's two harms, F-CANOPY-071's refill, and how the parent recovers from a selection made during a fetch. "Regression" on that last point rests on the source, hedged in the ledger for the parent's possible F-CANOPY-058 chain.
- **The bar's other fields on the idle legs.** The census watches 3 of the bar's 11 non-ack outputs.
- **Two edited probes were not run:** `r8_a_pair_r7` and `r8_b_extract`, checked statically only.
- **Also not checked:** Phase 9's dash version, dash 4.4.1, rating interpretations (Lane B's), and rounds 1–7's passes, which I did not replay.

**SECRETS/PII:**
- **Not done:** I printed, requested or sent no environment variables, tokens, credentials or email fields, and made no `gh` or PyPI call.
- **Git commands used:**
  - juniper-ml worktree: `log --format='%h %s'`, `diff`, `diff --stat`, `diff --name-only`, `show <rev>:<path>`, `ls-tree` and `status --short`.
  - canopy: `show`, `rev-parse`, `grep`, `ls-tree` and `archive`. `archive` is outside the brief's `show` form; it is a read-only object-store read, with the tar written to my scratch.
- **Transcripts:** I located two round-8 transcripts by filename with `find` and read them only through a script that prints lengths and equality.
- **Changed:** nothing outside `…/scratchpad/lane12R9A.qrbWIB`. The worktree status is unchanged, and nothing in the round-8 lanes' directories is newer than my start.
- **Slips:**
  - Plain shell commands (git, grep, sed, cmp, find, tar) ran without `TMPDIR`; every Python script had it set.
  - The shell guard refused three commands before they ran (a compound `git -C`, a `sed`, an `awk`).

---

## Lane 12-R9B (analysis review, adversarial, on round 8's corrections)

*agent `a7a722f5f68a941b7` · round 1 · last-assistant-text (not resumed) · 13082 chars*

**VERDICT: SOUND-WITH-FIXES, with three MAJORs.** Round 8's pass replays byte for byte and its counts and figures re-derive. Three of its changes are not supported:

- the regression claim that moved the no-stream model-selection case into F-CANOPY-069;
- the fold of that case into "the cost canopy#731 discloses", where an owner ACCEPT would sweep it in;
- the idle-page bar harm, which the owed drive cannot rate as written.

All three change an owed action or a disposition, so §4 of `JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md` requires round 10. The file should not land as a document of record before those fixes.

Short names:
- **L** = `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md` at `2c7fdd57`.
- **R** = `reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md` at `2c7fdd57`.
- **PR** = `reports/e2e-canopy-2026-09-02/drafts/phase12_pr_body_draft.md` at `2c7fdd57`.
- **R8** = `reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round8.md`.
- **dm** = canopy's `dashboard_manager.py` at `25c5c887` (the merge); **dmP** = the same file at `4f69524b` (the parent).
- **dr** = dash 4.2.0's `dash_renderer.dev.js`.

**TABLE**

| Claim | Re-derived | Result | Evidence |
|---|---|---|---|
| Pass replays on `2df398ec`; "19 … and 1" | `--check`: "all 20 substitutions match once, in order (19 in the ledger, 1 in the README)"; the applied files equal `2c7fdd57`'s | MATCH | scratch replay, `filecmp` |
| 82/56/1/2/23; 4 open P1; 19 open P2 | The same | MATCH | repo triage run on L |
| Phase 9's parent bar read Stopped 2.7 s after the stop; both legs were training before it | Deny sample at t=2.7 reads `Stopped`/`357`; every allow sample has `is_running` true (28/28, 33/33) | MATCH | `2026-09-23_f055_f025_allow_arm_demo_drive.json` |
| Phase 9's parent wires the bar as `4f69524b` does | That leg served `78c057e2` (R8A's table named `ce78e0de`; L names no commit). Its status-bar decorator is identical to dmP:4102-4128 | MATCH | `diff` |
| "No page this phase measured the bar on was such a page" | Trio legs: the parent's bar applied 0 of 118. Demo legs: shortest round trip 4.5 s, under the emulated 2,500 ms | MATCH | latency-drive JSON |
| Merge feeder's only Input is the request store (`:2681`, `:4911`); eviction at dr:3027; prune at dr:3113-3136 | As cited. The request and ack stores sit outside the rebuilt container (dm:2105-2106). The pacer is reached through its display-mode Input inside the chunk (dr:6983-6995) | MATCH | canopy, dr |
| Parent's Interval Input (dmP:4761) is no callback's Output, so its initial call is kept | True | MATCH | dmP, dr |
| "so by the source the case is a regression" | The parent's same rebuild fires F-CANOPY-058's trigger | MISMATCH | Finding 1 |
| In flight a median 3.5–3.7 s of each 4.3–5.4 s cycle | L:11463-11464 | MATCH | L |
| canopy#731: "at most one response" (`:494-498`); its one disclosed cost (`:504-506`) | As cited | MATCH | dm |
| F-CANOPY-071: 192 and 212 epochs in 89.8 s; 2.1–2.4 frames/s; 3.5–4 min | 826→1018 and 839→1051 → 2.138 and 2.361/s → 212–234 s | MATCH | latency-drive JSON |
| One frame per epoch; step-count emits; backend interval 1.0; `settings.py:275` not applied | `demo_mode.py:1565`, `:1629`, `:1397-1400`, `:1533-1536`; `src/backend/__init__.py:85`, `:115` | MATCH | canopy |
| Plan §11; F-CANOPY-067's rule; round 2's third leg | PLAN:699-701; L:10283 (its word is "zeros"); L:11991 | MATCH | — |
| Corrections to the round-6 and round-7 records; 14 round-8 probes; 7 CodeQL edits for r8; archiver docstring | Each confirmed (`git diff 3e755469 edf8984a`; R7:11; the fixer's EDITS) | MATCH | — |
| L:12350-12351: R8A "ran each CodeQL-edited probe" | R8A ran 11 of the 12 edited probes; `r7_a_pair_runs` was checked statically only (R8:47, :98) | MISMATCH | NIT 6 |
| PR: "the parent retried a non-OK reply in 0.9–3.9 s" | The 0.9 s was a network abort | MISMATCH | Finding 5 |
| "Re-derived by the orchestrator before applying" | No artifact records it | UNTRACEABLE | — |

**FINDINGS**

1. **MAJOR. The regression that moved the selection case is not shown by the source, and the drive that would decide it is not owed on the parent.**
   - **Text:**
     - L:11654-11656: "The parent's rebuilt feeder keeps its initial call … so by the source the case is a regression, though the parent's guard, released by the evicted request, could start an F-CANOPY-058 chain there".
     - L:9167, F-CANOPY-058's Status: "now rated … as a regression against the parent".
     - The record, L:12369-12370.
     - Item 28, L:12525-12526: the selection drive is not owed "on both commits".
   - **Evidence:** a kept initial call is not an applied one.
     - On the parent, the rebuild evicts the request in flight (dr:3027). That request's completion still releases `running=` (dmP:4765). This is F-CANOPY-058's own trigger (L:9151), seen 20 times on the parent's control leg (L:11465).
     - The rebuild also re-runs the tab/apply gate. Its outputs include panel Intervals inside `visualization-tabs` (dmP:482-487), and it has `prevent_initial_call=False` (dmP:2500). An Output in a new chunk gets an initial call (dr:6976-6978), so the gate writes `metrics-store-interval.disabled=False` (dmP:474) mid-fetch. The parent's own comment says this "re-enables the clock and reopens the eviction window" (dmP:4747-4750).
     - The lane ticks every 1 s (`canopy_constants.py:410` at `4f69524b`) and requests took a median 3.0 s (L:11465). So the chain is the expected course, not just a possibility. canopy#731 itself says the path is chain-free only "because no guard is left to release" (dm:494-495).
     - Chains on these legs ran 2–8 evictions (L:11486-11487), and up to 11 evictions over 34.8 s (L:9151). The merge holds about 26–30 s.
     - Lane 12-R8B called "slower than the parent" "likely rather than shown" (R8:204). The pass's own cannot-support entry agrees (L:12404-12405). Rounds 2 and 3 sorted the sibling limb as a limit because it was "about as bad as the parent" (L:11672-11677).
   - **Fix:**
     - Say the source does not settle the regression.
     - Owe item 28's selection-during-fetch drive on both commits, timed against the 16 s row.
     - Decide by that drive: comparable means a limit of F-CANOPY-058's fix (round 7's disposition); worse means Finding 2's filing.
     - Amend F-CANOPY-058's Status, item 3's "canopy#731's, not the envelope's" (L:12453) and the record to match.
   - **Changes a number/disposition/action?** Yes: an owed action and a disposition.

2. **MAJOR. The fold puts an undisclosed, unmeasured case that needs no failure inside "the cost canopy#731 discloses", where an owner ACCEPT would close it.**
   - **Text:**
     - Header, L:11608: "a feeder request that fails outside the feeder, with a non-OK reply or a network failure … the cost canopy#731 discloses". The Summary says the same (L:11321).
     - Owner questions, L:11680-11681: "ACCEPT the cost as the design's price, and the entry reads ACCEPTED, or ask canopy for a faster recovery from a failed request".
     - PR: "The owner may also ACCEPT the cost".
     - The record's reason, L:12386: "since the case shares F-CANOPY-069's hold and its drive".
   - **Evidence:**
     - canopy#731 discloses one cost (dm:504-506) and denies this path ("at most one response", dm:494-498). The pass itself says "canopy#731 does not disclose this" (L:11653).
     - Round 2 scoped F-CANOPY-069 "to what canopy#731 discloses and this phase measured" (L:11989-11990). This case is neither.
     - Its fix is not "a faster recovery from a failed request", and its drive is a separate regime in item 28.
     - So an ACCEPT would close it under a label canopy#731 contradicts. A fix of the disclosed cost could also mark F-CANOPY-069 FIXED with this case untouched.
   - **Fix:**
     - If Finding 1's drive shows a regression, file it as its own finding, P2 pending that drive. That gives 83 findings, 24 open, 4 open P1 and 20 open P2.
     - If not, keep it a limit of F-CANOPY-058's fix.
     - Meanwhile, take it out of F-CANOPY-069's ACCEPT question and out of the "discloses" label in the header, the Summary, R and PR.
   - **Changes a number/disposition/action?** Yes: an owed action (the owner question), and a count if filed. It holds whichever way Finding 1 resolves.

3. **MAJOR. On an idle page the bar harm changes nothing documented, so item 28's drive as written cannot rate it P1.**
   - **Text:**
     - L:11638-11642: "on an idle page where the parent's bar applied … the bar's recovery goes from a tick to at least 30 s. There canopy's manual governs it … (status indicators update every second …)".
     - Item 28, L:12528-12530: "a failure injected on an idle page … timing the bar's recovery on both commits".
   - **Evidence:**
     - The Rating's own test: "the hold froze only the merge's latency readout, the one field its bar changed on those legs" (L:11635-11636).
     - On an idle page that is again the only field that changes. Phase 9's cited parent leg read `Stopped`/`357` at every deny sample from 2.7 s to 44.6 s.
     - The manual's status indicators are the System Status dot, the training status line and the WebSocket badge (`docs/USER_MANUAL.md:155-171` at `25c5c887`). The latency readout is not among them, and the other two do not change on an idle page.
     - Starting a run during the hold makes it a training page, which is P2 at most (L:11642-11643).
     - So the harm is visible only after a server-state change during the hold that is not an interaction on that page. The pass's own example is one: a stop.
     - The drive as written would only repeat the request gap already measured on the trio legs (36.9 s and 37.1 s).
   - **Fix:**
     - Make the P1 condition a documented indicator held 30 s or more past a server-state change during the hold.
     - Have item 28 inject on the bar just before an API stop, on a demo leg where the parent's bar applies, and time "Stopped" on both commits.
     - Or say why the latency readout counts as a documented status indicator.
   - **Changes a number/disposition/action?** Yes: an owed action. No count.

4. **MINOR. F-CANOPY-071's new rating basis contradicts the starvation case the same pass added.**
   - **Text:**
     - Rating, L:11747-11748: "a user-visible loss of the view's earlier history, every value it shows still correct".
     - Not driven, L:11744-11746: "if it is starved they stay without traces".
     - Item 28 says only "timing the refill".
   - **Evidence:**
     - After the rebuild the charts have no traces, and only the display callback can draw them (`metrics_panel.py:970`, `:1075`, `:1092`).
     - If it is starved, the view shows no curves at all, not a shorter history.
     - That is the empty view the pass rates against the 16 s row for F-CANOPY-069. The contract's scope note also excludes a surface that never paints (L:190-193).
   - **Fix:**
     - Condition the Rating on the charts redrawing.
     - Have item 28's F-CANOPY-071 drive read the charts' traces, not only the store.
   - **Changes a number/disposition/action?** Wording of a rating basis and of a drive. No count.

5. **MINOR. The PR body's parent figure is wrong.**
   - **Text:** PR:6 "the parent retried a non-OK reply in 0.9–3.9 s".
   - **Evidence:**
     - `2026-10-10_failure_injection.json`, parent: status bar 500 at 1.381 s, status bar abort at 0.908 s.
     - The metrics store's 500s took 3.1–3.9 s.
     - So non-OK replies took 1.4–3.9 s, and the PR body's own table says "1–4 s".
     - The figure dates from `cb8f792c`. Round 8 rewrote the bullet and kept it.
   - **Fix:** "a non-OK reply in 1.4–3.9 s (a network abort on the bar in 0.9 s)".
   - **Changes a number/disposition/action?** A number only.

6. **NIT.** L:12350-12351 should say Lane 12-R8A "ran 11 of the 12 CodeQL-edited probes … and checked `r7_a_pair_runs` statically". **Changes a number/disposition/action?** No.

**WHAT YOU COULD NOT CHECK**
- Nothing was driven. The parent's chain after a rebuild is read from the source, not measured.
- The gate's initial call on the parent's rebuild comes from the renderer source alone. canopy's docstring at dmP:2472-2477 assumes it does not fire. Finding 1 holds on the evicted request's release alone.
- Whether the parent's bar applies on an unemulated Phase 12 demo leg.
- The display-callback starvation.
- Also not checked: dash 4.4.1, rounds 1–7's passes, and the byte-identity of the archived probes.

**SECRETS/PII:**
- I printed, requested and sent no environment variables, tokens, credentials or email fields, and made no gh or PyPI call.
- Git commands used: `log --format='%h %s'`, `diff --stat`, `diff <a> <b> -- <path>`, `diff --name-only`, `show <rev>:<path>`, `ls-tree -r --name-only`, `cat-file -t`, and canopy's `log --format='%h %s' -1 <sha> --` and `grep <rev>`.
- I wrote only under `…/scratchpad/lane12R9B.Bc7AbP`.
- **Slip:** plain git, grep, sed and awk shells, and one inline `python3 -I -B -c`, ran without `TMPDIR`. Every script had it set.

---

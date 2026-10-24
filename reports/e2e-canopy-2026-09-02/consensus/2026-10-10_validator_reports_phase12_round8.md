<!-- markdownlint-disable -->

# Phase 12 ledger validation, round 8 — validator reports (verbatim)

Round 8 of the consensus review of the canopy E2E ledger's Phase 12 (notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md), on the frozen 2df398ec (round 7's pass applied to edf8984a), 2026-10-10. Two lanes, briefed on round 7's corrections only, from reports/e2e-canopy-2026-09-02/drafts/lane12R8{A,B}_phase12_ledger_brief.md. Each report below is the lane's final message, verbatim (each lane ran once, so the archiver's round-1 mode applies). The orchestrator's dispositions are in the ledger's Phase 12 Consensus record; the correction pass is util/ad-hoc/2026-10-10_phase12_ledger_round8_corrections.py.

## Lane 12-R8A (measurement re-creation, on round 7's corrections)

*agent `af764a99e7f640909` · round 1 · last-assistant-text (not resumed) · 11777 chars*

**VERDICT: SOUND-WITH-FIXES.** Round 7's pass replays byte for byte. Every figure, line, quote and count it added re-derives. The 22 archived probes rebuild exactly, and none of the CodeQL edits changes what a probe computes. I found one MINOR and three NITs. The MINOR changes an owed action (item 28's drive), so if it is taken, §4's stopping test is not met.

Short names:
- **L** = `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md` at `2df398ec`.
- **R** = `reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md` at `2df398ec`.
- **R5 / R6 / R7** = `reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round{5,6,7}.md`.
- **dm / mp / cc** = canopy's `dashboard_manager.py`, `metrics_panel.py` and `canopy_constants.py` at `25c5c887`.
- **S** = `/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/afdd6855-d0bf-4031-ba5a-00221554bed6/scratchpad/lane12R8A.KEhEbh`.

**TABLE**

| Claim | Re-derived | Result | Evidence (command → output) |
|---|---|---|---|
| Pass replays on `edf8984a`'s two files | `--check`: "all 25 substitutions match once, in order (23 in the ledger, 2 in the README)". Applying it gives files identical to `2df398ec`'s (L sha256 `584550de…`, R `bad46eb2…`) | MATCH | `cmp` exit 0 on both files |
| "23 substitutions in the ledger and 2 in the evidence README" (L:12306-12307) | 23 and 2 | MATCH | `--check` |
| Metrics store, non-OK reply: 31.1–34.1 s against 3.1–3.9 s | My reader: merge 34.072, 31.673, 31.073 s; parent 3.277, 3.941, 3.136 s | MATCH | `S/bin/inj_reader.py` on both injection JSONs |
| Status bar: 36.9 s and 37.1 s | 36.853 s (abort), 37.076 s (500) | MATCH | same |
| Parent's bar applied none of 118 | 118 watched, 0 executed, NEVER-APPLIES; the merge executed 31 of 32 | MATCH | `…status_bar_apply_census_{parent_4f69524b,merge_25c5c887}.json` |
| Store written only at mount on the idle legs | Answers that wrote the store: merge 1/304 and 1/303 (request id 1 each time), parent 1/263 (id 1); demo legs 3/381 and 0/356 | MATCH. Applying this to the injection runs is an inference: same legs, cascor idle at epoch 76, and the injection JSONs record no store writes | `S/bin/census_props.py` (props == 2 means store plus ack, per shim `:73`, `:102` and dm:4908-4933) |
| "as on Phase 9's demo legs", the parent's bar applied | Both legs: BAR APPLIES, `is_running: True`, phase `candidate`, bar texts Running then Stopped. Phase 9's parent `ce78e0de` wires the bar the same way as `4f69524b` (dm:4107-4126 vs :4035-4054) | MATCH, but these were training pages (Finding 1) | `2026-09-23_f055_f025_allow_arm_demo_drive.json` |
| `USER_MANUAL.md:175`; badge at `:168` | :175 "Fast Updates (1 second): Status indicators…"; :168 "WebSocket Status" sits under ":155 ### Status Indicators"; the manual is the same at the parent | MATCH | `awk`; `cmp` |
| `:588`: a display-mode change waits behind the bound | `if (!acked && now - issuedAt < staleMs) return NU` comes before the `extra` check at :592-593 | MATCH | dm |
| The contract has four rows, only the fourth "during-run"; row 1 names the WS badge | L:185-188 | MATCH | L |
| M-CANDIDATES-07: driven 3/3, FAIL at 16 s, left unfiled as F-004's envelope | L:7562-7573 | MATCH | L |
| F-067 "P2 pending a live drive, though by source … P1"; "Executed, not observed" | L:10207, :10221 | MATCH | L |
| F-071 window of 500 | dm:8045-8047 trims to the display-mode store's `window_size`. The append reads that store as State (dm:4946); it starts at `DEFAULT_SLIDING_WINDOW_SIZE` (mp:642), which is 500 (cc:526) | MATCH | canopy |
| dm:8102; Between Hidden Units | `full_fetch = mode in ("full","hidden_units")`; mp:606 maps the label "Between Hidden Units" to `hidden_units` | MATCH | canopy |
| cc:522 | `WS_LIVENESS_WINDOW_MS = 5000` | MATCH | canopy |
| `settings.py:275` | `demo_update_interval = 1.0`, used at `demo_mode.py:544` | MATCH | canopy `grep` |
| `base_component.py:55`; mp:1075, :1092 | `go.Figure()` with no traces (returned at mp:1600-1603 for an empty store); the extension needs `data.length > 0` | MATCH | canopy |
| The same at `4f69524b` | cc:507/511; dm:7894-7896, :7934; mp:642 identical; base and settings identical | MATCH | canopy |
| Stream live on the demo legs while training | `metrics_live` true in 17/17 and 16/16 readings | MATCH | `…ws_liveness_demo_*.json` |
| Counts: 82/56/1/2/23; 4 open P1; 19 open P2; 069, 070, 071 OPEN P2 | My reader first: 82 ids; 55 FIXED + 1 HEALED; 1 accepted; 2 withdrawn; 23 open. Open P1 are 064, 065, CASCOR-001, CASCOR-002; open P2 are 19. The repo's triage gives the same | MATCH | `S/bin/own_counts.py`; `e2e_finding_triage.py --note S/L7.md` |
| Conditional counts 3/20, 5/18, 4/19 | Arithmetic holds | MATCH | — |
| Round-6 figures or ratings outside a historical record | Only in the rounds 3–6 records (L:12016-17, :12084, :12091-92, :12154, :12217-19, :12231-32, :12244) and round 7's new conditionals (:12284, :12332). None in R | MATCH | `grep` |
| 22 archived r7 probes are the lanes' own | Archiver `--round 7` into `S/rebuild` writes 22 files; prescreen "13 predicted alert(s) in 22 file(s)"; fixer `--round r7` "13 edits in 12 files". Result: 22/22 byte-identical to `2df398ec`. A census of all 249 script files in both lane dirs finds every other file is a juniper-ml or canopy blob or an archiver output | MATCH | `S/bin/lane_census.py` |
| The edits change nothing computed | 11 edited probes run verbatim and fixed on identical inputs: exit codes, stdout, stderr and written files all identical. `r7_a_pair_runs` is static only: its one edit drops `import filecmp`, which nothing references | MATCH | `S/bin/pair_r7.py` → "ALL IDENTICAL" |
| Prescreen on `git diff --name-only 2a69b817 2df398ec` | 230 paths, none deleted, 161 `.py`: "0 predicted alert(s) in 161 file(s)". The instrument can fire: it found 13 on the verbatim probes | MATCH | prescreen |
| R7 (and R5, R6) are verbatim | Each lane's last transcript text equals its report body (13474 and 14514 chars; R5 and R6 likewise) | MATCH | `S/bin/cmp_reports.py` (prints lengths only) |
| Round 7 record: verdicts, attributions, slips, finding 5's handling, 22 files, 13 alerts | Matches R7 | MATCH, except NIT 2 | R7 |
| Corrections to rounds 5's and 6's records | Round 5's "during-run" matches R5:162. R6A 1(a) "6 open P1 and 16 open P2" matches R6:59. R6B findings 1, 3, 4 and 5 match R6:166, :199, :209, :216 | MATCH, except NIT 2 | R5, R6 |
| Archiver docstring for round 6 (R7A NIT 4) | `verbatim_r5/` has 16 files, all with the header | MATCH | `grep -L` |
| "Re-derived by the orchestrator before applying" | No artifact records the orchestrator's re-derivation; every cited fact matches | UNTRACEABLE | — |

**FINDINGS**

1. **MINOR. The bar harm's P1 condition and its owed drive leave out "idle", and the Rating's example is a training page.**
   - **Text:**
     - Header (L:11605) and R:270-271: "though by the source a page where the parent's bar applied, and an interaction made during the hold, would make it P1".
     - Rating (L:11633): "on a page where the parent's bar applied, as on Phase 9's demo legs".
     - Record (L:12280) and the Matrix (L:12331-12332) say the same.
     - Item 28 (L:12436-12437): "a failure injected on a page where the parent's bar applies".
   - **Evidence:**
     - The Rating's own rule (L:11644-11645) rates against the contract where it speaks. Its fourth row covers during-run steady-state polling: "best-effort; no freshness guarantee" (L:188). The Rating's own first harm bullet makes the bar harm P1 only "on an idle page" (L:11634-11638).
     - Phase 9's demo legs were mid-run: the transcript shows `is_running: True` and bar text "Running" on both legs.
     - Phase 12 found no page where the parent's bar applies. The trio legs applied 0 of 118, and the demo legs read `"BAR": "FROZEN"`, round trips median 29.6 s (`2026-10-10_allow_arm_latency_drive.log.txt`).
     - So item 28's drive, run on a training page, cannot rate F-CANOPY-069 P1.
   - **Fix:**
     - Write "an idle page where the parent's bar applied" in the header, Summary, R, the record and the Matrix.
     - In item 28, say the injection must be on an idle page fast enough for the parent's 1 s feeder (for example, a demo leg after its run stops). Phase 9's parent bar applied "Stopped" after the stop.
     - Add this regime to the Summary's "Not verified live" list.
   - **Changes a number/disposition/action?** Yes: an owed action. No count changes.

2. **NIT. The Round 7 record misstates Lane 12-R7A's verdict, and one clause about round 6 overstates.**
   - **Text:** L:12275, "Lane 12-R7A's three MINORs change an owed action".
   - **Evidence:** R7:11 says "One MINOR changes what item 29 asks". Findings 2 and 3 each answer "No" (R7:79, :88).
   - **Second text:** L:12247, "none of them done in round 6". But round 6 did put the live-stream case into F-CANOPY-058's Status (its `edf8984a` line: "with one, it drops the view's history … (F-CANOPY-071; round 6, Lane 12-R6B)").
   - **Fix:** "one of Lane 12-R7A's three MINORs"; and "done in round 6 only in part".
   - **Changes a number/disposition/action?** No.

3. **NIT. The pass left a dangling reference in R.**
   - **Text:** R:272, "which state none of that contract".
   - **Evidence:** The pass removed the only antecedent: `edf8984a`'s R:269-270 read "F-CANOPY-004's during-run freshness row". `grep "F-CANOPY-004\|freshness"` on R at `2df398ec` returns nothing.
   - **Fix:** "none of F-CANOPY-004's freshness contract".
   - **Changes a number/disposition/action?** No.

4. **NIT. The archiver's round-7 "not copied" list is incomplete.** This is the same kind of omission round 7 corrected for round 6 (R7A NIT 4).
   - **Text:** `util/ad-hoc/2026-10-10_archive_phase12_lane_probes.py:57-60` names only `archived_edf/`, `rebuild_verbatim/` and `ev/` among the directories.
   - **Evidence:** It omits Lane 12-R7A's `at_edf/`, `canopy/`, `changed_at_edf/`, `pairs/`, `rebuild/` and `replay/`, and Lane 12-R7B's `canopy/`, `ev/` and `replay_tree/`. All hold only blobs or archiver outputs (`S/bin/dir_census.py`).
   - **Fix:** List them.
   - **Changes a number/disposition/action?** No.

**WHAT YOU COULD NOT CHECK**
- Nothing was driven: neither harm of F-CANOPY-069, nor F-CANOPY-071's refill time.
- **Store writes during the injection runs themselves.** I inferred them from the census runs on the same legs.
- **The owner's intent** on how far rows 1–3 reach (item 3), and M-CANDIDATES-07's run state.
- **The orchestrator's re-derivation.** No artifact records it.
- **`r7_a_pair_runs` was not executed**, because it deletes and rewrites a tree in Lane 12-R7A's directory. That edit is checked statically only.
- **The archived `r7_a_cmp_transcripts` cannot run as written.** Its transcript path no longer exists. I re-pointed it with the same patch in both versions; Lane 12-R7A's transcript shows its own run printed `identical=True`.
- **Also not checked:** dash 4.4.1, and rounds 1–6's passes, which I did not replay.

**SECRETS/PII:**
- **Not done:** I printed, requested or sent no environment variables, tokens, credentials or email fields, and made no `gh` or PyPI call.
- **Git commands used:** `log --format='%h %s'`, `diff`, `diff --stat`, `diff --name-only`, `show <rev>:<path>`, `ls-tree`, `rev-parse`, `cat-file`, `merge-base` and `grep <rev>`. Canopy was read only from its object store.
- **Transcripts:** read only by script, printing lengths and equality.
- **Changed:** nothing in any repo or in any other lane's directory. The worktree status is clean, and `find -newer` over the lane directories is empty.
- **Slip:** the plain shell commands and about 10 read-only inline `python3 -I -B -c` checks ran without `TMPDIR`. Every script had it set.

---

## Lane 12-R8B (analysis review, adversarial, on round 7's corrections)

*agent `a20b0e551a9dfef0d` · round 1 · last-assistant-text (not resumed) · 11117 chars*

**VERDICT: SOUND-WITH-FIXES.** Round 7's pass replays byte for byte and its counts re-derive. Two MAJORs change a disposition and an owed action but no count, so §4 of `JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md` requires round 9.

Short names: **L** is `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md` at `2df398ec`. **R** is `reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md` at `2df398ec`. **R7** is `reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round7.md`. **dm**, **mp** and **cc** are canopy's `dashboard_manager.py`, `metrics_panel.py` and `canopy_constants.py` at `25c5c887` unless stated.

**TABLE**

| Claim | Re-derived | Result | Evidence |
|---|---|---|---|
| The pass replays | `--check`: 25 substitutions (23 in L, 2 in R). The applied files are byte-identical to `2df398ec`. The record's "23 … and 2" matches. | MATCH | `cmp` on both files |
| Counts 82/56/1/2/23; 4 open P1, 19 open P2; 3/20; 5/18; 4/19 | The same | MATCH | repo triage run on L |
| No stale "F-069 P1", "5 open P1 / 18 open P2", "no row reaches" or "long-standing" outside the records | None found. Item 29's "steady-state polling on an idle page, which no row reaches" is correctly qualified. | MATCH | grep of L and R |
| "as F-CANOPY-067 was rated" | F-067 reads "P2 pending a live drive, though by source … would make it P1", "Executed, not observed" (L:10207, :10248). F-069's P1 harms rest on weaker evidence, so P2 follows a fortiori. | MATCH | L |
| "What was measured changed nothing a user would see" | On the idle legs the store was written only at mount, and the parent's bar applied 0 of 118. The merge bar's only changing field is its latency readout (4–8 ms): 19 changes in 150 s, gaps 4.0–23.1 s. A 37 s hold freezes it. | MATCH in substance (NIT 5c) | merge status-bar census JSON |
| Harm 1: "a page where the parent's bar applied … would make it P1" | By the stated rule this is P1 only on an idle page. The example given (Phase 9's demo legs) was training. | MISMATCH | Finding 2 |
| The 16 s row is "limited by no run state"; M-CANDIDATES-07 was driven 3 of 3, scored FAIL, and left unfiled as F-004's envelope | L:185–188 and L:7560–7573 | MATCH | L |
| "one rule … applied both ways" | Read as written, it rates F-070 P1 | MISMATCH | Finding 4 |
| F-071's 500-point window; trim; window reset on rebuild; Between Hidden Units full fetch; 5 s liveness window | cc:526 (cc:511 at the parent); dm:8045–8047; mp:617–642 (user-editable, 10–1000); dm:8102; cc:522 | MATCH | canopy |
| F-071's chart path | `create_empty_plot` has no traces (`src/frontend/base_component.py:55`). The extension needs `data.length > 0` (mp:1075, :1092). The display callback's Inputs include the store (mp:968–972). | MATCH | canopy |
| "about 500 s at the demo stream's 1 s (`settings.py:275`)" | 2.14 and 2.36 frames/s on the training demo legs, so about 210–235 s | MISMATCH | Finding 3 |
| "as it was on the demo legs while they trained" | `metrics_live` true at 17 of 17 and 16 of 16 readings, but only in ~20 s probes with training restarted | MATCH (thin) | R:319–321 |
| "Recorded rather than filed … as round 2 did" | Round 2's rule had a third leg, "nor a regression against the parent", which the pass dropped | MISMATCH | Finding 1 |
| Manual lines `:168`, `:175`, `:176`, `:321`; pacer `:587`/`:588` | As cited | MATCH | canopy |
| 22 archived probes; 13 CodeQL alerts; archiver docstring | 12 + 10 files; 13 entries for `r7` in the fixer's EDITS; docstring corrected | MATCH | `git diff edf8984a 2df398ec` |
| "Lane 12-R7A's three MINORs change an owed action" | R7A says one does (finding 1). Findings 2 and 3 answer "No". | MISMATCH | NIT 5a |

**FINDINGS**

1. **MAJOR. The no-stream model-selection case is left unrated, for a reason that fails the ledger's own rules.**
   - **Text** (L:12300–12304): "The ledger records the pacer's undisclosed, source-only limits in the Status of the finding it fixed, as round 2 did the page whose round trips stay above the bound".
   - **Evidence:**
     - Round 2's rule had three legs: "neither disclosed nor measured nor a regression against the parent" (L:11963–11967). The pass cites two of them.
     - The case runs on F-069's own mechanism: a request whose ack never lands holds the lane for the bound.
       - The rebuild evicts the request in flight, and the rebuilt feeder's initial call is pruned while the pacer answers `no_update` (L:9166–9172).
       - The prune (`dash_renderer.dev.js:3113-3136`) drops a callback only when every Input is a prop its group could update.
       - On the merge the feeder's only Input is the pacer's Output (dm:2681, :4911). On the parent, its Interval Input (`4f69524b` dm:4761) is no callback's Output, so the parent's initial call is never pruned.
       - The pass itself calls the case "canopy#731's own".
     - The pass's new rule applies the 16 s row on any page. F-069's harm 2 treats the same model-selection wait as P1-grade when it follows a failure. This case needs no failure, and on the trio-like legs a request is in flight 3.5–3.7 s of every 4.3–5.4 s cycle (L:11461–11462).
     - canopy#731's own text says this path costs "at most one response". If the drive confirms the case, today the only consequence is item 29's documentation correction, with no rating.
   - **Fix:** fold the case into F-069 as part of harm 2: a request left unacknowledged, by a failure or by the selection's own eviction, holds an interaction past 16 s. Item 28's existing drive decides it. Alternatively, file it P2 pending that drive, or state why the 16 s row does not reach it.
   - **Changes a number/disposition/action?** Yes, a disposition. No count if folded; +1 finding and +1 open P2 if filed.

2. **MAJOR. Harm 1 makes F-069 P1 only on an idle page, but five places drop "idle".**
   - **Text:**
     - The header (L:11605) and the Summary (L:11320–11322): "a page where the parent's bar applied … would make it P1".
     - The record (L:12280) and R:270–271 say the same.
     - Item 28 (L:12436): "a failure injected on a page where the parent's bar applies".
   - **Evidence:**
     - By the stated rule, during a run the contract's steady-state row governs the bar: "best-effort; no freshness guarantee" (L:188). So a hold on a training page breaks nothing documented and is P2 at most. Only an idle page reaches P1, through the manual (L:11633–11638).
     - The example, Phase 9's demo legs, shows the parent's bar APPLIES while `Running` (L:8917–8918).
     - In Phase 12 the parent's demo bar was FROZEN during training (the latency-drive log, 06:41:36).
     - The only idle page in L where the parent's bar applied is Phase 9's deny arm, 2.7 s after the stop (L:8918).
   - **Fix:**
     - Write "an idle page where the parent's bar applies" in all five places.
     - Run item 28's drive on such a page, for example a demo leg after its training stops, with the parent's bar shown applying first.
     - Note that on a training page the bar's hold is P2 at most.
   - **Changes a number/disposition/action?** Yes, an owed action. No count.

3. **MINOR. F-071's refill time is more than twice too long, and "transient" contradicts F-067.**
   - **Text:** "about 500 s at the demo stream's 1 s (`settings.py:275`)" (L:11718–11719); "transient, since the window refills itself" (L:11723).
   - **Evidence:**
     - The demo emits one metrics frame per epoch increment (`demo_mode.py:1565`, `:1629`).
     - On the training demo legs (06:36–06:41), the latency-drive JSON's samples go 826→1018 and 839→1051 in 89.8 s: 2.14 and 2.36 frames/s, about 7.6/s in output phases. So 500 frames take about 210–235 s.
     - Output phases emit every 50 of 1000 steps whatever the time (`demo_mode.py:1397-1400`, `:1533-1536`; cc:236–237). The 1 s is only the time fallback.
     - `settings.py:275` is not applied: the demo backend hard-codes `update_interval=1.0` (`src/backend/__init__.py:85`, `:115`; `demo_mode.py:544`). This is the ledger's own D-10.
     - F-067 called the same Sliding Window bound ("until a 5 s gap … or 500 newer rows") "Not bounded to a few seconds", which by its rule predicts P1 (L:10276–10282).
     - Lane 12-R7B's unchecked item is also missing from "cannot support": if the display callback is starved during a run, the charts stay without traces.
   - **Fix:**
     - Replace the figure with "about 3.5–4 min on the demo legs" and cite `src/backend/__init__.py`.
     - Base P2 on "only missing, never wrong values" rather than "transient", or rate it as F-067 was.
     - Add the display-callback limit to "cannot support".
   - **Changes a number/disposition/action?** Yes, a number. No count.

4. **MINOR. The "one rule" leaves out plan §11, and as written it would rate F-070 P1.**
   - **Text:** "against canopy's manual where the contract is silent" (L:11644–11645); "one rule … applied both ways" (L:12286).
   - **Evidence:**
     - F-070's idle-page bar applied about every 4.8 s against the manual's 1 s (L:11680–11682), and the contract is silent there. The rule as written therefore makes F-070 P1.
     - F-070 is P2 only because §11's "unless the code behaviour is itself wrong" applies (plan :699–701; L:11695–11700).
     - Harm 1's idle-page P1 needs that exception, and F-069's Rating does not cite it. Lane 12-R7B's finding 1 raised this.
   - **Fix:** add "for a behaviour the code got wrong (§11's exception: slower than the code it replaced); otherwise a manual that differs from the code is drift".
   - **Changes a number/disposition/action?** No (wording that a literal reader would act on).

5. **NIT.**
   - (a) L:12275's "three MINORs change an owed action": only Lane 12-R7A's finding 1 does.
   - (b) The Summary's F-071 bullet (L:11342–11345) omits Between Hidden Units and credits round 6 only.
   - (c) L:11629's "changed nothing a user would see": the record's "nothing worse" is the accurate form, since the latency readout freezes for about 37 s.
   - **Changes a number/disposition/action?** No.

**WHAT YOU COULD NOT CHECK**
- **Nothing was driven.**
- **The parent's no-stream recovery.** Its initial call is not pruned, but the forced eviction can start an F-058 chain, so "slower than the parent" is likely rather than shown. Finding 1 rests on parity with the 16 s rule, not on that comparison.
- **Whether an idle page where the parent's bar applies can be produced on this host.**
- **The frame rate's spread.** The 2.1–2.4 frames/s comes from one 90 s window per leg, measured under concurrent load.
- **Also not checked:** the owner's intent (item 3), dash 4.4.1, and rounds 1–6's passes, which I did not replay.

**SECRETS/PII:** I printed, requested and sent no environment variables, tokens, credentials or email fields, and made no gh or PyPI calls. Git use was limited to `log --format='%h %s'`, `diff --stat`, `diff -- <paths>`, `show <rev>:<path>`, `ls-tree`, `cat-file -t` and canopy `grep <rev>`. I wrote only under `…/scratchpad/lane12R8B.h5n4yT`. Slip: plain git, grep and sed shells ran without `TMPDIR`; every Python script had it set.

---

<!-- markdownlint-disable -->

# Phase 12 ledger validation, round 6 — validator reports (verbatim)

Round 6 of the consensus review of the canopy E2E ledger's Phase 12 (notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md), on the frozen 3e755469 (round 5's pass applied to 7942895d), 2026-10-10. Two lanes, briefed on round 5's corrections only, from reports/e2e-canopy-2026-09-02/drafts/lane12R6{A,B}_phase12_ledger_brief.md. Each report below is the lane's final message, verbatim (each lane ran once, so the archiver's round-1 mode applies). The orchestrator's dispositions are in the ledger's Phase 12 Consensus record; the correction pass is util/ad-hoc/2026-10-10_phase12_ledger_round6_corrections.py.

## Lane 12-R6A (measurement re-creation, on round 5's corrections)

*agent `aad28568b8c1e87e2` · round 1 · last-assistant-text (not resumed) · 12336 chars*

**VERDICT: SOUND-WITH-FIXES.** Round 5's pass replays byte for byte. Every figure, line, quote and count it added re-derives, and the archived probes rebuild exactly. One MAJOR remains, and the brief asked me to rule on it directly. The contract's steady-state row, by its own words, covers only "during-run" surfaces, yet the pass applies it to idle pages and makes P2 the default. That P2 rating has no support in the evidence, and if the fix is taken it moves the counts. So §4 of the consensus procedure requires round 7.

Short names:
- **S** is `…/scratchpad/lane12R6A.EYWGbA`.
- **L** is the ledger, `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`, at `3e755469`.
- **R** is the evidence README, `reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md`, at `3e755469`.
- **R5** is the round-5 reports file, `reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round5.md`.
- **dm** is canopy's `dashboard_manager.py` at `25c5c887`.

**TABLE**

| Claim | Re-derived | Result | Evidence |
|---|---|---|---|
| Replay of the pass on `7942895d`'s two files | `--check`: "all 22 substitutions match once, in order (20 in the ledger, 2 in the README)". The applied files are identical to `3e755469`'s: L sha256 `0b01e417…` (1,028,830 B), R `8cb50966…` (29,812 B). The record's "20 … and 2" matches. | MATCH | `S/scripts/replay_driver.py` |
| F-CANOPY-004's owner disposition and contract table | L:174–192. L:182: "The contract, as it must be stated in user-facing docs and in any row that asserts freshness". Rows: clientside "immediate"; interaction-triggered "≤ 16 s"; fresh-session "≤ 40 s". L:188: "during-run steady-state polling surfaces \| best-effort; **no freshness guarantee**". | MATCH | L |
| The acceptance in Phase 2 | L:6030–6035 and L:6079–6084: "F-004 is now ACCEPTED … during-run steady-state best-effort". | MATCH | L |
| The steady-state row applied to F-CANOPY-053 (Phase 7) | L:7483–7486: "That row governs *refresh*. F-053 falls under the contract's scope limit instead". The row was stated there; F-053's P1 came from the scope limit. | MATCH | L |
| Item 3 | Phase 7 item 5 (L:7860–7861): "Owner: re-evaluate F-CANOPY-004's contract … idle L is p50 5 s". Phase 8 item 4 (L:8482). Phase 9 item 3 (L:9753). The Phase 10 and 11 lists change nothing about item 3 (grep). | MATCH | L |
| **Does the row's wording cover idle pages?** | **No.** The row reads "during-run". F-069's injections and F-070's status-bar census ran only on `:8052` and `:8053`, the trio's legs, with cascor idle (R's timeline). L:12145 itself lists this under "cannot support". | → Finding 1 | L; R |
| Census answers that wrote the store | My reader of the raw `req` records: 1 of 304 (run 1), 1 of 303 (run 2) and 3 of 381 (demo, requests 1, 342 and 344) on the merge; 1 of 263 (control) and 0 of 356 (demo) on the parent. The fourth field is `Object.keys(executionResult.data).length` (shim `:73`, `:102`). The repo's `r5_b_census_props.py` gives the same. | MATCH | `S/scripts/census_store_writes.py` |
| Status bar | Merge: 32 watched, 31 executed in 150.0 s (one every 4.84 s), APPLIES. Parent: 118 watched, 0 executed, NEVER-APPLIES. | MATCH | the two status-bar census JSONs |
| Demo full-view cycles and refetch periods | Request cycles 1.85 s and 2.45 s; full refetch every 9.5 s and 13.4 s (R's table). | MATCH | R:279–284 |
| canopy at `25c5c887` | dm `:8107-8108` skips the REST fetch when `ws_live and not full_fetch`. `:4943-4952` is the append callback. `:4597-4610` drains on `fast-update-interval` (1000 ms). `:8035-8041` and `:8084-8085` are the full view's opt-out and "non-real-time". `:575` and `:588-595` are the pacer. `:8171-8172` suppresses an identical fetch. `metrics_panel.py:751` is `data=[]`. `canopy_constants.py:526` is `DEFAULT_SLIDING_WINDOW_SIZE = 500`. `main.py:4180-4183` is the same-backend return; `:4185-4190` is the 409 during training. The parent has the same skip (`:7939`) and append (`:4794-4799`). Renderer `js:6983-6994` collects the rebuilt pacer by its input with no `prevent_initial_call` check. | MATCH | `git -C canopy show` |
| The manual | At `25c5c887`: `:173` heading, `:175`, `:176`, `:321`. Unchanged by canopy#731 (`git diff --stat 4f69524b 25c5c887` is empty). At v0.8.1: `:171`, **`:172`**, `:276`. | MATCH, NIT 4 | same |
| No canopy doc states the contract | `git grep -i` at `25c5c887`, over `docs` and the root `README.md` / `AGENTS.md`, for freshness, best-effort, fresh-session, interaction-triggered, ≤16 and ≤40: only lockfile-freshness hits and unrelated best-effort hits. | MATCH | grep |
| Phase 1's 2.51 s fast tick | L:5186, Phase 1 segment 15. | MATCH | L |
| Counts | `e2e_finding_triage.py`: 81 / 56 / 1 / 2 / 22. 4 open P1 (F-CANOPY-064, F-CANOPY-065, F-CASCOR-001, F-CASCOR-002) and 18 open P2, F-CANOPY-069 and -070 among them. My own reader (last status word; first P-token in the last parenthetical) gives the same. The conditional counts 3/19, 6/16 and 5/17 add up. No round-4 figure survives outside the round 3 and 4 records (L:11966–7, L:12034–43). The triage's case-insensitive ACCEPTED test is not tripped: "accepted" sits 327 and 556 characters from the end of the two headers, outside its 170-character window. | MATCH | triage; `S/scripts/own_counts.py` |
| 16 archived probes and their CodeQL edits | The archiver's `--round 5` logic, run into S, gives 16 files. The prescreen on these verbatim copies: "3 predicted alert(s) in 16 file(s)". `--round r5`: "3 edits in 3 files". All 16 are byte-identical to `3e755469`. Every other script in the lanes' directories is a blob in this repo's object store, except six re-pointed or verbatim copies of round-4 probes. | MATCH | `S/scripts/cmp_archive.py`, `S/scripts/lane_file_census.py` |
| The edits leave what each probe computes unchanged | Verbatim and fixed runs on the same inputs, for `r5_a_cadence`, `r5_b_peek_census` and `r5_b_extract` (including its 9 written files): exit code, stdout, stderr and files are identical. | MATCH | `S/scripts/pair_runs.py` |
| Prescreen on `git diff --name-only 2a69b817 3e755469` | 125 `.py` files, none deleted: "0 predicted alert(s) in 125 file(s)". The instrument can fire: it found 3 on the verbatim probes. | MATCH | `S/scripts/prescreen_changed.py` |
| The Round 5 record against R5 | Both verdicts SOUND-WITH-FIXES. R5A: 2 MINORs and 4 NITs. R5B: 2 MAJORs, 4 MINORs and 2 NITs. Every finding is attributed to the lane that raised it. The slips match. 16 files and 3 alerts. Declared report lengths 13329 and 14763 equal the measured ones. "No round … had cited" the contract: rounds 1–4's reports never mention F-CANOPY-004 or freshness. | MATCH, except Finding 3 | `S/at3e/r1–r5.md` |
| Round 5's corrections to rounds 3's and 4's records | R2A cited dm `:494-498`, `:2893-2900` and `:4930-4933`, and no renderer line (round 2's reports `:59-62`). R4B's finding 1 (first fix) and finding 2 were taken as offered (round 4's reports `:143`, `:155`). Item 26 sweeps open findings. Item 29 now cites `:173-176`. ("re-rated both findings" has an ambiguous referent; that is style.) | MATCH | rounds 2 and 4 reports |

**FINDINGS**

1. **MAJOR. The default P2 for F-CANOPY-069 and -070 rests on a row whose words do not reach where either was measured.**
   - **Text:**
     - F-069's Rating (L:11618–11628): "Rating: P2, under F-CANOPY-004's freshness contract … The row reads "during-run", and these measurements were on idle legs; if the owner's open re-evaluation … leaves idle pages to the manual, this is P1".
     - F-070's Rating: "P1 if item 3's re-evaluation … leaves idle pages to the manual".
     - The counts: "4 open P1 and 18 open P2".
   - **Evidence:**
     - The only row cited is "during-run" (L:188), and F-CANOPY-004 itself is about lag "during a live run". There is no idle row.
     - Both findings were measured only on idle legs.
     - The ledger counts the manual without a ruling: L:11282, "canopy's manual, which §6.3 already counts".
     - The ledger's own record says the evidence cannot support "whether F-CANOPY-004's "during-run" row covers idle pages" (L:12145).
     - Where an owner question is pending, the ledger counts the higher rating: F-CANOPY-065 and F-068 read "P1 if …, else P2" and are counted P1.
     - R5B named the opposite reading as its alternative (R5 `:173`) and listed the owner's intent as something it could not check.
   - **Fix:**
     - (a) Rate both P1 pending item 3, giving 6 open P1 and 16 open P2, and P2 if the owner extends the row to idle pages. This matches how F-065 and F-068 are treated.
     - (b) At minimum, state that P2 extends the row beyond its "during-run" wording, record it as the reconciler's interpretation and as dissent (§5.3), and resolve the contradiction with L:12145.
   - **Changes a number, disposition or action?** Yes under (a).

2. **MINOR. The paraphrases drop "during-run", so the contract reads as disclaiming every cadence.**
   - **Text:**
     - F-070's header and the Summary (L:11338): the contract "makes them no freshness guarantee".
     - Item 29 (L:12269–12272): "gives them none; stating the contract there fixes F-CANOPY-070 and needs no measurement".
     - R:269–270: "which that contract disclaims", and F-069 "(OPEN; P2 under F-CANOPY-004's freshness contract)" with no P1 condition.
   - **Evidence:** L:188. Item 29's correction ("in place of its fixed cadences"; item 29 is not tied to item 3) would remove the manual's idle-page 1 s cadence, which the contract does not disclaim. That closes F-070 by documentation before the owner rules on idle pages.
   - **Fix:**
     - Write "during-run steady-state polling surfaces" in each paraphrase.
     - Make item 29's manual correction wait on item 3 for idle pages.
     - Restore the P1 condition in R.
   - **Changes a number, disposition or action?** Yes, the content of an owed action; no count.

3. **MINOR. The record misreports R5B's finding 1.**
   - **Text:** "Its finding 1 offered rating both P2 under the contract, or putting the idle-page question beside item 3; the pass does both" (L:12129–12131).
   - **Evidence:** R5B wrote "Alternatively, argue that the contract's "during-run" row leaves idle pages to the manual, and put that narrower question beside item 3" (R5 `:173`). The two options set opposite defaults for idle pages, and the pass did not take the argument.
   - **Fix:** Quote the alternative in full and say it was not taken, and why.
   - **Changes a number, disposition or action?** No.

4. **NIT. A misaligned 0.8.1 reference in F-070.**
   - **Text:** "the same text in 0.8.1 at `:171` and `:276`" (L:11647) now precedes three cites, `:175`, `:176` and `:321`.
   - **Evidence:** At v0.8.1 the Slow Updates line is `:172`.
   - **Fix:** "`:171-172` and `:276`".
   - **Changes a number, disposition or action?** No.

**WHAT YOU COULD NOT CHECK**
- **The owner's intent:** whether the "during-run" row was meant to cover idle pages. That is the owner's question (item 3).
- **Nothing was driven.** The model-selection and stream-fed readings come from source only. Of the renderer I read only `js:6960-6998`; I did not re-read `:3027` or `:3113-3136`, or dash 4.4.1.
- **The reports' faithfulness:** whether R5's reports are the agents' actual final messages. Only their declared lengths match.
- **Unarchived lane code:** any inline code the round-5 lanes ran without leaving it in their directories.
- **Earlier passes:** I did not replay rounds 1–4.

**SECRETS/PII:**
- **Not done:** I printed no environment variables, tokens or credentials, requested no email field, made no `gh` or PyPI call, and never ran a `git show` without a path.
- **Git commands used:** `log --format='%h %s'`, `status --short`, `diff`, `diff --stat`, `diff --name-only`, `show <rev>:<path>`, `ls-tree`, `cat-file`, `tag -l`, `rev-parse --short` and `grep <rev>`.
- **Changed:** nothing in any repo. The worktree status is unchanged.
- **Slip:** I did not export `TMPDIR` in my plain shells (the git reads above, sed, awk, grep, ls, find, mkdir and cp) or in five inline `python3 -c` checks. Every script run had it set.
- **Order slip:** I ran the repo's triage before my own counts reader, the reverse of the brief's order.
- **Interpreter flags:** the CodeQL fixer ran with `-B` but without `-I`, because it needs pyflakes.

---

## Lane 12-R6B (analysis review, adversarial, on round 5's corrections)

*agent `abfa38405432caeec` · round 1 · last-assistant-text (not resumed) · 15679 chars*

**VERDICT: SOUND-WITH-FIXES, but not as round 5 left it.** The pass replays byte for byte, and every count, census figure and line it cites re-derives. Its three central changes do not hold:
- **The P2 default.** It rests on the freshness contract's "during-run" row, but both findings were measured only on idle legs, and the ledger's own rules then count P1.
- **The new "breaks no behaviour the contract documents" claim** is contradicted by the contract's 16 s interaction row and by F-CANOPY-069's own reading of the source.
- **The live-stream model-selection reading** contradicts F-CANOPY-058's Status and the round-5 record. It is not owed in a form that tests it, and nothing files it.

That is three MAJORs, two MINORs and one NIT bundle, so §4 of `JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md` requires round 7.

Key to the short names:
- **L** is `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md` and **R** is `reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md`, both at `3e755469`.
- **R5** is `reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round5.md`.
- **P** is `notes/JUNIPER_2026-08-08_JUNIPER-CANOPY_E2E-FRONTEND-VALIDATION-PLAN.md`.
- **dm**, **mp** and **cc** are canopy's `dashboard_manager.py`, `metrics_panel.py` and `canopy_constants.py`; **UM** is canopy's `docs/USER_MANUAL.md`. All are at `25c5c887` unless another commit is given.
- **js** is dash 4.2.0's `dash_renderer.dev.js`.

**TABLE**

| Claim | Re-derived | Result | Evidence |
|---|---|---|---|
| Pass replays on `7942895d`; "20 substitutions in the ledger and 2 in the evidence README" | 22 match once, in order (20 + 2); both outputs byte-identical to `3e755469` | MATCH | replay of copies in scratch |
| 81 / 56 / 1 / 2 / 22; 4 open P1, 18 open P2; conditional 3/19, 6/16, 5/17 | Same, and the arithmetic holds. The triage counts the first severity token in a header | MATCH (the default is finding 1) | `e2e_finding_triage.py` (`_PRI_RE`) on L |
| "1 of 304 and 1 of 303 … 1 of 263"; record's "3 of 381", "0 of 356" | Answers that carried the store: merge trio 1/304 and 1/303 (request 1, the mount, props=2); parent trio 1/263; merge demo 3/381; parent demo 0/356 | MATCH | 5 census transcripts; shim `:73`, `:102` |
| Status bar 31 of 32 in 150 s (~4.8 s); parent 0 of 118 | 31/32 executed in 150.0 s; 0/118 | MATCH | both status-bar census JSONs |
| Demo full-view cycles 1.85 s / 2.45 s; store every 9.5 s / 13.4 s | 1,845.0 / 2,454.9 ms; refetch medians 9.5 / 13.4 s | MATCH | full-mode cadence JSONs |
| "No canopy doc at `25c5c887` states it"; "in none of canopy's" | `git grep` of docs/, notes/, README, AGENTS and CHANGELOG for freshness, best-effort, fresh-session, interaction-triggered, PERF-004, steady-state, F-CANOPY-004 and 16 s/40 s: no statement of the contract | MATCH | canopy object store |
| "which no round of this phase's review had cited" | 0 hits in the round 1–4 reports, their 11 briefs, and Phase 12 at `7942895d` | MATCH | grep |
| Live-stream refill "on either commit" | At `4f69524b`: the same rebuild callback, mp `:751` `data=[]`, mp `:642` window default, the REST skip (dm `:7939`), the append (dm `:7895`); `main.py` byte-identical | MATCH | canopy at both commits |
| dm `:8107-8108`, `:4943-4952`, `:4597-4610`, `:575`, `:588-595`, `:8035-8041`, `:8084-8085`; cc `:526` = 500 | As cited | MATCH | canopy |
| "the rebuilt pacer asks at once" | The pacer's output is outside the chunk, so it is collected by its input with no `prevent_initial_call` check (js `:6983-6995`) | MATCH | js; dm |
| 16 round-5 probes; 3 CodeQL alerts | Prescreen on the lanes' originals: 3 in 16; on the archived copies: 0 in 16 | MATCH | prescreen |
| Phase 1's 2.51 s tick; Lane 12-R2A "citing no renderer line" | L:5181-5190 (during a run); the R2A section has no renderer cite | MATCH | L; round-2 report :58-62 |
| "so the row governs it" for idle-leg measurements | The row is "during-run" (L:188); every injection ran on `:8052` and `:8053`, which were idle | MISMATCH | finding 1 |
| "a late refresh breaks no behaviour the contract documents" | The contract's row for click/select/toggle is ≤ 16 s (L:186), and by F-CANOPY-069's own source reading those renders wait out a bound of 30 s or more | MISMATCH | finding 2 |
| "With nothing unacknowledged, a selection costs about one round trip, as canopy says" | Holds only without a live stream | MISMATCH | finding 3 |
| Record: the live-stream reading went to F-CANOPY-069, F-CANOPY-058's Status, the Summary, items 28 and 29 and R | Only the cost section and item 28 carry it | MISMATCH | finding 3 |
| Record: Lane 12-R5B's finding 1 offered "putting the idle-page question beside item 3; the pass does both" | Its alternative was to "argue that the contract's 'during-run' row leaves idle pages to the manual" (R5 :173) | MISMATCH | finding 1 |
| F-CANOPY-070 title: the contract makes the manual's 1 s surfaces "no freshness guarantee" | The contract lists the WS badge as clientside, "immediate" (L:185) | MISMATCH | finding 5 |
| Item 27's preconditions and fallback | Present (L:12242-12245) | MATCH | L |

**FINDINGS**

**1. MAJOR. The P2 default and the counts rest on a "during-run" row that reaches none of the measurements.**
- **Text:**
  - F-CANOPY-069's Rating (L:11622-11628): "so the row governs it … The row reads 'during-run', and these measurements were on idle legs; if the owner's open re-evaluation … leaves idle pages to the manual, this is P1".
  - Also the Counts (L:11355-11357, :12156-12162), item 3 (L:12185-12189), item 15 (L:12232-12234) and R:269-270.
- **The row's text:** the row is "during-run steady-state polling surfaces" (L:188). Both injection runs used `:8052` and `:8053`, the trio's idle legs, with the bar at "Completed — early stopped", epoch 76.
- **The pass removed the half its own premise needed:**
  - Lane 12-R5B's finding 1 leaned on "F-070's training-leg half is during a run" (R5 :166).
  - The same pass narrowed F-CANOPY-070 to the idle legs, as Lane 12-R5A's finding 1 and Lane 12-R5B's finding 2 asked.
  - So no measured instance of either finding is now during a run.
- **No idle-page precedent:** the row's only prior use, F-CANOPY-053 (L:7483-7486), quoted it as "during-run". That finding was framed "through a live candidate phase" and rated on the scope limit.
- **The ledger's own rules:**
  - The manual counts with no ruling (L:11250, :11282).
  - Open owner questions are counted at their P1 branch: Phase 11 counted F-CANOPY-065 and -068 at P1 "as the triage counts them" (L:11226).
  - The triage counts the first-named rating, and round 5 named P2 first.
- **The record:** it misstates Lane 12-R5B's alternative, which reverses the default (L:12129-12130).
- **Fix:**
  - Rate F-CANOPY-069 "P1 on the manual, which the during-run row does not reach on the idle legs measured; P2 if item 3 extends that row to idle pages". With finding 4 taken, that gives 5 open P1 and 17 open P2 (4 and 18 with F-CANOPY-065 P2, or 6 and 16 if F-CANOPY-070's P1 branch is kept and counted the same way).
  - Alternatively, give a ground for P2 that reaches idle pages and drop the P1 branch.
  - Put "during-run" back wherever the row is restated: L:11621, F-CANOPY-070's title, L:11337-11339, item 29 (L:12270-12271), L:12099 and R:270.
  - Give R:269-270 the conditional, and correct the record.
- **Changes a number, disposition or action?** Yes: the counts.

**2. MAJOR. "A late refresh breaks no behaviour the contract documents" is false by the pass's own reading.**
- **Text:** L:11622-11624.
- **The contract's interaction row:** it gives interaction-triggered renders (click, select, toggle) 16 s at most (L:186), with no run-state limit.
- **F-CANOPY-069's own source reading:** a display-mode change "waits behind the bound" (L:11611, pacer `:588`), and a model selection leaves the view empty until the bound (L:11613-11616). The bound is 30–120 s.
- **The ledger's precedent:** a breach of the 16 s row was "recorded for the owner's re-evaluation … and not filed separately" (M-CANDIDATES-07, L:7561-7573).
- **The yardstick:** §6.3 measures against documented behaviour, which the ledger reads from canopy's docs (L:11282). The contract is in none of them.
- **Nothing owes the measurement:** no item owes a timed display-mode change during a hold. Item 25 scores evictions in mid-request, and item 28 gives no 16 s yardstick.
- **Fix:**
  - Strike the sentence.
  - Record, from the source, that F-CANOPY-069 reaches the 16 s interaction row, and put that beside item 3.
  - Owe a drive, timed from the interaction against 16 s, of a display-mode change (with a history longer than the window) and of a model selection during a hold after a failure (item 28).
- **Changes a number, disposition or action?** Yes: an owed action.

**3. MAJOR. The live-stream model-selection reading contradicts other text, is owed in the wrong scope, and is filed nowhere.**
- **Text:**
  - F-CANOPY-058's Status (L:9173-9174): "With nothing unacknowledged, a selection costs about one round trip, as canopy says". It carries no "by the source".
  - The record says the same (L:12112-12116).
  - Item 28 scopes the case to a selection "made while a metrics request is unacknowledged" (L:12250-12254).
  - Item 29 omits it (L:12275-12277).
- **Re-derived from the source:**
  - `ws-liveness-store` and `ws-metrics-buffer` sit outside the tab container (dm `:2149`, `:2161`), so the stream's live flag survives the rebuild.
  - The rebuilt store is `data=[]` (mp `:751`) in window mode (mp `:642`).
  - The REST fetch answers `no_update` for every request while the stream is live (dm `:8107-8108`; `:7939` at `4f69524b`).
  - The stream's append writes an empty list plus the new frames (dm `:8039-8047`).
- **What that means:** any successful selection on a live page drops the earlier history until the stream goes stale. That holds with or without an unacknowledged request, and on both commits, so it is not a pacer regime.
- **Where the reading went:** only the cost section and item 28 carry it. Lane 12-R5A's finding 2 asked for it in F-CANOPY-058's Status and item 29 (R5 :64).
- **Precedent for filing:** the ledger files user-visible losses read from the source as P2 pending a drive (F-CANOPY-067, L:10206).
- **Fix:**
  - Qualify F-CANOPY-058's sentence and the record with "without a live metrics stream".
  - State the loss, unscoped, wherever the limit is stated.
  - Owe a drive of a selection with nothing unacknowledged on a training page, on both commits.
  - File the loss as P2 pending that drive, or record why not.
  - Correct the record's list of where the reading went.
- **Changes a number, disposition or action?** Yes: an owed action, and a count if the loss is filed.

**4. MINOR. F-CANOPY-070's P1 branch is not a rating of what it records.**
- **Text:** "P2, drift … P1 if item 3's re-evaluation … leaves idle pages to the manual, where the measured bar falls short of its 1 s" (L:11672-11674). Also its "Fixed when" line (L:11675) and item 29's "needs no measurement" (L:12271-12272).
- **It is drift:** its own ground and its fix are a manual correction. P §11 rates drift P2 "unless it would mislead an operator into a destructive action" (P:699-702), and that is the path D-1 to D-12 took (L:6011-6016). Lane 12-R5B said the same (R5 :168).
- **Its other text assumes P2:** in the P1 branch the shortfall becomes a behaviour, the bar's ~4.8 s cadence. The manual then could not "state the contract in place of its fixed cadences" for idle pages without measuring them, so the "Fixed when" line and item 29 hold only in the P2 branch.
- **Fix:** rate F-CANOPY-070 P2 with no P1 branch. Carry any idle shortfall as a behaviour, with F-CANOPY-069 (finding 1), and make item 29's "needs no measurement" conditional on item 3.
- **Changes a number, disposition or action?** Yes: the conditional counts, which become 5/17 instead of 6/16.

**5. MINOR. The contract does not disclaim every surface F-CANOPY-070 says it does.**
- **Text:** the title (L:11645), the Summary (L:11337-11339), item 29's "gives them none" (L:12271) and R:270's "which that contract disclaims".
- **The WS badge:** the manual's status indicators include the WebSocket status (UM `:168`). That is the badge the contract lists as clientside, "immediate" (L:185), drawn clientside every fast tick (dm `:4685-4695`, `:4732-4738`).
- **The charts:** during training they are extended by a clientside `Plotly.extendTraces` callback on each drained buffer (mp `:1004-1142`). F-CANOPY-070's account of the window view cites only the store's path.
- **Dropped:** Lane 12-R5B's finding 2 raised the badge, and the record is silent on it.
- **Fix:** limit the claim to the server-fed surfaces during a run (the bar and the store). Name the clientside paths under the contract's "immediate" row, have item 29 state the whole contract table, and have item 28 read the charts' clientside path as well as the store.
- **Changes a number, disposition or action?** No count; an item's wording.

**6. NIT (six small points; none changes a number).**
- (a) **Scope limit.** F-CANOPY-070's "never on the parent" describes a bar that never applies. The contract's scope limit excludes that case (L:190-193); it is F-CANOPY-055's, which 0.8.1 still ships, not a cadence shortfall.
- (b) **A missing line.** L:11647 gives the 0.8.1 lines `:171` and `:276` for three quoted lines; Slow Updates is at `v0.8.1:172`.
- (c) **The Summary's rating.** The Summary's F-CANOPY-070 bullet (L:11336) lacks the P1 branch that its header and the counts give.
- (d) **An old scope.** F-CANOPY-058's Status keeps "during a fetch" (L:9168), where every other place now says "while a metrics request is unacknowledged".
- (e) **Item 29's reach.** Item 3's "item 29 owes" (L:12188) covers only UM `:173-176` and `:321`. The "<100ms latency" claims at UM `:39` and `:1445`, and at `docs/demo/DEMO_MODE_QUICK_START.md:59`, remain.
- (f) **The Slow Updates check.** Lane 12-R5A's NIT 4 asked to owe it explicitly. The record lists the change as wording, not as a fix taken in another form, and in item 3's P1 branch nothing owes the check.

**WHAT YOU COULD NOT CHECK**
- **Nothing was driven.** Every model-selection, live-stream, clientside and interaction-row statement comes from the source. I read js `:6960-6998` myself. The prune at `:3113-3136` and the eviction at `:3027` I took from rounds 3 to 5.
- **The owner's intent:** whether the owner meant the "during-run" row, or the 16 s row, to reach these cases (item 3).
- **The fast tick during a run in Phase 12,** which sets the clientside chart path's real cadence. Phase 1 measured 2.51 s, and nothing has measured it since.
- **dash 4.4.1.**
- **The round-5 reports:** whether they are the agents' verbatim final messages.

**SECRETS/PII:**
- **Not done:** I printed, requested or sent no secrets, tokens, credentials or email fields, and made no PyPI or GitHub API calls.
- **Git commands used:** `log --format='%h %s'`, `diff --stat`, `diff <a> <b> -- <paths>`, `ls-tree --name-only`, and, from scripts, `show <rev>:<path>`, `rev-parse --verify` and `grep <rev>`. Canopy was read only from its object store, and juniper-ml only through the worktree.
- **`TMPDIR`:** exported in every shell after the `mktemp` that created the directory.
- **Writes:** only under `/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/afdd6855-d0bf-4031-ba5a-00221554bed6/scratchpad/lane12R6B.kagHIq`.
- **Other lanes' scratch:** I read Lane 12-R5A's and Lane 12-R5B's directories without changing them.
- **Changed:** nothing in any repo. No slips.

---

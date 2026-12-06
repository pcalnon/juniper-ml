<!-- markdownlint-disable -->

# Phase 12 ledger validation, round 7 — validator reports (verbatim)

Round 7 of the consensus review of the canopy E2E ledger's Phase 12 (notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md), on the frozen edf8984a (round 6's pass applied to 3e755469), 2026-10-10. Two lanes, briefed on round 6's corrections only, from reports/e2e-canopy-2026-09-02/drafts/lane12R7{A,B}_phase12_ledger_brief.md. Each report below is the lane's final message, verbatim (each lane ran once, so the archiver's round-1 mode applies). The orchestrator's dispositions are in the ledger's Phase 12 Consensus record; the correction pass is util/ad-hoc/2026-10-10_phase12_ledger_round7_corrections.py.

## Lane 12-R7A (measurement re-creation, on round 6's corrections)

*agent `a18b00d263e6c99f7` · round 1 · last-assistant-text (not resumed) · 13474 chars*

**VERDICT: SOUND-WITH-FIXES.** Round 6's pass replays byte for byte, and the counts are right: 82 findings, 23 open, 5 open P1, 18 open P2. F-CANOPY-071's path holds on both commits, and so does its central claim that the charts keep only the points after the selection. The archived probes rebuild exactly and the prescreen reports nothing on the changed files. I found three MINOR problems and one NIT. One MINOR changes what item 29 asks canopy's manual to say (an owed action), so round 7's termination test is not yet met.

Short names, all at `edf8984a` unless stated:
- **L** is `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`.
- **README** is `reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md`.
- **R6** is `reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round6.md`; **R5** is the matching round-5 file.
- **dm** and **mp** are canopy's `src/frontend/dashboard_manager.py` and `src/frontend/components/metrics_panel.py`, at `25c5c887` unless stated.
- **js** is dash 4.2.0's `dash_renderer.dev.js`.
- **S** is my scratch directory, `/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/afdd6855-d0bf-4031-ba5a-00221554bed6/scratchpad/lane12R7A.5JjGiQ`.

**TABLE**

| Claim | Re-derived | Result | Evidence |
|---|---|---|---|
| Replay of the pass on `3e755469`'s two files | `--check`: "all 19 substitutions match once, in order (18 in the ledger, 1 in the README)". The applied files are identical to `edf8984a`'s (ledger sha256 `06374795…`, README `36c531c3…`). | MATCH | `cmp` exit 0 on both |
| The record's "18 substitutions in the ledger and 1 in the evidence README" (L:12227) | 18 and 1 | MATCH | `--check` |
| Counts: 82 / 56 / 1 / 2 / 23; 5 open P1; 18 open P2 | My reader first (`S/bin/own_counts.py`): 82 ids; 55 FIXED + 1 HEALED; 1 ACCEPTED; 2 WITHDRAWN; 23 OPEN. Open P1 are F-CASCOR-001, F-CASCOR-002, F-CANOPY-064, -065 and -069. Open P2 are 17 plus F-CANOPY-051 ("P2/P3"). The repo's triage then gives the same, with F-CANOPY-069 OPEN P1 and -070 and -071 OPEN P2. | MATCH | both runs |
| Conditional counts: 4 and 19; 3 and 20 | The arithmetic holds | MATCH | — |
| Disposition tokens near the end of the new headers | F-070's "accepted" sits 518 characters from its header's end, outside the triage's 170-character window | MATCH | measured |
| Round-5 figures or ratings outside a historical record | None. "81 findings", "22 open", "4 open P1", "6 open P1", "16 open P2" and "P2 under" appear only in the round 3–5 records (L:12002, :12076-12077, :12133-12139) and Phase 9–11 history. The README has no counts. | MATCH | grep |
| Steady-state row "during-run"; injection legs idle | L:188 reads "during-run steady-state polling surfaces". The injection JSONs name only `:8052` and `:8053`. The status-bar census reads `is_running: false`, epoch 76, and README:17 says the trio's cascor was "read only". | MATCH (inferred: the injection JSONs carry no run-state field) | evidence JSONs |
| F-CANOPY-053 "during a live phase" | L:7441: "through a live candidate phase" | MATCH | L |
| "counted at P1, as the ledger counts F-CANOPY-065's and -068's open questions" | L:11224-11227, "as the triage counts them" | MATCH | L |
| M-CANDIDATES-07's 16 s breach recorded and not filed; F-CANOPY-067 filed from the source | L:7562-7573: "recorded for the owner's re-evaluation … not filed separately". L:10207: "P2 pending a live drive" | MATCH | L |
| Plan §11's drift rule | Plan :699-702: "code is truth … severity P2 unless it would mislead an operator into a destructive action" | MATCH | plan |
| Pacer: bound at most 120 s; a mode change waits behind it | dm:587 sets `staleMs = min(cap, max(...))`. dm:588 returns `NU` while a request is unacked and younger than the bound. | MATCH | canopy |
| The manual | At `25c5c887`: :39 "(<100ms latency)", :173-176, :321, :1445 "**Latency:** <100ms". At v0.8.1: :171-172 and :276. `DEMO_MODE_QUICK_START.md:59`. The docs are absent from `git diff --stat 4f69524b 25c5c887`. | MATCH | canopy |
| Contract: "clientside ones are immediate" | Row 1 (L:185) says clientside callbacks, including the WS badge, are "immediate" | MATCH | L |
| Contract: "Its rows say nothing of idle pages" | Literally true, but only row 4 is scoped "during-run" | MATCH (see Finding 1) | L:183-188 |
| Status bar | Merge: 31 of 32 executed in 150.0 s, one every 4.84 s. Parent: 0 of 118. | MATCH | both census JSONs |
| F-CANOPY-071's path at `25c5c887` | dm:2952 is the `model-class-store` output and :3640 returns `execution`. dm:2893-2900 rebuilds `visualization-tabs.children`. dm:2149 and :2161 are top-level stores outside the Tabs (:2025-2032). dm:8107-8108 skips the fetch; :4943-4952 and :8039-8047 append. mp:642 starts in window mode with 500; mp:751 is `data=[]`; mp:1003-1143 is the extension (line 1003 is blank). `main.py:4180-4183` returns before the 409 at :4185-4190. | MATCH | canopy |
| The same path at `4f69524b` | `main.py` is byte-identical, and mp differs only at :1223-1227. dm:7939-7940 and :7895 match. The other cited dm lines move at the parent (:2007, :2019, :2753-2760, :2812, :3500, :4792-4801). The ledger gives parent numbers only for the two. | MATCH (path) | canopy |
| Do the charts keep only post-selection points, given the 5,000-point cap and the display callback's initial call? | Yes, by this chain: (1) js:2509-2511 re-requests the dependents of every prop a callback returns, unchanged values included. (2) On the rebuilt chunk, js:2526 and :6972-6978 initial-call every output callback without `prevent_initial_call`. (3) The display callback (mp:958-981) therefore draws `create_empty_plot`, which has no traces. (4) The feeder's initial call answers `no_update` while the stream is live. (5) The extension is not called on the chunk, skips a figure with no traces (mp:1075, :1092), and 5,000 is only a per-trace cap. (6) Every store write redraws the figure from the store (mp:970). | MATCH on the conclusion (see Finding 2) | canopy; js |
| Round 5's record, corrected: Lane 12-R5B's alternative quoted | Matches R5:173 | MATCH | R5 |
| Round 5's record, corrected: where the qualifier and the refill went | At `3e755469` the qualifier is at L:9170, :11330, :11588, :11615, :12253 and :12276, and README:266. The refill appears only at :11590 and :12253-12254. The unqualified "one round trip" is at :9174. | MATCH; "both corrected" holds only in part (Finding 3) | `3e755469` |
| Round 6 record: verdicts, findings per lane, slips | Matches R6 | MATCH | R6 |
| Round 6 record: "none of these writes temporary files" | No artifact records what those shells wrote | UNTRACEABLE | — |
| Round 6 record: "Not taken" | Incomplete | MISMATCH (Finding 3) | R6 |
| R6 holds the lanes' actual final messages | Each subagent transcript's last assistant text is identical to its report body (12,336 and 15,679 characters) | MATCH | `S/bin/cmp_transcripts.py` |
| The 12 archived probes are the lanes' own files | The archiver's `--round 6` logic, run into S, gives 12 files. The prescreen flags 6 alerts on them. The fixer reports "6 edits in 4 files". The result is 12 of 12 byte-identical to `edf8984a`. A census of 218 script files in the two lane directories finds no own file left out. | MATCH | `S/bin/cmp_archived.py`, `S/bin/lane_census.py` |
| The CodeQL edits change nothing computed | Verbatim and fixed runs on identical inputs give identical exit codes, stdout, stderr and written files for `census_props`, `cgrep` (5 modes), `replay` and `lane_file_census`. The dropped `with_props` reads only keys every record has. | MATCH | `S/bin/pair_runs.py` |
| Prescreen on `git diff --name-only 2a69b817 edf8984a` | 204 paths, 138 of them `.py`, none deleted: "0 predicted alert(s) in 138 file(s)". It is able to fire: it found 6 on the verbatim copies. | MATCH | `S/bin/prescreen_changed.py` |

**FINDINGS**

1. **MINOR. The contract's reach is overstated, and the text contradicts itself.**
   - **Text:**
     - F-069's Rating (L:11632-11633): "Both injection runs were on the trio's idle legs, which no row of the contract reaches".
     - Item 29 (L:12374-12375): "for idle pages, which its rows do not reach, the manual waits on item 3".
   - **Evidence:**
     - Only row 4 is scoped "during-run" (L:185-188; Phase 2, L:6081-6083).
     - Lane 12-R6B's finding 2, which the pass took, reads the 16 s row "with no run-state limit" (R6:172). The pass then applies that row to "F-CANOPY-069's hold" (L:11638-11640, :12283-12285), which was measured only on idle legs.
     - Phase 7 applied the 16 s and 40 s rows on a page whose lag it attributed to an L "measured at idle" (L:7425-7426, :7545-7548, :7562-7573, :7860-7861).
   - **Fix:**
     - In F-069, say "which the contract's only steady-state row, 'during-run', does not reach".
     - In item 29, state rows 1–3 for every page now and row 4 for a run; only an idle page's steady-state cadence waits on item 3.
   - **Changes a number/disposition/action?** Yes: what item 29 owes. No count changes.

2. **MINOR. F-CANOPY-071 overstates how long the loss lasts, and misstates one path.**
   - **Text:**
     - The header: "comes back only when the stream goes stale, the view is switched to full or the page reloads".
     - The Summary (L:11344-11345): "drops … history until …".
     - The path (L:11706-11707): "the charts, redrawn from the empty store, are then extended clientside".
   - **Evidence:**
     - The rebuilt window holds 500 rows (mp:642; `canopy_constants.py:526`), and the append trims to it (dm:8045-8047). After 500 new frames the window view is identical to an unselected page's.
     - "Between Hidden Units" also fetches the full history (dm:8102, :8107).
     - The empty plot has no traces (`base_component.py:55-76`), and the extension skips such a figure (mp:1075, :1092). The first new points therefore arrive through the append and the display callback, not clientside.
   - **Fix:** Bound the loss by "500 new frames, a stale stream, the full or Between Hidden Units view, or a reload". Correct the chart path. Have item 28's drive time the refill.
   - **Changes a number/disposition/action?** No. P2 stands; item 28's drive is refined.

3. **MINOR. The Round 6 record's "Not taken" list is incomplete.**
   - **Text:** L:12223-12225 lists only Lane 12-R6B's NITs (c) and (d). L:12151-12153 says "both corrected in round 6".
   - **Evidence:**
     - Lane 12-R6A's finding 1(a) asked for F-070 at P1 too, giving 6 open P1 and 16 open P2 (R6:59). The pass followed Lane 12-R6B's finding 4 instead (L:12207), so the two lanes disagreed, and the record does not say so (§5.3).
     - Lane 12-R6B's finding 1 asked for "during-run" in round 5's record (R6:166). That line is unchanged (L:12133-12135).
     - Lane 12-R6B's finding 3 asked to state the loss "wherever the limit is stated" (R6:199). F-069's derived bullet (L:11624-11626), item 29 (L:12377-12381) and README:264-266 still state only the case without a live stream.
   - **Fix:** List all three under "Not taken", with reasons.
   - **Changes a number/disposition/action?** No.

4. **NIT. The archiver's docstring misdescribes and omits lane directories.**
   - **Text:** `util/ad-hoc/2026-10-10_archive_phase12_lane_probes.py:53`: "``verbatim_r5/`` (the round-5 lanes' scripts before their headers)".
   - **Evidence:** All 16 files there carry the archiver's "ARCHIVED VERBATIM" header; they are the archived probes before their CodeQL edits. The not-copied list also omits Lane 12-R6A's `pairs/` and `changed_at3e/`, both of which hold only copies.
   - **Fix:** Correct the wording and add the two directories.
   - **Changes a number/disposition/action?** No.

**WHAT YOU COULD NOT CHECK**
- **Nothing was driven:** not F-CANOPY-071, not the 16 s reading, not how fast the window refills. That speed depends on cascor's frame rate.
- **Whether Phase 7's M-CANDIDATES-07 page was idle:** its JSONs record no run state. I inferred it from the ledger's attribution to an idle L and from the fixture's static 30 candidate rows.
- **The owner's intent** on how far the contract reaches (item 3).
- **Not adjudicated (an interpretation, for Lane B):** on the idle legs, the merge's metrics store wrote 1 of 304 answers and the parent's bar applied 0 of 118. The measured "slower than the code it replaced" therefore has no user-visible counterpart there. Whether that still grounds P1 is not a measurement question.
- **Whether `census_props` could ever differ:** dropping `with_props` changes behaviour only if a timestamp were non-numeric, and no transcript has one.
- **Also not checked:** dash 4.4.1, and the earlier passes (rounds 1–5), which I did not replay.

**SECRETS/PII:**
- **Not done:** I printed, requested or sent no environment variables, tokens, credentials or email fields, and made no gh or PyPI call.
- **Git commands used:** `log --format='%h %s'`, `diff`, `diff --stat`, `diff --name-only`, `show <rev>:<path>`, `ls-tree --name-only`, `rev-parse`, canopy `grep <rev>`, and `cat-file -e` / `--batch-check`.
- **Transcripts:** I read the two subagent transcripts by script, printing only lengths and equality.
- **Changed:** nothing in any repo or in any other lane's directory. The worktree status is unchanged, and `find -newer` over the lane directories is empty.
- **Slip:** `TMPDIR` was not exported in my plain shells (git reads, grep, sed, awk, cat, ls, find, sort, cmp, sha256sum, mkdir, cp, diff). Every Python run had it set.

---

## Lane 12-R7B (analysis review, adversarial, on round 6's corrections)

*agent `afda46d3f96e8ddd0` · round 1 · last-assistant-text (not resumed) · 14514 chars*

**VERDICT: SOUND-WITH-FIXES, but not as round 6 left it.** Round 6's pass replays byte for byte, and its counts, canopy lines and quotes all re-derive. The restored P1 for F-CANOPY-069 is not carried by the idle-leg measurements under round 6's own §11 split (MAJOR, finding 1). One remedy moves the counts to 4 open P1 and 18+1 = 19 open P2. So §4 of `JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md` requires round 8.

Short names: **L** is the ledger (`notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md` at `edf8984a`). **R** is `reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md` at `edf8984a`. **P** is the plan (`notes/JUNIPER_2026-08-08_JUNIPER-CANOPY_E2E-FRONTEND-VALIDATION-PLAN.md`). **dm**, **mp**, **cc** and **UM** are canopy's `dashboard_manager.py`, `metrics_panel.py`, `canopy_constants.py` and `docs/USER_MANUAL.md` at `25c5c887`; "@P" means the same file at `4f69524b`.

**TABLE**

| Claim | Re-derived | Result | Evidence |
|---|---|---|---|
| The pass replays; "18 substitutions in the ledger and 1 in the evidence README" | All 19 match once, in order. Both outputs equal `edf8984a`'s: ledger sha256 `0637479536021dc1…` (1,040,114 B), README `36c531c3…` (29,907 B) | MATCH | My replay on `3e755469`'s files |
| 82 / 56 / 1 / 2 / 23; 5 open P1; 18 open P2; 4/19; 3/20 | Same. The open P1 are F-CANOPY-064, -065, -069, F-CASCOR-001 and -002 | MATCH | `e2e_finding_triage.py` on L |
| Both injection runs were on the trio's idle legs | Both runs were on `:8052`/`:8053`, 06:35–07:00. cascor reported `is_running: false`, epoch 76 | MATCH | R:109–111; the status-bar census JSON |
| "…idle legs, which no row of the contract reaches" (L:11633) | Rows 1–3 (clientside, ≤16 s, ≤40 s) carry no run-state qualifier. Only row 4 says "during-run" | MISMATCH | L:185–188 → finding 2 |
| "counted at P1, as the ledger counts F-CANOPY-065's and -068's open questions" | Phase 11 counted both at P1 "as the triage counts them" | MATCH | L:11224–11227 |
| F-069's §11 ground: "slower than the code it replaced" (L:11690–11691) | Holds only for the metrics store's non-OK reply. On those legs that store was written only at mount (1 of 304, 1 of 303, 1 of 263). The status bar took 36.9/37.1 s against a parent that applied 0 of 118 | MISMATCH | L:11612–11617, :11677–11679 → finding 1 |
| F-070: "the steady-state cadence is … long-standing" | The merge's bar cadence comes from canopy#731's pacer; the parent's bar never applied on those legs | MISMATCH | L:11673–11675 → finding 1 |
| "as M-CANDIDATES-07 was" | M-CANDIDATES-07 was driven 3 of 3 (~30 s), its row scored FAIL at the 16 s row, and it went unfiled as F-004's envelope | MISMATCH | L:7560–7573 → finding 3 |
| F-071's path, "on canopy#731 and its parent alike" | Model-class write dm:2952/:3640 (@P :2812/:3500). Rebuild :2893–2900 (@P :2753–2760). Fresh panel :2715–2720. mp:642/:751 identical @P. Skip :8107–8108 (@P :7939–7940). Append :8039–8047 (@P :7888–7896). main.py:4180–4183. canopy#731 changed only a comment in mp | MATCH | canopy object store |
| F-071: "comes back only when the stream goes stale, … full, or … reloads" | The append trims to `window_size`, which is 500. Window mode plots the store unfiltered. "Between Hidden Units" also full-fetches | MISMATCH | dm:8045–8047, :8102; mp:642, :1606–1608; cc:526 → finding 4 |
| F-071: "the charts … are then extended clientside" | The empty-store figure has no traces, and the clientside extension needs `data.length > 0` | MISMATCH | `base_component.py:55`; mp:1600–1603, :1075, :1092 |
| "as F-CANOPY-067 was filed from the source" | F-067 was "Executed, not observed" | MISMATCH | L:10221–10226 |
| "whatever the pacer's state"; "no Phase 12 instrument read either" | The skip precedes everything (dm:8107). No transcript names the store, the buffer or a plot; the liveness probe reads only the flag | MATCH | My transcript probes |
| Latency quotes; 0.8.1 lines; "states none of the contract" | UM:39, :1445; demo quick start :59; v0.8.1 :171–172, :276. `git grep` finds no contract wording | MATCH | canopy |
| A model selection is reachable during training | The change button is never disabled; Select is disabled only when incompatible; a same-backend selection returns 200 | MATCH | dm:3997–4001; main:4180–4183, :4225 |
| "(12 files)"; "6 CodeQL alerts" | 12 r6 probes added; 6 r6 edits in the fixer | MATCH | diff (prescreen not re-run) |
| The Round 6 record against the round-6 reports | Five lane proposals dropped without a record | MISMATCH | finding 6 |

**FINDINGS**

**1. MAJOR. F-CANOPY-069's P1 rests on two grounds that fall on different measured limbs.**
- **Text:**
  - F-069's Rating (L:11632–11635): "canopy's manual governs them, read with no ruling as item 26 reads it … a 30–37 s hold after one failure breaks that."
  - F-070's Rating (L:11688–11692): "the steady-state cadence is the page's own and long-standing. F-CANOPY-069 is rated as a behaviour instead: a hold canopy#731 introduced, slower than the code it replaced … [reading the manual at its word was] against §11."
- **Evidence:**
  - F-069 grounds its P1 on exactly the reading that F-070's Rating calls "against §11". §11's exception ("unless the code behaviour is itself wrong", P:699–701) appears only in F-070's Rating.
  - **The measured regression changed nothing visible.** It is the metrics store's non-OK reply (31.1–34.1 s against 3.1–3.9 s). On those legs the store was written only at mount, with cascor idle at epoch 76. So the hold delayed nothing a user would see, except interactions, which the pass leaves unrated (finding 3).
  - **The visible limb is not a regression there.** It is the status bar, whose only changing field on `:8052` was its latency readout: 19 changes in 150 s, all 4–8 ms (`2026-10-10_status_bar_apply_census_merge_25c5c887.json`). The parent applied 0 of 118, so the merge is not slower than what it replaced.
  - "Long-standing" is false for F-070's measured surface: the merge's bar cadence is the pacer's.
  - Every P1-grade harm is source-only. One is the bar going from a tick to ≥30 s on a page where the parent's bar applied (L:11618–11620). The other is interactions made during the hold.
- **Fix:** either:
  - (a) rate it as F-067 was: "P2 pending a live drive, though by source [those two harms] would make it P1". That gives 4 open P1 and 19 open P2, and owes an injection on a page where the parent's bar applies; or
  - (b) keep P1, but say it rests on those source readings and §11's exception, not on the idle measurements. State the residual uncertainty (§5.4) and record the dissent.
  - In both cases, strike "long-standing".
- **Changes a number, disposition or action?** Yes: the rating's basis, and the counts under (a).

**2. MINOR. "No row reaches idle pages" is false for three of the four rows.**
- **Text:**
  - L:11633: "which no row of the contract reaches".
  - F-070 (L:11672): "Its rows say nothing of idle pages".
  - F-070's "Fixed when" (L:11693–11694).
  - Item 29 (L:12374–12375): "for idle pages, which its rows do not reach".
  - The Owner questions (L:11654–11655): "extends to idle pages, which would make this P2".
- **Evidence:** the clientside, interaction (≤16 s) and fresh-session (≤40 s) rows are unscoped (L:185–187). The same Rating applies the 16 s row to the idle-leg hold. Phase 7 scored M-CANDIDATES-07 against that row and attributed the lag to the latency it measured at idle (L:7425–7426, :7571–7572, :7860–7861).
  - Item 29 as written would have canopy state rows the owner left unscoped as holding "for a run" only.
  - The P2 branch overstates: extending row 4 to idle pages would not cover the interaction limb, which row 2 already governs there.
- **Fix:**
  - Reword to "no row governs steady-state polling on idle pages".
  - In item 29 and in "Fixed when", state rows 1–3 unscoped and row 4 for a run.
  - Have the P2 branch name the interaction limb as outside the extension.
- **Changes a number, disposition or action?** The content of an owed action; no count.

**3. MINOR. The 16 s reading is not handled "as M-CANDIDATES-07 was", and the contract is used one way only.**
- **Text:**
  - L:11640–11642: "…without filing it (M-CANDIDATES-07, Phase 7), and does the same here, the contract being in none of canopy's docs, against which §6.3 rates".
  - The same claim at L:12284–12285 (item 3) and L:12205–12206 (the record).
- **Evidence:**
  - M-CANDIDATES-07 was driven (3 of 3), and its row was scored FAIL "at F-004's 16 s interaction contract". It went unfiled because it was attributed to "F-CANOPY-004's envelope" (L:7562–7573), not because the contract is missing from canopy's docs. So the ledger has rated against the contract before.
  - Here the reading is source-only, and the cause is canopy#731's pacer (F-069), not F-004's envelope.
  - The same paragraph lets the contract lower F-069 to P2 while denying it any standing to raise a rating.
- **Fix:** describe M-CANDIDATES-07 as it was handled, attach the 16 s reading to F-069 as a source-only limb pending item 28, and state one rule for the contract's standing that applies to both branches.
- **Changes a number, disposition or action?** No count.

**4. MINOR. F-CANOPY-071 overstates how long the loss lasts, and misstates its precedent.**
- **Text:**
  - The header: "earlier history comes back only when the stream goes stale, the view is switched to full or the page reloads". The same at L:11344–11345, :11598–11599 and :9175.
  - The path: "the charts … are then extended clientside".
  - The Rating: "as F-CANOPY-067 was filed from the source".
  - The header: "as it is while training".
- **Evidence:**
  - **The view refills itself.** The append keeps only the last `window_size` points: `merged[-window_size:]` (dm:8047, a line the pass itself cites). The window is 500 on both commits, a 500-row window Phase 10 already recorded (L:10456). Window mode plots the store unfiltered. So after 500 new frames the view is back to what it would have been. At the demo's 1.0 s per frame (`settings.py:275`) that is about 500 s.
  - "Between Hidden Units" also restores the history (dm:8102).
  - **The charts recover server-side.** The empty-store figure has no traces, so the clientside extension does nothing until the server-side redraw.
  - **The precedent differs.** F-067 was executed, not observed. Its P2 rested on the loss being transient, with persistence as its P1 case (L:10248–10258).
  - A live stream was read only on demo pages. Any 5 s gap in frames (cc:522) re-engages the REST window fetch.
- **Fix:**
  - State the 500-point bound and the refill, and correct the chart path.
  - Call F-071 source-only, unlike F-067, and keep it P2 because the loss is transient.
  - Have item 28's drive time the refill, and include cascor training.
- **Changes a number, disposition or action?** No count.

**5. MINOR. F-071 is filed, but the analogous no-stream case stays an unfiled limit, with no reason given.**
- **Text:** F-058's Status, the second limit "from the source and not driven" (L:9166–9173): the view stays empty until the bound.
- **Evidence:**
  - That case is canopy#731's own: the dropped initial call needs the pacer's `no_update` (L:11593–11596).
  - On the trio's legs a request is in flight 3.5–3.7 s of every 4.3–5.4 s cycle (L:11461–11462), so most selections there would hit it.
  - F-069's filing rule ("slower than the code it replaced") fits this case better than it fits F-071.
- **Fix:** file it, fold it into F-069, or record why one is a finding and the other a limit.
- **Changes a number, disposition or action?** A count if filed.

**6. MINOR. The Round 6 record drops lane proposals without saying so (§5.3).** Its "Not taken" bullet (L:12223–12225) lists only Lane 12-R6B's NITs (c) and (d). Not taken and not recorded:
- (a) Lane 12-R6A's finding 1(a) also rated F-CANOPY-070 P1 pending item 3 (6 open P1, 16 open P2). This is unrecorded dissent on a rating.
- (b) Lane 12-R6B's finding 4, "Carry any idle shortfall as a behaviour, with F-CANOPY-069".
- (c) Lane 12-R6B's finding 1 asked for "during-run" at L:12099 (now L:12133–12134).
- (d) Lane 12-R6B's finding 3, "State the loss, unscoped, wherever the limit is stated". F-069 (L:11624–11626), R:263–268 and item 29 (L:12377–12381) still lack the F-071 pointer.
- (e) Lane 12-R6B's finding 5 noted the badge Lane 12-R5B raised had been dropped. Both records are still silent, and F-070 omits the WS badge (UM:168).
- **Fix:** list each with its reason, and record (a) and (b) as dissent.
- **Changes a number, disposition or action?** No.

**7. NIT. An ambiguous clause in F-058's Status.**
- **Text:** L:9173–9175, "…without a live metrics stream, as canopy says; with one, it drops the view's history".
- **Evidence:** read in parallel with "With nothing unacknowledged", "with one" can mean one unacknowledged request. The clause also lacks "by the source".
- **Fix:** "on a page with a live metrics stream, by the source, …".
- **Changes a number, disposition or action?** No.

**WHAT YOU COULD NOT CHECK**
- **Nothing was driven.** F-071, the refill, the chart recovery and the 16 s reading are all source readings.
- **The display callback during a run.** If it is starved, the charts depend on the clientside extension alone (5,000-point cap), which would change F-071's chart half.
- **cascor's frame cadence and gaps,** which set the refill time on a cascor page.
- **The owner's intent** (item 3).
- **M-CANDIDATES-07's run state.** Its transcript records none; I relied on the ledger's attribution to idle latency.
- **The parent's no-stream recovery** in finding 5. I took it from rounds 3–5's renderer reading and did not open the renderer.
- **The prescreen on round 6's original probes.** I counted only the fixer's 6 edits.
- **dash 4.4.1.**
- **Whether the round-6 reports are verbatim.**

**SECRETS/PII:**
- **Not done:** I printed no environment variables, tokens or credentials, requested no email field, and made no `gh` or PyPI call.
- **Git commands used:** `log --format='%h %s'`, `diff --stat`, `diff`, `show <rev>:<path>`, `ls-tree`, `grep <rev>`. I never ran `git show` without a path.
- **Unlisted read:** one read-only `git grep HEAD` of juniper-cascor, which the brief did not list.
- **Slip:** the shell guard refused `export TMPDIR; git …` compounds, so 12 plain read-only `git -C` commands ran without `TMPDIR` exported. Every script ran with it set.
- **Writes:** only under `lane12R7B.YMiD9P`. No repo changed.

---

<!-- markdownlint-disable -->

# Phase 12 ledger validation, round 5 — validator reports (verbatim)

Round 5 of the consensus review of the canopy E2E ledger's Phase 12 (notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md), on the frozen 7942895d (round 4's pass applied to 5996ef22), 2026-10-10. Two lanes, briefed on round 4's corrections only, from reports/e2e-canopy-2026-09-02/drafts/lane12R5{A,B}_phase12_ledger_brief.md. Each report below is the lane's final message, verbatim (each lane ran once, so the archiver's round-1 mode applies). The orchestrator's dispositions are in the ledger's Phase 12 Consensus record; the correction pass is util/ad-hoc/2026-10-10_phase12_ledger_round5_corrections.py.

## Lane 12-R5A (measurement re-creation, on round 4's corrections)

*agent `a2d4fcbf487f9b279` · round 1 · last-assistant-text (not resumed) · 13329 chars*

**VERDICT: SOUND-WITH-FIXES.** Round 4's pass replays byte for byte. Every count, canopy line and quote it added re-derives. The 17 round-4 probes rebuild byte-identical, and the prescreen finds nothing on the 108 changed Python files. Two MINOR findings remain: F-CANOPY-070's training-page evidence was taken with an instrument that cannot see how that page updates, and the new "emptied until the bound" limit is stretched to training pages, where canopy's own source says otherwise. Neither changes a count, a status or a rating. There are also four NITs.

S = `…/scratchpad/lane12R5A.a1GyI5`, with my readers in `S/bin/`. L = the ledger at `7942895d`. R = the evidence README. dm, mp and main = canopy `dashboard_manager.py`, `metrics_panel.py` and `main.py` at `25c5c887`. js = dash 4.2.0's `dash_renderer.dev.js`.

**TABLE**

| Claim | Re-derived | Result | Evidence |
|---|---|---|---|
| Replay of the round-4 pass on `5996ef22`; "24 substitutions in the ledger and 2 in the evidence README" | `--check`: "all 26 substitutions match once, in order (24 in the ledger, 2 in the README)". The applied output is identical for both files (sha256 `61b6586b…`, `92083d03…`). | MATCH | `cmp`, `sha256sum` |
| F-070: four median lane cycles, 4,982.0 / 5,223.0 / 1,845.0 / 2,454.9 ms | Median gap between request `start_ms` values: 4982.0 (n=29), 5223.0 (31), 1845.0 (79), 2454.9 (54). | MATCH | `S/bin/cadence.py` on the 3 transcripts |
| What else a reader could call the cadence | **Mean gap:** 4.94 / 4.78 / 1.88 / 2.76 s. **Full-history refetch period** (in full mode the store changes only on the 1-in-5 fetching requests; 7/30, 7/32, 17/80, 11/55): 24.0 / 26.8 / 9.5 / 13.4 s. **Default window view, from the F-058 censuses:** trio merge 5.04 / 4.81 s, parent 5.11 / 5.14 s; demo merge 1.27 / 1.34 s, parent 2.13 / 1.86 s. **Default view while training:** the store is fed by the WebSocket stream; nothing measured it. | NO ARTIFACT for the last | transcripts' `fetch` flags and `cadence_ms_median` |
| "The parent was slower on every leg measured" | True by median on every leg and census pair. By mean, the trio's parent was faster (4.78 against 4.94 s). | MATCH (by the stated measure) | same |
| Status-bar census: 31 of 32 executed in 150 s, about one every 4.8 s; 0 of 118 | Merge `:8052`: watched 32, executed 31, seconds 150.0 (150.8 elapsed), so one every 4.84–4.86 s. Parent `:8053`: watched 118, executed 0. | MATCH | both census JSONs |
| Cost section: "this leg … census on `:8053`" | Census `:8053` read at 11:32:10Z. Injection run 1 put the parent on `:8053` (11:35:54–11:45:50Z) with both status-bar injections. | MATCH | `failure_injection.json` |
| Manual text and lines | At `25c5c887`: `:173` heading, `:175` Fast Updates, `:176` Slow Updates, `:321` under "### Training Metrics Tab". At v0.8.1: `:171` and `:276`. The file is byte-identical at `4f69524b` and `25c5c887`, so canopy#731 left it unchanged. | MATCH | `cmp`; canopy object store |
| main `:4180-4183` / `:4185-4190`; dm `:3638-3644`, `:575`, `:588-595`, `:494-498`, `:4895-4898`; mp `:751`, `:978`; `CHANGELOG.md:225-227` | Each as cited. The CHANGELOG entry sits under `[Unreleased]` (`:10`). | MATCH | canopy at `25c5c887` |
| A same-backend selection is reachable from the page during training | Nothing outputs `disabled` on `nn-model-change-button` (`git grep`). Select is `disabled=not is_compatible` (dm `:4001`), so the active row's "Selected" button stays enabled. The route reaches `:4180` with no training check. | MATCH | dm `:2930-2970`, `:3995-4003`; main `:4210-4225` |
| The rebuild empties the Training Metrics view until the bound | **On an idle page: holds.** js `:2511` re-requests dependents even when the value is unchanged, so `suppress_cascade_tabs` (dm `:2893-2900`) runs. js `:3027` evicts the in-flight request. js `:3118-3136` prunes the feeder after the pacer's `no_update`. The store is rebuilt with `data=[]`. **On a training page with a live stream: does not hold** (Finding 2). | MATCH (idle) / MISMATCH (training) | js; dm; mp |
| Intervals: `:370`, `:412` at `25c5c887`; `:370`, `:410` at `4f69524b` | All 1000 ms at those lines. | MATCH | `canopy_constants.py` at both commits |
| "nominal" since Phase 6; item 26 "needs no ruling"; F-056 and F-057 rated P1 on the manual; F-057 "P2 once its manual was corrected" | The word "nominal" first appears in Phase 6 (L:6910, :6961, :6975). Item 26: L:11248, :11280. F-056: L:9086-9089. F-057: L:9106, :9141-9146. **However, the fast lane was measured below 1 Hz much earlier** (Phase 1 segment 15, L:5181-5186; Phase 5, L:6479). | MATCH / NIT 3 | grep L |
| Counts | `e2e_finding_triage.py --note S/at7942/ledger.md`: 81 / 56 / 1 / 2 / 22; open P1: 064, 065, 069, 070, CASCOR-001, CASCOR-002 (6); open P2: 16. Conditional counts 5/17, 4/18 and 3/19 are arithmetically right. The old figures survive only in rounds 1's and 3's records (L:11807, :11948). | MATCH | triage output |
| 17 round-4 probes and their CodeQL edits | Archiver `--round 4` run in `S/rebuild/`: "17 files". The prescreen on these verbatim copies: "4 predicted alert(s) in 17 file(s)". `--round r4`: "4 edits in 4 files". 17 of 17 byte-identical to `7942895d`. Files left out of the archive are byte copies (pass3 and pass_r3 = the round-3 pass; prescreen, release_trace, triage; `arch_r3` 16/16). | MATCH | `cmp` |
| The edits leave what each probe computes unchanged | 7 runs of peek_json, report_chars and show: identical stdout, stderr and exit. replay3 (run on copies of its inputs, never the lane's directory) is identical under `PYTHONHASHSEED=0`. Without a fixed seed only the order of its `set()` printout varies, in both versions alike. | MATCH | `S/bin/pair_run.py` |
| Prescreen on every `.py` in `git diff --name-only 2a69b817 7942895d` | "0 predicted alert(s) in 108 file(s)". | MATCH | `S/bin/prescreen_changed.py` |
| Round-4 record against the round-4 reports | Verdicts, 4 NITs, 2 MAJORs, finding attributions, slips (R4B's two git commands without `TMPDIR`; `/tmp` allowed by its brief's `mktemp -d`; R4A none) all match. Declared lengths 11767 / 13180 equal the measured ones. | MATCH (NIT 1) | `r4reports.md` |
| Corrections to rounds 2's and 3's records | R2B finding 5 and R2A finding 7 (r2reports `:168`, `:71`), absent at `3a929ce9`. Third fix taken in another form (R3B finding 1 owed the manual's correction outright). The training refusal's reach. | MATCH | rounds 2 and 3 reports; L at `3a929ce9` |
| Round 3's record: "Lane 12-R2A from canopy's comment alone" | R2A also cited canopy's lines `:2893-2900` and `:4930-4933` (r2reports `:61`). | MISMATCH (NIT 2) | `r2reports.md` |

**FINDINGS**

1. **MINOR. F-CANOPY-070's training-page evidence does not measure the training page's default view.**
   - **Text:**
     - "on neither page measured in Phase 12 does either commit update them that often: the metrics lane's median cycle was 1.85–5.22 s" (L:11639, and the Summary at L:11333-11337).
     - Item 29: "a cadence neither commit applies on either page measured" (L:12176).
     - R:269: "which no leg here delivered".
   - **What the demo figures actually measure:** 1.85 s and 2.45 s are request cycles of the REST feeder in **full** mode. canopy calls that view non-real-time (dm `:8036`, `:8084`). In it the store changes only on every fifth request, which is the 9.5 s / 13.4 s refetch period.
   - **What the default view does while training:** in the default **window** view, while the stream is live, the REST feeder answers `no_update` (dm `:8107-8108`; `4f69524b` `:7939`). The store is then written by the WebSocket-append callback (dm `:4943-4952`, `:8039-8047`), drained on the 1 s fast tick (dm `:4596-4610`).
   - **The stream was live on those legs:** the liveness probe read 17/17 and 16/16, and the parent's demo census answered 0 of 53 and 0 of 63 requests with props (L:11490-11493). The manual's own `:321` says "REST + WebSocket-assisted buffering". No Phase 12 instrument read that path.
   - **The pass widened the claim:** Lane 12-R4B scoped the shortfall to the trio's page (`r4reports.md:143`); the pass extended it to both pages.
   - **The finding still stands on the trio's idle page:** the window-view REST cycle was 4.8–5.1 s, and the status bar applied every ~4.84 s on the merge and never on the parent.
   - **Fix:**
     - Narrow F-070's title, the Summary, item 29 and R:269 to the trio's page and to the full view.
     - Label the demo figures as the full view's request cycle, with the store refreshed every 9.5 s / 13.4 s.
     - Add the default view's stream-fed cadence during training to what the evidence cannot support, and owe it in item 28.
   - **Changes a number, disposition or action?** No count, status or rating. Yes for the content of an owed action: item 29's manual correction must not be written from the full-view figures.

2. **MINOR. "Emptied until the bound" is extended to training pages, where canopy's source says the view refills.**
   - **Text:**
     - F-058's Status: "which a same-backend selection can make even during training … waits out the bound with the Training Metrics view emptied" (L:9166-9170).
     - Item 28: "on an idle or a training page … with the Training Metrics view emptied" (L:12159-12162).
     - Item 29: "costs the rest of the bound with an emptied Training Metrics view" (L:12180).
   - **Evidence:** the rebuild resets the display-mode store to window mode (mp `:642`). In window mode with a live stream, REST answers `no_update` (dm `:8107-8108`), and the WebSocket append writes `[] + new events` on the next drained tick (dm `:4943-4952`, `:8046-8047`). So by the source the view refills within about a tick, holding only post-selection points, up to its window of 500 (`canopy_constants.py:526`). It is not empty until the bound.
   - **Inconsistency:** the pass hedged this only in the cost section (L:11582-11583) and in its "cannot support" list (L:12057-12059).
   - **Fix:** limit "emptied until the bound" to pages without a live stream. For training pages, state the source reading (history dropped, refilled from the stream) as undriven, in F-058's Status, item 28 and item 29.
   - **Changes a number, disposition or action?** No count. It changes a limit's wording and item 28's and 29's text.

3. **NIT 1. "Two fixes were taken in another form" (round 4's record).**
   - **Evidence:** both were taken as offered. Lane 12-R4B's finding 1, first fix, ends "Item 15 then asks the owner to confirm or downgrade" (`r4reports.md:143`). Its finding 2 asks for the drive "before the release that ships canopy#731" (`:155`), which item 28 now owes.
   - **Fix:** say they were taken as offered.
   - **Changes a number, disposition or action?** No.

4. **NIT 2. Round 3's record: "Lane 12-R2A from canopy's comment alone".**
   - **Evidence:** R2A cited `:494-498`, `:2893-2900` and `:4930-4933` (`r2reports.md:61`).
   - **Fix:** "from canopy's comment and source, citing no renderer line".
   - **Changes a number, disposition or action?** No.

5. **NIT 3. "measured below its nominal 1 Hz since Phase 6" (L:11617).**
   - **Evidence:** a 2.51 s tick was measured in Phase 1 segment 15 (L:5181-5186), and ~0.87/s in Phase 5 (L:6479).
   - **Fix:** "since Phase 1".
   - **Changes a number, disposition or action?** No.

6. **NIT 4. Two pointers in F-070.**
   - **Evidence:**
     - "(The three statuses)" points to a section that does not hold the 31/32 and 0/118 figures; they are at L:11494-11499.
     - "item 26's sweep reads them": item 26 sweeps open findings (L:11279-11286) and names no Slow Updates check, so that check is owed nowhere.
   - **Fix:** point to "The live checks on the merge", and owe the Slow Updates check explicitly.
   - **Changes a number, disposition or action?** No.

**WHAT YOU COULD NOT CHECK**
- **Nothing was driven.** Findings 1 and 2 rest on canopy's source and dash 4.2.0's renderer.
- **The stream-fed store's real cadence:** the demo backend's emit rate and the delivered fast-tick rate were never measured in Phase 12 (NO ARTIFACT).
- **dash 4.4.1.**
- **The round-4 reports' faithfulness:** whether they are the agents' actual final messages; only their declared lengths match.
- **R4B's word on its slip:** that its two git commands without `TMPDIR` wrote nothing.
- **The prescreen:** it is a predictor, not CodeQL; I did not run `--known-answer`.
- **Earlier passes:** I did not replay rounds 1 to 3.

**SECRETS/PII:**
- **Not done:** I printed, requested or sent no environment variables, tokens, credentials or email fields, and made no PyPI or GitHub API call.
- **Git commands used:** `log --format='%h %s'`, `status --short`, `show <rev>:<path>`, `diff <a> <b> -- <paths>`, `diff --stat`, `diff --name-only`, `ls-tree --name-only`, and against canopy `rev-parse --verify` and `grep <rev>`.
- **Slip:** `TMPDIR` was not exported in the plain shells: the worktree's read-only git commands, and one canopy `rev-parse --verify`, which failed. None of these writes temporary files. Every Python run and every git call made from a script had `TMPDIR` set to S.
- **Changed:** nothing in any repo; the worktree's `git status` is unchanged.
- **Other lanes' scratch:** I read both round-4 lanes' directories without changing them, and copied five of Lane 12-R4B's files into S to run replay3 against copies.

---

## Lane 12-R5B (analysis review, adversarial, on round 4's corrections)

*agent `a4e95281ece4e7bbf` · round 1 · last-assistant-text (not resumed) · 14763 chars*

**VERDICT: SOUND-WITH-FIXES, but not as round 4 left it.** The pass replays byte for byte, and every figure it added re-derives. Its two central changes do not survive:

- Both new P1 ratings rest on "no ruling". The owner did rule on canopy's freshness, on 2026-08-26 (F-CANOPY-004), and the ledger applied that ruling in Phase 7.
- F-CANOPY-070's "neither commit, either page" is measured by an instrument that cannot see a store update. Phase 12's own census transcripts show the metrics lane's answers almost never wrote the store.

The widened model-selection limit is also over-generalised in the correction that item 29 would send to canopy. That makes two MAJORs, four MINORs and two NITs, so §4 of `JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md` requires round 6.

Key to the short names:
- **L** is `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md` at `7942895d`, and **R** is `reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md` at `7942895d`.
- **R2** and **R4** are `reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round{2,4}.md`.
- **P** is `notes/JUNIPER_2026-08-08_JUNIPER-CANOPY_E2E-FRONTEND-VALIDATION-PLAN.md`.
- **dm**, **mp**, **main** and **cc** are canopy's `dashboard_manager.py`, `metrics_panel.py`, `main.py` and `canopy_constants.py`, at `25c5c887` unless another pin is given.
- **js** is dash 4.2.0's `dash_renderer.dev.js`.

**TABLE**

| Claim | Re-derived | Result | Evidence |
|---|---|---|---|
| Pass replays on `5996ef22`, "24 substitutions in the ledger and 2 in the evidence README" | 26 substitutions, 24 + 2, and both outputs identical to `7942895d` | MATCH | replay in scratch (`replay.py`) |
| 81 / 56 / 1 / 2 / 22; 6 open P1; 16 open P2; conditional counts 5/17, 4/18, 3/19 | Same, and the arithmetic holds | MATCH (but see 1) | `e2e_finding_triage.py` on my copy |
| Manual `:175`, `:176`, `:321`; unchanged by #731; the same text in 0.8.1 at `:171` and `:276` | As stated | MATCH | `git show`; `cmp` |
| Intervals at `:370` and `:412` (`25c5c887`), `:370` and `:410` (`4f69524b`) | As stated | MATCH | cc |
| Median lane cycles of 4,982.0, 5,223.0, 1,845.0 and 2,454.9 ms | As stated | MATCH (the wrong measure; see 2) | the full-mode cadence JSONs |
| Status bar: 31 of 32 executed in 150 s; parent 0 of 118 | As stated | MATCH | R:166-167 |
| "on neither page measured does either commit update them that often" | The metrics feeder wrote the store in 1 of 304, 1 of 303 and 3 of 381 merge answers, and in 1 of 263 and 0 of 356 parent answers. The window view's WS writer was never measured | MISMATCH | finding 2 |
| "median cycle was 1.85–5.22 s" | The census measured the merge's training leg at 1.27–1.44 s (L:11478) | MISMATCH | finding 2 |
| "with no ruling" / "the manual counts with no ruling" | The owner ruled on F-CANOPY-004's contract on 2026-08-26, and the ledger applied it to F-053 | MISMATCH | finding 1 |
| "measured below its nominal 1 Hz since Phase 6" | It was measured in Phase 1 (a 2.51 s tick, L:5181-5190) | MISMATCH | finding 1 |
| "as it did to rate F-CANOPY-056 and -057 P1" | Those were behaviours that did not exist, not slower rates | MISMATCH | finding 1 |
| "rates P2 once corrected, as F-CANOPY-057 did" | F-057's correction described the defect itself | MISMATCH | finding 4 |
| A same-backend selection is reachable during training | Yes: Select is disabled only when incompatible (dm:4001); nothing disables the change button; main:4180-4183 runs before :4185 | MATCH | source |
| A failed selection changes nothing; the rebuilt store is `data=[]`; the display makes an initial call | dm:3638-3644; mp:751; mp:978 | MATCH | source |
| "any successful selection … empties the view until the bound" | Only when a request is unacknowledged and the stream is not live | MISMATCH | finding 3 |
| `CHANGELOG.md:225-227`, dm:494-498 and :4895-4898 say "at most one response" | As stated | MATCH | source |
| "item 26's sweep reads them" (Slow Updates) | Item 26 sweeps open findings, not the manual's cadences | MISMATCH | finding 5 |
| 17 archived probes; 4 CodeQL edits | 12 + 5 files; prescreen finds 0 predicted alerts in round 4's 20 changed `.py` files | MATCH | prescreen |
| Round 4 record against R4 | Verdicts, findings taken and slips all match, with two exceptions | MATCH, except findings 3 and 8 | R4 |
| No canopy release after 0.8.1; `main` is `25c5c887` | As stated | MATCH | `gh api` tags; git ref |
| Stale counts or conditional F-069 text outside the historical records | None, except R:269 | MATCH, except finding 2 | grep L, R |

**FINDINGS**

**1. MAJOR. Both P1 ratings rest on "no ruling", but the owner has ruled.**

- **Text:**
  - "The ledger reads the manual itself, with no ruling (item 26), as it did to rate F-CANOPY-056 and -057 P1" (L:11612-11613).
  - "the manual counts with no ruling" (L:11621).
  - "a rate the ledger has measured below its nominal 1 Hz since Phase 6 without reading the manual against it" (L:11617-11618; again at L:12018-12019).
  - Also: item 15 (L:12142-12146), the owner questions (L:11634-11637), and the counts (L:11349-11352, :12069-12077).
- **Evidence:**
  - F-CANOPY-004 is ACCEPTED by an owner disposition dated 2026-08-26.
    - The disposition says the contract is one "as it must be stated in user-facing docs". Its row reads "during-run steady-state polling surfaces | best-effort; **no freshness guarantee**" (L:172-188, :6079-6084).
    - The ledger applied that row to F-053: "That row governs *refresh*". F-053 was rated P1 only because it never rendered (L:7483-7486).
    - Phase 9's item 3, "Owner: F-CANOPY-004's contract" (L:9751), is still open: no later list changes it.
    - The contract never reached canopy's docs. No user-facing doc carries it, and the manual still says "Fast Updates (1 second)".
  - F-069 (a lane held 30–37 s, then recovering) and F-070 (a cadence of 1.3–5 s) are both findings about how often a steady-state polling surface refreshes, which is exactly that row's class. F-070's training-leg half is during a run.
  - F-056 and F-057 were rated P1 for a documented behaviour that "does not exist" (L:9086-9089, :9142-9144), not for a slower rate.
  - F-070's own fix rule is a corrected manual (L:11656). That makes it drift, which §6.3 rates P2 (P:359-360).
  - "Since Phase 6" is wrong: the ledger measured a 2.51 s fast tick in Phase 1 (L:5181-5190), and 30 s–minutes of staleness when F-004 was found (L:199).
- **Fix:**
  - Cite F-004's contract in both Ratings, in item 15 and in the record.
  - Rate both findings P2 under it, which gives 4 open P1 and 18 open P2. F-070 is then the owed user-facing statement of that contract.
  - Alternatively, argue that the contract's "during-run" row leaves idle pages to the manual, and put that narrower question beside item 3.
  - Replace "since Phase 6".
- **Changes a number/disposition/action?** Yes.

**2. MAJOR. F-070's "training metrics" half, and its universal claim, were not measured.**

- **Text:**
  - The title: "on neither page measured in Phase 12 does either commit update them that often: the metrics lane's median cycle was 1.85–5.22 s" (L:11639).
  - Also L:11645-11648, the Summary (L:11333-11337), R:269 ("which no leg here delivered"), and item 29's owed correction (L:12174-12177).
- **Evidence:**
  - **Request gaps are not store writes.** The census shim counts the outputs each answer carried (`util/ad-hoc/2026-10-04_f058_census_v2_shim.py:73`, `:102`).
    - On the merge, the feeder wrote the store in 1 of 304 and 1 of 303 answers on the trio leg (the mount call each time) and in 3 of 381 on the training demo leg.
    - On the parent, it wrote the store in 1 of 263 and 0 of 356.
    - On an idle page, canopy suppresses an identical fetch (dm:8171-8172), which is the ledger's own Phase 9 lesson (L:9239, :9722).
  - **The 1.85 s and 2.45 s figures are full-mode request cycles.**
    - Four requests in five skip (dm:8113-8114; 17 of 80 and 11 of 55 were predicted fetches).
    - WS appends opt out of full mode (dm:8040-8041), and canopy designs full mode at about 0.2 Hz (dm:8094-8098).
    - So the store updated only at the 9.5 s and 13.4 s refetches. The merge demo leg's 8 sub-second gaps (of 79) were mostly skips.
  - **The view `:321` describes was never measured.** That is the window view ("REST + WebSocket-assisted buffering").
    - During training, the REST feeder answers `no_update` while the stream is live (dm:8107-8108; L:11488-11493).
    - The WS append (dm:4943-4952) writes the store instead, drained on the unpaced 1 s fast Interval (dm:4597-4610; at `4f69524b`, :4439-4452).
    - The demo stream emits every 1.0 s (`src/settings.py:275`).
    - In that view, the merge's lane cycled every 1.27–1.44 s, which falls outside the title's range.
  - **"Status indicators" covers more than was measured.** It includes the WebSocket badge (manual :155, :168), which is clientside and re-rendered every fast tick on both commits (dm:4685-4695, :4732-4738). Only the server-fed status bar was measured.
- **Fix:**
  - Narrow F-070 to the status bar on the trio's idle legs: about every 4.8 s on the merge, never on the parent.
  - Drop "training metrics", "neither page" and "1.85–5.22 s", or owe a measurement of store writes in the window view while training, on both commits.
  - Withdraw the owed correction of `:321` until that measurement exists.
  - Fix R:269.
- **Changes a number/disposition/action?** Yes.

**3. MINOR. The model-selection cost is over-generalised, and mis-stated for training pages.**

- **Text:**
  - Item 29: "any successful selection takes it, and it costs the rest of the bound with an emptied Training Metrics view, not one response" (L:12179-12181).
  - The round-4 record: "the rebuild empties the Training Metrics view until the bound" (L:12027-12030).
  - Item 28's expected outcome on training pages (L:12159-12162), and F-058's Status (L:9166-9170).
  - The cost section: "unless a live metrics stream appends to it, which was not traced" (L:11581-11583).
- **Evidence:**
  - The rebuilt pacer runs: it is collected by its input with no `prevent_initial_call` check (js:6983-6994).
    - It answers `no_update` only while the last request is unacknowledged and younger than the bound (dm:588-591). Otherwise it issues a new request (dm:592-595); the orchestrator re-derived exactly this (L:12051-12052).
    - So a selection with nothing outstanding refills the view within one round trip, and canopy's "at most one response" holds there.
  - On a live training page, the REST feeder answers `no_update` in every case (dm:8107-8108), so the bound restores nothing.
    - The emptied store refills from new frames only (dm:8042-8047), up to 500 rows (cc:526).
    - Lane 12-R4B said this ("the poll is skipped while the stream is live", R4:204); the pass reduced it to "not traced".
- **Fix:**
  - Scope the limit to a selection made while a request is unacknowledged.
  - For live training pages, state by the source that the history before the selection is lost until the stream goes stale.
  - Correct item 28's expected outcome to match.
- **Changes a number/disposition/action?** A limit and an owed correction's wording.

**4. MINOR. F-069's route to P2 does not follow from the precedent it cites.**

- **Text:** "Once the manual describes the cadence canopy delivers (item 29), this rates P2, as F-CANOPY-057 did" (L:11621-11623); item 29 "leaves F-CANOPY-069 P2" (L:12176-12177).
- **Evidence:** F-057 dropped to P2 once the manual described the defect itself (L:9108-9113). Item 29's correction states the steady-state cadence, which a 30–37 s hold after a failure still breaks.
- **Fix:** F-069 rates P2 when the manual documents the hold after a failure. The point is moot if finding 1 is taken.
- **Changes a number/disposition/action?** The condition for a future re-rating.

**5. MINOR. "item 26's sweep reads them" is false.**

- **Text:** L:11654-11655 and L:12059-12060.
- **Evidence:** Item 26 checks open findings against the manual (L:11279-11285). Nothing owes a check of the manual's 5 s Slow Updates, though L:211 measured the topology renderer slower than 5 s.
- **Fix:** Owe that check, or drop the pointer.
- **Changes a number/disposition/action?** No.

**6. MINOR. Nothing the release reads enforces "before the release".**

- **Text:** L:12164-12165 and L:12178-12181.
- **Evidence:** Item 27, the release item (L:12150-12154), names only F-069's owner questions. It does not list the drive or the correction, and nothing says what happens if the release is cut first.
- **Fix:** List both in item 27 as preconditions, with a fallback.
- **Changes a number/disposition/action?** An item's wording.

**7. NIT. "The parent was slower on every leg measured" is too broad.** It reads at L:11651-11652. On those same legs, the parent recovered faster after a failure: 3.1–3.9 s against 31.1–34.1 s, and 0.9/1.4 s against 36.9/37.1 s. Fix: add "in the steady state" (as L:11614-11615 does). Changes: no.

**8. NIT. Round 3's record mis-states what Lane 12-R2A cited.** It says "Lane 12-R2A from canopy's comment alone (`dashboard_manager.py:494-498`)" (L:11989-11990). R2A also cited `:2893-2900` and `:4930-4933` (R2:59-62). Fix: "from canopy's source alone". Changes: no.

**WHAT YOU COULD NOT CHECK**

- Nothing was driven. How often the WS path updates the window view during training comes from the source only. The WS append is a server callback re-requested at every drain; whether it keeps up, or evicts itself the way F-035's lane did, is unmeasured.
- Whether the owner meant F-004's "during-run" row to cover idle pages.
- I took the eviction (js:3027) and the pruning (js:3113-3136) from Lanes 12-R3A, R4A and R4B, and read only js:2490-2520 and :6960-6995 myself. I did not read dash 4.4.1.
- What caused answers 342 and 344 to write the store on the merge's demo census.

**SECRETS/PII:**
- **Nothing exposed.** I printed, requested and sent no secrets, tokens or e-mail fields, and did not fetch PyPI.
- **GitHub:** only GETs of `repos/pcalnon/juniper-canopy/tags` (names and shas) and `git/ref/heads/main`; neither carries author fields.
- **Git:** only `show <rev>:<path>`, `diff --stat`, `diff --name-only`, `log --format='%h %s'`, `ls-tree`, `rev-parse --verify`, `tag --list`, `grep <rev>` and `status --porcelain`.
- **Reads:** canopy from its object store; the primary juniper-ml checkout never touched. Every Python run used `-B`, with TMPDIR passed to its subprocesses.
- **One slip:** I did not `export TMPDIR` in the read-only shells that ran only grep, sed, awk or git object reads. None of them writes temporary files.
- **Changed:** nothing in any repo. All scratch is in `…/scratchpad/lane12R5B.B29F57`.

---

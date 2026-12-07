# Handoff: LMU skill-study reevaluation, session 3 -- L1 part 2 landed, L2 part A open (juniper-ml#2912), the Overtoad's 2026-12-05 rulings logged; next: land pre-registration v1.1 (final text reviewed), then L1 part 3 and Phase 2

**Written**: 2026-12-05 (UTC) by session `snug-conjuring-meteor-d2` [bdb92c] (transcript `d2d705d6`), worktree
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor`.
**Predecessor**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-04_lmu-reeval-s2-v4-q7-landed-l1p2-scan-blocked-l2d4-review-prereg-v1-1-next.md`
(juniper-ml#2787). Session 3 was started on the Phase-1 handoff of 2026-12-03
(`prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-03_lmu-reeval-phase1-landed-owner-questions-l1-part2-phase2-next.md`,
juniper-ml#2781), two generations stale; it ran #2787's.
**Merge approval**: granted by the Overtoad for this arc (Appendix A of the plan named below); restated for this worktree at session
3's start ("merge approval granted for current worktree").
**Plan of record**: `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md` (v0.6; the v0.7
changes, reviewed, are in `tmp/reeval/v1_1/plan_v0_7_REVIEWED.md`).
**Pre-registration of record**: `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md`, still v1.0 (sha256
`8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba`); its log
`reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md` holds every ruling, the four of 2026-12-05
included (this handoff's pull request lands them).
**Running log (read first)**: `tmp/reeval/RUNNING_LOG.md` in the worktree (every step, agent record and ruling, UTC).
**Agent rules**: every brief extends `tmp/reeval/briefs/COMMON_RULES.md`, `COMMON_RULES_S2.md` and `COMMON_RULES_S3.md`.
`COMMON_RULES_S3.md` says v1.0's sha256 binds "until v1.1 is pushed" and lists only the 2026-12-04 rulings: once item 1
lands, add a session-4 addendum beside them (v1.1's sha256; the four rulings of 2026-12-05) before briefing any agent.

## Goal

Continue the reevaluation of why the LMU equities skill study found no skill (lines LD, L0 to L5 and the synthesis S;
explanations E0 to E7). Each line is designed, run, reviewed by independent adversarial lanes, landed and merged. The
next step is pre-registration v1.1, which every later line reads.

## Done in session 3

| What | Where | When (UTC) |
| --- | --- | --- |
| L1 part 2 (the L1 note v0.5, `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md`) rebuilt on main's American spelling (juniper-ml#2832); the catalog's output fields `key`/`raw_key` renamed `source_id`/`raw_id` (the pinned gitleaks read 11 citation keys as credentials, 26 findings; clean after, control 26); `norm_title`'s dash defect fixed (PRISMA duplicates 339 to 341, screened 1,649 to 1,647); the 07:21:04Z rulings recorded; one-lane landing check (0 BLOCKER, 1 MAJOR, 4 MINOR, 6 NIT; 12 fixes) and one locator from L2's review | juniper-ml#2909, squash `c3126409` | merged 08:01:00 |
| L2 part A (the L2 note v0.2, `notes/JUNIPER_2026-12-04_JUNIPER-RECURRENCE_LMU-EQUITIES-BEST-PRACTICES-GAP-ANALYSIS.md`): two blind HIGH lanes (S: 2 BLOCKER, 7 MAJOR, 12 MINOR, 3 NIT; R: 0, 3, 7, 1), an editor (56 fixes; R1 on in-fold blocks; c = 5 bp re-run; L = 2h, the model confidence set's level and R3 at the forecast level; Clark and McCracken 2001 fetched), a check of the editor (0, 1, 10, 7; 28 fixes) | juniper-ml#2912 | NOT merged at writing: its CI run sat queued from 09:47:48Z behind 64 queued runs (Actions operational: concurrency, not an outage), so `safe_merge` refused at 2,800 s with six required checks absent and disarmed its net. Re-run at 10:35:41Z: it clamped `--timeout 14400` to its 3,300 s ceiling (`tmp/reeval/s3_safe_merge_2912b.log`), re-armed the net and updated the branch (head `094e4611`; content commit `74318a75`); if CI has not finished by about 11:31Z it refuses and disarms the net again |
| The Overtoad's four rulings of 2026-12-05T10:01:10Z, as rows of the pre-registration's log | this handoff's pull request | asked 09:48:48 (transcript) |
| Pre-registration v1.1: DRAFT (every ruling of 2026-12-04, every moved number computed twice), FINAL with the 2026-12-05 answers (`fb054b64...`), its one-lane HIGH fidelity review (push-with-fixes: 0 BLOCKER, 1 MAJOR, 5 MINOR, 11 NIT; every number re-derived by two paths, v1.0's first), and all 22 of its fixes applied: `preregistration_phase1_v1_1_REVIEWED.md` (sha256 `705b5d9e6f39e885...`) and `plan_v0_7_REVIEWED.md` (`b56be09867b2c0d8...`) | `tmp/reeval/v1_1/`, `tmp/reeval-v1_1-review/` | review 10:51Z |

**The Overtoad's rulings of 2026-12-05T10:01:10Z** (verbatim in the log's last four rows; asked in one question):

- L1's items, "Adopt all five": (g) PR-2.2 widens only a headline chosen after the evaluation results were seen; (h)
  PR-2.3 maps an R2 computed exactly from reported losses on the same rows; (i) S2 treats a pretrained model's training
  data as inputs (PASS only if they provably end before the evaluation period, FAIL if into it, UNCLEAR if undisclosed);
  (k2) the per-claim screen is S1 and S5 per claim, S2 per specification, S3 and S4 per source; (O1) an R2 against a
  zero forecast, where the source reports the historical mean as the worse benchmark, is a lower bound only.
- Conventions, "Adopt all five": (l) authors by ORCID, else full name; (m) reviews coded "discovery only"; (O2) PR-2.1's
  squared Sharpe ratio is the conditional one; (d) also puts U3's threshold, theta and q on the noise-corrected scale;
  (J6) its result is reported beside E1's share (PR-6.6 unchanged).
- P1, U1's test: "Amend: forward demeaning", with the note "let's keep, evaluate, and display both of these. error
  differences over longer horizons is a signal i'm interested in evaluating." Read (and so told to the Overtoad, who
  may correct it): the amended statistic decides U1; PR-1.3's statistic is computed and displayed beside it with its
  measured size; the ratio of their standard errors is evaluated and displayed at every horizon.
- P2, U2's null: "Forecast verdict + method beside": forecast-level verdicts (Giacomini and White's conditional null;
  Bartlett at 2h lags with fixed-b critical values at h 1, R1 at h 2 to 63), the method-level test (Bartlett at b = 1,
  fixed-b critical value 3.764) reported beside every U2 verdict with its measured size.

## Remaining, in order

1. **Land pre-registration v1.1** (one pull request).
   - Land it after juniper-ml#2912 and this handoff's pull request (it carries the log's 2026-12-05 rows), on current
     `origin/main`. Start from `tmp/reeval/v1_1/preregistration_phase1_v1_1_REVIEWED.md` (sha256
     `705b5d9e6f39e8851c62e477bc611dd331ff22108c1301ffb6090b83b13bcf2d`: the FINAL with the fidelity review's 16
     fixes applied; the review's record is `tmp/reeval-v1_1-review/findings.txt` and its final message is in the running
     log) and `tmp/reeval/v1_1/plan_v0_7_REVIEWED.md` (its 6 fixes applied). The review's MAJOR, V11-1, is applied: the
     "measured size" figures are credited to line L2, leaving open whether L5 measures its own. No second review is
     owed for the fixes themselves, but run a one-lane fidelity check of the whole pull request (scripts, notes, plan)
     before the push.
   - Freeze v1.0 as `reports/2026-12-03_lmu-skill-reevaluation/validation/frozen/prereg_v1_0.md` (the precedent:
     `prereg_v0_1.md`, `prereg_v0_2.md`), replace `preregistration_phase1.md` with v1.1, update the sidecar
     `preregistration_phase1.sha256`, and add the v1.1 row to the log (drafted at the end of `tmp/reeval/v1_1/CHANGES.md`). Archive
     the fidelity review (`tmp/reeval-v1_1-review/`) and the pre-push check under `reports/2026-12-03_lmu-skill-reevaluation/validation/`
     (as `validation/prereg-r1/` was) and fill `<record path>`, `<v1.1 sha256>` and the dates in that row and in the plan's
     P11; update the README's "The Phase-1 pre-registration" table (it still says v1.0: add the frozen v1.0 and the review
     record); log v1.1's sha256 in the running log (v1.1's header says it is recorded there).
   - Move the 13 scripts' constants (`tmp/reeval/v1_1/script_constants.txt`): `PREREG_SHA256`, `PREREG_VERSION` "v1.1"
     and the refusal messages that name v1.0 (`l2_claims`, `l2_ocr`); move `l0_checks` and `l0_n8_recompute` together
     (one checks the other). Prove each script's cheapest check accepts v1.1, on copies or with outputs redirected:
     `l2_repro_check` rewrites the committed `l2/repro_check.json` (listed in `l2/SHA256SUMS`). Re-grep first: the L2
     editor moved `l2_claims`'s lines (now 137 and 147) and `l2_repro_check`'s (52), and changed three L2 scripts'
     sha256, after `script_constants.txt` was written.
   - Traps: `util/ad-hoc/2026-12-04_lmu_reeval_l4_envs.py`'s `--verify` rejects its committed
     `reports/2026-12-03_lmu-skill-reevaluation/l4/environments.json` (it records v1.0) once its constant moves: re-record
     it without rebuilding the environments. The L2 note's D4.10 table records the four changed L2 scripts' sha256: move
     them. The L0 note (`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-VS-VOELKER-2019-IMPLEMENTATION-AUDIT.md`)
     records four moving scripts' sha256 (`l0_checks`, `l0_n8_recompute`, `l0p_annotations`, `l0p_ledger`); it and the LD
     note (`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-EQUITIES-DATASET-AUDIT.md`, which records no moving script's) are
     sha256-pinned (`reports/2026-12-03_lmu-skill-reevaluation/validation/l0-review/editor_output_verification.json`,
     `reports/2026-12-03_lmu-skill-reevaluation/validation/ld-review/editor_E5_output_verification.json`) and keep British
     spelling: record the broken script pins rather than rewrite them. The L3 note
     (`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-TOPOLOGY-VISUALIZATION-SURVEY.md`) is neither pinned nor British (#2832
     converted it): add the new `l3_topology_viz` sha256 beside the `ea07ec3f` its line 8 records.
   - The plan's v0.7 from `tmp/reeval/v1_1/plan_v0_7_REVIEWED.md`: P01 to P06 and P08 to P12 (the review dropped P07 as
     not forced and amended P01 and P10; the pre-review `plan_v0_7.md` is superseded).
   - Record the outcomes: the L2 note's "For the Overtoad" gains the 10:01:10Z rulings, and
     every sentence that still treats P1 or P2 as open or only recommended changes with it (its Status line, Part 1,
     D4.0 to D4.3, D4.7's table, D4.8 items 9 and 10, D4.9: the L1 note's L1PL-1 was this defect); the L1 note's Part 7 item 1 and
     Part 9 item 1 mark (g), (h), (i), (l) and (m) ruled; the evidence README
     (`reports/2026-12-03_lmu-skill-reevaluation/README.md`) gains an `l2/` section (it has none).
   - Gates: G-TMP, G-PATH, the CodeQL prescreen, `tmp/reeval/checks/unused_module_loopvars.py`, no redundant lambda,
     pre-commit (it skips `reports/` by configuration: check those files directly), the doc links with `--exclude tmp`,
     the pinned gitleaks with a control, and the draft-hits helper
     (`util/ad-hoc/2026-11-30_british_spelling_sweep_draft_hits.py`, with codespell's `dictionary_en-GB_to_en-US.txt`
     under `tmp/reeval/venvs/codespell/`) on every new sentence. Then
     `tmp/reeval/checks/signed_pr.py open` and `util/safe_merge.py`.
2. **L1 part 3** (the rulings unblocked it; before any PES value or E5 verdict): regrade the catalog under the per-claim
   screen and rulings (g), (h), (i), (l), (m) and O1; screen every new source under them; snowball until PR-5.6's
   stopping rule (round 2 left 1,535 and 1,134 filtered citers unscreened, four HTTP 429 arXiv searches and 97
   E-PRIORITY records); seek the 41 records kept and never sought; find routes to the 29 unreachable reports; screen
   the two unscreened RQ8 sources and `m6_2023`. The L1 note's Part 9 is the list.
3. **Phase 2** (as #2787's item 5): LD's PR-4.6 re-selection (a logged deferral, about 2 CPU hours, before E0's share);
   L2 part B (its result review: MEDIUM, three lanes, the third HIGH); L4's comparisons C1 to C4 and C6 (environments
   ready); C5 under L5's pre-registration; **L5's pre-registration** (after items 1 and 2: it fixes the pre-registration's
   Part 9 as v1.1 amends it, the plan's Part 10, the L2 note's D4.8 items 1 to 13, and P1 and P2 as ruled; it gets its
   own review round before any L5 run); Q7 Phase C; L3's V7.
   - Open for L5's pre-registration or the next question (the v1.1 drafter): whether "evaluated" (the standard-error
     ratio) means an interval or a test; whether "measured size" is L2's synthetic figure or L5's own (v1.1 credits
     the figures to line L2: V11-1). U2's absence-claim route is settled (V11-7, applied: R2's upper bound read at the
     forecast level by the route U2's verdict takes at h). PR-3.1's bootstrap is oversized at the forecast level too (0.080 to 0.152) and still
     decides the share bounds and U3's threshold: it needs a later ruling.
4. **Small**: the parent `Juniper/AGENTS.md` conda table still lacks a `JuniperRecurrence` row (the Overtoad's file;
   told again on 2026-12-05); V4's deferred L3V4R-5 and the L3 note's status line at V4's next redraw
   (`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-TOPOLOGY-VISUALIZATION-SURVEY.md`); the memory index `MEMORY.md`
   is 24.6 KB against its 20 KB target (housekeeping left since session 2: compact by retiring entries into hubs, never
   by stripping hooks; edit it by content, never by position, since other sessions append to it).

## Traps met in session 3

- **A stale handoff.** Check `git ls-tree --name-only origin/main prompts/thread-handoff_automated-prompts/` for a newer
  handoff of this arc, and `python3 util/ad-hoc/2026-11-30_peer_session_task_scan.py` for a live holder, before acting.
- **The Write tool overwrote an existing file** (`tmp/reeval/checks/logline.py`; it said "updated", not "created").
  Recovered from the earlier session's transcript with `tmp/reeval/checks/recover_write.py`. Read before writing.
- **The worktree guard** refuses `$var`, loops and `$(...)` in any command that names git, and the word "git" inside a
  logged text. Use `git ls-tree -r origin/main > file` plus `tmp/reeval/checks/s3_classify_vs_main.py`, and `git restore
  --pathspec-from-file=<list>`.
- **Rebuilding on converted files**: `git merge-file -p LOCAL BASE MAIN`, conflicts to LOCAL
  (`tmp/reeval/checks/s3_take_local.py`), then the draft-hits helper (codespell 2.4.1's dictionary is in
  `tmp/reeval/venvs/codespell/`). Generated outputs that a `SHA256SUMS` records keep their spelling; lane findings
  convert; quoted program output and proper names stay.
- **A clean secret scan needs a control**: rescan the pre-change copy (`tmp/reeval/l1p2_scan/`: 26 findings).
- **The SEC cache's trust ends 2026-12-10T13:14:52Z** (`reports/2026-12-03_lmu-skill-reevaluation/infra/setup_record.json`,
  `trusted_by_juniper_data_until_utc`): after it, a run that rebuilds data through juniper-data fetches live SEC data.
  Before any such Phase-2 run, re-extract by hand as #2787's trap says (`tar -xzmf`; `-m` restarts the trust);
  re-running `util/ad-hoc/2026-12-03_lmu_reeval_setup_pins.py` does not do it.
- **The answer time** of an AskUserQuestion is the first timestamped transcript record carrying it
  (`tmp/reeval/checks/answer_time.py`): 10:01:10Z here.
- **R1 has landed** (juniper-recurrence#256, merged 2026-12-04T09:11:03Z; R3's model half, #261, at 22:03:35Z). A run
  against a post-R1 model (L5's arms on the fixed model; Q7 Phase C if it leaves the pins) must not use the study
  harness's fast path (`_fast_fit_predict` drops the constant-column mask and silently reproduces unguarded numbers):
  use the slow path or a new harness version that passes the mask, and run `fast-check` first (running log,
  2026-12-04T08:59:50Z). The pinned 0.6.0 runs are unaffected. The R1 to R4 arc is now held by
  `velvet-stirring-hippo-e0` (transcript `6b6bf600`, started 2026-12-05T06:48:40Z; confirm with the peer scan): what
  bears on R1 to R4 goes to it first (the plan's Part 4.3).
- `safe_merge.py` merges through its armed net; read its `MERGED` line. It clamps `--timeout` to 3,300 s, and any refusal
  (a timeout, three BEHIND cycles, a transient BLOCKED) disarms the net: re-run it.
- Still live from #2787's traps: `push_signed_commit.py --expected-head` takes the full head SHA (`gh pr view N --json
  headRefOid`); a landed script that loses a function or constant fails Sequence Safety unless a commit's last paragraph
  is `Allow-Symbol-Loss: func:<name> const:<name>`; a commit message naming a git command goes in `--commit-body-file`;
  the pinned gitleaks (v8.24.3) runs by full path in a plain command,
  `/home/pcalnon/.cache/pre-commit/repotw5tescj/golangenv-system/bin/gitleaks dir <dir> --config .gitleaks.toml --redact`;
  start background work before any AskUserQuestion (one answer took 4 h 12 min on 2026-12-04).

## Verify the starting state

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor
git fetch origin main && git log -1 --oneline origin/main     # at or after the pull request that lands this handoff
gh pr view 2909 --repo pcalnon/juniper-ml --json state --jq .state    # MERGED
gh pr view 2912 --repo pcalnon/juniper-ml --json state,autoMergeRequest --jq '[.state, (.autoMergeRequest != null)]'   # ["MERGED",false]; ["OPEN",false]: a refusal disarmed the net, re-run `python3 -u util/safe_merge.py --repo juniper-ml --pr 2912 --merge-method squash --execute`
sha256sum reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md   # 8f161232... (v1.0 until item 1 lands)
tail -4 reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md | cut -c1-60   # four rows, 2026-12-05T10:01:10Z
sha256sum tmp/reeval/v1_1/preregistration_phase1_v1_1_REVIEWED.md   # 705b5d9e... (item 1's starting text)
PYTHONDONTWRITEBYTECODE=1 /opt/miniforge3/envs/JuniperCascor1/bin/python -B util/ad-hoc/2026-12-03_lmu_reeval_pinned_env.py check >/dev/null && echo pins-ok
git status --short | wc -l      # 13 at drafting: L2 part A's 12 entries (42 files) and the log; 0 after both merge and the ff
tail -15 tmp/reeval/RUNNING_LOG.md
```

## Git status at handoff

Branch `worktree-snug-conjuring-meteor` at `c3126409` (main after #2909); `origin/main` has moved on (other sessions'
merges). Nothing is committed locally: every landing goes through `util/open_signed_pr.py` (via
`tmp/reeval/checks/signed_pr.py`) and `util/push_signed_commit.py`. Uncommitted: L2 part A's 42 files (blob-identical to
#2912's content commit `74318a75`; its head is now `094e4611`, safe_merge's update-branch merge of 10:35:47Z) and the pre-registration log's four 2026-12-05 rows (this handoff's pull request lands them).
After #2912 and this handoff merge, fast-forward: compare each local copy with `git ls-tree -r origin/main` blob
hashes (`tmp/reeval/checks/s3_classify_vs_main.py`), move the identical untracked copies aside (session 3 used
`tmp/reeval/ff_backup_s3/`), restore the identical tracked ones with `git restore --pathspec-from-file=<list>`, then
`git merge --ff-only origin/main`.

## Scratch to keep (the retention rule; `git worktree remove` deletes this worktree's `tmp/`)

Everything #2787 listed, and from session 3: `tmp/reeval/v1_1/` (item 1's input), `tmp/reeval-v1_1-review/`,
`tmp/reeval-l2r/` (`frozen/`, both lanes, the editor, the check; lane R's 211 MB of raw records),
`tmp/reeval-l1p2-landing/`, `tmp/reeval/s3_*` (the pre-rename copies, scans and PR lists), `tmp/reeval/ff_backup_s3/`,
`tmp/reeval/venvs/codespell/`, the briefs `COMMON_RULES_S3.md`, `L2A_REVIEW_COMMON.md`, `L2A_EDITOR.md` and
`PREREG_V1_1_DRAFT.md`, and the helpers in `tmp/reeval/checks/`; also `tmp/reeval/handoff-validation-s2/` and
`tmp/reeval/handoff-validation-s3/` (the two handoffs' validation records). Three session-3 lane briefs were inline
prompts, kept only in transcript `d2d705d6` (the L1 part 2 landing check at 07:07:21Z, the L2 editor's check at
09:14:24Z, the v1.1 fidelity review at 10:17:48Z).

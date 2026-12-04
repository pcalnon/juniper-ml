# Handoff: LMU skill-study reevaluation, session 2 -- V4 and Q7 Phase B landed, six owner rulings recorded; next: land L1 part 2 (secret-scan false positives first), review L2's D4 rulings, write pre-registration v1.1

**Written**: 2026-12-04 (UTC) by session `snug-conjuring-meteor-37` [d9df28], worktree
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor`.
**Predecessor**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-03_lmu-reeval-phase1-landed-owner-questions-l1-part2-phase2-next.md`.
**Merge approval**: granted by the Overtoad for this arc (the plan's Appendix A); restated by the Overtoad on 2026-12-04 at the
start of this session ("merge approval granted").
**Plan of record**: `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md` (v0.6).
**Pre-registration of record**: `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md`, still v1.0 (sha256
`8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba`); its log
`reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md` holds every ruling in the Owner rulings list below but the L3-message one, which the L3 note's validation record holds
(`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-TOPOLOGY-VISUALIZATION-SURVEY.md`).
**Running log (read first)**: `tmp/reeval/RUNNING_LOG.md` in this worktree (every step, agent result and ruling, in UTC).
**Agent rules**: every brief extends `tmp/reeval/briefs/COMMON_RULES.md` and `COMMON_RULES_S2.md` (templates: `L1P2_REVIEW_COMMON.md`, `L2_D4.md`): `JuniperCascor1` with `-B` and `PYTHONDONTWRITEBYTECODE=1` (`-I -B` on fetched files); `activate()` first, ONE BLAS thread for any study cell, workers re-activate; the harness's functions in process (its `sweep` and `parity` run git outside the worktree); User-Agent `lit-review/1.0`; nothing price-derived committed (`tmp/reeval/ld/rows/`); before each push, beside G-TMP, G-PATH, the CodeQL prescreen, pre-commit and the doc links (`--exclude tmp`): `tmp/reeval/checks/unused_module_loopvars.py` and no `lambda x: f(x)` (the prescreen misses both: #2771, #2776); a PNG, JPG or SVG goes as a Git LFS pointer (#2774). Both files predate this handoff: first add a session-3 addendum beside them (PR-1.3 was ratified at 01:35Z and its values changed at 07:21Z, where both still say PROPOSED; from item 3 on, v1.1's sha256 replaces the v1.0 sha256 both state and every script they govern must hold).

## Goal

Continue the reevaluation of why the LMU equities skill study found no skill (lines LD, L0 to L5 and the synthesis S;
explanations E0 to E7). Each line is designed, run, reviewed by independent adversarial lanes, landed and merged.

## Done in session 2

| What | Where | When (UTC) |
| --- | --- | --- |
| Figure V4, the dead-mode map (L3 follow-up), one-lane review, fixes applied; the 01:35Z rulings logged | juniper-ml#2785, squash `efe1ed38` | merged 02:36:43 |
| The `JuniperRecurrence` conda spec (Q7 Phase B) and three AGENTS.md lines | juniper-recurrence#254, squash `0acf0f1a` | merged 02:16:23 |
| V4's reviewed finding on juniper-recurrence#248 (numpy's eigenvalues of A: 0.21 relative error at d 32) | issuecomment-7399147037 | 02:37 |
| `JuniperRecurrence` created on the host from #254's spec (909 MB; py 3.14.10; the three repo packages NOT installed) | `/opt/miniforge3/envs/JuniperRecurrence` | 02:17 to 02:19 |
| L4 reference environments K1 (keras-lmu 0.9.0, TF 2.19.1, py 3.12), K2 (s4 `e757cef5` matrices, torch CPU), K3 (nengolib 0.5.2, py 3.8; runs, unproven) | `tmp/reeval/venvs/l4-k{1,2,3}`, whose interpreters live in `tmp/reeval/l4/uv/python` (with uv's hard-linked cache: 3.23 GiB, all in this worktree's `tmp/`; keep both) | 01:55 to 02:11 |

**Owner rulings** (verbatim in the log; asked with AskUserQuestion):
- 01:35:00Z: PR-1.3's Q6 table ratified, subject to a source check; L1's candidates (a) signed mappings, (b) one-sided
  95% bounds in PR-5.4, (c) information ratios not mapped, (d) delta_3 on the noise-corrected QLIKE ratio (stated in
  L5's pre-registration); L0's J6 as a one-change arm in L5's design and P4's ledger grade kept, S reporting E1's and E3's shares under both readings; the L3 message
  "but rewrite it as described." was not the Overtoad's.
- 07:21:04Z, after the reviewed source check: c = 5 bp per round trip; U2's market Sharpe 0.40 rising to 0.45
  (Delta S^2 = 0.0425 a year); delta_3 stays 0.02; PR-5.2's screen graded PER CLAIM.

The peer R1 to R4 session (`pure-giggling-flask-46` [1e70e1] in ListAgents since 07:48Z, when its message arrived (the message's own "~08:05Z" is a clock slip), successor of `enchanted-jingling-mccarthy-dd`; the holder has changed at least three times, so confirm the holder and note its `[ref]`; whatever bears on R1 to R4, L2 part B's representation practices included, goes to it first: plan Part 4.3) knows: #248 is unowned (ruling Q3), R1 lands
a 1e-8 guard now, R2 merged as juniper-recurrence#251, V4's numbers and the new environment (the last two went to `-dd` at 02:37Z, msg e5c0e75e; the successor's 07:48Z message mentions neither, so confirm it has them).

## Done but NOT landed (local in this worktree)

- **L1 part 2**: the note `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md` v0.4,
  `reports/2026-12-03_lmu-skill-reevaluation/l1/` (incl. `q6_values_check.{json,md}`, `determinability.json`),
  `reports/2026-12-03_lmu-skill-reevaluation/validation/l1-review-p2/`, edited `util/ad-hoc/2026-12-03_lmu_reeval_l1_{build,common,verify_citations}.py`,
  new `util/ad-hoc/2026-12-04_lmu_reeval_l1_{c_view,part2_edits,q6check,review2_edits}.py`. Reviewed (lanes F2, C2) and
  edited: verify 874 checks, 0 FAIL, 0 UNVERIFIED. The README's part-2 `l1/` text is saved at
  `tmp/reeval/README_with_l1p2_l4_q7.md`.
- **L2 part A (the D4 rulings)**: `notes/JUNIPER_2026-12-04_JUNIPER-RECURRENCE_LMU-EQUITIES-BEST-PRACTICES-GAP-ANALYSIS.md`,
  `reports/2026-12-03_lmu-skill-reevaluation/l2/`, `util/ad-hoc/2026-12-04_lmu_reeval_l2_*.py` (9). NOT reviewed.

## Remaining, in order

1. **Land L1 part 2.** The pinned scanner (v8.24.3, main's config) reports 26 `generic-api-key` FALSE POSITIVES on 11
   distinct citation keys (letters and a year, most with a suffix): 21 after the JSON fields `key`/`raw_key`
   (`catalogue.json` 16, `q6_values_check.json` 5; 10 distinct keys), two literals each in `q6check.py` and `review2_edits.py`, and one prose line in
   `lane-C2_findings.txt` (its line 335: two citation keys listed, comma-separated, after the word "keys"); report `tmp/reeval/l1p2_scan_report.json` (over `tmp/reeval/l1p2_pr_files.txt`'s 38 entries, 12 of which this
   handoff's PR lands; L1 part 2's PR is the other 26 plus `README.md`, which both PRs change). The repo allows
   only commit-scoped `.gitleaksignore` entries, and main's push scan (`--no-merges --first-parent`) would see a squash
   commit no PR-time entry covers. Recommended: rename those two output fields (for example `id`/`raw_id`) in the
   build and q6check outputs,
   restructure the four code literals, replace that one comma in the archived copy with a
   stated note, change the readers with them (`2026-12-03_lmu_reeval_l1_verify_citations.py:266` reads `source["key"], source["raw_key"]`; `review2_edits.py`; L2's `2026-12-04_lmu_reeval_l2_sources.py:349` indexes L1's catalog by `s["key"]`, and L2's `sources_catalog.json` already records a stale sha256 of it, `eb71a919` against today's `a75448b5`: change that reader too; item 2's editor then re-runs its `verify` (its `fetch` re-fetches nothing already on disk), `2026-12-04_lmu_reeval_l2_rulings.py build` and `sha256sums` (`d4_rulings.json` records the sources catalog's sha256), and moves the script's sha256 in the L2 note's D4.10 table (`ce748693` today); tell item 2's lane), check L1's `norm_title` for the dash defect L2's note D4.9 found in its twin, record the 07:21:04Z rulings in the note (v0.4 was edited at ~03:03Z, before them: its Parts 7 and 9 still call item (k) open, it twice calls the screen unit "a post hoc question for the Overtoad", and its Part 7 item 1 leaves (f) pending), re-run build, q6check and verify (`-I -B`, per their docstrings; build reads `tmp/reeval/l1/cat/`), drop from `tmp/reeval/l1p2_pr_files.txt` what the handoff PR lands except `README.md`, apply to main's README only the `l1/` hunk of the saved one, and prove 0 findings with the pinned scanner before opening the PR.
   Alternatives: ignore entries plus a merge-commit merge (check that main-verify tolerates it), or an allowlist in
   `.gitleaks.toml` (a policy change: the Overtoad's).
2. **L2 part A's review**: the D4 rulings' own lane (plan Part 7), at HIGH rigor (Part 4.5: L2's recomputation lane is HIGH), re-fetching every source behind a ruling and re-running
   the size simulations on its own seeds (about 3.7 CPU h and 680 MB of raw records last time: state the budget), attacking what the note's D4.9 discloses for the review lane; tell it the line ran at c = 10 bp (`COST_ROUND_TRIP`, `2026-12-04_lmu_reeval_l2_size_sims.py:85`; D4.3's net-of-cost size), superseded at 07:21Z, so that figure is re-run at 5 bp or labeled; then an editor; then, in ONE question with L1's open post hoc candidates ((g) a headline chosen among several, (h) an R2 computed from reported losses, (i) a pretrained model's training window, (l) author identity, (m) the coding of reviews, Observations 1 and 2: `tmp/reeval/l1/proposed_prereg_note.txt`; the L1 note's Part 9 item 1 makes (g) to (i) a gate on part 3), two post hoc proposals go to the Overtoad: U1's block
   t is oversized on PR-1.3's statistic (0.067 to 0.292 at nominal 0.05; forward demeaning gives 0.037 to 0.056 on the light readout, mean of two runs), and
   U2's null read at the forecast level (post hoc, DR-8; R1, worst cell 0.054 to 0.063), because the pre-registered
   method-level null fails every admitted route (0.38 to 0.70). Land L2 part A (archive `tmp/reeval/l2/LOG.md`'s decision-rule freeze lines under `validation/`, as LD did, since the note cites that gitignored log; re-scan with the pinned scanner: clean on 12-04).
3. **Pre-registration v1.1**: once item 2's ONE question is answered (it is the first to carry L1's open candidates: the four the L1 note's
   Part 7 item 1 still lists, (g) PR-2.2's headline chosen among several, (h) PR-2.3's R2 computed from reported losses, (i) PR-5.2's
   S2 for pretrained models and (l) PR-5.3's author identity, plus (m) and Observations 1 and 2 from `tmp/reeval/l1/proposed_prereg_note.txt`; do not ask them a second time), ONE new version carrying every ruling above and every ruling that question returns: PR-1.3's values,
   PR-2.1's SESOI_U3, PR-2.3, PR-5.2 (S1 and S5 per claim and S2 per specification: the reading behind the per-claim counts the Overtoad was shown, the L1 note's Part 7 item 1; if unsure, add it to item 2's question), PR-5.4, Part 9 (J6 arm, P4 both ways) and PR-0.7's list; and every number the new values move: PR-2.1's SESOI_U2 formula (line 326 hard-codes S_h 0.50 and DeltaS2 0.11), PR-1.3's magnitudes table, its crossing near h 1.7 and its borrow-fee remark (part A: HIGH), PR-2.3's fifteen times SESOI_U2,1 and PR-3.4's 0.00044 (now about 0.0003 for U1 and 0.00017 for U2 at h 1, crossing near h 1.3: recompute); the sha256 sidecar; a
   log row; every script constant moved to the new sha256 in the same pull request (PR-0.3: the seven `2026-12-03`
   scripts that hold it, plus `util/ad-hoc/2026-12-04_lmu_reeval_l3_v4_output_checks.py`, `util/ad-hoc/2026-12-04_lmu_reeval_l4_envs.py`
   (its `check_prereg()` runs first in every mode) and the four L2 scripts that hold it: `claims`, `common`, `ocr`,
   `repro_check`; 13 at drafting (L4 comparison scripts written before v1.1 add to them): list them by grepping `util/ad-hoc/*lmu_reeval*` for `8f1612320afb`; each `PREREG_VERSION` (ten of the 13 hold one) moves too, as does the "v1.0's" in `l2_claims`'s and `l2_ocr`'s refusal messages; the archived reviewer script `validation/l3v4-review/r3_eigen_and_counts.py` stays as archived); a
   one-lane fidelity review before the push; the plan's v0.7 aligned.
4. **L1 part 3** (before any PES value or E5 verdict): first, once (g) to (i) are ruled, regrade the catalog to the per-claim reading (the 07:21Z ruling; the note's Part 9 item 1; it applies per source today: 12 of the 41 screened sources pass, 23 per claim) and screen every new source under it; snowballing until PR-5.6's stopping rule (round 2 left 1,535 and 1,134 filtered citers unscreened, four HTTP 429 arXiv searches and 97 E-PRIORITY records); the 41 records kept and
   never sought (ten are market-return studies; two more, Andersen, Bollerslev and Meddahi 2004 and Hansen and Lunde 2006, bear on ruling (d)'s noise floor); routes to the 29 unreachable reports (Goyal, Welch and Zafirov;
   Rapach, Strauss and Zhou; Jegadeesh 1990; Avramov, Cheng and Metzker among them); the two unscreened RQ8 sources
   and `m6_2023`.
5. **Phase 2 and on**: LD's PR-4.6 re-selection (a logged deferral, about 2 CPU h by the LD note's reviewed estimate, before E0's share); L2 part B;
   L4's comparisons C1 to C4 and C6 (environments ready; K5's author must not have read the model; Part 4.2 runs them beside L2 and L5's pre-registration, and C1 to C4 gate L5's tiers 2 and 3, so they may start during the owner waits); C5 only under L5's pre-registration (plan Part 4.2: its Mackey-Glass runs are T2.1's, made once; plan Part 9's C5 row: its rung order is fixed there; gate G1 binds it; plan Part 4.8: time one epoch per configuration and write the budget first); L5's pre-registration
   (after items 1 to 4; it fixes the pre-registration's Part 9 as v1.1 amends it, the plan's Part 10 and the L2 note's D4.8, then gets its own review round before any L5 run: plan Parts 4.2 and 4.5); Q7 Phase C (reproduce the study in `JuniperRecurrence` from the pinned wheels in `tmp/reeval/pins/wheels/`, never an editable install from the primary checkout; bit-exact or every difference documented, plan Part 4.4; first decide what the Q7 agent left open, the `[torch]` and `[bench*]` extras, `pypdf`, and juniper-ci-tools and pre-commit, which no pyproject declares: `tmp/reeval/q7/AGENT_REPORT.txt`; runs stay on `JuniperCascor1` until it passes, PR-8.2, so it precedes any L5 baseline run there); L3's V7, from L5's T3.2 fits.
6. Small: the parent `Juniper/AGENTS.md` conda table needs a `JuniperRecurrence` row (the Overtoad's file; told at 02:15:06Z, before #254 merged and the environment existed: remind them now that both are true);
   V4's deferred L3V4R-5 (figure text) at its next redraw, with the L3 note's status line (line 6 on main still says V4 is unreviewed); the L1 and L3 notes' British spellings are the spelling sweep's again: its last PR (item 4 of the handoff juniper-ml#2786 put on main at 07:52Z) converts this arc's residue, the L1 note (65 words), the L3 note (10), the pre-registration log (3), the reevaluation README (1), `validation/prereg_round1_record.md` (4) and 15 new tracked `.txt` files, mostly lane findings, regenerated from main just before upload. That handoff names this arc's session `abstract-wiggling-beacon-f1` and will message it when the PR opens: tell that arc's holder ours, and pass on that the L3 note's decision-rule paragraphs are durable copies of sha256-recorded scratch files such as `tmp/reeval/l3/decision_rules.md` (`2f9386f4`). (The 01:35Z L1-candidates log row's "catalogue", "catalogued" and "labelled" were corrected in the pull request that lands this handoff.)

## Traps met this session

- The owner's second answer took 4 h 12 min (03:09 to 07:21Z): start background work before any AskUserQuestion.
- The worktree guard refuses a command that names git in a complex form: the word `gitleaks` inside `$(...)` or a
  variable, `--exclude-dir=.git`, heredocs, a loop or a `$var` in any command whose text contains git (`--config .gitleaks.toml` counts), an API path with `/git/`, and a commit message naming a git command (use `--commit-body-file`). Call the scanner by its full path in a plain command
  (`/home/pcalnon/.cache/pre-commit/repotw5tescj/golangenv-system/bin/gitleaks dir <dir> --config .gitleaks.toml --redact`; the directory is pre-commit's cache, so after a cache clean find the binary again under `~/.cache/pre-commit/`).
- `push_signed_commit.py --expected-head` needs the real full SHA (`gh pr view N --json headRefOid`).
- Removing a function from a landed script fails Sequence Safety: waive it with `Allow-Symbol-Loss: func:<name>
  const:<name>` as the last-paragraph trailer of a commit in the PR (#2785).
- `safe_merge.py` can REFUSE on a transient `mergeStateStatus=BLOCKED` with every check green (it disarms its net):
  re-run it (#254). It also gives up after three BEHIND cycles on a busy main (#2778): re-run it.
- Spelling: the sweep CLOSED (ml#2772) before Phase 1 landed, so the predecessor's "leave it to the sweep" went stale; juniper-ml#2786 (07:52Z) has since reopened the sweep for this arc's residue (item 6). A whole-file upload of a file its last PR converts (item 1's L1 note, the README, the L3 note) must start from current `origin/main`'s copy: one built on an older base silently reverts the conversions.
  New text is American; the plan, pre-registration and the L0 and LD notes are sha256-pinned (they keep British).
- juniper-data trusts the extracted SEC cache only until 2026-12-10T13:14:52Z (`reports/2026-12-03_lmu-skill-reevaluation/infra/setup_record.json`; a 7-day mtime trust); after it a run that rebuilds data through juniper-data fetches live SEC data. Re-extract first, by hand: `tar -xzmf <the archive setup_record.json's steps.d_archive.archive names> -C tmp/reeval/archive` (`-m` restarts the trust; the rehomed registries are separate files). Re-running `util/ad-hoc/2026-12-03_lmu_reeval_setup_pins.py` does not do it: its step d verifies a populated `tmp/reeval/archive/` without extracting (line 447), and the run rewrites the committed `setup_record.json`.

## Verify the starting state

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor
git fetch origin main && git log -1 --oneline origin/main     # at or after the PR that lands this handoff
gh pr view 2785 --repo pcalnon/juniper-ml --json state --jq .state          # MERGED
gh pr view 254 --repo pcalnon/juniper-recurrence --json state --jq .state   # MERGED
sha256sum reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md   # 8f161232... (v1.0)
PYTHONDONTWRITEBYTECODE=1 /opt/miniforge3/envs/JuniperCascor1/bin/python -B util/ad-hoc/2026-12-03_lmu_reeval_pinned_env.py check >/dev/null && echo pins-ok
PYTHONDONTWRITEBYTECODE=1 /opt/miniforge3/envs/JuniperRecurrence/bin/python -B -s -c "import sklearn, statsmodels, arch, lightgbm, pandas; print('env-ok')"
git status --short | wc -l      # 36 at drafting: 20 L1 part 2, 11 L2 part A, 5 this handoff's PR lands; 31 after the ff
tail -15 tmp/reeval/RUNNING_LOG.md
```

## Git status at handoff

Branch `worktree-snug-conjuring-meteor` at `efe1ed38` (main after #2785). Nothing is committed locally; every landing
goes through `util/open_signed_pr.py` and `util/push_signed_commit.py`. The pull request that lands this handoff also
carries the log's 07:21Z rows and the L4 and `JuniperRecurrence` environment records; fast-forward after moving aside
the identical local copies, each compared with main's copy first (the 07:22Z fast-forward compared git blob hashes with `git ls-tree -r origin/main`: `tmp/reeval/ff2_main_tree.txt`, `ff2_changed_by_main.txt`); a tracked file the PR changes (the log, the README) is restored, not moved; `tmp/reeval/ff_backup*` holds earlier copies.

**Scratch to keep** (the retention rule; this worktree's `tmp/` dies with `git worktree remove`, so check it first and archive what a record cites): `tmp/reeval/RUNNING_LOG.md` (PR-0.3 names it as a record of the sha256); `pins/` (PR-8.2: every in-process run) and `archive/` (the study archive: LD's re-selection, L2 part B, Q7 Phase C); `l1/` (`cat/` is the build's input for item 1; `raw/`; `proposed_prereg_note.txt` for items 2 and 3); `l2/` (`raw/`; `sim/`, 664 MiB (695 MB) of raw records the committed summaries name by sha256; `LOG.md`); `venvs/` (`l2_check` and `l2_ocr` for item 2; `l4-k1` to `l4-k3`) and `l4/` (its `uv/python` holds those three venvs' interpreters and `uv/cache` the files they hard-link); `q7/` (item 5's open extras, the creation records); item 1's `README_with_l1p2_l4_q7.md`, `l1p2_pr_files.txt` and `l1p2_scan_report.json`; `ld/` (`rulings_frozen.sha256`; `rows/` is price-derived, never committed); `l3/` and `l3v4/` (`decision_rules.md`, sha256-cited by the L3 note); `briefs/`, `checks/`, `ext/abr-fix-mg/`, `lfs_pointers*`, `ff_backup*`, the scan copies and post texts; and every `tmp/reeval-*` lane directory (the frozen plan and pre-registration copies the records cite; the lanes' raw re-fetches).

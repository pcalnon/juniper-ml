# Handoff: LMU skill-study reevaluation, session 5 -- L4's comparisons (juniper-ml#2923) and L1 part 3 (#2924) landed; the rulings of 2026-12-08 logged; next: pre-registration v1.2, then L1 part 4

**Written**: 2026-12-08 (UTC) by session `snug-conjuring-meteor-97` (transcript `ac9751fd`), launched in the arc's own
worktree `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor`, where the arc's
scratch lives (`tmp/`, 12.7 GiB at writing, about 5.5 GiB more than at session 4's handoff: lane R1's rebuilt
environments 3.9 GB sit in `tmp/reeval-l4c-review/`; `tmp/reeval/`, now 8.0 GiB, grew by 1.6 GiB, L4's exchanged
arrays 616 MB and the L4 editor's re-runs 594 MB among it).
**Predecessor**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-07_lmu-reeval-s4-prereg-v1-1-landed-l1-part3-next.md`
(juniper-ml#2920). Its item 1 is done; of its item 2, line L4's comparisons C1 to C4 and C6 are done; the rest of items 2
and 3 carries forward below.
**Merge approval**: granted by the Overtoad for this arc, restated for session 5 ("merge approval granted for this work arc").
**Plan of record**: `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md`, v0.7 (unchanged).
**Pre-registration of record**: `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md`, v1.1 (sha256
`705b5d9e6f39e8851c62e477bc611dd331ff22108c1301ffb6090b83b13bcf2d`). Its log,
`reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md`, gains four rows of 2026-12-08T04:30:09Z in
this handoff's pull request; the candidate texts ruled on are archived beside them,
`reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_2-rulings/RULINGS_NEEDED.txt` (sha256 `7c92da9b...`).
**Running log (read first)**: `tmp/reeval/RUNNING_LOG.md` in the arc's worktree.
**Agent rules**: every brief extends `tmp/reeval/briefs/COMMON_RULES.md`, `COMMON_RULES_S2.md`, `COMMON_RULES_S3.md`,
`COMMON_RULES_S4.md` and `COMMON_RULES_S5.md` (written this session: v1.1 landed; the landing hazards). Write a session-6
addendum before briefing any agent (v1.2 once it lands; the 2026-12-08 rulings).

## Goal

Continue the reevaluation of why the LMU equities skill study found no skill (lines LD, L0 to L5 and the synthesis S;
explanations E0 to E7). Each line is designed, run, reviewed by independent adversarial lanes, landed and merged. Next:
pre-registration v1.2 (the rulings of 2026-12-08), then line L1's part 4 under the scoped stopping rule, then L5's
pre-registration.

## Done in session 5

| What | Where | When (UTC) |
| --- | --- | --- |
| **L1 part 3**: protocol `l1/protocol_part3.md` before any grade; the catalog regraded under v1.1's rulings (`l1/regrade_part3.json`); the 41 kept records (24 cataloged, 15 not retrieved, 1 excluded, 1 unreadable); the 29 unreachable reports (8 retrieved, 21 not); snowballing rounds 2 and 3 (79 and 17 eligible additions; stopping rule NOT MET); 183 review sources; verify 1,946 checks, 0 FAIL, 0 UNVERIFIED. Review (lanes F3 0/2/3/2, C3 0/6/8/3), editor (24 findings: F3-1 Wang mapped, F3-2 the build keeps a squared correlation's sign, C3-1 to C3-3 regrades post hoc; counts both ways in `determinability.json`), and one orchestrator landing edit (the note's Part 2: inline screen grades are parts 1 and 2's). Note `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md` v0.8 | juniper-ml#2924, squash `f5f1d328` | merged 02:49:47Z |
| **L4 comparisons C1 to C4 and C6** with K5, an LMU memory implemented from the paper alone by an agent that opened neither the model nor its docstrings: C1, C4 and C6 PASS; C2 and C3 FAIL at the study's d 24 and d 32, and C3, graded per memory column, at d 16 too (theta 5 and 21): juniper-recurrence#248, confirmed by three references independent of L0's; no new defect. Review (R1 0/0/2/4, a bit-for-bit rebuild and rerun; R2 0/3/3/3; R3 0/1/0/4, K5's 102 tool calls audited), editor (decision-rule addendum 3 in `l4/comparisons/decision_rules.md`, post hoc: C3 per column, PR-6.4 at study points; reruns bit-identical). Note `notes/JUNIPER_2026-12-07_JUNIPER-RECURRENCE_LMU-KNOWN-GOOD-IMPLEMENTATION-COMPARISON.md` v0.2 | juniper-ml#2923, squash `161cde1a` | merged 02:30:51Z |
| The reviewed L4 finding posted on juniper-recurrence#248 | issuecomment-7503679943 | 02:36Z |
| **The Overtoad's rulings** (asked 02:37:14Z by the running log's line, the question's own transcript record 02:37:33Z; one question of four parts; candidate texts R1 to R12): "Adopt all six A" (R1 to R6, before PES), "Confirm all four" (R7 to R10: the review's regrades and the provenance of reposted copies), "A for both" (R11, R12, before E5), "Scope rule, part 4 first" (PR-5.6 counts only additions bearing on E5 or PES, a round complete within its stated keyword filters; L1 part 4 under it; L5's pre-registration waits). Logged as four rows; the text changes in v1.2 | this handoff's pull request | answered 04:30:09Z |

**Counts under v1.1, as landed** (`reports/2026-12-03_lmu-skill-reevaluation/l1/determinability.json`; no PES value, no
E5 verdict): own-ticker UNDETERMINED at every h; cross-sectional determinable at h 10 (class 2: 3 effects, 3 groups);
market-wide at h 10 (class 3: 7, 6), h 21 and 42 (class 2: 7, 6) and h 63 (class 2: 4, 3). PR-5.4: none at h 1 and 2;
Wolff and Echterling at h 3, 5 and 10 (lower bound above 0); two from two groups at h 21 and 42 (no bound); one at h 63.

## Remaining, in order

1. **Pre-registration v1.2**: draft every ruling of 2026-12-08T04:30:09Z into the text (R1 to R12, each candidate A as
   `RULINGS_NEEDED.txt` words it, and PR-5.6's scoping), label each post hoc (PR-0.5); a one-lane fidelity review; then
   land as session 4 landed v1.1 (juniper-ml#2919; its helpers in `tmp/reeval/s4/`: `edit_scripts.py`,
   `prove_checks.py`, written for v1.0 to v1.1 and 13 scripts: adapt them): v1.1 frozen, the sidecar, a log row, and **every script holding v1.1's sha256 moved in the same
   pull request, each one's own check proven to accept v1.2 and refuse v1.1** (`..._l3_v4_output_checks.py` records the mismatch
   instead of refusing, as in session 4; this edit of `..._l3_topology_viz.py` and `..._l0_n8_recompute.py` is item 4's
   "next edit": fix their refusal texts, P-5, in it). Fourteen scripts hold it as a literal
   now: the 13 of session 4 and `util/ad-hoc/2026-12-07_lmu_reeval_l4_compare_common.py` (the other part-3 and L4
   scripts take it from `..._l1_common.py` or `..._l4_compare_common.py`). Line L4's environment record names the
   pre-registration (its `prereg` field: `util/ad-hoc/2026-12-04_lmu_reeval_l4_envs.py --verify` reports "the record
   names another pre-registration" once that script's constant moves) and hashes the plan: re-record it in the same
   pull request, last, after the plan's final edit (`--build record`, then `--verify`; freeze files byte-identical), as
   session 4 did for v1.1. As v1.1's landing did, record v1.2 in the plan's Part 14 (14.6 is v1.1's entry, plan v0.7)
   and in the first two table rows of the evidence README, `reports/2026-12-03_lmu-skill-reevaluation/README.md`.
2. **L1 part 4** (after v1.2): snowballing under the scoped rule. The list is Part 9 of the L1 note,
   `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md` (its "What part 3 did"
   item 3 and "What remains" item 3, Coverage): round 2's 799 and round 3's 370 kept records never sought, round 3's
   26 seeds not run, the 1,625 citers inside the keyword filters never screened (C3-6), P3-S1's unrun last step
   (forward from twelve more roots, then part 1's E-PRIORITY records), 58 of part 2's 93 E-PRIORITY records kept and
   never sought (C3-11), the out-of-sample studies Welch and Goyal cite, never sought or not retrieved (C3-17: the
   comprehensive comparisons the market-wide pools lack), `tsiakas2004` and `patton2011` unscreened, and 90 reports
   unretrieved; then rounds 4 and on until two consecutive complete rounds add no source bearing on E5 or PES. Apply R4 (nearest-horizon
   tie-break) and R5 (map, then median) in the build: they change which values count, not any cell's state. The catalog
   as landed already reads R1, R2 and R6 to R12 as ruled (R12 as part 3's P3-4 does); R3 moves no landed value, but
   part 4 maps a new source's R2 computed exactly from two R2 values against a zero forecast, labeled computed. The
   Q4 scoping answers p3-e; v1.2 should say whether it also settles p3-d and p3-h (the stopping rule's accounting:
   `RULINGS_NEEDED.txt`, its closing section). The build's stopping-rule accounting (`l1/prisma.json`) must count as
   the scoped PR-5.6 does, its summary state the in-filter unscreened counts (C3-6), and the rounds' 1,169 records
   never sought reconcile with the deduplicated 1,142 (C3-12). A result review (two lanes) as for part 3.
3. **Phase 2** (carried): LD's PR-4.6 re-selection (about 2 CPU hours, before E0's share; the LD and L0 notes
   (`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-EQUITIES-DATASET-AUDIT.md`,
   `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-VS-VOELKER-2019-IMPLEMENTATION-AUDIT.md`; pinned by sha256) name
   v1.0 as "the pre-registration", now at `validation/frozen/prereg_v1_0.md`); L2 part B (its result review: MEDIUM,
   three lanes, the third HIGH); L4's C5 under L5's pre-registration; **L5's pre-registration** after item 2, with its own review round before any
   L5 run (it fixes
   PES from the catalog; v1.1's Part 9; the plan's Part 10; the L2 note's
   (`notes/JUNIPER_2026-12-04_JUNIPER-RECURRENCE_LMU-EQUITIES-BEST-PRACTICES-GAP-ANALYSIS.md`) D4.8 items 1 to 14; P1 and P2 as ruled;
   the open points of section 6 of the v1.1 record,
   `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg_v1_1_record.md`, and D4.8 item 2's "as U1's is",
   inexact since P1 (lane E left it); and two items from this session: L4's finding that Figure 3's
   rising error is the paper code's read misalignment, so T1.1 reads each delay at its sample's center
   (`tmp/reeval/l4/editor/PROPOSED_ISSUE_COMMENTS_corrections.txt`, item 2), and C3-16: which value an own-ticker
   median takes for Wong et al.'s and Wolff and Echterling's mapped R2, the cross-sectionally demeaned target's, which
   PR-2.3 multiplies by the target's idiosyncratic share before it meets a raw-return SESOI);
   Q7 Phase C; L3's V7.
4. **Small** (carried, unchanged): the parent `Juniper/AGENTS.md` conda table (the Overtoad's file: it has no
   `JuniperRecurrence` row and still says juniper-recurrence has no conda environment); V4's deferred L3V4R-5 and the
   status line of the L3 note, `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-TOPOLOGY-VISUALIZATION-SURVEY.md`, at
   V4's next redraw (its output checks then report `prereg` as a known difference: v1.0 recorded, the current version
   checked); P-5's refusal texts at the next edit of
   `util/ad-hoc/2026-12-03_lmu_reeval_l3_topology_viz.py` or `..._l0_n8_recompute.py`; the plan's stale sentence
   "Nothing in Parts 5 to 11 has been executed." (N01); the memory index `MEMORY.md` (about 24.5 KB against its 20 KB
   target: retire entries into hubs, never strip hooks).

## Traps met in session 5

- **A subagent's context holds the memory index.** K5's author, briefed to see nothing of the model, saw the index
  line "ZOH wrong from d17 (#248)"; it quoted the line in its statement and lane R3 found no break. For any
  independence-critical brief, ask the agent to quote what the harness preloaded.
- **pre-commit's doc-link hook checks `reports/` markdown, and the doc-link checker reads `.txt` too** (a quoted
  markdown link in K5's statement, `reports/2026-12-03_lmu-skill-reevaluation/l4/k5/k5_statement.md`, failed it;
  `tmp/reeval/briefs/L4_K5.md` had said pre-commit skips `reports/`). Every other hook does skip `reports/` and
  `prompts/` (the configuration's global exclude): check those files directly (`tmp/reeval/s5/gates.py` runs the
  doc-link check over the tree and the secret scan over copies).
- **Two pull requests editing one file** (the evidence README, `reports/2026-12-03_lmu-skill-reevaluation/README.md`): land them in turn, and build the second after
  fast-forwarding past the first, since `util/open_signed_pr.py` uploads whole files.
- **Fast-forward with other work uncommitted**: after `git fetch origin main` (it reads the local `origin/main`),
  `tmp/reeval/s5/ff_selective.py BACKUP [--dry-run]` handles only the paths main changed (each must be absent or
  blob-identical: moved or restored) and leaves the rest. It aborts, changing nothing, on any path main changed that
  you have not touched (another session's pull request: #2917 alone would stop it on 4 paths), which `git merge
  --ff-only` would update: then move the identical untracked copies aside and restore the identical modified ones by
  hand, and run `git merge --ff-only origin/main`.
- **The worktree guard** refused one command mixing a script run, git, grep and `${PIPESTATUS[0]}`; run git commands
  plainly and separately. Heredocs without git words passed.
- **activate()'s record carries the data-client checkout's absolute path** into every L4 output; 71 landed arc report
  files carry a home-directory path (62 before #2923; accepted precedent). Lane R3's archived extract carries transcript paths too.
- **Long line agents' forks hit turn limits**: three of L1 part 3's four forks were resumed by their parent.
- **`fetch refs` drops ids silently** (`util/ad-hoc/2026-12-03_lmu_reeval_l1_fetch.py`): its batch lookup (OpenAlex's
  `openalex_id` filter, 50 per call) omitted 9 of 302 references in 7 queries, and `fetch screen` records decisions
  only for a logged query's hits (`tmp/reeval/l1/part3/P3-S2/SUMMARY.txt`, item 6a; no landed file records it). Part
  4's backward rounds rest on it: first have `refs` report the ids it did not return and fetch those singly (add a
  function: Sequence Safety fails a landed script that loses one).
- Still live from session 4 (sessions): **a session launched outside this worktree moves in first**: the archive's
  rehomed registries (`tmp/reeval/archive/*.rehomed.json`) and line L4's virtual environments embed this worktree's
  path, so from another worktree the pins check fails its archive half and an L4 re-record (item 1) writes home paths
  into the record, and Write and Edit refuse a path that resolves into another worktree:
  `EnterWorktree(path=/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor)`;
  at session exit choose **keep** for it. Never `git clean -x` here: it deletes `tmp/`. Edit `MEMORY.md` by content,
  never by position.
- Still live from sessions 2 to 4 (landing): Sequence Safety fails a landed script that loses a function or constant
  unless a commit's last paragraph is `Allow-Symbol-Loss: func:<name> const:<name>`; a commit message naming a git
  command goes in `--commit-body-file`; the pinned gitleaks runs by full path,
  `/home/pcalnon/.cache/pre-commit/repotw5tescj/golangenv-system/bin/gitleaks dir <dir> --config .gitleaks.toml --redact`,
  with its control `tmp/reeval/l1p2_scan/` (26 findings); `tmp/reeval/s5/gates.py LIST TAG` runs every gate on a pull
  request's file list; `util/ad-hoc/2026-11-15_seqsafety_probe_worktree.py --worktree . --base origin/main --paths-file
  F --message-file M --python /opt/miniforge3/envs/JuniperCascor1/bin/python --scope 'tests/*.py' --scope
  'util/**/*.py' --scope 'util/**/*.bash'` after `git fetch origin main`; `safe_merge.py` merges through its armed net
  (read its `MERGED` line; it clamps `--timeout` to 3,300 s and a refusal disarms the net: re-run it);
  `util/push_signed_commit.py --expected-head` takes the full 40-character head sha.
- Still live from session 3 (runs and sessions): **the SEC cache's trust ends 2026-12-10T13:14:52Z**
  (`reports/2026-12-03_lmu-skill-reevaluation/infra/setup_record.json`): before any Phase-2 run that rebuilds data
  through juniper-data after it, re-extract by hand (`tar -xzmf`; re-running
  `util/ad-hoc/2026-12-03_lmu_reeval_setup_pins.py` does not restart it); a run against a post-R1 model (juniper-recurrence#256;
  juniper-recurrence-model 0.7.0 and later) must not use the study harness's fast path (`_fast_fit_predict` drops the
  constant-column mask; the pinned 0.6.0 runs are unaffected): use the slow path, or one that passes the mask, and run
  `fast-check` first (running log, 2026-12-04T08:59:50Z);
  the R1 to R5 arc belongs to another session (its newest handoff on main is
  `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-08_lmu-followups-app-0-9-0-at-pypi-gate-verify-next.md`,
  juniper-ml#2922): check `python3 util/ad-hoc/2026-11-30_peer_session_task_scan.py` before acting on it, and
  report to it first any finding that bears on R1 to R4 (the plan's Part 4.3; its session at this writing is
  `gentle-pondering-dragon-44`, idle); look for a
  newer handoff of this arc first (`git ls-tree --name-only origin/main prompts/thread-handoff_automated-prompts/`);
  read a file before the Write tool replaces it (`tmp/reeval/checks/recover_write.py`); date an AskUserQuestion's answer
  from its first timestamped transcript record (`tmp/reeval/checks/answer_time.py TRANSCRIPT "Your questions have been
  answered"`), and start background work before asking (this session's answer took 1 h 53 min);
  `util/ad-hoc/2026-12-04_lmu_reeval_l2_repro_check.py` rewrites the committed `l2/repro_check.json` whenever it runs.

## Verify the starting state

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor
git fetch origin main && git log -1 --oneline origin/main   # at or after the pull request that lands this handoff
gh pr view 2923 --repo pcalnon/juniper-ml --json state,mergeCommit --jq '[.state, .mergeCommit.oid]'   # MERGED 161cde1a...
gh pr view 2924 --repo pcalnon/juniper-ml --json state,mergeCommit --jq '[.state, .mergeCommit.oid]'   # MERGED f5f1d328...
sha256sum reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md   # 705b5d9e... (v1.1)
grep -c '^| 2026-12-08T04:30:09Z | v1.1 |' reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md   # 4
PYTHONDONTWRITEBYTECODE=1 /opt/miniforge3/envs/JuniperCascor1/bin/python -B util/ad-hoc/2026-12-03_lmu_reeval_pinned_env.py check >/dev/null && echo pins-ok
git status --short | wc -l      # 0 after the fast-forward under "Git status at handoff"
tail -5 tmp/reeval/RUNNING_LOG.md
python3 util/ad-hoc/2026-11-30_peer_session_task_scan.py --grep 'reeval|preregistration_phase1'   # no live holder but this handoff's writer, snug-conjuring-meteor-97 (ac9751fd), if still open
# (gentle-pondering-dragon-44, which the scan also lists with old matches, is the R1 to R5 arc's session)
```

## Git status at handoff

Branch `worktree-snug-conjuring-meteor` at `f5f1d328` (main after #2924). Uncommitted, all landing in this handoff's
pull request: the pre-registration log's four rows, `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_2-rulings/`
(`RULINGS_NEEDED.txt`, `SHA256SUMS`), its row in the evidence README's table of `validation/` entries
(`reports/2026-12-03_lmu-skill-reevaluation/README.md`), and this handoff. Nothing is committed locally; landings go through
`tmp/reeval/checks/signed_pr.py open ... --dry-run` first, then `util/safe_merge.py`. Session 5 fast-forwards the
worktree once that pull request merges (`tmp/reeval/s5/ff_selective.py tmp/reeval/ff_backup_s5c`) and logs it as the
running log's last line; if that line is missing, run the same command (`--dry-run` first).

## Scratch to keep (the retention rule; `git worktree remove` deletes this worktree's `tmp/`)

Everything the predecessors listed, and from session 5: `tmp/reeval/s5/` (gates, fast-forward, README and note edit
helpers, PR bodies, logs, `HANDOFF_DRAFT_S5.md`); `tmp/reeval/l1/` (part 3's `part3/`, `editor_p3/`, new raw bytes);
`tmp/reeval/l4/` (`compare/` with `xfer/` 616 MB, `editor/` with `rerun/`, `k5/`); the review lanes
`tmp/reeval-l4c-review/` (lane R1 3.9 GB of rebuilt environments) and `tmp/reeval-l1-review-p3/`; the fast-forward
backups `tmp/reeval/ff_backup_s5/` and `ff_backup_s5b/` (31 and 11 copies identical to main) and session 4's late
`tmp/reeval/ff_backup_s4/` (36 files, moved after its handoff was written); this handoff's validation
`tmp/reeval/handoff-validation-s5/` and its brief `S5_HANDOFF_VALIDATION.md`; the briefs `COMMON_RULES_S5.md`,
`L1_PART3.md`, `L1P3_REVIEW_COMMON.md`, `L1P3_EDITOR.md`, `L4_K5.md`, `L4_COMPARE.md`, `L4C_REVIEW_COMMON.md`,
`L4C_EDITOR.md`; and the subagent transcripts of this session (K5's,
`~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml--claude-worktrees-snug-conjuring-meteor/ac9751fd-e2d3-40ba-9b2d-f56047977503/subagents/agent-a12c7ae0c9b2eb70e.jsonl`,
is the evidence of its independence; lane R3's extract is archived).

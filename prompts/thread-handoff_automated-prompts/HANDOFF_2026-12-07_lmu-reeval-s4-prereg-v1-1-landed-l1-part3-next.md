# Handoff: LMU skill-study reevaluation, session 4 -- pre-registration v1.1 landed (juniper-ml#2919); next: L1 part 3, then Phase 2

**Written**: 2026-12-07 (UTC) by session `breezy-cooking-barto-d8` (transcript `2ac337e6`; its ListAgents ref was never read). It was launched in
worktree `.claude/worktrees/breezy-cooking-barto` (left clean at `52b072d5`, its `tmp/` links removed: nothing of the arc's is there) and moved, with `EnterWorktree(path=...)`,
into the arc's worktree `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor`,
where the arc's scratch lives (`tmp/`, 7.2 GiB, of which `tmp/reeval/` is 6.4 GiB).
**Predecessor**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-05_lmu-reeval-s3-l1p2-landed-l2a-open-rulings-logged-prereg-v1-1-reviewed-land-next.md`
(juniper-ml#2913). Its item 1 is done here; its items 2 to 4 carry forward below.
**Merge approval**: granted by the Overtoad for this arc (Appendix A of the plan named below), restated for session 4
("merge approval granted").
**Plan of record**: `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md`, v0.7 (sha256
`d0f177702bff6f0f...`; its Part 14.6 records v1.1).
**Pre-registration of record**: `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md`, **v1.1** (sha256
`705b5d9e6f39e8851c62e477bc611dd331ff22108c1301ffb6090b83b13bcf2d`; v1.0 frozen as
`reports/2026-12-03_lmu-skill-reevaluation/validation/frozen/prereg_v1_0.md`). Its log,
`reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md`, holds every ruling and v1.1's row; its review
and landing record is `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg_v1_1_record.md`.
**Running log (read first)**: `tmp/reeval/RUNNING_LOG.md` in the arc's worktree.
**Agent rules**: every brief extends `tmp/reeval/briefs/COMMON_RULES.md`, `COMMON_RULES_S2.md`, `COMMON_RULES_S3.md` and
`COMMON_RULES_S4.md` (v1.1 binds every script; the four rulings of 2026-12-05). Its "is being landed" wording dates from
before #2919 merged: note that in a session-5 addendum before briefing any agent.

## Goal

Continue the reevaluation of why the LMU equities skill study found no skill (lines LD, L0 to L5 and the synthesis S;
explanations E0 to E7). Each line is designed, run, reviewed by independent adversarial lanes, landed and merged. The
next step is L1 part 3, which the rulings carried by v1.1 unblocked.

## Done in session 4

| What | Where | When (UTC) |
| --- | --- | --- |
| Pre-registration v1.1 landed: the reviewed bytes unchanged; v1.0 and the reviewed FINAL frozen; the sidecar; the log's v1.1 row; the 13 scripts' constants moved to v1.1, each one's own check proven to accept v1.1 and refuse v1.0 (12 refuse; `l3_v4_output_checks` records the mismatch); line L4's record re-recorded under v1.1 without a rebuild (`--verify` OK, freeze files byte-identical); the plan's v0.7 (P01 to P06, P08 to P12, and V11-17's sentence); the L2 note v0.3 (`notes/JUNIPER_2026-12-04_JUNIPER-RECURRENCE_LMU-EQUITIES-BEST-PRACTICES-GAP-ANALYSIS.md`: P1 and P2 answered everywhere, D4.8 items 9, 10 and the new 14); the L1 note v0.6 (`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md`: its items ruled; Part 9 item 1 still regrades); the evidence README (`reports/2026-12-03_lmu-skill-reevaluation/README.md`: v1.1, the record, a new `l2/` section); the L3 note's new script sha256 (`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-TOPOLOGY-VISUALIZATION-SURVEY.md`, line 8); the review and landing archived in `validation/prereg-v1_1-review/` (`lane-V11/`, `drafter/`, `landing/`, `prepush/`) | juniper-ml#2919, squash `c874e9c8` | merged 18:58:42 (through the armed net, after one base refresh) |
| An editor lane (E) for the ruling edits in the L2 note, the L1 note and the evidence README (44 edits: 27, 12 and 5), then a one-lane pre-push check of the whole pull request (0 BLOCKER, 2 MAJOR, 8 MINOR, 4 NIT; all 19 fixes applied; P-5 left) | lane P: the record's section 5 and `validation/prereg-v1_1-review/prepush/`; lane E: `tmp/reeval/s4/editor/CHANGES.md` and the running log at 17:49:30Z | 17:22Z to 18:23Z |

## Remaining, in order

1. **L1 part 3** (before any PES value or E5 verdict): regrade the catalog under the per-claim screen and v1.1's rulings
   (g), (h), (i), (k2), (l), (m) and (O1) (v1.1's PR-2.2, PR-2.3, PR-5.1 to PR-5.3; the L1 note's Part 7 item 1 quotes
   them); screen every new source under them; snowball until PR-5.6's stopping rule (round 2 left 1,535 and 1,134
   filtered citers unscreened, four HTTP 429 arXiv searches and 97 E-PRIORITY records); seek the 41 records kept and
   never sought; find routes to the 29 unreachable reports; screen the two unscreened RQ8 sources and `m6_2023`. The L1
   note's Part 9 is the list. `util/ad-hoc/2026-12-03_lmu_reeval_l1_common.py` now holds v1.1's sha256, so part 3's
   outputs record v1.1; parts 1 and 2's outputs keep v1.0's, as computed.
2. **Phase 2** (as the predecessor's item 3): LD's PR-4.6 re-selection (a logged deferral, about 2 CPU hours, before
   E0's share; the LD note, `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-EQUITIES-DATASET-AUDIT.md`, and the L0 note,
   `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-VS-VOELKER-2019-IMPLEMENTATION-AUDIT.md`, are pinned by sha256 and still name
   `preregistration_phase1.md` as v1.0: their "the pre-registration" means v1.0, now at
   `validation/frozen/prereg_v1_0.md`, as the record's section 4 says); L2 part B (its result review: MEDIUM, three lanes, the third HIGH); L4's comparisons C1 to C4 and C6
   (environments ready, record on v1.1); C5 under L5's pre-registration; **L5's pre-registration** (after item 1: it
   fixes v1.1's Part 9, the plan's Part 10, the L2 note's D4.8 items 1 to 14, and P1 and P2 as ruled; its own review
   round before any L5 run); Q7 Phase C; L3's V7.
   - Open for L5's pre-registration or a later ruling (the record's section 6; the L2 note's D4.8 items 9, 10, 14):
     whether "evaluated" (P1's standard-error ratio) means an interval or a test; whether "measured size" is line L2's
     synthetic figure or L5's own (v1.1 credits the figures to line L2: V11-1); PR-3.1's bootstrap, oversized at the
     forecast level too (0.080 to 0.152, `l2/size_tables.md` Table 1), still decides the share bounds and U3's
     threshold. Lane E left D4.8 item 2's "as U1's is" (inexact since P1: v1.0's statistic now carries the size).
3. **Small**: the parent `Juniper/AGENTS.md` conda table still lacks a `JuniperRecurrence` row and still says
   juniper-recurrence has no conda environment (the Overtoad's file; told on 2026-12-04 and 2026-12-05); V4's deferred
   L3V4R-5 and the L3 note's status line at V4's next redraw (its output checks will then report `prereg` as a
   known difference, v1.0 recorded and v1.1 now: the record's section 4); at the next edit of
   `util/ad-hoc/2026-12-03_lmu_reeval_l3_topology_viz.py` or `..._l0_n8_recompute.py`, their refusal texts' "was written
   against" (pre-push P-5); the plan's stale status sentence "Nothing in Parts 5 to 11 has been executed." (N01); the
   memory index `MEMORY.md` is about 24.8 KB (24,755 bytes at 2026-12-07T18:51:58Z) against its 20 KB target (compact by retiring entries into hubs, never
   by stripping hooks; edit by content, never by position).

## Traps met in session 4

- **A session launched outside the arc's worktree.** The archive's rehomed registries
  (`tmp/reeval/archive/*.rehomed.json`) and line L4's virtual environments embed this worktree's absolute path, so
  from another worktree the pins check fails its archive half and an L4 re-record writes home paths into the record;
  Write and Edit also refuse a path that resolves (through a symlink) into another worktree. Move first:
  `EnterWorktree(path=/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor)`.
  At session exit, choose **keep** for that worktree.
- **The worktree guard** refused compound commands that mix a heredoc and `mkdir`, loops with `$var` or `--exclude-dir=.git`
  near the word git, `$(...)` beside a git command, and git-like substrings (GitHub, gitleaks) anywhere in one. Write helpers to `tmp/reeval/s4/` with the Write tool and run them plainly
  (`find_values.py` searches every file outside `tmp/` and `.git/`, tracked or not).
- **Line L4's record hashes the plan** (`specification`): re-record it last, after the plan's final edit
  (`--build record`, then `--verify`); the freeze files must come out byte-identical.
- **A review lane wrote scratch one level up** (into `tmp/reeval/s4/`); its names were new. Compare the orchestrator's
  files' sha256 after any lane run.
- **Sequence safety before a signed push** (after `git fetch origin main`: the probe parents on it): `util/ad-hoc/2026-11-15_seqsafety_probe_worktree.py --worktree . --base
  origin/main --paths-file F --message-file M --python /opt/miniforge3/envs/JuniperCascor1/bin/python --scope
  'tests/*.py' --scope 'util/**/*.py' --scope 'util/**/*.bash'` (JuniperCascor1 has juniper-ci-tools).
- Still live from sessions 2 and 3 (landing): a landed script that loses a function or constant fails Sequence
  Safety unless a commit's last paragraph is `Allow-Symbol-Loss: func:<name> const:<name>`; a commit message naming
  a git command goes in `--commit-body-file`; the pinned gitleaks (v8.24.3) runs by full path in a plain command,
  `/home/pcalnon/.cache/pre-commit/repotw5tescj/golangenv-system/bin/gitleaks dir <dir> --config .gitleaks.toml --redact`, and a clean
  scan needs its control (`tmp/reeval/l1p2_scan/`: 26 findings); pre-commit skips `reports/` by configuration, so
  check those files directly.
- Still live from session 3: **the SEC cache's trust ends 2026-12-10T13:14:52Z**
  (`reports/2026-12-03_lmu-skill-reevaluation/infra/setup_record.json`): before any Phase-2 run that rebuilds data
  through juniper-data after it, re-extract by hand (`tar -xzmf`; `-m` restarts the trust; re-running
  `util/ad-hoc/2026-12-03_lmu_reeval_setup_pins.py` does not). **R1 has landed**
  (juniper-recurrence#256): a run against a post-R1 model must not use the study harness's fast path
  (`_fast_fit_predict` drops the constant-column mask); the pinned 0.6.0 runs are unaffected. juniper-recurrence-model 0.7.0
  and later carry R1 (0.8.0 is on PyPI from 2026-12-07 17:11Z). The R1 to R5 arc (its R3b runner change,
  juniper-ml#2917, reached main on 2026-12-07; its newest handoff, juniper-ml#2918,
  `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-07_lmu-followups-r3b-landed-app-0-9-0-release-next.md`, puts the app's 0.9.0 next) belongs
  to another session: send it first what bears on R1 to R4 (the plan's Part 4.3), and check
  `python3 util/ad-hoc/2026-11-30_peer_session_task_scan.py` before acting on it.
- `safe_merge.py` merges through its armed net (read its `MERGED` line); it clamps `--timeout` to 3,300 s and any
  refusal disarms the net: re-run it. `push_signed_commit.py --expected-head` takes the full head SHA.
- Still live from session 3 (runs and sessions): look for a newer handoff of this arc first,
  `git ls-tree --name-only origin/main prompts/thread-handoff_automated-prompts/`; read a file before the Write tool
  replaces it (`tmp/reeval/checks/recover_write.py` restores one from a transcript); date an AskUserQuestion's answer
  from its first timestamped transcript record (`tmp/reeval/checks/answer_time.py`), and start background work before
  asking (one answer took 4 h 12 min); against a post-R1 model use the harness's slow path, or one that passes the
  mask, and run `fast-check` first (running log, 2026-12-04T08:59:50Z);
  `util/ad-hoc/2026-12-04_lmu_reeval_l2_repro_check.py` rewrites the committed `l2/repro_check.json` (listed in
  `l2/SHA256SUMS`; it records v1.0) whenever it runs. Session 3's merge-file recipe for converted files is moot: no
  sweep follows juniper-ml#2832.

## Verify the starting state

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor
git fetch origin main && git log -1 --oneline origin/main     # at or after the pull request that lands this handoff
gh pr view 2919 --repo pcalnon/juniper-ml --json state,mergeCommit --jq '[.state, .mergeCommit.oid]'   # ["MERGED", the squash commit's full sha]
sha256sum reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md   # 705b5d9e... (v1.1)
tail -1 reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md | cut -c1-30   # | 2026-12-07 (push) | v1.1 | *
PYTHONDONTWRITEBYTECODE=1 /opt/miniforge3/envs/JuniperCascor1/bin/python -B util/ad-hoc/2026-12-03_lmu_reeval_pinned_env.py check >/dev/null && echo pins-ok
git status --short | wc -l      # 0 after the fast-forward under "Git status at handoff" (27 before it: #2919's files)
tail -15 tmp/reeval/RUNNING_LOG.md
python3 util/ad-hoc/2026-11-30_peer_session_task_scan.py --grep 'reeval|preregistration_phase1'   # no live holder but this handoff's writer, breezy-cooking-barto-d8 (2ac337e6), if still open
```

## Git status at handoff

Branch `worktree-snug-conjuring-meteor` at `52b072d5` (main before #2918 and #2919). At writing, uncommitted: #2919's
58 files (27 status entries: 23 modified, 4 untracked paths), blob-identical to main since #2919 merged (`c874e9c8`;
checked with `s3_classify_vs_main.py`: 58 SAME), and this handoff, which its own pull request lands. Session 4
fast-forwards the worktree once that pull request merges and logs it as the running log's last line; if that line is
missing, use the recipe below.

Nothing is committed locally. A landing goes through `util/open_signed_pr.py` by way of
`python3 -B tmp/reeval/checks/signed_pr.py open --files LIST --branch B --message M --title T --body-file F --commit-body-file C`
(with `--dry-run` first; #2919 was opened so), then `util/safe_merge.py`. Once #2919 and this handoff's pull request
have merged, their files still sit here uncommitted and blob-identical to main; fast-forward so:

```bash
git fetch origin main
git ls-tree -r origin/main > tmp/reeval/s5_tree.txt
python3 -B tmp/reeval/checks/s3_classify_vs_main.py tmp/reeval/s5_tree.txt tmp/reeval/s4/pr_paths.txt   # 58 SAME (before the merge: CHANGED 23, NEW 35); check this handoff's path too
git status --short   # move the untracked (??) copies aside, as session 3 did into tmp/reeval/ff_backup_s3b/; list the modified (M) paths
git restore --pathspec-from-file=MODIFIED_LIST
git merge --ff-only origin/main   # then git status --short prints nothing; never git clean -x: it deletes tmp/
```

## Scratch to keep (the retention rule; `git worktree remove` deletes this worktree's `tmp/`)

Everything the predecessor listed, and from session 4: `tmp/reeval/s4/` (the landing's helpers, the editor's and
lane P's directories `editor/` and `prepush/`, the frozen snapshots `prepush/` and `final_snapshot/`, the PR body and
commit message, `prepush_apply/`), the briefs `COMMON_RULES_S4.md`, `S4_RECORD_RULINGS_EDITOR.md` and
`S4_PREPUSH_CHECK.md`, line L4's `tmp/reeval/l4/LOG.md` (two re-record lines), this handoff's validation
`tmp/reeval/handoff-validation-s4/` and its brief `S4_HANDOFF_VALIDATION.md`, and session 3's late fast-forward backup
`tmp/reeval/ff_backup_s3b/` (43 copies identical to main). The reviewed inputs
(`tmp/reeval/v1_1/`, `tmp/reeval-v1_1-review/`) are archived only in part in the pull request (lane V11's 16 of 29 files, the drafter's 6 of 36) and stay as
provenance.

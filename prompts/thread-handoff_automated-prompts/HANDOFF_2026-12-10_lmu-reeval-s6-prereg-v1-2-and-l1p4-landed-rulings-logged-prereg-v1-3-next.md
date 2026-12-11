# Handoff: LMU skill-study reevaluation, session 6 -- pre-registration v1.2 (juniper-ml#2927) and L1 part 4 (#2928) landed; the Overtoad's rulings of 2026-12-10T22:53:54Z logged; next: pre-registration v1.3, then L1 part 5 (bounded), then L5's pre-registration

**Written**: 2026-12-10 (UTC) by session `snug-conjuring-meteor-1d` (transcript `8b32b9cf`), launched in the arc's
worktree `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor`, where the arc's
scratch lives (`tmp/`, about 15 GB). A usage limit paused the session from 2026-12-09T21:44Z (the limit message's transcript record, 21:44:24Z) to
2026-12-10T14:48Z;
its state survived on disk.
**Predecessor**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-08_lmu-reeval-s5-l4-l1p3-landed-rulings-logged-prereg-v1-2-next.md`
(juniper-ml#2925). Its item 1 is done (#2927); its item 2 is done but for the stopping rule, still NOT MET (#2928); item
4's plan sentence (N01) and refusal texts (P-5) are done (#2927); the rest of items 3 and 4 carries forward below.
**Merge approval**: granted by the Overtoad for this arc, restated for session 6 ("merge approval granted for this work arc").
**Plan of record**: `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md`, v0.8 (sha256
`ff7c41743253941959476507f27be2aec1dcc202aafc9bd65edc777aefcdfc33`; Part 14.7 records v1.2).
**Pre-registration of record**: `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md`, v1.2 (sha256
`0058f7707d827d9c2897017e100d0f00a71f18707eb19877bc15fc1926800fb7`); its record
`reports/2026-12-03_lmu-skill-reevaluation/validation/prereg_v1_2_record.md`; its log
`reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md` (the row `2026-12-10 (push)` from #2927, and four rows of 2026-12-10T22:53:54Z added in this handoff's pull request; the candidate texts ruled on are archived beside them, `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_3-rulings/` (`RULINGS_NEEDED.txt`, sha256 `db50143d...`, and `proposed_prereg_note_part4.txt`)).
**Running log (read first)**: `tmp/reeval/RUNNING_LOG.md` in the arc's worktree.
**Agent rules**: every brief extends `tmp/reeval/briefs/COMMON_RULES.md` and `COMMON_RULES_S2.md` to `COMMON_RULES_S6.md`.
Write a session-7 addendum before briefing any agent (v1.2 landed; part 4 landed; the rulings of 2026-12-10T22:53:54Z).

## Goal

Continue the reevaluation of why the LMU equities skill study found no skill (lines LD, L0 to L5 and the synthesis S;
explanations E0 to E7). Each line is designed, run, reviewed by independent adversarial lanes, landed and merged.
Next: pre-registration v1.3 (the rulings of 2026-12-10T22:53:54Z), then line L1's bounded part 5, then L5's pre-registration, whatever the stopping rule's state, with the coverage reported as a limit.

## Done in session 6

| What | Where | When (UTC) |
| --- | --- | --- |
| **Pre-registration v1.2**: R1 to R12 in their candidate A words and PR-5.6's stopping rule scoped (only additions bearing on E5 or PES, as v1.2 defines it; each round complete or complete within its keyword filters; two consecutive rounds), new departure PR-0.7 (21); drafter D (19 changes, inversion exact), fidelity lane V12 (0/1/4/7, 17 fixes), pre-push lane P6 (0/0/7/12, 21 fixes); 14 scripts moved (each accepts v1.2 and refuses v1.1; P-5 fixed); plan v0.8; L2 note v0.4; L1, L3 and L4 note lines (the L4 note: `notes/JUNIPER_2026-12-07_JUNIPER-RECURRENCE_LMU-KNOWN-GOOD-IMPLEMENTATION-COMPARISON.md`); line L4's record (`reports/2026-12-03_lmu-skill-reevaluation/l4/environments.json`) re-recorded; README (`reports/2026-12-03_lmu-skill-reevaluation/README.md`) | juniper-ml#2927, squash `3797755c` | merged 2026-12-10T15:52:51Z |
| **V12-1, told to the Overtoad** (session 6's report, 2026-12-10): the 3, 50 and 5 "bearing" counts shown with the scoping ruling of 2026-12-08 mixed two readings (round 3's `bears_on_e5` marked 5 of 17); v1.2 defines the flag; the rule stays NOT MET | v1.2's PR-5.6; the log's v1.2 row | 2026-12-10 |
| **L1 part 4**: protocol `l1/protocol_part4.md` first; 240 sources added (423 review sources); all 2,144 in-filter citers screened; R4 and R5 in the build (values move, no state); `fetch refs` reports and re-fetches dropped ids. Result review F4 (0/4/3/5: 53 of 54 re-fetched, 531 excerpts found) and C4 (0/3/5/5: every cell re-derived); editor (25 findings; nine sources changed post hoc). Note v0.10, `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md` | juniper-ml#2928, squash `18dd2202` | merged 2026-12-10T19:40:00Z |
| **The Overtoad's rulings** (asked 19:41:59Z by the running log; one question of four parts; answered after 3 h 11 min, the answer's first transcript record 22:53:54.255Z): "Adopt both A" (Q1, a mixed stocks-and-funds cross-section takes its farthest member's class; Q2, p0 is the no-skill training-majority constant), "Confirm all four" (Q3 to Q6: R4's same standing, R5's scope, the review's regrades, class 1's broad universe), "Adopt all recommended" (S1 to S10, the stopping rule's accounting: p4-i a fixed rule is out-of-sample, p4-j an unstated horizon does not bear), "Bounded part 5, then L5" (one budgeted part, then L5's pre-registration whatever the rule's state, coverage as a limit). Logged as four rows; the text changes in v1.3 | this handoff's pull request | answered 22:53:54Z |

**Counts under v1.2, as edited** (`reports/2026-12-03_lmu-skill-reevaluation/l1/determinability.json`; no PES value, no E5
verdict): PES_h,k determinable in 17 of 24 cells: cross-sectional class 2 at h 2, 3, 5, 10, 21, 42 and 63; market-wide
class 2 at h 1, 2, 21, 42 and 63 and class 3 at h 3 and 10; own-ticker class 2 at h 2, 3 and 10; UNDETERMINED at
cross-sectional h 1, own-ticker h 1, 5, 21, 42 and 63, and market-wide h 5. PR-5.4: h 1 and 2 one value (Fons et al.),
no bound; h 3, 5 and 10 one value (Wolff and Echterling), its lower bound above 0; h 21 and 42 two values from two
groups, no bound; h 63 one value; no (O1) bound. As part 4 delivered the catalog (kept as a record,
`review4_counts_both_ways`): a different 17, and PR-5.4 two values at h 3, 5 and 10 and three at h 21. **Stopping rule
NOT MET**: rounds 1 to 4 added 60, 172, 104 and 5 eligible sources (57, 144, 102 and 4 bearing on E5 or PES); 4,545
kept records never sought; 176 seeds of rounds 2 to 4 unrun (50, 109 and 17); round 5 not started. Part 5 moves
these per-round counts when it applies S1's and S2's catalog changes (`RULINGS_NEEDED.txt`, S1 and S2: round 2's
bearing additions 143 under S2's A).

## Remaining, in order

1. **Pre-registration v1.3**: draft every ruling of 2026-12-10T22:53:54Z into the text, each labeled post hoc (PR-0.5):
   Q1 to Q6 in their candidate A words (`validation/prereg-v1_3-rulings/RULINGS_NEEDED.txt`); S1 to S10 in their
   recommended words (the same file and `proposed_prereg_note_part4.txt`, which carries part 4's texts); and the next-step
   ruling (one bounded part 5, then L5's pre-registration whatever PR-5.6's state, coverage reported as a limit: check it
   against the plan, which may need a departure). A one-lane fidelity review; then land as #2927 landed v1.2, with
   session 6's helpers in `tmp/reeval/s6/` (`install_v12.py`, `edit_scripts.py`, `prove_checks.py`, `note_pin_edits.py`,
   `apply_plan_v0_8.py`, `log_row.py`, `readme_edits.py`, `archive_review.py`, `pr_files.py`, `snapshot_pr.py`,
   `script_table.py`: adapt them from v1.2 to v1.3): v1.2 frozen, the sidecar, a log row, every script holding v1.2's
   sha256 moved in the same pull request (re-grep: the 14 that held v1.1's hold v1.2's literal now; part 4's five 2026-12-10 scripts hold none,
   calling `util/ad-hoc/2026-12-03_lmu_reeval_l1_common.py`'s `check_prereg`), each
   one's own check proven to accept v1.3 and refuse v1.2; the plan's v0.9 with Part 14.8 (v0.8's status line still says L1's
   parts 1 to 3 have results and part 4 is not yet run: stale since #2928); line L4's record re-recorded
   last (`PYTHONDONTWRITEBYTECODE=1 ... -I -B ... --build record`, then `--verify`); the evidence README's first rows;
   the record `validation/prereg_v1_3_record.md`; a pre-push lane; and the present-tense version statements the
   prefix finders miss (grep "v1.2").
2. **L1 part 5, bounded** (about 4 h, under v1.3): round 5's seeds (round 4's 5 additions) and the 176 seeds of rounds 2 to 4 not run
   in every direction (50, 109 and 17: `prisma.json`); the 4,545 kept
   records never sought, those that can bear on E5 or PES first; S1's and S2's catalog changes (the Ichimoku rule and
   the momentum-trend grid cataloged; p4-j's six records cataloged with claims only; yan2025hstmamba no longer bears;
   oaw3027969370 assessed); Q6's convention applied to the entries coded "all US stocks" (28 in part 4; no count
   moves); S10's count of all citers logged for the ten keyword-filtered sets without one (round 1's four, five of round
   2's, one of round 4's), without which those rounds cannot be complete;
   NBER's five retries (it was in maintenance during part 4) and lin2025chart (its only route failed TLS for lane F4);
   then the stopping rule's state, whatever it is, with the coverage stated as a limit (the records never sought,
   the seeds not run, the 391 reports not retrieved: the L1 note's Part 8; the citers outside the keyword filters,
   lower bounds in rounds 2 and 4 and uncounted in round 1: its Part 1.3). A two-lane result review and an
   editor, as for part 4 (`tmp/reeval/briefs/L1_PART4.md`, `L1P4_REVIEW_COMMON.md`, `L1P4_EDITOR.md`).
   Long line agents' forks can hit turn limits (three of part 3's four were resumed by their parent).
3. **L5's pre-registration** (after part 5), with its own review round before any L5 run: it fixes PES from the catalog;
   the pre-registration's Part 9 (with v1.2's carry items, C3-16 and T1.1 read at each delay's sample center); the
   plan's Part 10; the L2 note's (`notes/JUNIPER_2026-12-04_JUNIPER-RECURRENCE_LMU-EQUITIES-BEST-PRACTICES-GAP-ANALYSIS.md`)
   D4.8 items 1 to 14 (item 2's "as U1's is" is inexact since P1; lane E left it); P1 and P2 as ruled; the open points of section 6 of
   `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg_v1_1_record.md` and of `prereg_v1_2_record.md`.
4. **Phase 2** (carried): LD's PR-4.6 re-selection (about 2 CPU hours, before E0's share; the SEC cache must be
   re-extracted first, its trust having ended; the LD and L0 notes,
   `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-EQUITIES-DATASET-AUDIT.md` and
   `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-VS-VOELKER-2019-IMPLEMENTATION-AUDIT.md`, pinned by sha256, name v1.0
   as "the pre-registration", now `reports/2026-12-03_lmu-skill-reevaluation/validation/frozen/prereg_v1_0.md`); L2 part B (its result review: MEDIUM, three lanes, the third HIGH); L4's
   C5 under L5's pre-registration; Q7 Phase C; L3's V7.
5. **Small** (carried): the parent `Juniper/AGENTS.md` conda table (the Overtoad's file: it has no `JuniperRecurrence`
   row and still says juniper-recurrence has no conda environment); V4's deferred L3V4R-5 and the status line of the L3
   note, `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-TOPOLOGY-VISUALIZATION-SURVEY.md`, at V4's next redraw (its
   output checks then report `prereg` as a known difference); the memory index `MEMORY.md` (about 24.5 KB against its
   20 KB target: retire entries into hubs, never strip hooks; its arc line and the topic file
   `project_lmu_skill_reevaluation_arc_2026-12-03.md`, last written 2026-12-10T15:53Z, still name part 4 as next to land,
   and every subagent preloads the index: bring them up to date if session 6 has not).

## Traps met in session 6

- **A landing beside a running line needs an EXPLICIT file list** (`tmp/reeval/s6/pr_files.py`,
  `tmp/reeval/s6/snapshot_pr.py`, which also reports any modified tracked path not listed), never `git status`; tell the
  line which files it must not touch (the L1 note waited on `tmp/reeval/s6/V12_MERGED.txt`).
- **The arc's applier (`util/ad-hoc/2026-12-03_lmu_reeval_apply_fixes.py`) tries every fix on its `--target`**: in `--strict` mode split a lane's fixes per file first
  (`tmp/reeval/s6/apply_prepush_fixes.py`).
- **`util/ad-hoc/2026-12-04_lmu_reeval_l4_envs.py --build record` captures `sys.flags` and `PYTHONDONTWRITEBYTECODE`**:
  run it as `PYTHONDONTWRITEBYTECODE=1 /opt/miniforge3/envs/JuniperCascor1/bin/python -I -B`, as session 4 did, or the
  record's interpreter fields flip; re-record last, after the plan's final edit; `--verify` after.
- **G-TMP and G-PATH pass vacuously on `reports/`** ("the named files: 0 files"): grep archived `.py` files by hand.
  Home paths in `reports/` are an accepted precedent: activate()'s record carries the data-client checkout's absolute
  path into every L4 output, and 71 files under `reports/2026-12-03_lmu-skill-reevaluation/` carry a home-directory path
  (71 since #2923, 62 before it); lane R3's archived extract carries transcript paths too.
- **A present-tense statement with no sha256** ("holds v1.1's", "is at v1.1") escapes the prefix finders
  (`tmp/reeval/s6/script_pins.py`, `file_pins.py`): grep the version words too (v1.2's V12-7).
- **`signed_pr.py open` with 24 files (2.7 MB) failed with HTTP 499** after creating the branch at main (no commit, no
  pull request): push batches of 1 MB or less, or one large file alone (4.2 MB worked), with `signed_pr.py push
  --expected-head` (`tmp/reeval/s6/l1p4_push_rest.py`), check every commit verified and every blob, then `gh pr create`. Two pull requests that edit one file
  (v1.3's and part 5's both edit the evidence README and the pre-registration log) land in turn, the second built after
  fast-forwarding past the first: `tmp/reeval/checks/signed_pr.py` uploads whole files from the worktree.
- **A peer session was started from the predecessor's handoff** (6228ad4c, 2026-12-10T14:49Z; it stopped itself, holding
  nothing): run the peer scan before acting, and say so in the running log.
- **The SEC cache's trust ENDED 2026-12-10T13:14:52Z** (`reports/2026-12-03_lmu-skill-reevaluation/infra/setup_record.json`):
  before any Phase-2 run that rebuilds data through juniper-data, re-extract by hand (`tar -xzmf`; re-running
  `util/ad-hoc/2026-12-03_lmu_reeval_setup_pins.py` does not restart it).
- Still live from sessions 2 to 5 (landing and sessions): Sequence Safety fails a landed script that loses a function or
  constant unless a commit's last paragraph is `Allow-Symbol-Loss: func:<name> const:<name>`; a commit message naming a
  git command goes in `--commit-body-file`; the pinned gitleaks runs by full path,
  `/home/pcalnon/.cache/pre-commit/repotw5tescj/golangenv-system/bin/gitleaks dir <dir> --config .gitleaks.toml --redact`,
  with its control `tmp/reeval/l1p2_scan/` (26 findings); `tmp/reeval/s5/gates.py LIST TAG` runs every gate;
  `util/ad-hoc/2026-11-15_seqsafety_probe_worktree.py --worktree . --base origin/main --paths-file F --message-file M
  --python /opt/miniforge3/envs/JuniperCascor1/bin/python --scope 'tests/*.py' --scope 'util/**/*.py' --scope
  'util/**/*.bash'` after `git fetch origin main`; `util/safe_merge.py` merges through its armed net (read its `MERGED`
  line; it clamps `--timeout` to 3,300 s and a refusal disarms the net: re-run it); `util/push_signed_commit.py
  --expected-head` takes the full 40-character head sha; fast-forward with other work uncommitted via
  `tmp/reeval/s5/ff_selective.py BACKUP [--dry-run]` after `git fetch origin main` (it aborts, changing nothing, on any
  path main changed that this worktree never touched: then move the identical untracked copies aside, restore the
  identical modified ones by hand and run `git merge --ff-only origin/main`); a session launched outside this
  worktree moves in first (`EnterWorktree(path=...snug-conjuring-meteor)`; at exit choose **keep**); never `git clean
  -x` here; edit `MEMORY.md` by content; read a file before the Write tool replaces it (`tmp/reeval/checks/recover_write.py`);
  date an AskUserQuestion answer from its first timestamped transcript record
  (`tmp/reeval/checks/answer_time.py TRANSCRIPT "Your questions have been answered"`; with its default marker it prints
  nothing on session 6's transcript), and start background work before asking (session 6's answer took 3 h 11 min);
  the harness preloads the memory index into every subagent, as an older snapshot (lane H6, launched
  2026-12-10T22:56Z, received the index as it stood before session 6's 15:53Z edit: a memory edit made mid-session does
  not reach that session's later subagents, so a brief carries what it depends on); pre-commit's doc-link hook checks `reports/` markdown and
  the checker reads `.txt` too; the worktree guard refuses compound commands mixing git with `$(...)`, variables or
  pipes, or that name a git-like word such as GitHub, gitleaks or .git (run a script); a run against a post-R1 model (juniper-recurrence#256; juniper-recurrence-model 0.7.0 and later) must not
  use the study harness's fast path (`_fast_fit_predict` drops the constant-column mask): take the slow path or one that
  passes the mask, and run `fast-check` first; the R1 to R5 arc
  belongs to another session (its handoff on main is
  `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-08_lmu-followups-app-0-9-0-at-pypi-gate-verify-next.md`,
  juniper-ml#2922; a session started from it at 2026-12-10T23:05:38Z, 2c314b0d in worktree `flickering-crunching-brooks`):
  check `python3 util/ad-hoc/2026-11-30_peer_session_task_scan.py` first, and report to it first any finding that bears
  on R1 to R4 (the plan's Part 4.3);
  `util/ad-hoc/2026-12-04_lmu_reeval_l2_repro_check.py` rewrites `l2/repro_check.json` whenever it runs.

## Verify the starting state

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor
git fetch origin main && git log -1 --oneline origin/main   # at or after the pull request that lands this handoff
git ls-tree --name-only origin/main prompts/thread-handoff_automated-prompts/ | grep lmu-reeval   # the newest is the one you started from
gh pr view 2927 --repo pcalnon/juniper-ml --json state,mergeCommit --jq '[.state, .mergeCommit.oid]'   # MERGED 3797755c...
gh pr view 2928 --repo pcalnon/juniper-ml --json state,mergeCommit --jq '[.state, .mergeCommit.oid]'   # MERGED 18dd2202...
sha256sum reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md   # 0058f770... (v1.2)
grep -c '^| 2026-12-10 (push) | v1.2 |' reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md   # 1
git grep -c '^| 2026-12-10T22:53:54Z | v1.2 |' origin/main -- reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md   # ...:4 (main's copy; the uncommitted worktree copy printed 4 before the merge)
PYTHONDONTWRITEBYTECODE=1 /opt/miniforge3/envs/JuniperCascor1/bin/python -B util/ad-hoc/2026-12-03_lmu_reeval_pinned_env.py check >/dev/null && echo pins-ok
git status --short | wc -l      # 0 after the fast-forward under "Git status at handoff"
tail -5 tmp/reeval/RUNNING_LOG.md
python3 util/ad-hoc/2026-11-30_peer_session_task_scan.py --grep 'reeval|preregistration_phase1'   # no live holder of this arc but this handoff's writer, snug-conjuring-meteor-1d (8b32b9cf), if still open;
# other sessions can match the grep without holding this arc (at 2026-12-10T23:09Z the R1 to R5 arc's 2c314b0d and the flood-4 session d6aabe74)
```

## Git status at handoff

Branch `worktree-snug-conjuring-meteor` at `18dd2202` (main after #2928). Uncommitted, all landing in this handoff's pull request: the pre-registration log's four rows of 2026-12-10T22:53:54Z,
`reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_3-rulings/` (`RULINGS_NEEDED.txt`,
`proposed_prereg_note_part4.txt`, `SHA256SUMS`), its row in the evidence README's table of `validation/` entries
(`reports/2026-12-03_lmu-skill-reevaluation/README.md`), and this handoff. Nothing is committed locally; landings go
through `tmp/reeval/checks/signed_pr.py open ... --dry-run` first, then `util/safe_merge.py`. Session 6 fast-forwards
the worktree once that pull request merges and logs it as the running log's last line; if that line is missing, do it
yourself, but not with `tmp/reeval/s5/ff_selective.py tmp/reeval/ff_backup_s6c` alone: it aborts, changing nothing,
because main moved past `18dd2202` with tracked files this worktree never touched (#2916 `.github/workflows/claude.yml`;
#2914 and #2915, about 30 `conf/requirements_ci*.txt` files; its `--dry-run` on 2026-12-10 printed "ABORT:
.github/workflows/claude.yml differs from origin/main"). None of them is a path of this pull request. After `git fetch origin main`, check that each of this
pull request's paths is blob-identical to main's, move the untracked copies (`validation/prereg-v1_3-rulings/`'s three
files and this handoff) to `tmp/reeval/ff_backup_s6c/` under their paths, `git restore` the README and the log, then
run `git merge --ff-only origin/main`.

## Scratch to keep (the retention rule; `git worktree remove` deletes this worktree's `tmp/`)

Everything the predecessors listed, and from session 6: `tmp/reeval/s6/` (the landing scripts, file lists, snapshots
`prepush_in/`, the pre-push lane `prepush/`, PR bodies, logs, `HANDOFF_DRAFT_S6.md`); `tmp/reeval/v1_2/` (the drafter,
with its `analysis/` and `frozen/`); `tmp/reeval-v1_2-review/` (lane V12, with its `analysis/`, V12-1's evidence beyond
the archive); `tmp/reeval/l1/` (part 4's `part4/`, `editor_p4/` with `RULINGS_NEEDED.txt` and `scenarios.txt`, new raw
bytes, `AGENT_REPORT_P4.txt`); `tmp/reeval-l1-review-p4/` (lanes F4 and C4, with their re-fetched bytes); the
fast-forward backups `tmp/reeval/ff_backup_s6/` and `ff_backup_s6b/`; the briefs `COMMON_RULES_S6.md`,
`PREREG_V1_2_DRAFT.md`, `PREREG_V1_2_FIDELITY.md`, `S6_PREPUSH_CHECK.md`, `L1_PART4.md`, `L1P4_REVIEW_COMMON.md`,
`L1P4_EDITOR.md`; this handoff's validation `tmp/reeval/handoff-validation-s6/` and its brief
`S6_HANDOFF_VALIDATION.md`; session 5's late fast-forward backup `tmp/reeval/ff_backup_s5c/` (3 files, made after its
handoff was written) and `tmp/reeval/ff_backup_s6c/` once made; and this session's subagent transcripts.

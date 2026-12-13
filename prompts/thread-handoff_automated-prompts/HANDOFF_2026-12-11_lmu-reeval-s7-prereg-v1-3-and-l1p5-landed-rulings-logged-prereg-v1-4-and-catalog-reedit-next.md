# Handoff: LMU skill-study reevaluation, session 7 -- pre-registration v1.3 (juniper-ml#2934) and L1 part 5 (juniper-ml#2936) landed; the Overtoad's rulings of 2026-12-11T22:32:51Z logged; next: pre-registration v1.4 and line L1's catalog re-edited to the rulings, then L5's pre-registration

**Written**: 2026-12-11 (UTC) by session 87ec5181 ("LMU skill-study reevaluation"), launched in worktree
`mighty-whistling-nest` and moved by `EnterWorktree(path=...)` into the arc's worktree
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor`, where the arc's scratch
lives (`tmp/`). **Predecessor**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-10_lmu-reeval-s6-prereg-v1-2-and-l1p4-landed-rulings-logged-prereg-v1-3-next.md`
(juniper-ml#2930): its item 1 is done (juniper-ml#2934), its item 2 is done but for the stopping rule, NOT MET (juniper-ml#2936), its item 3 is item 2 here, after the new item 1, and its items 4 and 5 carry forward as items 3 and 4.
**Merge approval**: granted by the Overtoad for this arc, restated for session 7 ("merge approval granted for this work
arc").
**Plan of record**: `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md`, v0.9 (sha256
`c96f244e8146a53c977b43f8f263aa5163613671ab7a86c934c074a40a19ac27`; Part 14.8 records v1.3).
**Pre-registration of record**: `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md`, v1.3 (sha256
`05304d7e9b6e471806c21810c4016af0f034219266483d5d8620d4faf69c859b`); its record
`reports/2026-12-03_lmu-skill-reevaluation/validation/prereg_v1_3_record.md`; its log
`reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md` (the row `2026-12-11 (push)`, and three rows of 2026-12-11T22:32:51Z added in this handoff's pull request; the candidate texts ruled on are archived beside them, `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_4-rulings/` (`RULINGS_NEEDED.txt`, sha256 `ddd307fd...`, and `proposed_prereg_note_part5.txt`)).
**Running log (read first)**: `tmp/reeval/RUNNING_LOG.md` in the arc's worktree.
**Agent rules**: every brief extends `tmp/reeval/briefs/COMMON_RULES.md` and `COMMON_RULES_S2.md` to `COMMON_RULES_S7.md`.
Write a session-8 addendum before briefing any agent.

## Goal

Continue the reevaluation of why the LMU equities skill study (`notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md`) found no skill (lines LD, L0 to L5 and the synthesis S;
explanations E0 to E7). Each line is designed, run, reviewed by independent adversarial lanes, landed and merged.
Line L1's searching is closed (its catalog is re-edited in item 1 (b)), as v1.3's PR-0.7 (22) rules it (one bounded part 5, then L5's pre-registration whatever PR-5.6's
state, the coverage reported as a limit). Next: pre-registration v1.4 and line L1's catalog re-edited to the rulings, then L5's pre-registration.

## Done in session 7

| What | Where | When (UTC) |
| --- | --- | --- |
| **Pre-registration v1.3**: the rulings of 2026-12-10T22:53:54Z (Q1 to Q6 as candidate A, S1 to S10 as recommended, the next step as the new departure PR-0.7 (22)); drafter D3 (19 changes, inversion exact), fidelity lane V13 (0/0/4/3, 11 fixes), pre-push lane P7 (1/0/3/10, 17 fixes); 14 scripts moved (each accepts v1.3 and refuses v1.2); plan v0.9; L2 note v0.5 (`notes/JUNIPER_2026-12-04_JUNIPER-RECURRENCE_LMU-EQUITIES-BEST-PRACTICES-GAP-ANALYSIS.md`); L1, L3 and L4 note lines (`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md`, `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-TOPOLOGY-VISUALIZATION-SURVEY.md`, `notes/JUNIPER_2026-12-07_JUNIPER-RECURRENCE_LMU-KNOWN-GOOD-IMPLEMENTATION-COMPARISON.md`); L4's record (`reports/2026-12-03_lmu-skill-reevaluation/l4/environments.json`) re-recorded; README (`reports/2026-12-03_lmu-skill-reevaluation/README.md`); record and 53-file review archive | juniper-ml#2934, squash `811fa5d7` | merged 2026-12-11T13:32:13Z |
| **L1 part 5** (bounded; P5-A, 12:14:50Z to 15:24Z, under v1.3 as installed before the push): step 1 (S1, S2, Q6, S10) moved no cell; round 5, all 4,545 kept records triaged, all 184 seeds run; result review F5 (0/5/6/3) and C5 (0/2/7/2); editor (25 findings: 23 adopted, F5-2 and F5-4 not, each with its reason; counts both ways; the L1 note v0.12) | juniper-ml#2936 | merged 2026-12-11T17:05:22Z (squash `7a0eeec5`) |
| **The Overtoad's rulings** (asked 16:49:55Z by the running log, 16:50:08Z by its transcript record; three questions; answered after 5 h 43 min, the answer's first transcript record 22:32:51.565Z): "Both B (as delivered)" (R1: a ticker's own past is own-ticker whatever the instrument, and an index's own past is market-wide as well; R2: a predictor's cross-section membership is not an estimate under R7 (ii), so Babiak et al. and Almeida et al. keep S2 PASS); "R3 A, R4 B" (R3: a hit rate whose source shows neither the training data's sign nor its majority class is not mapped; R4: a chosen subset of US large caps is class 2, like entries coded alike); "Adopt all recommended (Recommended)" (A1 to A5, the stopping rule's accounting; its option text: "the texts for A1 and A2 go into pre-registration v1.4"). R1, R2 and R4 differ from the result review's edits (these R1 to R4 are neither v1.2's R1 to R12 nor the R1 to R5 arc's items: cite each with its time). Logged as three rows; the text changes in v1.4 | this handoff's pull request | answered 22:32:51Z |

**Counts under v1.3, as edited** (`reports/2026-12-03_lmu-skill-reevaluation/l1/determinability.json`, `review5_counts_both_ways`: as edited, PES_h,k determinable in 20 of 24 cells; as part 5 delivered them, 24 of 24, all class 2; under the rulings, by the items' own counts (the re-edit computes it), 24 of 24, with PR-5.4 holding one value at h 1 and 2 (Fons et al., no bound), one at h 3, 5 and 10 (Wolff and Echterling, its lower bound above 0), two at h 21 and 42 (no bound) and one at h 63, and no (O1) bound): no PES value, no E5 verdict. **PR-5.6 NOT MET** (a budget stop); the
coverage limit is in `reports/2026-12-03_lmu-skill-reevaluation/l1/prisma.json` (`coverage_limit_part5`: 6,890 kept records never sought, 2,599 titles coded by keyword rules without being read (C5-2), 48 retrieved reports not assessed, the seeds not run, round 6 not started, 847 reports not retrieved).

## Remaining, in order

1. **Pre-registration v1.4, and line L1's catalog re-edited to the rulings of 2026-12-11T22:32:51Z.** (a) v1.4: draft every ruling of that time into the text, each labeled post hoc (PR-0.5), in the words of the chosen candidates (`validation/prereg-v1_4-rulings/RULINGS_NEEDED.txt`: R1's B, R2's B, R3's A and R4's B texts; A1's and A2's A texts; A3 to A5 need none), checked against the plan (no departure is expected), with a one-lane fidelity review; then land it as juniper-ml#2934 landed v1.3, adapting session 7's helpers in `tmp/reeval/s7/` from v1.3 to v1.4 (the 14 scripts, the proofs, the plan's v1.0 or v0.10 with Part 14.9 (v0.9's status line still lists L1's bounded part 5 as not yet run), the L1 note's version lines (its line 171 says `l1_common.py` "holds v1.3's since the pull request that lands v1.3"), the L2, L3 and L4 note pins, line L4's record re-recorded last, the README, the record, a pre-push lane, the token-level concatenation check). (b) The catalog re-edit, under v1.4 as installed (it may start before v1.4's push, as part 5 did under v1.3): undo the review's edits the rulings reverse, R1's B (an index's own past enters the own-ticker kind too: C5-1's edit, with F5-14, undone; part 4's eight unmapped index or fund effects stay as coded) and R2's B (Babiak et al.'s and Almeida et al.'s S2 back to PASS: F5-5's edit undone); and apply R4's B, which the editor did not adopt (F5-2: class 0 kept, no coding change): Kwiatkowski and Chudziak's subset class 2, like entries alike (the P5-J, P5-K and P5-S like effects coded other_stocks, pgc-sp-ic-1d among them; R4 in `RULINGS_NEEDED.txt` says parts 1 to 4 code like subsets class 0 too, and that B moves the same counts on part 5's entries or on every entry: state which). R3's A and A1 to A5 are as edited. Rebuild, verify (0 FAIL, 0 UNVERIFIED), record the counts, a one-lane check of the re-edit, the L1 note's next version, then land it. The build reads two overlays in `tmp/reeval/l1/editor_p5/` (`rescreen_review5.jsonl`, `fulltext_decisions_review5.jsonl`) and embeds `review5_edits_report.json` when present: keep them. The edits to undo are `util/ad-hoc/2026-12-11_lmu_reeval_l1_review5_edits.py`'s (on main; each run starts from `tmp/reeval/l1/editor_p5/backup/`); `util/ad-hoc/2026-12-11_lmu_reeval_l1_review5_scenarios.py` computed R2's B and R4's B alone (`readings_for_the_overtoad`), never the rulings together; `verify` needs the network (OpenAlex answered 429 from about 14:38Z).
2. **L5's pre-registration**, with its own review round before any L5 run: it fixes PES from line L1's catalog (the
   cells and values per cell in `l1/determinability.json` as item 1 (b) re-edits it, not as part 5's review edited it) and carries line L1's coverage limit into the
   verdicts (v1.3's PR-0.7 (22)); the pre-registration's Part 9 (C3-16 and T1.1 read at each delay's sample center);
   the plan's Part 10; the L2 note's (`notes/JUNIPER_2026-12-04_JUNIPER-RECURRENCE_LMU-EQUITIES-BEST-PRACTICES-GAP-ANALYSIS.md`)
   D4.8 items 1 to 14 (item 2's "as U1's is" is inexact since P1); P1 and P2 as ruled; the open points of section 6 of
   `validation/prereg_v1_1_record.md`, `prereg_v1_2_record.md` and `prereg_v1_3_record.md`.
3. **Phase 2** (carried): LD's PR-4.6 re-selection (about 2 CPU hours, before E0's share; the SEC cache must be
   re-extracted first, its trust having ended 2026-12-10T13:14:52Z; the LD and L0 notes,
   `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-EQUITIES-DATASET-AUDIT.md` and
   `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-VS-VOELKER-2019-IMPLEMENTATION-AUDIT.md`, pinned by sha256, name v1.0
   as "the pre-registration", now `validation/frozen/prereg_v1_0.md`); L2 part B (its result review MEDIUM, three lanes, the third HIGH: the plan's Part 7); L4's C5 under L5's
   pre-registration; Q7 Phase C; L3's V7.
4. **Small** (carried): the parent `Juniper/AGENTS.md` conda table (the Overtoad's file: no `JuniperRecurrence` row, and its lines 34 and 120 still say juniper-recurrence has no conda environment);
   V4's deferred L3V4R-5 and the L3 note's (`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-TOPOLOGY-VISUALIZATION-SURVEY.md`) status line at V4's next redraw (its output checks then report `prereg` as a known difference); the memory index `MEMORY.md` (about 24.5 KB
   against its 20 KB target: retire entries into hubs, never strip hooks; its arc line, written 2026-12-11T17:01Z, still says part 5 is RUNNING, and the topic file `project_lmu_skill_reevaluation_arc_2026-12-03.md` stops at v1.3: bring both up to date unless session 7's last running-log line says it did).

## Traps met in session 7

- **The CodeQL prescreen is blind to `py/implicit-string-concatenation-in-list`**, and the PR's CodeQL run scans
  archived `.py` files under `reports/` too: a landing script archived with one list element made of adjacent literals
  would have blocked the merge (P7-1). Run `tmp/reeval/s7/implicit_concat_check.py FILE...` (token-level; control: the
  frozen pre-fix copy `tmp/reeval/s7/prepush_in/frozen/reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_3-review/landing/note_pin_edits.py`: 2 hits) on every `.py` a pull request adds.
- **`util/safe_merge.py --repo` takes the bare name** (`--repo juniper-ml`): `pcalnon/juniper-ml` becomes a host path
  and the run exits 3 ("error connecting to pcalnon").
- **The post-merge fast-forward beside uncommitted work is scripted**: `tmp/reeval/s7/ff_after_merge.py LIST BACKUP
  [--dry-run]` (every listed path must equal main's; moves the untracked copies to BACKUP, restores the tracked ones,
  `git merge --ff-only origin/main`; it fetches first, `--dry-run` included).
- **A line started under an installed, unpushed pre-registration** must not edit the files its landing carries: part 5
  waited on `tmp/reeval/s7/V13_MERGED.txt` before editing the L1 note; its build labels were left to it.
- **Peers ask to hold merges**: the R1 to R5 arc's session (2c314b0d, `flickering-crunching-brooks`) asked at about
  13:35Z (its message's transcript record: 13:36:26Z) for a 20-minute hold while its handoff (#2932) raced main; agreed, nothing was in flight. That arc's latest handoff is now `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-11_lmu-followups-juniper-ml-0-11-6-at-pypi-gate-verify-next.md` (juniper-ml#2938, parked at the `pypi` gate), and its session at 22:47Z was a4bac6fb (`golden-kindling-starfish`), not the 2c314b0d that COMMON_RULES_S7.md names: the session-8 addendum names the current one.
- Still live from sessions 2 to 6 (see the predecessor's "Traps"): Sequence Safety and `Allow-Symbol-Loss:`; commit
  messages naming git commands go in `--commit-body-file`; the pinned gitleaks by full path with its control
  `tmp/reeval/l1p2_scan/` (26); `tmp/reeval/s5/gates.py LIST TAG`; the Sequence Safety probe; `signed_pr.py` pushes of
  1 MB or less, or one large file alone (juniper-ml#2936 pushed catalogue.json, 7.3 MB, alone: `tmp/reeval/s7/p5_batches.py`, `p5_push_rest.py`; also `batches.py`, `push_rest.py`, `verify_pr.py`, through `tmp/reeval/checks/signed_pr.py`); `util/safe_merge.py` refuses after three BEHIND cycles while main merges faster than CI (#2930 took three runs); the worktree guard; the memory index
  preloaded into subagents as an older snapshot; G-TMP and G-PATH vacuous on `reports/`; present-tense version
  statements escape prefix finders (grep the version words); L4's record re-recorded last with `-I -B`
  and `PYTHONDONTWRITEBYTECODE=1`; the SEC cache's trust ended; date an AskUserQuestion answer from its first
  timestamped transcript record (`tmp/reeval/checks/answer_time.py TRANSCRIPT "Your questions have been answered"`: its default marker prints nothing on sessions 6's and 7's transcripts).

## Verify the starting state

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor
git fetch origin main && git log -1 --oneline origin/main   # this handoff's squash or later (run the block as a script, as tmp/reeval/s7/verify_start.bash did)
git ls-tree --name-only origin/main prompts/thread-handoff_automated-prompts/ | grep lmu-reeval   # the newest is this one (without the grep: about 245 names)
gh api repos/pcalnon/juniper-ml/pulls/2934 --jq '[.merged, .merge_commit_sha]'   # true, 811fa5d7...
gh api repos/pcalnon/juniper-ml/pulls/2936 --jq '[.merged, .merge_commit_sha]'   # true, 7a0eeec5...
git grep -c '^| 2026-12-11T22:32:51Z | v1.3 |' origin/main -- reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md   # ...:3
sha256sum reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md   # 05304d7e... (v1.3)
grep -c '^| 2026-12-11 (push) | v1.3 |' reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md   # 1
PYTHONDONTWRITEBYTECODE=1 /opt/miniforge3/envs/JuniperCascor1/bin/python -B util/ad-hoc/2026-12-03_lmu_reeval_pinned_env.py check >/dev/null && echo pins-ok
git status --short | wc -l   # 0 after session 7's fast-forward (Git status at handoff); 4 before it
tail -3 tmp/reeval/RUNNING_LOG.md   # last: session 7's fast-forward after this handoff merged
python3 util/ad-hoc/2026-11-30_peer_session_task_scan.py --grep 'reeval|preregistration_phase1'   # this handoff's writer 87ec5181 if still open; at 22:47Z also the R1 to R5 arc's a4bac6fb and flood-4's 9bdaafa6, neither holding this arc
```

## Git status at handoff

Branch `worktree-snug-conjuring-meteor` at `81c58aa3` (#2937's squash: main at the fast-forward after #2936). Uncommitted, all landing in this handoff's pull request: the pre-registration log's three rows of 2026-12-11T22:32:51Z, `reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_4-rulings/` (`RULINGS_NEEDED.txt`, `proposed_prereg_note_part5.txt`, `SHA256SUMS`), its row in the evidence README, and this handoff (the list: `tmp/reeval/s7/handoff_pr_files.txt`). Session 7 fast-forwards the worktree once that pull request merges and logs it as the running log's last line; if that line is missing, run `python3 -B tmp/reeval/s7/ff_after_merge.py tmp/reeval/s7/handoff_pr_files.txt tmp/reeval/ff_backup_s7c --dry-run`, then without `--dry-run`.

## Scratch to keep (the retention rule; `git worktree remove` deletes this worktree's `tmp/`)

Everything the predecessors listed, and from session 7: `tmp/reeval/s7/` (the landing scripts, lists, snapshots
`prepush_in/`, the pre-push lane `prepush/`, PR bodies, logs, this draft); `tmp/reeval/v1_3/` (drafter D3, with its
`analysis/` and `frozen/`); `tmp/reeval-v1_3-review/` (lane V13, with its `checks/` and helpers);
`tmp/reeval/l1/part5/` and part 5's raw bytes and cat files; `tmp/reeval-l1-review-p5/` (lanes F5 and C5);
`tmp/reeval/l1/editor_p5/`; the fast-forward backup `tmp/reeval/ff_backup_s7/`, `tmp/reeval/ff_backup_s7b/` and, once made, `tmp/reeval/ff_backup_s7c/`; the briefs
`COMMON_RULES_S7.md`, `PREREG_V1_3_DRAFT.md`, `PREREG_V1_3_FIDELITY.md`, `S7_PREPUSH_CHECK.md`, `L1_PART5.md`,
`L1P5_REVIEW_COMMON.md`, `L1P5_LANES.md`, `L1P5_EDITOR.md`; this handoff's validation `tmp/reeval/handoff-validation-s7/` and its brief `S7_HANDOFF_VALIDATION.md`; and this session's subagent transcripts.

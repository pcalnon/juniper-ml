# Handoff: LMU skill-study reevaluation, session 13 -- line L5's draft v0.3 rev6 edited, checked and landed; L5V-Q14 and L5VC6-N1 settled from the documents and L5VC6-N2 by a count (no new question); the values code brought to rev6, reviewed, review fixes applied; next: the values lane

**Written**: 2026-12-22 (UTC) by session 13, Amp thread T-01a29dce-eca8-7458-a536-b6c2b447ac4a, in the arc's worktree
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor` (scratch `tmp/`).
**Predecessor**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-21_lmu-reeval-s12-rev5-code-repinned-v12-table-and-probe-done-l5v-q12-q13-ruled-rev6-editor-next.md`
(juniper-ml#3061): its items 1 and 2 are done; items 3 to 5 carry forward (below).
**Merge approval**: granted by the Overtoad for this arc ("merge approval granted for this work arc", 2026-12-22).
**Plan of record**: `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md`, v0.11, unchanged.
**Pre-registration of record**: `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md`, v1.5 (sha256
`837bb5de74b4d6a62e00809aaa329cbabd8370cb85501483f16d86ebbc05b645`), unchanged.
**Line L5's rulings of record**: unchanged since juniper-ml#3061: `validation/l5-prereg-rulings/` (L5D-Q1 to Q23),
`validation/l5-open-points-rulings/` (L5P-Q1 to Q22), `validation/l5-values-rulings/` (L5V-Q1 to Q13; 12 files). Session
13 asked the Overtoad nothing.
**Running log (read first)**: `tmp/reeval/RUNNING_LOG.md` (session 13's lines start "S13" or "SESSION 13").
**Agent rules**: every brief extends the files `tmp/reeval/briefs/COMMON_RULES_S13.md` names, and that file. Write a
session-14 addendum before briefing any agent (session 13's lane directories read-only; the values lane's no-value
exemption stated in its own brief).

## Goal

Continue the reevaluation of why the LMU equities skill study (`notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md`)
found no skill. Line L5's draft and its values code are now at rev6 and reviewed; the values lane computes Part 2's
values, v0.4 prints them, L5's review round reads v0.4, and it is pushed.

## Done in session 13

| What | Where |
| --- | --- |
| **juniper-ml#3061 landed** (squash `c9c8fc3e`, 2026-12-22T12:58:07Z). An auto-merge net armed at 12:40:16Z with an EMPTY commit body merged it, so the squash has **no body and no trailers** (`util/safe_merge.py` refused its retry on exactly that net and could not disarm it in time); not repairable without rewriting `main`. Worktree fast-forwarded | `tmp/reeval/s13/safe_merge_3061_b.log`; running log |
| **Rev6 editor pass** (lane L5F6): replay of rev5 + 12 steps byte-equal to the base; 27 + 14 consequential fixes (header, rulings lists, rev6 paths, L5-0.7 done marks, L5V-Q13 B's consequences); drafted L5V-Q14 | `tmp/reeval/l5/rev6_edit/` |
| **Independent check of everything since rev5** (lane L5R6C: 0/2/3/2). Both MAJORs: L5F6 had reworded the ruled L5V-Q13 B text (L5-7.9 (c), V3); restored as printed, its point moved to a sentence beside it. **L5V-Q14 settled from the documents as candidate A** (v1.5 PR-5.5, PR-2.2, L5V-Q13 B's printed text; fix L5R6C-5 in L5-7.7): T3.1 (i) and the lag-1 autocorrelation keep one direction per ticker, each read at its own floor. "(Proposed)" texts still proposed: T3.4's encodings, T3.1 (i)'s fixed sign, T3.3's injected direction's sign, the ridge grid and inner split, T3.1 (ii)-(iv)'s fit units | `tmp/reeval/l5/rev6_check/` |
| **Rev6 landed**: L5R6C's 5 + 4 fixes `--strict` on L5F6's candidates, byte-equal to L5R6C's checked copies, 0 markers | `tmp/reeval/s13/l5_preregistration_DRAFT_v0_3_rev6.md` (`db2313ace7821b138e04e9b4340bfe10fdd6131fc6fc62d2e815dcfa3014fb24`), `tmp/reeval/s13/VALUES_SPEC_v0_3_rev6.txt` (`9fe3962023f84b4bc575b70861c5d6546a53c68bf5fa3dc182bc2001436a1d95`) |
| **The values code brought to rev6** (lane L5VC6, on a copy of L5VC's): L5NT's N1 fix; L5V-Q12 A per-fold scaling; L5V-Q13 B's `shared_xs_demeaned` arm; fixed signs (T3.1 (i) +1, T3.3 -1); T3.4's four builders (the 224 cells); R16's `v12_table` pinned to `TABLE_checked.json`; `answers_l5v` re-pinned (`0c8ca655...`); pinned to rev6 as landed (`code/l5v_common.py` lines 58-59, the only two constants a re-pin changes); rev5 and the L5F6 candidates refused (exit 2). Arm (i) keeps every lag (the draft, over the brief's misreading of L5Q13C-4) | `tmp/reeval/l5/values_code_rev6/` (`SHA256SUMS` sha256 `1e9cfef77a837f171b35d3cc610a4191aaeecf574f6caecee3216c0b9513a08b`; `REPIN_DONE_REV6.txt`, `NEW_POINTS_REV6.txt`, `ESTIMATE.txt`) |
| **L5VC6's two points settled**: N1 (V12's metric filter) moot from the documents (lane L5N6: the pinned table's three effects all carry T3.1's own metric, so every option gives the same 48 lists; precedent P15 in L5-2.6); its two text fixes HELD for v0.4's editor (rev6 and the pins unchanged). N2 (fractional `target_dt`) settled by a count: 44/44 archived NPZs, 0 non-whole, 0 non-finite (calendar fact) | `tmp/reeval/l5/vc6_points/` (`fixes_draft.json` `588c8f9a...`, `fixes_values_spec.json` `2b3b2583...`); `util/ad-hoc/2026-12-22_lmu_reeval_s13_target_dt_integrality_check.py` (this pull request), `tmp/reeval/s13/target_dt_integrality.json` |
| **Reviewing lane on the changed code** (lane L5VR6: 0/1/3/2): MAJOR L5VR6-1, the driver test checked the recorded construction, not the signal built (a wiring mutant moved p_h unnoticed; code correct). 10/11 mutants caught; gates: CodeQL prescreen 0, G-TMP/G-PATH 0 (vacuous on `tmp/`), flake8 with pre-commit arguments 0, bandit as L5VC's; A/B independence holds | `tmp/reeval/l5/values_code_rev6_review/` |
| **Review fixes applied** (L5VC6): driver test rebuilds all 76 signals and compares exactly (wiring mutant caught); R9 rows permuted (mutant m10 caught); ESTIMATE corrected; Related lines; DESIGN.md. Fit 12/12, unit 64/64, driver 23/23, synthetic only. **CPU estimate about 13.6 h (12.0 to 20.4)** | `tmp/reeval/l5/values_code_rev6/` (as above), `tests/mutants_l5vr6/RESULTS.json` |

## Remaining, in order

1. **The values lane** (lane L5V) from `tmp/reeval/l5/values_code_rev6/code/` as it stands (re-check its `SHA256SUMS`
   first), by rev6 and every ruling of the three archives. It is the only lane allowed a value of record and the
   driver's real-input flag; brief it so. About 13.6 CPU hours (GARCH part in JuniperCascor1, HAR in JuniperRecurrence),
   so it spans sessions: run it detached under the worktree's `tmp/`, with a pid file and log the orphan reaper's
   protection keys recognize (AGENTS.md Hazards), and resume from its log. No threshold on CPU (L5V-Q10).
2. **v0.4** prints the values: an editor pass on rev6 that also applies lane L5N6's held fixes
   (`tmp/reeval/l5/vc6_points/fixes_*.json`), then its check.
3. **Line L5's review round on v0.4**, then its push (the push's log gains the rulings of 2026-12-20 and 2026-12-21
   from `validation/l5-values-rulings/`; the round also attacks the "(proposed)" texts listed above).
4. **Phase 2 and the small items** (session 10's handoff items 4 and 5, unchanged). Memory: `MEMORY.md` is over its
   20 KB target; session 13 ran in Amp and did not update the Claude Code memory files, so bring the arc hook and the
   topic file `project_lmu_skill_reevaluation_arc_2026-12-03.md` to session 13 when next in Claude Code.

## Traps met in session 13

- **An editor lane reworded a ruled text** (L5F6 on L5V-Q13 B): every editor brief now says ruled texts stay as
  printed and a consequence goes in a sentence beside them; every check compares ruled texts verbatim.
- **A test hashed the real input files** (L5VC6's first unit run: sha256 only, no content parsed, no value printed):
  every coding brief says no test reads the real archive or catalog, even to hash it.
- **A test that checks what code records, not what it builds, passes a wiring mutant**: a reviewing lane writes mutants.
- **An auto-merge net with an empty body lands a squash with no trailers**, and `gh pr merge --disable-auto` can fail
  on it; check `gh pr view --json autoMergeRequest` before relying on a retry of `util/safe_merge.py`.
- Still live: session 12's (draft, check, then dialog; `<RULINGS-TIME>`; write nothing outside the lane's directory;
  dialog option order) and earlier sessions'.

## Verify the starting state

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor
git fetch origin main && git log -1 --oneline origin/main   # this handoff's squash or later
git ls-tree --name-only origin/main prompts/thread-handoff_automated-prompts/ | grep lmu-reeval | tail -1   # this one
sha256sum reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md   # 837bb5de... (v1.5)
sha256sum tmp/reeval/s13/l5_preregistration_DRAFT_v0_3_rev6.md tmp/reeval/s13/VALUES_SPEC_v0_3_rev6.txt   # db2313ac..., 9fe39620...
(cd tmp/reeval/l5/values_code_rev6 && sha256sum SHA256SUMS && sha256sum -c --quiet SHA256SUMS && echo code-ok)   # 1e9cfef7...
sed -n 58,59p tmp/reeval/l5/values_code_rev6/code/l5v_common.py   # the rev6 pins
PYTHONDONTWRITEBYTECODE=1 /opt/miniforge3/envs/JuniperCascor1/bin/python -B util/ad-hoc/2026-12-03_lmu_reeval_pinned_env.py check >/dev/null && echo pins-ok
git status --short | wc -l   # 0 after session 13's fast-forward
tail -1 tmp/reeval/RUNNING_LOG.md
python3 util/ad-hoc/2026-11-30_peer_session_task_scan.py --grep 'reeval|preregistration_phase1'   # none holding this arc
```

## Git status at handoff

Branch `worktree-snug-conjuring-meteor` at `c9c8fc3e` (session 12's handoff squash). Uncommitted, all landing in this
handoff's pull request: `util/ad-hoc/2026-12-22_lmu_reeval_s13_target_dt_integrality_check.py` and this handoff (the
list: `tmp/reeval/s13/handoff_pr_files.txt`). If the running log's last line is not the fast-forward, run
`python3 -B tmp/reeval/s7/ff_after_merge.py tmp/reeval/s13/handoff_pr_files.txt tmp/reeval/ff_backup_s13 --dry-run`,
then without `--dry-run`.

## Scratch to keep (the retention rule; `git worktree remove` deletes this worktree's `tmp/`)

Everything the predecessors listed, and from session 13: `tmp/reeval/s13/` (rev6, the integrality count, the merge
logs); the lanes' directories under `tmp/reeval/l5/`: `rev6_edit/` (L5F6), `rev6_check/` (L5R6C), `values_code_rev6/`
(L5VC6, the code the values lane runs), `vc6_points/` (L5N6, with the held fixes), `values_code_rev6_review/` (L5VR6);
the briefs `COMMON_RULES_S13.md`, `L5_REV6_EDITOR.md`, `L5_REV6_CHECK.md`, `L5_VALUES_CODE_REV6.md`,
`L5_VC6_POINTS_TRIAGE.md`, `L5_VALUES_CODE_REV6_REVIEW.md`; the transcript of Amp thread
T-01a29dce-eca8-7458-a536-b6c2b447ac4a and its sub-agents.

# HANDOFF 2026-12-30: LMU reeval session 15 -> 16. Ruling L5V-Q19 A landed; v0.4 landed; review round 1 done and triaged; L5R-Q1 to Q3 ruled A; editor pass to v0.5 next

Written 2026-12-30T20:52Z by Amp thread T-01a2bf82-c22a-700c-b86d-4727518776fc (session 15), at the Overtoad's request,
so the arc continues on Opus 5.6. Continues
`HANDOFF_2026-12-29_lmu-reeval-s14-values-run-clean-v0-4-printed-checked-npv4-1-decision-next.md` (same directory).

## 1. Goal and standing constraints

- **Arc**: line L5 of the LMU skill-study reevaluation. Order now: review round 1 on v0.4 (DONE, triaged, checked) ->
  rulings L5R-Q1 to Q3 (DONE, recorded, **not yet archived or applied**) -> **editor pass to v0.5** -> second look at
  v0.5 -> review record -> the push as **v1.0**.
- **Merge approval**: granted by the Overtoad for this arc (archive PRs and the final push PR), merged through
  `util/safe_merge.py`.
- **No-value rule (orchestrator)**: the orchestrator never reads or prints a value of line L5. Only liveness, file
  presence, counts, booleans, exit codes, key names and sha256. Lanes may read v0.4 and the values of record when their
  brief says so; their final messages and AGENT_REPORT.txt carry no value. When you must look at draft lines, mask
  decimals (`sed -E 's/[0-9]+\.[0-9]{3,}([eE][-+]?[0-9]+)?/#.#/g'`).
- **Never open** `tmp/reeval/l5/values_run/out/` (the first, failed run).
- **Rulings process**: settle from the documents first; an unsettled point becomes a drafted question, gets an
  independent check lane, and only then goes to the Overtoad. **Ruled texts stay as printed**; a consequence goes in a
  sentence beside one, never inside it.
- **Placement**: no `/tmp`; scripts in `util/ad-hoc/`; scratch in the worktree's `tmp/`. Signed commits only, via
  `util/open_signed_pr.py`. Summaries name every document referenced or changed (AGENTS.md rule).
- **Every lane brief** extends `tmp/reeval/briefs/COMMON_RULES_S15.md` (and the chain it names). Write a
  `COMMON_RULES_S16.md` addendum before briefing any lane of the new session.

## 2. Where things are

Worktree: `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor` (branch
`worktree-snug-conjuring-meteor`, HEAD `797d6ff12` = juniper-ml#3188's squash; origin/main has since moved to
`a2496acfd`; `git status` clean, everything below is gitignored scratch under `tmp/`). Log: `tmp/reeval/RUNNING_LOG.md`.
Review round: `tmp/reeval-l5-prereg-r1/`. R = `reports/2026-12-03_lmu-skill-reevaluation`.

| Item | Path (under the worktree) | sha256 |
|---|---|---|
| Ruling L5V-Q19 A record | `tmp/reeval/s14/ANSWERS_L5V_dialog12.txt` | 4616acff... |
| Rulings archive on main (Q1 to Q19) | `R/validation/l5-values-rulings/ANSWERS.txt` | e88054f8... |
| **v0.4 landed** (frozen for round 1) | `tmp/reeval/s14/l5_preregistration_DRAFT_v0_4.md`, `tmp/reeval/s14/VALUES_SPEC_v0_4.txt` (= `tmp/reeval-l5-prereg-r1/l5_prereg_v0_4_frozen.md`, `VALUES_SPEC_v0_4_frozen.txt`; `frozen.sha256`) | 15d988e5..., c304b885... |
| Values of record (unchanged) | `tmp/reeval/l5/values_run2/out/values.json` | 26a49db3... |
| Six review lanes | `tmp/reeval-l5-prereg-r1/lane-{F,S,D,B,T,V}/` (findings.txt, fixes_*.json, AGENT_REPORT.txt) | - |
| Triage 1 (lanes S, D, F, V, T-1, T-10) | `tmp/reeval-l5-prereg-r1/triage-1/` (SHA256SUMS e21053a8...) | fixes 4d2aa2bc..., 0d100009... |
| Triage 2 (lanes T, B; manifest) | `tmp/reeval-l5-prereg-r1/triage-2/` (SHA256SUMS 5ec4fc6d...); `TRACEABILITY_v0_4_r1.md` | 8afabe92... |
| **Triage check (the base for v0.5)** | `tmp/reeval-l5-prereg-r1/triage-check/` (SHA256SUMS 4745beeb..., 126 files) | - |
| Merged fixes | `triage-check/merged_fixes_r1_draft.json` (53), `merged_fixes_r1_values_spec.json` (6) | 207678de..., 111859df... |
| Merged results (v0.4 + round 1's fixes) | `triage-check/merged_draft_r1.md`, `merged_values_spec_r1.txt` | 602c805c..., ad99e3ae... |
| Questions as asked, forms as shown | `triage-check/QUESTIONS_L5R_checked.txt`, `DIALOG_FORMS_L5R_checked.txt` | 989bf3fd..., 92edb777... |
| **Rulings L5R-Q1 A, Q2 A, Q3 A record** | `tmp/reeval/s15/ANSWERS_L5R_dialog1.txt` | 76c8c4af... |
| Ruled candidate texts | `triage-check/candidate_fixes_L5R-Q{1,2,3}_A_draft.json` (7 + 1 + 1 entries; the `_values_spec` files are empty) | in SHA256SUMS |
| Push manifest as checked | `triage-check/PUSH_MANIFEST_checked.txt` (over `triage-2/PUSH_MANIFEST.txt`, `manifest_rows.json`, `push_layout/`) | 119bb0da... |
| Briefs of session 15 | `tmp/reeval/briefs/COMMON_RULES_S15.md`, `L5_V0_4_Q19_EDITOR.md`, `L5_V0_4_Q19_CHECK.md`, `L5_PREREG_REVIEW_COMMON.md`, `L5_PREREG_REVIEW_LANES.md`, `L5_R1_TRIAGE.md`, `L5_R1_TRIAGE_CHECK.md` | - |

## 3. Done in session 15

- **Ruling L5V-Q19 A** ("Rule L5V-Q19 option 1: apply the rules as written", recorded 2026-12-29T02:07:18Z). Archived
  by juniper-ml#3188 (squash `797d6ff1`, merged 2026-12-29T03:13:34Z). The s14 settled pair
  (`tmp/reeval/l5/v0_4_final/`) was NOT landed.
- **v0.4**: lane L5F10 applied the ruled text and 22 + 4 consequential edits (`tmp/reeval/l5/v0_4_q19_edit/`); lane
  L5F10C checked it (`tmp/reeval/l5/v0_4_q19_check/`, 0/1/3/6) and settled NPV4Q19-1 from the documents (E3's
  presence, L5-9.3 (a), at the 12 negative-margin units; `SETTLEMENT_NPV4Q19_1.txt`). Landed as the pair above.
- **Review round 1** (six blind lanes; briefs `L5_PREREG_REVIEW_COMMON.md`, `L5_PREREG_REVIEW_LANES.md`): 66 findings,
  no BLOCKER, every verdict on the push "yes-with-fixes". Lane V: 286 of 286 printed tokens equal values.json. Lane T:
  61 ruled texts, 54 verbatim, 2 amended under a marked ruling, 5 not verbatim (T-2 to T-6).
- **Triage** (lanes L5RT1, L5RT2) and **its check** (lane L5RC: 0/3/5/3, coverage 66 of 66): the merged fixes apply
  `--strict` in one pass on the frozen pair; check_values RESULT PASS; absolute ruled-text check: none lost, four
  restored (L5P-Q19, L5P-Q16, L5V-Q3 restored as printed; L5D-Q1's added clause moved out; L5D-Q21's amendment kept
  and marked). The CPU cap is exceeded by about 42 hours at the rates on record (block G cut): stated as a limit.
- **Rulings L5R-Q1 A, L5R-Q2 A, L5R-Q3 A**: the Overtoad answered "Option 1 on all three: L5R-Q1, L5R-Q2 and L5R-Q3."
  (message sent 2026-12-30T20:43:21Z; recorded **2026-12-30T20:50:01Z**, which is the `<RULINGS-TIME>`).
  Q1 A: "a target above the floor" gates E3's REFUTED branch only (post hoc, toward SUPPORTED only; the earlier
  reading's verdict is printed beside, deciding nothing). Q2 A: T1.2 cells with no random draw run once per distinct
  signal, a step floor, no interval (not post hoc). Q3 A: U5's F_U3 on volatility is the model-minus-stronger-baseline
  contrast at the horizons' family of sixteen (text labeled post hoc). **Nothing after the record was started.**

## 4. Continuation plan

1. **Archive the L5R rulings** (finding L5RC-5; `PUSH_MANIFEST_checked.txt` section 2b). A new archive in the form of
   the three existing ones, name proposed `R/validation/l5-prereg-r1-rulings/`: `QUESTIONS_L5R.txt` (byte copy of
   `QUESTIONS_L5R_checked.txt`), `DIALOG_L5R.txt` (byte copy of `DIALOG_FORMS_L5R_checked.txt`), `ANSWERS.txt` (the
   record), the three chosen candidate draft files, the sha256 of the frozen pair, the merged fix files and the merged
   results they replay on, `SHA256SUMS`. Either its own signed PR now (as #3188; lets v0.5 cite a merged archive) or
   inside the push PR; the earlier rulings were each archived by their own PR before the text cited them.
2. **Editor lane to v0.5** (model: `tmp/reeval/briefs/L5_V0_4_Q19_EDITOR.md`). Base: `merged_draft_r1.md` and
   `merged_values_spec_r1.txt` (or replay the merged fixes `--strict` on the frozen pair: must be byte-equal). Apply
   the three `_A_draft.json` files with `<RULINGS-TIME>` = 2026-12-30T20:50:01Z (a probe on the merged draft gave
   APPLIED=9, nothing skipped). Then the consequential edits no candidate file carries (L5RC-6): the Version line
   (v0.5), the header's rulings list, L5-0.3 (a), L5-0.7's steps, L5-12.1 to L5-12.5, L5-12.3 (l)'s post hoc list
   (L5R-Q1 A and L5R-Q3 A), VALUES_SPEC's rulings list, no "(open: ... L5R-Q3 ...)" left; `VALUE_MAP.json`'s range for
   finding V-4; the forge's merge time of juniper-ml#3157 (L5RC-9; `gh pr view 3157 --json mergedAt`, the orchestrator
   may read it and pass it in the brief).
   **Decide first (orchestrator's choice, no rule turns on it; L5RC-4)**: (i) keep `garch_outputs.json` and
   `har_outputs.json` out of the push (the merged files are in this state: a sentence says where "beside" is), or
   (ii) install both under `R/l5/` (13.6 MB more; run gitleaks and the other gates on copies first) and replace that
   sentence. Recommended: (i).
3. **Check lane on v0.5** = the required **second look** (the plan's Part 4.5; L5-0.3 (a)'s last sentence; the Phase-1
   precedent `R/validation/prereg_round2_record.md`: two lanes). Scope: every span round 1's fixes and the three
   rulings changed; the six texts round 1 added marked "(proposed)" (R1-S4, R1-S5, R1-S6, R1-S9, R1-S14, R1-D8, and
   R1-S9's reach into L5-4.5, L5RC-7); the **absolute** ruled-text check (every ruled text of the archives present as
   printed, not the one-step span checker: finding T-11; lane L5RC's scripts under `triage-check/scripts/`);
   check_values RESULT PASS with unchanged counts; the push-state edits replayed. Findings get fixed or become
   questions; land v0.5 as `tmp/reeval/s15/l5_preregistration_DRAFT_v0_5.md` and `tmp/reeval/s15/VALUES_SPEC_v0_5.txt`.
4. **Review record** (the plan's Part 4.5: finding, verdict, what changed), in the form of
   `R/validation/prereg_round1_record.md`: all 66 findings with dispositions (the two `DISPOSITIONS.txt`, lane L5RC's
   `COVERAGE.txt` and overturns), the second look's findings, the limits stated. Where it cites the edit of L5P-Q19's
   text of 2026-12-20, say "the check lane of v0.3 rev2" (L5RC-8: that lane was also named L5RC).
5. **Push as v1.0**: assemble from `PUSH_MANIFEST_checked.txt` (113 rows, about 10.3 MB; rows "at assembly" filled per
   its section 2c; plus the L5R archive). Installs `R/l5/preregistration.md`, `preregistration.sha256`,
   `preregistration_log.md` (first row), `values.json` **bytes unchanged**, VALUES_SPEC, the run's `COMMAND.txt`,
   `ARGS.txt`, `STATUS.txt`, the values code of record, the 13 ruled-text JSON files (T-7), the sources archive, the
   frozen v0.4 pair, the lanes' findings and the record. **Must not be pushed**: `tmp/reeval/briefs/COMMON_RULES_S3.md`
   (secret scanner), `fit_inputs.npz`, `signals/`, `partial/`, anything of `values_run/` but its STATUS.txt, the code
   tree's tests and mutants. Before the PR: CodeQL prescreen on every `.py`, G-TMP, doc links with `--exclude tmp`,
   markdown structure; gitleaks' commit scan and CodeQL can only run on the PR. One signed PR via
   `util/open_signed_pr.py`; subscribe to CI and PR comments; merge with safe_merge. Then README row, the plan's next
   version (L5-0.3 (c)), and the session-16 handoff.

## 5. Traps met in session 15

- **safe_merge refused once** ("went BEHIND 3 times": main moved faster than CI) and disarmed its net; a plain retry
  merged. Check the log; do not assume the first run merged.
- **A lane died with a harness "Internal error"** near its end; its files were intact and resuming it with its id and
  an instruction to re-run its proofs finished it. Tell lanes to write each deliverable as soon as it is complete.
- **Blind lanes' fixes collide**: six lanes' draft fixes gave 4 NOT-FOUND when applied together; two triages never
  saw each other's halves (L5RC-4). Always run a merge-and-check lane before an editor.
- **A "settlement from the documents" can hide a choice**: NPV4-2's printed reason was false (four lanes), and S-10's
  settlement rested on a judgment (now L5R-Q3). Check lanes must derive first.
- **The span checker tests one edit step** (T-11): it passed while five ruled texts were not as printed.
- Subagent ids of session 15 work only from thread T-01a2bf82-...: L5F10 TU-035MqXGOXPCt0NyM3TOw6C, L5F10C
  TU-035MqzMIkboxjxauVe3lid, lanes F/S/D/B/T/V TU-035Ms8fypoYwsmA8TCAM0h, TU-035Ms8iO4vbuXeKW9mCQd7,
  TU-035Ms8josqVySyw50A2qmB, TU-035Ms8mwTc28cbgjNDMqRz, TU-035Ms8oJTpZbyyiEq43ACS, TU-035Ms8pn726t4LXLy7dgXs, L5RT1
  TU-035Mt41WUnipP1NXxr03DD, L5RT2 TU-035Mt434Py1Ii0m9Z9X3sf, L5RC TU-035MuEikfgiSghSTyjEC2t.

## 6. Recipes

- Fix applier: `python3 -B util/ad-hoc/2026-12-03_lmu_reeval_apply_fixes.py --strict --target X --out Y fixes.json [more.json]`
- Values check (reads values, prints PASS and counts): `tmp/reeval/l5/v0_4_edit/check_values.py` (invocation in
  `tmp/reeval/l5/v0_4_q19_edit/` or `triage-check/check_values_merged_draft.out`); run it inside a lane, not yourself.
- Spelling: `python3 -B util/ad-hoc/2026-11-30_british_spelling_sweep_draft_hits.py tmp/reeval/venvs/codespell/lib/python3.14/site-packages/codespell_lib/data/dictionary_en-GB_to_en-US.txt <file>`
- Archive PR: as juniper-ml#3188 (`tmp/reeval/s15/archive_l5v_q19/`, `tmp/reeval/s15/archive_q19_pr_body.md`):
  `python3 util/open_signed_pr.py --repo juniper-ml --branch <b> --add LOCAL:REPOPATH ... --message ... --commit-body ... --title ... --body-file <f>`
- Merge: `nohup python3 util/safe_merge.py --pr N --repo juniper-ml --merge-method squash --timeout 3300 --execute > tmp/reeval/s16/safe_merge_N.log 2>&1 &`
  (3300 s is the tool's ceiling). After a merge: `git fetch -q origin && git merge -q --ff-only origin/main` in the worktree.
- After every push: subscribe the thread to CI for the head commit and to the PR's comments (`amp.create_github_subscription`).

## 7. External state

- No process of this arc is running. No open PR of this arc. No schedule. Both GitHub subscriptions of #3188 ended.
- A `safe_merge.py --pr 3231` process on the host belongs to another session: leave it alone.
- Primary checkout (`juniper-ml/`, branch main, 45 behind origin): this handoff and the s14 handoff are **untracked**
  there, beside other sessions' untracked files and a modified `.env.enc`; none of that is this arc's to commit except
  the two handoffs, which go in with the session-16 handoff PR or the push.

## 8. Verification for the next thread

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor
git status -sb; git log -1 --format='%h %s'                      # clean; 797d6ff12 ... (#3188)
(cd tmp/reeval-l5-prereg-r1 && sha256sum -c --quiet frozen.sha256 && echo frozen ok)
for d in triage-1 triage-2 triage-check; do (cd tmp/reeval-l5-prereg-r1/$d && sha256sum -c --quiet SHA256SUMS && echo "$d ok"); done
(cd tmp/reeval/l5/values_run2/out && sha256sum -c values.sha256)  # OK (reads no value)
sha256sum tmp/reeval/s14/l5_preregistration_DRAFT_v0_4.md tmp/reeval/s14/VALUES_SPEC_v0_4.txt tmp/reeval/s15/ANSWERS_L5R_dialog1.txt
(cd reports/2026-12-03_lmu-skill-reevaluation/validation/l5-values-rulings && sha256sum -c --quiet SHA256SUMS && echo archive ok)
cat tmp/reeval/s15/ANSWERS_L5R_dialog1.txt; tail -6 tmp/reeval/RUNNING_LOG.md
```

## 9. Documents referenced or changed by session 15

Changed or created (worktree scratch): `tmp/reeval/s14/ANSWERS_L5V_dialog12.txt`,
`tmp/reeval/s14/l5_preregistration_DRAFT_v0_4.md`, `tmp/reeval/s14/VALUES_SPEC_v0_4.txt`; `tmp/reeval/s15/`
(`ANSWERS_L5R_dialog1.txt`, `archive_l5v_q19/`, `archive_q19_pr_body.md`, `ANSWERS_main_before_q19.txt`,
`safe_merge_3188.log`, `safe_merge_3188_b.log`); `tmp/reeval/l5/{v0_4_ruled,v0_4_q19_edit,v0_4_q19_check}/`;
`tmp/reeval-l5-prereg-r1/` (frozen pair, `frozen.sha256`, `lane-{F,S,D,B,T,V}/`, `triage-1/`, `triage-2/`,
`triage-check/`); the seven briefs of section 2; `tmp/reeval/RUNNING_LOG.md`. On main, via juniper-ml#3188:
`reports/2026-12-03_lmu-skill-reevaluation/validation/l5-values-rulings/ANSWERS.txt`, `QUESTIONS_L5V_Q19.txt`,
`DIALOG_Q19.txt`, `SHA256SUMS`. In the primary checkout (untracked): this file.

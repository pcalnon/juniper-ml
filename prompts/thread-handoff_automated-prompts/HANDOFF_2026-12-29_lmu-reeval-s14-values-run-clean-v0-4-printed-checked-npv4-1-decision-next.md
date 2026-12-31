# HANDOFF 2026-12-29: LMU reeval session 14 -> 15. Values run of record clean; v0.4 printed and checked; NPV4-1 / L5V-Q19 decision next

Written 2026-12-29T01:41Z by Amp thread T-01a29fb2-c472-7022-9168-b34ce20f2686 (session 14), at the Overtoad's request,
before he decides NPV4-1. Continues `HANDOFF_2026-12-22_lmu-reeval-s13-rev6-landed-checked-values-code-at-rev6-reviewed-values-lane-next.md`.

## 1. Goal and standing constraints

- **Arc**: line L5 of the LMU skill-study reevaluation. Order: values lane computes Part 2's values (DONE) -> v0.4 prints
  them (DONE, checked) -> **line L5's review round on v0.4** -> the push.
- **Merge approval**: granted by the Overtoad for this arc (archive PRs and the final push PR), merged through
  `util/safe_merge.py`.
- **No-value rule (orchestrator)**: the orchestrator never reads or prints a value of line L5. Only liveness, file
  presence, counts, booleans, exit codes, key names and sha256. Lanes L5F9, L5V4C and L5Q19C were allowed to read the
  values of record and write them into their files; their reports to the orchestrator carried none. Keep it that way.
- **Never open** `tmp/reeval/l5/values_run/out/` (the first, failed run). It is reported by status and counts only.
- **Rulings process**: settle from the documents first; an unsettled point becomes a drafted question, gets an
  independent check lane, and only then goes to the Overtoad. Ruled texts stay as printed.
- **Placement**: no `/tmp`; scripts in `util/ad-hoc/`; scratch in the worktree's `tmp/`. Signed commits only, via
  `util/open_signed_pr.py`. Summaries name every document referenced or changed (AGENTS.md rule).

## 2. Where things are

Worktree: `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor`
(branch `worktree-snug-conjuring-meteor`, HEAD `5785903a5` = origin/main as of #3157; origin/main has since moved to
`b854f1802`; `git status` clean, everything below is gitignored scratch under `tmp/`). Log: `tmp/reeval/RUNNING_LOG.md`.
Briefs: `tmp/reeval/briefs/` (`COMMON_RULES_S14.md` binds every lane).

| Item | Path | sha256 |
|---|---|---|
| Draft rev8 (landed; the run's pin) | `tmp/reeval/s14/l5_preregistration_DRAFT_v0_3_rev8.md` | f7a2b491... |
| VALUES_SPEC rev8 (landed) | `tmp/reeval/s14/VALUES_SPEC_v0_3_rev8.txt` | bc645e29... |
| Values code of record | `tmp/reeval/l5/values_code_rev6b/` (SHA256SUMS) | 8bd67b39... |
| Values of record | `tmp/reeval/l5/values_run2/out/values.json` (= `values.sha256`) | 26a49db3... |
| v0.4 base (rev8 + Q18 A) | `tmp/reeval/l5/v0_4_base/rev8_plus_Q18A_{draft.md,values_spec.txt}` | 5dc3c34d..., 761c721a... |
| v0.4 candidate (lane L5F9) | `tmp/reeval/l5/v0_4_edit/` (SHA256SUMS 6f24c0ec...) | draft 2c099064..., VS 72542358... |
| v0.4 checked (lane L5V4C) | `tmp/reeval/l5/v0_4_check/v0_4_checked_{draft.md,values_spec.txt}` | d0c56c9a..., 2f90c668... |
| **v0.4 settled (checked + NPV4-1 settlement)** | `tmp/reeval/l5/v0_4_final/v0_4_settled_{draft.md,values_spec.txt}` | **1e87b982...**, 2f90c668... |
| NPV4-1 settlement | `tmp/reeval/l5/q19_check/SETTLEMENT.txt`, `settled_fixes_Q19_draft.json` | 05b77a1c..., d8fbdf8e... |
| L5V-Q19 fallback question | `tmp/reeval/l5/q19_check/QUESTIONS_L5V_Q19_checked.txt`, `DIALOG_FORM_Q19_checked.txt` | 381f95a2..., 9e30b5a9... |
| Rulings archive on main | `reports/2026-12-03_lmu-skill-reevaluation/validation/l5-values-rulings/ANSWERS.txt` | a392adf9... |

## 3. Done in session 14 (since the s13 handoff)

- First values run (`tmp/reeval/l5/values_run/`, exit 3, 24 blocking disagreements) diagnosed and fixed: two path-B
  defects and one tolerance point; code rounds 1-10 in `values_code_rev6b/`.
- Rulings L5V-Q15 A, Q16 A, Q17 A, Q18 A recorded (`tmp/reeval/s14/ANSWERS_L5V_dialog8..11.txt`) and archived on main:
  juniper-ml#3091 (f4ff5d2e), #3097 (0ef803e0), #3139 (c496113b), #3157 (5785903a).
  Q17 A: q and m_U3 print path A's. Q18 A (2026-12-27T01:13:23Z): every other unassigned duplicated value prints path A's.
- Rev8 landed (lanes L5F8/L5R8C, L5F8F/L5R8FC); code re-pinned to rev8 and answers 11da3044 (round 11; unit 139/139,
  fit 12/12, driver 34/34, synthetic e2e exit 0).
- **Run of record** `tmp/reeval/l5/values_run2/`: started 2026-12-26T15:40:00Z, ended 2026-12-27T09:47:27Z,
  DRIVER_EXIT 0, 0 blocking disagreements, 550 recorded non-blocking differences, no traceback.
- **v0.4**: lane L5F9 printed the values (`check_values.py` PASS, 170 numbers, 0 `[values lane]` markers left; L5-11.1
  reports both runs). Lane L5V4C re-verified 140 cells independently plus 51 by hand, fixed L5V4C-2/3/8, settled
  NPV4-2 to NPV4-7, and drafted NPV4-1 as L5V-Q19. Lane L5Q19C found 4 MAJOR errors in that question and **settled
  NPV4-1 from the documents** (= candidate A, apply the rules as written).

## 4. The open decision (the next thread's first step)

**NPV4-1**: in 12 of 176 units (E2's unit and C1's/C2's h-1 units among them) NF_h lies above GARCH(1,1)'s mean QLIKE,
so q and m_U3 are negative. SETTLEMENT.txt shows the documents already give every verdict: U3 shares SUPPORTED or NOT
MEASURABLE; E2 SUPPORTED still needs the seeds' spread (L5-6.5 / L5D-Q12); the GARCH threshold at h 1 on C1/C2 becomes
a slightly stricter beat-it test (PR-1.3 via the L2 note's D4.3); U5 NOT MEASURABLE at all 12; GARCH's loss lies within
NF_h's interval in every unit ("a baseline close to the oracle"). Candidates B, C, D need a new Phase-1 version and
would be chosen after the values were read (strongest post hoc case of the arc); D also needs code and a rerun.

The Overtoad chooses:
- **Accept the settlement** -> step 5.1 below.
- **Rule on L5V-Q19 (fallback form; option 1 = A recommended)** -> ask it as a thread message listing the four options
  of `DIALOG_FORM_Q19_checked.txt`; record `tmp/reeval/s14/ANSWERS_L5V_dialog12.txt` (question and form sha256, answer
  verbatim, candidate, `date -u` time); archive PR as for #3157 (recipe in section 6); apply
  `candidate_fixes_Q19_checked_<X>_draft.json` (and D's values_spec file) with `<RULINGS-TIME>` replaced, on
  `v0_4_check/v0_4_checked_draft.md` instead of the settlement. B/C/D: stop and plan the Phase-1 amendment with him.

Do not record a ruling until he picks clearly.

## 5. Continuation plan

1. Land v0.4: copy the chosen final pair to `tmp/reeval/s14/l5_preregistration_DRAFT_v0_4.md` and
   `tmp/reeval/s14/VALUES_SPEC_v0_4.txt` (`cp --update=none`), log sha256. Check its provenance lines name lane
   L5Q19C's settlement (or the ruling); if not, a short editor fix plus check.
2. Line L5's review round on v0.4: independent review lanes in the form of earlier rounds (see
   `tmp/reeval/briefs/*REVIEW_COMMON.md`, `L1P5_LANES.md`, and the s13 handoff's plan). Review lanes may read values;
   their reports to the orchestrator may not carry any. Findings get fixed or become questions.
3. Push: one signed PR with v0.4, its VALUES_SPEC, `values.json` **bytes unchanged** (NPV4-7 settled: home paths stay,
   G-PATH does not cover `reports/`) with its sha256, and the run's `COMMAND.txt`, `ARGS.txt`, `STATUS.txt`. Destination
   names: grep v0.4 for the planned `reports/2026-12-03_lmu-skill-reevaluation/...` paths. Subscribe to CI and PR
   comments; merge with safe_merge (timeout 5400).
4. Write the session-15 handoff when done.

## 6. Recipes

- Fix applier: `python3 -B util/ad-hoc/2026-12-03_lmu_reeval_apply_fixes.py --strict --target X --out Y fixes.json`
- Spelling: `python3 -B util/ad-hoc/2026-11-30_british_spelling_sweep_draft_hits.py tmp/reeval/venvs/codespell/lib/python3.14/site-packages/codespell_lib/data/dictionary_en-GB_to_en-US.txt <file>`
- Ruled-span check (read-only): `tmp/reeval/l5/rev8_check/check_ruled_spans.py` (copies in later check dirs).
- Archive PR: stage `tmp/reeval/s14/archive_l5v_qN/` from `git show origin/main:<rulings dir>/*`; append
  `\n################ ANSWERS_L5V_dialogN.txt\n` + the record to ANSWERS.txt; copy the checked question as
  `QUESTIONS_L5V_QN.txt` and form as `DIALOG_QN.txt`; regenerate SHA256SUMS; check prefix-identical; then
  `python3 util/open_signed_pr.py --repo juniper-ml --branch docs/lmu-reeval-l5v-qN-ruling-archive --add LOCAL:REPOPATH ... --message ... --commit-body ... --title ... --body-file tmp/reeval/s14/archive_qN_pr_body.md`
  (model: `tmp/reeval/s14/archive_q18_pr_body.md`).
- Merge: `nohup python3 util/safe_merge.py --pr N --repo juniper-ml --merge-method squash --timeout 5400 --execute > tmp/reeval/s14/safe_merge_N.log 2>&1 &`
- Subagent ids of this thread (usable only from thread T-01a29fb2-...): coding lane L5VC6B TU-035Jtnvyvc4WhWrZx2r1l0;
  v0.4 editor L5F9 TU-035LvdaL9FziX61LpH489A; checks L5V4C TU-035LwI6lRAC4BpqKtcs4TS, L5Q19C TU-035LwonOiCnXhYbjt03Qma.

## 7. External state

- No process of this arc is running (rerun finished; wrapper exited). Run dir
  `~/.local/state/juniper-experiments/lmu-reeval-l5v2-20261226T153949Z/` holds stale pid files only.
- No schedule is active (the last check, 3a9c3375..., is exhausted). No open PR of this arc.

## 8. Verification for the next thread

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor
git status -sb; git log -1 --format='%h %s'
grep DRIVER_EXIT tmp/reeval/l5/values_run2/STATUS.txt            # DRIVER_EXIT 0
(cd tmp/reeval/l5/values_run2/out && sha256sum -c values.sha256)  # OK (reads no value)
for d in values_code_rev6b v0_4_edit v0_4_check q19_check v0_4_final; do (cd tmp/reeval/l5/$d && sha256sum -c --quiet SHA256SUMS && echo "$d ok"); done
sha256sum tmp/reeval/s14/*rev8* tmp/reeval/l5/v0_4_final/v0_4_settled_draft.md
tail -8 tmp/reeval/RUNNING_LOG.md
```

## 9. Documents referenced or changed by session 14 (latest part)

Changed or created: `tmp/reeval/s14/ANSWERS_L5V_dialog10.txt`, `dialog11.txt`; `tmp/reeval/s14/archive_l5v_q17/`,
`archive_l5v_q18/`, `archive_q17_pr_body.md`, `archive_q18_pr_body.md`; `tmp/reeval/s14/*_rev8.*`;
`tmp/reeval/l5/{rev8_final,rev8f_edit,rev8f_check,q18_draft,q18_check,v0_4_base,values_run2,v0_4_edit,v0_4_check,q19_check,v0_4_final}/`;
`tmp/reeval/l5/values_code_rev6b/` (round 11, `REPIN_DONE_REV8.txt`); briefs `L5_REV8F_EDITOR.md`, `L5_REV8F_CHECK.md`,
`L5_Q18_DRAFT.md`, `L5_Q18_CHECK.md`, `L5_V0_4_EDITOR.md`, `L5_V0_4_CHECK.md`, `L5_Q19_CHECK.md`;
`tmp/reeval/RUNNING_LOG.md`. On main: the rulings archive files via #3139 and #3157.

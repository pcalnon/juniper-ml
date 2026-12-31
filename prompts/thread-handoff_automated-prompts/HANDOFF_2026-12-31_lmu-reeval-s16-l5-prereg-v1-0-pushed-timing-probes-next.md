# HANDOFF 2026-12-31: LMU reeval session 16 -> 17. Line L5's pre-registration v1.0 is on main and binds; timing probes next

Written 2026-12-31 by Amp thread T-01a2c8e5-5738-738a-8227-72cd6a628ce3 (session 16). Continues
`HANDOFF_2026-12-30_lmu-reeval-s15-review-round-1-done-l5r-q1-q3-ruled-a-editor-pass-to-v0-5-next.md` (same directory).
R = `reports/2026-12-03_lmu-skill-reevaluation`.

## 1. State

- **v1.0 is pushed**: `R/l5/preregistration.md`, sha256
  `403fa815d67affb9e38749e834ba893d07551281f7636b8dd5cd490132446a97`, by juniper-ml#3248 (merged 2026-12-31T12:59:17Z, squash
  `75ba98093267`). All 160 files on main equal the assembled tree. The plan is v0.12 (its Part 14.11).
- **No run of line L5 exists.** From here any change to the file is a new version, logged in `R/l5/preregistration_log.md` (L5-0.4).
  A run that departs from the file is a deviation, logged there before its result is read.
- The Phase-1 file stays at v1.5 and governs.

## 2. Done in session 16

- L5R-Q1 to L5R-Q3 archived (juniper-ml#3234, `R/validation/l5-prereg-r1-rulings/`).
- Draft v0.5 (lane L5F11); the second look (lanes L5R2S and L5R2F, 20 findings, no BLOCKER); its check and merge (lane L5R2C).
- **Ruling L5R-Q6 A** (recorded 2026-12-31T10:49:48Z): E3's presence uses one Holm family per target kind and horizon, the
  unadjusted verdict beside it. Post hoc; it can move SUPPORTED toward INCONCLUSIVE only.
- L5R-Q4 and L5R-Q5 settled from the documents. The Overtoad was told that he could overrule either; his answer did not mention them.
- Records: `R/validation/l5_prereg_round1_record.md`, `R/validation/l5_prereg_round2_record.md`.
- One correction by the orchestrator at assembly, read by no lane: the header and the round 2 record said that L5R-Q6's checked form
  had been shown unchanged. It was shown in the orchestrator's wording, archived verbatim in
  `R/validation/l5-prereg-r2-rulings/ANSWERS.txt`.

## 3. Standing constraints

- **Merge approval** was given for session 16's arc. Ask whether it covers the next one.
- **No-value rule** for the orchestrator, `tmp/reeval/l5/values_run/out/` never opened, ruled texts never edited, questions
  checked by a lane before they are asked: as in the session-15 handoff, section 1.
- Show the Overtoad the checked form of a question unchanged, or archive the wording shown.
- No `/tmp`; scripts in `util/ad-hoc/<date>_lmu_reeval_l5_*.py`; signed commits through `util/open_signed_pr.py` and
  `util/push_signed_commit.py`. Lane briefs extend `tmp/reeval/briefs/COMMON_RULES_S16.md`; write a `COMMON_RULES_S17.md` first.

## 4. Next steps (the order is L5-10.4's; read Part 10 of `R/l5/preregistration.md` in full first)

1. **Timing probes, L5-10.4 (1) and (1b).** Seconds only, on synthetic data or null-arm resamples, so that no probe reads a result.
   Every run the budget counts at a probe's projection or rate needs its probe before the first heavy run. Each L5 script checks
   the pre-registration's sha256 as a constant. Write the scripts, have a lane review them, then run.
2. **The budget, L5-10.5.** Log the projection in `R/l5/preregistration_log.md` before the first heavy run. The cap is 763 CPU hours
   plus each unmeasured item at its probe's projection, one BLAS thread, at most four processes. Round 1 found the cap exceeded by
   about 42 hours at the rates on record, which would cut block G whole; the probes decide. A cut is logged as a deviation.
3. **Tier 1, L5-10.4 (2)**, gates G1 and G2 checked per run (L5-10.1, L5-10.2): T1.1; PR-4.6's re-selection; T1.2's blocks in the
   order A, D, C, E, F, B; T1.3; T1.4. A configuration the re-selection ranks first and adds needs its values entered by a new version
   of the file, and a new Phase-1 version before any factorial result is read (L5-4.2 (e)).
4. Phase 3 after that, L5-10.4 (3).

Heavy runs share the host with other sessions: check the load first, and never run the orphan reaper or set `KILL_WORKERS`.

## 5. Traps met in session 16

- **CodeQL threads block the merge although every check is green.** The prescreen misses `py/unused-global-variable` for constants
  that another module reads. `docs/REFERENCE.md` says to fix them in code and not to dismiss them by hand; on pinned code only the
  Overtoad can decide. He dismissed alerts 1469 to 1472 himself on #3248.
- `safe_merge.py` stops for good on an unresolved thread and disarms its net: restart it once the threads are resolved.
- A push of 10.8 MB landed as six signed commits of at most 0.9 MB, `values.json` (7 MB) alone in the last
  (`tmp/reeval/s16/push_batches.bash`).
- `sha256sum -c` on `R/l5/values_code/SHA256SUMS` fails by design: it lists tests that are not installed.

## 6. External state

- Worktree: `.claude/worktrees/snug-conjuring-meteor` of juniper-ml, branch `worktree-snug-conjuring-meteor`, clean; the arc's scratch is
  its gitignored `tmp/`. **Do not remove it**: `garch_outputs.json`, `har_outputs.json`, the settlements the text says stay in the
  worktree, and `RUNNING_LOG.md` are only there.
- No process of this arc is running once this handoff's pull request has merged.
- The primary checkout holds untracked copies of the session-14, 15 and 16 handoffs. This pull request adds the same paths to main, so a
  fast-forward there stops until those copies are moved aside.

## 7. Verification for the next thread

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor
git fetch -q origin && git merge -q --ff-only origin/main; git status -sb
cd reports/2026-12-03_lmu-skill-reevaluation/l5
sha256sum -c preregistration.sha256 && sha256sum -c --quiet SHA256SUMS && echo l5 ok
sed -n '/^| 2026/p' preregistration_log.md
cd - > /dev/null; tail -4 tmp/reeval/RUNNING_LOG.md
```

## 8. Documents changed by session 16

On main: everything under `R/l5/`; `R/README.md`; the two round records; `R/validation/l5-prereg-r1-rulings/`,
`l5-prereg-r1/`, `l5-prereg-r2/`, `l5-prereg-r2-rulings/`, `l5-prereg-sources/`, `l5-prereg-rulings/print/`,
`l5-values-rulings/ruled-texts/`; in `R/validation/frozen/`, `l5_prereg_v0_4.md`, `l5_prereg_v0_5.md`, `l5_values_spec_v0_4.txt` and
`l5_values_spec_v0_5.txt`; `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md` (v0.12); and the handoffs
of sessions 14, 15 and 16. Scratch: `tmp/reeval/s16/`, `tmp/reeval/l5/v0_5_edit/`, `tmp/reeval-l5-prereg-r1/record/`,
`tmp/reeval-l5-prereg-r2/`, and in `tmp/reeval/briefs/`: `COMMON_RULES_S16.md`, `L5_V0_5_EDITOR.md`, `L5_PREREG_R2_LANES.md`,
`L5_R2_CHECK_MERGE.md`, `L5_R1_RECORD.md`, `L5_R2_RECORD_ASSEMBLY.md`.

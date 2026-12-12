# Closeout: LMU follow-ups -- the arc is closed; canopy's schema drift job, red since juniper-data 0.18.0, is fixed; the residue its handoffs lost now has homes

**Written**: 2026-12-12 ~04:30Z (`date -u`; 2026-12-11 evening on the host's clock) by the session in worktree
`squishy-shimmying-coral` (Claude Code session `016H76AobG2wP97EehUThCsr`). It was started on
`HANDOFF_2026-12-11_lmu-followups-juniper-ml-0-11-6-verified-post-release-docs-landed.md` (juniper-ml#2942) to close
the arc out, and revised the same session after three validation rounds (§ Validation). Every `HANDOFF_*` file named
here is in `prompts/thread-handoff_automated-prompts/`.

- **Worktree**: juniper-ml `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/squishy-shimmying-coral`.
- **Durable copy** (it survives `git worktree remove`): the primary's
  `tmp/lmu-followups-20261204/s-squishy-shimmying-coral/`, with a `SHA256SUMS` manifest that `sha256sum -c` passes.
  - `issues/`: the bodies of the six issues this session filed, both versions of its juniper-ml#2831 comment, and
    `filed.env`.
  - `canopy_pr/`: juniper-canopy#861's commit message, body, path list and `safe_merge.py` log.
  - `recapture/`: both capture outputs, and the drift job's last red run
    (`drift_run_48736397844_schedule_2026-12-11_failure.log`) and its green run on `main`
    (`drift_dispatch_48924486426_main.log`).
  - `recapture/` also holds the receipts:
    - `ci_scope_unit.log`, the local unit lane;
    - receipt A (the `JUNIPER_DATA_SRC` comparison) and receipt B (the negative control), each with its JUnit XML, and
      receipt B's mutated `receipt_B_mutant_dataset_schema.py`;
    - `verify_juniper_ml_0_11_6_published_run.log`.
  - `validation/`: `frozen_closing_record_r1.md`, `_r2.md` and `_r3.md`, the drafts the three validation rounds read.
  - `closing_pr/`: this record's PR texts.
- **Merge approval** was granted by the Overtoad for the arc's closeout.

## Status: the arc is closed

Everything the arc set out to do has landed and is verified:

- R1 to R5 are closed: juniper-recurrence#245, #246 and #247, juniper-data#560 and juniper-ml#2752.
- Five releases are on PyPI: juniper-recurrence-model 0.7.0 and 0.8.0, juniper-data 0.18.0, juniper-recurrence 0.9.0
  and juniper-ml 0.11.6.
- juniper-deploy pins recurrence 0.9.0 (juniper-deploy#290) and data 0.18.0 (juniper-deploy#291).

No publish run waits at a gate in juniper-ml, juniper-recurrence, juniper-data or juniper-deploy. None of the arc's
PRs is open: this session's juniper-canopy#861 merged. Every open item in the table below has a home outside the
handoff chain, so the arc needs no successor session.

## Corrections to `HANDOFF_2026-12-11_lmu-followups-juniper-ml-0-11-6-verified-post-release-docs-landed.md`

`HANDOFF_2026-12-11_lmu-followups-juniper-ml-0-11-6-verified-post-release-docs-landed.md` said nothing in the arc
was open to take unasked. This held for the arc's deliverables. But its residue list was missing items in four
categories, and one item was a live failure.

**A. Listed in an earlier handoff's remaining, not-this-arc's or closed-arc-residue list, then dropped:**

1. **Canopy's `juniper-data Schema Drift` job, red since juniper-data 0.18.0's publish.** It failed run 47875866281
   (2026-12-07 17:12Z, the release's own dispatch), then every daily run to 2026-12-11. It drifted three ways:
   - `equities_seq` gained R4's `feature_set`, which canopy therefore withheld from every request;
   - `equities_seq`'s description moved;
   - both equities generators' `symbols` description moved.

   The `symbols` rewrite (juniper-data#486) is what predicted the red job. The **Next** bullet of
   `notes/JUNIPER_2026-10-03_JUNIPER-RECURRENCE_EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md` (v1.7.24) said
   juniper-data's next release would turn the job red, and to re-capture then; R4 came later.

   The not-this-arc's lists of
   `HANDOFF_2026-12-05_lmu-followups-model-0-8-0-data-0-18-0-at-pypi-gates-r3b-app-0-9-0-next.md` and
   `HANDOFF_2026-12-07_lmu-followups-r3b-landed-app-0-9-0-release-next.md` named canopy's `feature_set` schema
   snapshot. From 2026-12-08 it fell out of every list. Fixed by juniper-canopy#861 (below).
2. **juniper-harcot's study schema refuses `feature_set`.** R4's consumer sweep (juniper-data#564's body) names three
   consumers: canopy (A1), harcot, and the study harness (C2). Only "Remaining work" item 6 of
   `HANDOFF_2026-12-04_lmu-followups-r4-r3a-opened-releases-252-r3b-next.md` names harcot's. Now juniper-harcot#32.
3. **Review finding D18-21**: juniper-data's docs say the Dependabot store lacks `CODECOV_TOKEN`. It was last carried
   by `HANDOFF_2026-12-07_lmu-followups-r3b-landed-app-0-9-0-release-next.md`. Now juniper-data#569.
4. **Removing the study arc's two worktrees**, from the closed-arc residue of
   `HANDOFF_2026-12-02_lmu-followups-r1-r5-r5-port-race-root-cause-uutils-mkdir-fix-next.md`. Now an owner row.
5. **A second copy of the study arc's backup**, from the same closed-arc residue of
   `HANDOFF_2026-12-02_lmu-followups-r1-r5-r5-port-race-root-cause-uutils-mkdir-fix-next.md`. Now an owner row.

**B. Recorded under completed work, as filed follow-ups or an owner's own action, and never carried as residue:**

1. **juniper-recurrence#253**, R2's GCV follow-ups, under "Follow-ups filed" in
   `HANDOFF_2026-12-04_lmu-followups-r2-landed-r1-reviewed-apply-findings-then-releases-r3-r4.md`. It is open.
2. **juniper-ml#2763**, R5's finding F2, a follow-up issue by the Overtoad's ruling of 2026-12-03. It is under
   "Completed" in `HANDOFF_2026-12-03_lmu-followups-r5-merged-present-uutils-report-then-r2-r1-r3-r4.md`. It is open
   and was never untracked: `notes/JUNIPER_2026-12-03_JUNIPER-ECOSYSTEM_UUTILS-MKDIR-RACE-REPORT.md` ("Still open:
   juniper-ml#2763") and `notes/releases/RELEASE_NOTES_v0.11.6.md` both name it.
3. **The upstream uutils reports.** `HANDOFF_2026-12-03_lmu-followups-uutils-report-landed-next-r2-r1-r3-r4.md`
   records under "Completed" that filing upstream is the Overtoad's (ruling 1), and that nothing was filed. Now an
   owner row.

**C. Recorded only in a handoff's key context or in a merged PR body:**

1. **R5's review lane C**: `TestHealthGateLiveness` leaks temp dirs, and `TestDoUpFailClosedTeardown` orphans
   `sleep 60` stubs. Recorded in juniper-ml#2764's body and in the key context of
   `HANDOFF_2026-12-03_lmu-followups-r5-round2-land-fix-present-uutils-report-then-r2-r1-r3-r4.md`. Now
   juniper-ml#2947.
2. **juniper-data#564's note** that the study harness indexes the 15 level columns by position. Recorded in that PR's
   body only. Now in a comment on juniper-ml#2831, the harness's issue.
3. **R2C-5**, which says the harness's fast path fits without R1's mask.
   `HANDOFF_2026-12-04_lmu-followups-r1-landed-model-0-7-0-release-in-progress-r3-r4-next.md` handed it to the
   reevaluation arc. That arc's handoffs for sessions 3 to 6 carry it:
   - `HANDOFF_2026-12-05_lmu-reeval-s3-l1p2-landed-l2a-open-rulings-logged-prereg-v1-1-reviewed-land-next.md`;
   - `HANDOFF_2026-12-07_lmu-reeval-s4-prereg-v1-1-landed-l1-part3-next.md`;
   - `HANDOFF_2026-12-08_lmu-reeval-s5-l4-l1p3-landed-rulings-logged-prereg-v1-2-next.md`;
   - `HANDOFF_2026-12-10_lmu-reeval-s6-prereg-v1-2-and-l1p4-landed-rulings-logged-prereg-v1-3-next.md`.

   The session 7 handoff,
   `HANDOFF_2026-12-11_lmu-reeval-s7-prereg-v1-3-and-l1p5-landed-rulings-logged-prereg-v1-4-and-catalog-reedit-next.md`,
   no longer does. Now in the same juniper-ml#2831 comment.

**D. Carried, but with no home outside the handoffs (now filed):**

1. `docs/REFERENCE.md`'s stale `default_ridge` rows: juniper-ml#2943.
2. `util/release_train/propose.py` does not move the `**Version**` line of juniper-recurrence's
   `juniper-recurrence/README.md`: juniper-ml#2944. PyPI's 0.8.1 page still shows `0.2.0`.
3. The plans of record do not record this arc: juniper-ml#2945. It covers, among others:
   - R19's row in `notes/JUNIPER_2026-11-23_JUNIPER-ECOSYSTEM_R-OBS-SC-2-FOLLOW-UPS-REMAINING-TASKS.md`;
   - `notes/JUNIPER_2026-10-04_JUNIPER-ECOSYSTEM_CONSOLIDATED-DEVELOPMENT-PLAN.md`'s line saying the parent
     `Juniper/AGENTS.md` names juniper-ml 0.11.5 as the latest;
   - the six unwritten releases in the parent `Juniper/AGENTS.md`'s paragraph.

## The arc's open residue, each with its home

| Item | Home | Owner |
|---|---|---|
| The client cannot send `alignment` | juniper-recurrence#267 | unassigned |
| The eigen-route ZOH loses accuracy as d grows | juniper-recurrence#248 | UNOWNED (the Overtoad's ruling Q3) |
| GCV readout follow-ups from #251's review | juniper-recurrence#253 | unassigned |
| The NULL_MODEL verdict text | juniper-harcot#31 | unassigned |
| harcot's study schema refuses `feature_set` | juniper-harcot#32 | unassigned |
| The study harness against `alignment`, R1's mask (R2C-5) and `feature_set` | juniper-ml#2831 | the LMU reevaluation arc |
| Teardown after a cross-lock-root port collision (R5's F2) | juniper-ml#2763 | unassigned |
| Test hygiene in `tests/test_experiment_stack_script.py` (R5's lane C) | juniper-ml#2947 | unassigned |
| P3-03 and P3-09, waived for 0.18.0 by the ruling of 2026-12-05 | `notes/JUNIPER_2026-10-04_JUNIPER-ECOSYSTEM_CONSOLIDATED-DEVELOPMENT-PLAN.md`'s §5 R-DATA-2 row and §9 gate table, which still call them hard gates of an unshipped 0.18.0. juniper-ml#2945 records the waiver. | unowned |
| The plans of record do not record this arc | juniper-ml#2945 | for the Overtoad to assign |
| `default_ridge` given as 0.0 in `docs/REFERENCE.md` | juniper-ml#2943 | unassigned |
| `util/release_train/propose.py` does not move `juniper-recurrence/README.md`'s `**Version**` line | juniper-ml#2944 | unassigned |
| juniper-data's docs on the Dependabot `CODECOV_TOKEN` | juniper-data#569 | unassigned |
| Smokes owed at the next bring-up | juniper-deploy's `CHANGELOG.md` `[Unreleased]`, both pin entries | the Overtoad (restarting the stack) |
| Removing the study arc's worktrees `mossy-swimming-beaver` and `streamed-gathering-pretzel` | the commands in the primary's `tmp/worktree-cleanup-2026-12-02-lmu-equities/README.md` | the Overtoad |
| A second copy of `Juniper/backups/2026-12-01_lmu-equities-skill-study/` | `tmp/worktree-cleanup-2026-12-02-lmu-equities/README.md` | the Overtoad |
| Upstream uutils reports: the `cp` issue (Appendix B), the `mv` case on uutils/coreutils#7791 (Appendix C) and Launchpad #2171333 (Appendix A) | `notes/JUNIPER_2026-12-03_JUNIPER-ECOSYSTEM_UUTILS-MKDIR-RACE-REPORT.md`, options 1 to 3 | the Overtoad (ruling 1) |

Related, and not this arc's:

- juniper-data#562 (found in the LMU reevaluation's design review) and #563 (from its dataset audit,
  `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-EQUITIES-DATASET-AUDIT.md`);
- juniper-recurrence#249 and #250, and juniper-ml#2780, which the reevaluation arc opened;
- `util/experiments/list_runs.py --prune` on a symlinked run id, also in juniper-ml#2764's "not fixed here". It is the
  Cursor flood-4 arc's. Its open PRs #2869, #2876 and #2878 pin and document the current behavior without changing it,
  and `HANDOFF_2026-12-11_flood4-session22-new-flood-triaged-19-landed-rulings-builders-next.md` calls the crash "a
  defect that needs a ruling".

## What this session did

- **Re-probed `HANDOFF_2026-12-11_lmu-followups-juniper-ml-0-11-6-verified-post-release-docs-landed.md`.**
  - juniper-ml#2941 and #2942 MERGED, and both commits are GitHub-verified.
  - PyPI serves 0.11.6.
  - `util/ad-hoc/2026-12-11_verify_juniper_ml_0_11_6_published.py --version 0.11.6` passes its 16 checks.
  - The parent `Juniper/AGENTS.md` sha256 is still `0529f013…`.

  Every factual claim held; its residue list did not (above).
- **juniper-canopy#861** merged as `eeabe61f` at 03:19:41Z, after `safe_merge.py`'s auto-merge net waited for the
  required checks to go green. It is signed, and its eight files are blob-identical on `main`. Both snapshots were
  re-captured with the commands the drift check prints:
  - the sequence fixture from a detached `v0.18.0` worktree of juniper-data (`5d842200`, clean);
  - the tabular fixture from the published 0.18.0 wheel: sha256 `2f9855c9…`, equal to PyPI's, with its 101 package
    files byte-identical to the tag.

  `DECLARED_PARAM_DEFAULTS["equities_seq"]` in `src/dataset_schema.py` gained `"feature_set": "levels"`, and every
  other entry came back identical. All three source strings name 0.18.0, as the capture pins require.

  The checks:
  - CI's own drift check on the PR passed.
  - The unit lane, by path, locally: 8,560 passed and 17 skipped, none failed.
  - Receipt A, `src/tests/unit/test_recurrence_request.py` on merged `main` with `JUNIPER_DATA_SRC` at juniper-data
    `v0.18.0`: 118 tests, none failed or skipped.
  - Receipt B, the same test file with `"feature_set": "levels"` removed from `src/dataset_schema.py` and no
    `JUNIPER_DATA_SRC`: 113 passed, the 4 expected failures, and 1 skipped (the source-tree comparison).
  - After the merge, a `workflow_dispatch` of the drift job on `main` (`eeabe61f`), run 48924486426, succeeded: "no
    drift: 8 generators in 2 fixture(s) match juniper-data 0.18.0".
- **Filed** juniper-ml#2943, #2944, #2945 and #2947, juniper-data#569 and juniper-harcot#32. Commented on
  juniper-ml#2831; the comment was corrected twice the same day.
- **Worktrees.** This session made two in `Juniper/worktrees/`: juniper-data detached at `v0.18.0`, and canopy's fix
  branch. Both were removed after the merge, along with canopy's local branch; GitHub deleted the remote branch on
  merge. Their evidence was copied and checked byte for byte first.

  Left in place under juniper-ml's `.claude/worktrees/`, all present:
  - the arc's session worktrees `enchanted-jingling-mccarthy`, `pure-giggling-flask`, `swirling-snacking-wind`,
    `velvet-stirring-hippo`, `peppy-nibbling-seal`, `gentle-pondering-dragon`, `ethereal-chasing-salamander`,
    `flickering-crunching-brooks`, `golden-kindling-starfish` and `rustling-wondering-treasure`;
  - this session's own `squishy-shimmying-coral`;
  - the peer `witty-nibbling-shore`, which fixed the app CI (juniper-recurrence#260) and verified model 0.7.0;
  - `streamed-gathering-pretzel`, the study arc's worktree, where this arc's first session also ran.

  **None of these may be removed before its `tmp/` is checked against the retention rule** in
  `notes/JUNIPER_2026-10-26_JUNIPER-ECOSYSTEM_REPO-TMP-DIRECTORY-CONVENTION.md`, because `git worktree remove` deletes
  it. Most session worktrees' `tmp/` directories still hold arc evidence that no durable copy has. Spot checks found
  no identical copy of these three files in any durable root:
  - `velvet-stirring-hippo`'s `tmp/s-velvet/data-0.18.0-body-v3.md`;
  - `peppy-nibbling-seal`'s `tmp/r3b/safe_merge_ml2918.log`;
  - `golden-kindling-starfish`'s `tmp/s-golden-kindling-starfish/ceremony-execute.log`.

  `enchanted-jingling-mccarthy` also has `tmp/r5/` and `tmp/r1r2/`. Four handoffs cite them:
  `HANDOFF_2026-12-03_lmu-followups-r5-merged-present-uutils-report-then-r2-r1-r3-r4.md`,
  `HANDOFF_2026-12-03_lmu-followups-r5-round2-land-fix-present-uutils-report-then-r2-r1-r3-r4.md`,
  `HANDOFF_2026-12-03_lmu-followups-uutils-report-landed-next-r2-r1-r3-r4.md` and
  `HANDOFF_2026-12-04_lmu-followups-r2-landed-r1-reviewed-apply-findings-then-releases-r3-r4.md`. They were copied
  into `tmp/r5-handoff-20261203/` on 2026-12-03 and have grown since.

  These are already safe:
  - `streamed-gathering-pretzel`'s `tmp/` is byte-identical to its archive,
    `tmp/worktree-cleanup-2026-12-02-lmu-equities/ml--streamed-gathering-pretzel/`;
  - `rustling-wondering-treasure`'s `tmp/` is empty;
  - this session copied `witty-nibbling-shore`'s `tmp/arc/` (395 files, without its two rebuildable venvs) to the
    primary's `tmp/lmu-followups-20261204/s-witty-nibbling-shore-arc/`;
  - this session's own `tmp/` is in its durable copy, apart from `tmp/receipts/`'s snapshots: `git archive` copies of
    canopy at `eeabe61f` and juniper-data at `v0.18.0`, and receipt B's mutant copy of the first, whose one changed file
    is archived.

  Removing any worktree beyond the two this session made was not part of the closeout the Overtoad approved.
- **Retention.** The arc's handoffs cite three durable roots in the primary's `tmp/`, and all are kept:
  - `tmp/lmu-followups-20261204/`, 423 MiB on disk by `du -sh`;
  - `tmp/r5-handoff-20261203/`, 117 MiB;
  - `tmp/worktree-cleanup-2026-12-02-lmu-equities/`, 469 MiB, the study arc's.

## Changed

- juniper-canopy, in juniper-canopy#861:
  - `src/dataset_schema.py` and `src/tests/unit/test_recurrence_request.py`;
  - `src/tests/fixtures/juniper_data_sequence_generator_schemas.json` and
    `src/tests/fixtures/juniper_data_tabular_generator_schemas.json`;
  - `docs/REFERENCE.md`, `docs/USER_MANUAL.md` and `docs/api/API_REFERENCE.md`;
  - `CHANGELOG.md`.
- juniper-ml: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-12_lmu-followups-arc-closed-canopy-drift-fixed-residue-filed.md`
  (new, this file).
- Outside git:
  - the six issues and the comment above, and juniper-ml#2947's body, corrected after filing;
  - the durable copy `tmp/lmu-followups-20261204/s-squishy-shimmying-coral/`;
  - the archive `tmp/lmu-followups-20261204/s-witty-nibbling-shore-arc/`;
  - three of this host's auto-memory files, named in the session's summary to the Overtoad.

## Validation

Round 1 had two independent lanes read `validation/frozen_closing_record_r1.md`:

- an adversarial fact-checker checked 101 claims and filed 12 findings: 10 failed claims and 2 on form;
- an omission auditor checked 78 earlier-handoff items and filed 12 findings.

They converged on four: the harcot item, the incomplete retention line, the missing receipts and the P3 row's home.

Round 2 read `validation/frozen_closing_record_r2.md`, briefed that a fix pass is the least trustworthy part of a
document. It checked 28 changed passages and 48 scoping statements, then did a full read, and filed 16 findings. Four
were MAJOR:

- an R2C-5 claim that was false;
- "seven issues", where the session filed six;
- the dropped worktree warning;
- four documents cited without their filenames.

Round 3 read `validation/frozen_closing_record_r3.md`. It checked 62 changed passages and 65 scoping statements and
found no BLOCKER or MAJOR, only 4 MINOR and 6 NIT findings. Among them:

- juniper-ml#2763 had never been in a residue list (juniper-recurrence#253, on checking, neither), so both moved to
  category B;
- R2C-5 is no longer carried by the reevaluation arc's session 7 handoff;
- receipt B named the wrong file as mutated;
- some references still lacked their filenames.

Every finding in all three rounds was re-verified at source before it was applied, and this version applies round 3's.

## Verify the state

```bash
gh pr view 861 --repo pcalnon/juniper-canopy --json state,mergeCommit --jq '"\(.state) \(.mergeCommit.oid)"'   # MERGED eeabe61f...
gh run list --repo pcalnon/juniper-canopy --workflow juniper-data-schema-drift.yml --branch main --limit 3 --json conclusion,event,createdAt --jq '.[] | "\(.createdAt) \(.event) \(.conclusion)"'   # newest: success
for i in 2763 2831 2943 2944 2945 2947; do gh issue view $i --repo pcalnon/juniper-ml --json state --jq "\"ml#$i \(.state)\""; done   # OPEN until each owner closes it
for i in 248 253 267; do gh issue view $i --repo pcalnon/juniper-recurrence --json state --jq "\"rec#$i \(.state)\""; done   # OPEN
gh issue view 569 --repo pcalnon/juniper-data --json state --jq '"data#569 \(.state)"'; for i in 31 32; do gh issue view $i --repo pcalnon/juniper-harcot --json state --jq "\"harcot#$i \(.state)\""; done   # OPEN
(cd /home/pcalnon/Development/python/Juniper/juniper-ml/tmp/lmu-followups-20261204/s-squishy-shimmying-coral && sha256sum -c --quiet SHA256SUMS && echo manifest OK)
```

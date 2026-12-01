# Handoff: run_tests rollout -- pin-B widenings landed; data, harcot open and cascor built on 0.10.1; the 0.11.0 design reviewed twice

**Date**: 2026-11-30 (written about 15:00Z)
**From**: session 9d035f2c, worktree `juniper-ml/.claude/worktrees/twinkly-bubbling-gem`
**Predecessor**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-30_run-tests-rollout-ci-tools-0-10-1-released-conversions-and-pin-b-widenings-next.md`
(merged as ml#2730). Its traps still stand.
**Memory**: `project_run_tests_rollout_2026-11-24.md`. The "Session 9d035f2c" block holds every sha below.
**The plan**: § 4.3 step 5 of `notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-EXTRACTION-PROPOSAL.md`.
**The 0.11.0 design**: `notes/JUNIPER_2026-11-29_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-0-11-0-DESIGN.md`. Revised by ml#2737; its § 13 is the review record.

---

## Goal

Continue § 4.3 step 5 of the extraction proposal (`…RUN-TESTS-ENGINE-EXTRACTION-PROPOSAL.md`). In order:

1. **0.10.1 on PyPI.**
   - Publish run 46393421667 still waited at its `pypi` gate at 14:53Z. Approval is the Overtoad's.
   - Once approved, verify it: `python3 util/ad-hoc/2026-11-28_verify_ci_tools_0_10_0_published_wheel.py --work tmp/verify-0101-<n> --version 0.10.1 --ref 81f4e22e27785bf6d630e007794b6e2fd627e4d7`. The script takes both arguments, so no copy is needed.
2. **Land juniper-data#555 and juniper-harcot#29.**
   - Both fail CI only at installing the unpublished pin.
   - Re-run them: `gh run rerun 46401925431 --failed -R pcalnon/juniper-data` and `gh run rerun 46402500142 --failed -R pcalnon/juniper-harcot`.
   - data merges through `safe_merge.py`.
   - harcot cannot (403): use `gh pr checks 29 -R pcalnon/juniper-harcot --watch`, then `gh pr merge 29 --squash --match-head-commit 721acef8…`.
3. **juniper-cascor, after the peer's #784 merges:**
   - first the torch 2.15.0 + lock-bot PR;
   - then the conversion PR.

   Both are built; see "Remaining work".
4. **0.11.0.**
   - First the Overtoad's four § 13.13 items.
   - Then review round 3: its brief is ready.
   - Then S1+S2.

**Merge approval does not carry over.** This session had it for the arc ("Approve merges for this arc", 10:07:30Z). Ask again. The Release cut and the `pypi` gate are always the Overtoad's.

## Completed (this session)

- **RULED 2026-11-30** (AskUserQuestion, answered by 10:07:30Z):
  - merges for this arc approved;
  - **all 13 of the design's § 10 answers accepted**, on the condition that § 11's review runs before any code.
- **Pin-B widenings, all MERGED.** Each moved `<0.11.0` to `<0.12.0`; floors unchanged.
  - recurrence#244 (`f8536a1f`), data-client#277 (`65da1d52`), cascor-client#209 (`a6a182ff`), worker#243 (`caca0615`). Post-merge verification passed.
  - The tool was `util/ad-hoc/2026-11-30_widen_sibling_engine_pin_ceilings.py`, census-driven.
  - The design's § 9.2 table undercounted two repos. recurrence needed 8 lines in 6 files (workflow comments and AGENTS.md prose), not 5. The worker needed 12 in 7: its runner suite holds `util/run_coverage.bash` and the cheatsheet to the gate's range.
- **ml#2730 MERGED** (`5d8db105`), and **ml#2710 MERGED** (`f549fa55`).
- **juniper-harcot#29 OPEN** (head `721acef8`).
  - The agent's commit is `6be0493e`. My fix-up adds a `pip:` entry for the engine to `conf/conda_environment.yaml`: that file mirrors `[test]`, and without the engine `pytest tests/` aborts.
  - Test results: 19-test runner suite; unit-tests 1,194 passed; 21/21 mutants killed.
- **juniper-data#555 OPEN** (head `10376691`, the lock bot's commit on top of `97f3730b`).
  - The bot moved four image pins: juniper-observability 0.4.3→0.4.4, sentry-sdk 3.0.1→3.0.2, lxml and cachetools. The peer and the PR body know.
  - Test results: `all` 2,687 + 74 passed; 19/19 mutants killed. The agent also moved 5 docs pins and `util/run_coverage.bash`, which the survey missed.
- **juniper-cascor: both PRs BUILT, NOT OPENED** (they wait on #784):
  - **torch** (13 files; worktree `Juniper/worktrees/juniper-cascor--fix--torch-2-15-lock-follows-dockerfile--20261130-0504--2519ffb4`):
    - The new freshness gate fails main's lock at 2.14.0 ("No solution found") and passes at 2.15.0.
    - The lock has 0 MISSes against torch 2.15.0's metadata. 16/16 mutants killed.
    - There is no `pyproject.toml` edit, so the lock bot will not fire.
  - **conversion** (11 files; worktree `…juniper-cascor--feat--run-tests-thin-spec--20261130-0444--2519ffb4`):
    - `all` is 7 lanes and ran in 10m34s locally, 6/7 green. The one failure is local only: an editable install at 0.11.0.
    - 27/27 mutants killed. `GO_RUNBOOK.txt` is in the archive.
  - **CORRECTION to the record**: cascor#744's 2.15 CUDA stack came from the LOCK BOT's `[dependabot skip]` regen commit `af6b7fec` (torch unpinned), not from Dependabot's own edit.
- **0.11.0 review, rounds 1 and 2** (procedure `notes/JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md`):
  - **Round 1**: Lane A + Lane B → 6 MAJOR (SIGABRT is -6 vs 134; `set +e` invisible; deploy's hermetic env keyed to a lane NAME; deploy docs; G15 not opt-in; § 7 too shallow) → 44 corrections.
  - **Round 2**: 2 Lane A from different entry points + Lane B → 2 MAJOR (the S13a/S14 green window; name keys replaced `"*"`) → 36 corrections.
  - Both rounds are folded into **ml#2737**: armed with a curated squash message, in `safe_merge.py` at writing.
  - **§ 13.13 lists the Overtoad's four OPEN items:**
    1. ratify R1's three exceptions, as amended;
    2. the two public-API additions (`RepoSpec.workflow_timeouts`, glob keys in `lane_settings`);
    3. S13a's wider scope, or landing S13a with S14;
    4. a separate juniper-ml fix: `docs-full-check.yml:201`/`:319` capture exit codes under `bash -e`, so their thresholds never apply.

## Remaining work

### A. When PyPI serves 0.10.1
Goal items 1 and 2. Then put the environment question to the Overtoad: **every converted repo's runner suite aborts the whole pytest run when the env lacks an in-range engine** (pytest 9.2 INTERNALERROR, or cascor's collection error).
- JuniperCascor1 (ci-tools 0.9.1) is already affected for the four repos converted on 11-29.
- JuniperData and JuniperHarcot become affected once #555 and #29 merge.
- The fix is one `pip install 'juniper-ci-tools>=0.10.1,<0.12.0'` per env, which is the Overtoad's call. A template-level alternative is a module skip outside CI.

### B. cascor (the peer `agile-cooking-thompson-f5` messages `twinkly-bubbling-gem-c6`: check #784 yourself)
1. After #784 merges, run the torch rebuild, with the full argv as in the archive's `juniper-cascor/torch/`:
   `python3 util/ad-hoc/2026-11-30_cascor_torch_rebuild_on_main.py --path <torch worktree> --save <dir> --torch 2.15.0 … --require <#784 merge sha> --uv /opt/miniforge3/envs/JuniperCascor1/bin/uv`
   - Then re-run the checks, compare every file to the live main, `open_signed_pr.py --dry-run`, upload, and confirm the commit's parent.
   - The commit and PR bodies are in the archive. Re-check the measured figures.
2. After the torch PR merges, follow the conversion's `GO_RUNBOOK.txt` (it covers the rebase, re-verification and pre-upload check). PyPI must already serve 0.10.1.

### C. 0.11.0
After the § 13.13 rulings, run round 3: `review-0-11-0/round3_brief.txt`, one adversarial agent on round 2's corrections only. Stop when a round changes nothing. Then S1+S2 (design § 8.2).

## Key context and traps (this session)

- **Agents leaked PyPI tokens.** Two agents (the cascor conversion and the torch port) printed `JUNIPER_ML_PYPI`/`JUNIPER_ML_TEST_PYPI` into their transcripts through an env listing. The Overtoad was told to consider rotating them. **Every brief that runs a shell must forbid env listings**: see `feedback_agent_briefs_forbid_secret_and_pii_egress.md`. Check a transcript without printing a value: `grep -c 'pypi-AgE' <file>`.
- **Whole-file uploads race Dependabot.** codeql bumps landed on two repos' `main` while the PRs were being built. The archive's `orchestrator/widenings/open_prs.py` checks every file against the LIVE main and allows only the intended diff.
- **A `CLAUDE.md` symlink must never be uploaded** (it would become a regular file). The widening script skips symlinks.
- **`safe_merge.py` waits on the head it saw.** An outside "Update branch" orphans it ("absent: Quality Gate"). Re-run it.
- **G-TMP flags `/tmp` in prose and rsync patterns.** Reword it, or add `# tmp-path-literal: allow` (not after a `\` continuation).

## Verification commands

```bash
git fetch origin && git log --oneline -1 origin/main
gh run view 46393421667 -R pcalnon/juniper-ml --json status,conclusion --jq '.status + " " + .conclusion'
curl -s https://pypi.org/pypi/juniper-ci-tools/json | python3 -c 'import json,sys; print(json.load(sys.stdin)["info"]["version"])'
for x in juniper-data:555 juniper-harcot:29 juniper-cascor:784 juniper-ml:2737; do gh pr view ${x##*:} -R pcalnon/${x%%:*} --json state,headRefOid --jq '"'$x' " + .state + " " + .headRefOid[0:8]'; done
```

## Git state

- **juniper-ml**:
  - This handoff and the arc's 21 `util/ad-hoc/2026-11-30_*` scripts land in one PR, from branch `docs/handoff-run-tests-widenings-landed-0-11-0-reviewed`.
  - Before upload, the scripts passed pre-commit and G-TMP (3 reworded, 1 allow marker) and contain no token.
- **Archive**: the primary's `tmp/run-tests-conversions--twinkly-bubbling-gem/`. It holds `juniper-data/`, `juniper-harcot/`, `juniper-cascor/{conversion,torch}/`, `widenings/`, `review-0-11-0/` (both rounds, the reconciler outputs, the round-2 and round-3 briefs) and `orchestrator/` (this worktree's `tmp/`).
- **Sibling worktrees, kept**:
  - data `…juniper-data--feat--run-tests-thin-spec-0-10-1--20261130-0406--f3f4a58d`;
  - harcot `…juniper-harcot--feat--run-tests-thin-spec--20261130-0406--dd3b0bd3`;
  - the two cascor worktrees above.

  Remove each with the helper's `remove --merged-into main` after its merge. The old data worktree `…--20261129-0517--a0bb1558` is obsolete: check its `tmp/`, then remove it.
- **juniper-ml agent worktrees**:
  - Remove `agent-a5a9d9c592fd3f5f6` and `agent-ab2f8623522f91ee8` (their PRs merged, records archived).
  - Keep the conversion agents' worktrees (`a701e6d5…`, `aeebccf1…`, `a11a1728…`, `ab464c3d…`) and the reconciler's (`a59167fe…`) until their PRs merge.

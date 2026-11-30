# Handoff: run_tests rollout -- ci-tools 0.10.1 released to its `pypi` gate; worker lock bot fixed; 0.11.0 design ruled B; conversions, pin widenings and cascor's torch next

**Date**: 2026-11-30 (written about 10:00Z)
**From**: session 5a2fc6aa, in worktree `juniper-ml/.claude/worktrees/shiny-fluttering-squid`
**Predecessor**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-29_run-tests-rollout-cascor-client-and-worker-landed-engine-0-10-1-next.md`.
Its items 1, 2 and 5 are done, and item 4's design is merged as a proposal. Its traps still stand.
**Memory**: `project_run_tests_rollout_2026-11-24.md` (the 11-29/30 block holds the rulings and every sha below).
**The plan**: § 4.3 step 5 of `notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-EXTRACTION-PROPOSAL.md`.
**The 0.11.0 design**: `notes/JUNIPER_2026-11-29_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-0-11-0-DESIGN.md` (ml#2710).

---

## Goal

Continue § 4.3 step 5 of `notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-EXTRACTION-PROPOSAL.md`. In order:

1. **Verify 0.10.1 on PyPI** once the Overtoad approves the `pypi` gate of publish run 46393421667.
2. **Convert juniper-data, juniper-harcot and juniper-cascor on 0.10.1**, pinning `juniper-ci-tools>=0.10.1,<0.12.0`
   (ruling B).
3. **Four pin-B widening PRs**: juniper-recurrence, juniper-data-client, juniper-cascor-client and
   juniper-cascor-worker move their engine ceilings `<0.11.0` -> `<0.12.0`. Floors stay.
4. **juniper-cascor: torch 2.14.0 -> 2.15.0, and port juniper-cascor-worker#240** (ruled).
5. Then 0.11.0 for canopy and deploy, per the design. Ask the Overtoad its § 10 open questions when that starts.

**Merge approval does not carry over.** This session had "merge approval granted for this work arc". Ask again. The
Release cut and the `pypi` gate are always the Overtoad's.

## Completed (this session)

- **juniper-cascor-worker#240 MERGED** 2026-11-30 00:07:51Z as `c10169a0`.
  - The lockfile bot and the required Lockfile Freshness gate read `ARG TORCH_VERSION` and pass
    `--constraint tmp/torch-constraint`. The path is repo-relative because uv writes it into the lock header.
  - The gate now fails a lock built for another torch ("No solution found"); the old gate passed it.
  - `tests/test_cuda_lock_follows_dockerfile_torch.py` (7 tests). 12 of 12 mutants killed by
    `util/ad-hoc/2026-11-29_cascor_worker_lock_bot_mutation_check.py`, which is in this handoff's PR.
- **ml#2714 MERGED** 03:29:20Z as `f85d72b5`: engine 0.10.1, the survey's fixes.
  - G1, G2, G4 (own checkout), G5a, G9, G10, G11, G12 and G16-G20 are in. The deferrals are in the ci-tools CHANGELOG.
  - Review found G10 withheld UPGRADE ranges too. A fix-up classifies a range by the releases it admits.
  - It was re-cut as one signed commit on main: #2717 had taken REFERENCE.md 0.6.90, and a CodeQL `py/missing-equals`
    thread blocked the merge. `_Hints` gained `__eq__` and `__ne__`.
  - 114 tests on 3.11 and 3.14; 60 of 60 mutants killed; `__all__` and the public record fields unchanged.
- **ml#2720 MERGED** 03:46:46Z as `81f4e22e`: the proposal, 0.10.0 -> 0.10.1.
- **ml#2722 MERGED** 04:18:52Z as `3823af07`: `notes/releases/RELEASE_NOTES_juniper-ci-tools_v0.10.1.md`.
- **Release `juniper-ci-tools-v0.10.1` CUT** 09:44:38Z at `81f4e22e`, `--latest=false`, on the Overtoad's approval.
  - TestPyPI: built, published and install-verified.
  - The wheel's sha256 is `45e713bd…`. Its `run_tests.py` (`bf46d58c…`) equals main's.
  - The four converted repos' runner suites pass on that TestPyPI wheel (12/18/19/19), the same as on 0.10.0.
- **RULED 2026-11-30**, in an AskUserQuestion asked about 03:49Z and answered by 09:44:19Z:
  1. Cut 0.10.1.
  2. Pin policy **B** (design § 9.4).
  3. cascor: **2.15.0 + port #240**.
  4. Merge the design as a proposal; the ruling is recorded in its Status, § 1.1 and § 9.4.
- **ml#2710** (the design): its net was armed with a curated message, waiting on checks at writing. Check that it
  merged.
- **MEMORY.md** 23,342 -> 21,544 bytes, with 150 of 150 links kept, by
  `util/ad-hoc/2026-11-29_memory_index_compaction.py` (in this PR).

## Remaining work

### 1. 0.10.1 on PyPI

- Approval is the Overtoad's: `gh run view 46393421667 -R pcalnon/juniper-ml`. The gate expires 30 days after the run.
- Then copy `util/ad-hoc/2026-11-28_verify_ci_tools_0_10_0_published_wheel.py` to a 0.10.1 version and run it.
  PyPI and TestPyPI must serve one artifact.

### 2. Conversions on 0.10.1 (task-executor agents, two at a time; static probes only near live services)

- **Templates**: data-client's and cascor-client's `util/run_tests.py` and `tests/test_run_tests.py`.
- **Candidate specs** (SPEC = the declaration): primary `tmp/run-tests-seven--vivid-giggling-locket/run-tests-gap-survey/specs/`.
- **Every pin is `>=0.10.1,<0.12.0`**, in the `[test]` extra, the thin script's `ENGINE_REQUIREMENT` and each lane
  job's install. The survey's § 3 lists the lines.
- **juniper-data**:
  - Reuse `Juniper/worktrees/juniper-data--feat--run-tests-thin-spec--20261129-0517--a0bb1558`. It is one commit
    behind (data#554 changed `pyproject.toml` and AGENTS.md), so re-apply its one-line `[test]` edit on current
    main and re-measure the AGENTS.md headroom.
  - JuniperData holds starlette 0.50.0, below data's own `>=1.0.1` floor. Upgrade it in the overlay venv only.
  - slow-tests is optional by G12 now.
  - The runner suite needs `pytestmark = [pytest.mark.unit]`.
  - Reproduced on 0.10.1: no lane refused, 31 of 32 requirements checked.
- **juniper-harcot**:
  - Private, so CI minutes are metered.
  - `contract-tests` is opt-in.
  - `safe_merge.py` cannot gate it (403): use `gh pr checks --watch` and `--match-head-commit`.
- **juniper-cascor**:
  - Two `job_lanes` strategies, with the explicit workflow list (G13).
  - Pop `JUNIPER_CASCOR_LOG_DIR` in the thin script; `security` is opt-in; long lanes need `--timeout 0`.
  - JuniperCascor1 lags cascor's floors, so use an overlay venv.
  - Never edit the cascor primary while a stack imports it.

### 3. Pin-B widenings (any time before 0.11.0's Release)

The design's § 9.2 lists the carriers:

| Repo | Lines | Files |
|---|---|---|
| recurrence | 5 | 5 |
| data-client | 5 | 4 |
| cascor-client | 5 | 4 |
| worker | 7 | 4 |

Widening a ceiling needs no lock refresh. Each repo's runner suite asserts the installed engine is in range.

### 4. juniper-cascor: torch 2.15.0 + the #240 port

- **Evidence**:
  - Since Dependabot's cascor#744 (2026-11-04), `requirements.lock` holds 2.15.0's CUDA stack. Measured against
    2.14.0's metadata, it has 4 MISSes: cuda-toolkit 13.2.2, cudnn 9.26.0.51, nvshmem 3.7.2, triton 3.9.0.
  - The Dockerfile and the CPU-lock header say 2.14.0.
  - `util/ad-hoc/2026-11-29_run_tests_cascor_worker_lock_compare.py` takes the two locks and a torch JSON.
- **Bump** `ARG TORCH_VERSION`, the CPU-lock header and the CPU lock. Its filterwarnings has no `error`, so no Metal
  exception is needed.
- **Port the bot and gate pin.** The GPU regen writes to `/tmp/requirements.lock.check`, then `mv`s it. Keep the
  uv-header path repo-relative.
- **Run the image smoke test on both arches.** The lockfile bot fires on a `pyproject.toml` edit: read its commit.
- The same PR may carry the conversion, but two PRs are cleaner.

## Key context and traps (this session)

- **The release train**:
  - `detect.py` classifies commits repo-wide, so #2717's `feat(util)` made a fixes-only ci-tools release MINOR. Edit
    the manifest's `proposed_bump`/`proposed_version`, keep the original, and say why in the proposal's body.
  - `ceremony.py --dry-run` HALTs until `ci.yml` is green on the target.
- **A review thread blocks a green PR.** `safe_merge.py` says "1 unresolved review thread(s)" and disarms the net.
  The CodeQL thread closed itself once the alert was fixed. The prescreen cannot see `py/missing-equals`.
- **A REFERENCE.md version collides with a concurrent PR.** Re-cut on main:
  1. a temp branch at main via the REST `git/refs`;
  2. `push_signed_commit.py` with every file;
  3. PATCH the PR ref with `force=true`;
  4. DELETE the temp branch.
- **The command guard** refuses `.github` plus a redirect, `git archive -o` into the primary's `tmp/`, compound git,
  and heredoc-plus-git. Write scripts to files and split commands.
- **juniper-ml's `strict:true`** means a curated squash needs `gh pr merge --auto --squash --subject --body-file`
  before `safe_merge.py`. A single-commit PR's default message is that commit's.
- **The dialog sat about 6 h.** Finish time-critical steps first.

## Verification commands

```bash
git fetch origin && git log --oneline -1 origin/main
gh release view juniper-ci-tools-v0.10.1 -R pcalnon/juniper-ml --json publishedAt,targetCommitish --jq '.publishedAt + " " + .targetCommitish'  # 2026-11-30T09:44:38Z 81f4e22e…
gh run view 46393421667 -R pcalnon/juniper-ml --json status,conclusion --jq '.status + " " + .conclusion'   # waiting -> completed success after the gate
curl -s https://pypi.org/pypi/juniper-ci-tools/json | python3 -c 'import json,sys; print(json.load(sys.stdin)["info"]["version"])'   # 0.10.1 once approved
for p in 2714 2720 2722 2710; do gh pr view $p -R pcalnon/juniper-ml --json state,mergeCommit --jq '"'$p' " + .state + " " + (.mergeCommit.oid // "")[0:8]'; done
gh pr view 240 -R pcalnon/juniper-cascor-worker --json state,mergeCommit --jq '.state + " " + .mergeCommit.oid[0:8]'   # MERGED c10169a0
```

## Git state

- **juniper-ml**:
  - This handoff and two ad-hoc scripts land in their own PR, from branch
    `docs/handoff-run-tests-0-10-1-released-conversions-next`.
  - The worktree `shiny-fluttering-squid` is at main with those three files untracked.
- **Agent worktrees, kept**:
  - `agent-a5a9d9c592fd3f5f6` (the engine; PR merged): its `tmp/` holds the 3.11 and 3.14 venvs, exports and mutant
    trees. Its records are copied to the primary's `tmp/run-tests-0-10-1--shiny-fluttering-squid/engine-agent/`.
  - `agent-ab2f8623522f91ee8` (the design).
  - Remove both once ml#2710 has merged.
- **Archive**: the primary's `tmp/run-tests-0-10-1--shiny-fluttering-squid/`. It holds the verification copies,
  overlay venvs, the TestPyPI wheel, the cascor lock evidence and MEMORY.md's pre-compaction copy.
- **Siblings**: no open branch from this arc. juniper-data's local-only `feat/run-tests-thin-spec` worktree is kept.

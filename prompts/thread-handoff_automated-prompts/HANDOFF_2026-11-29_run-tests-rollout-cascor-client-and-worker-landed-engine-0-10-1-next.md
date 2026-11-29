# Handoff: run_tests rollout -- ci-tools 0.10.0 published; four repos converted; the engine-gap survey says 0.10.1 (fixes) next, then data, harcot, cascor; 0.11.0 for canopy and deploy

**Date**: 2026-11-29 (written about 23:30Z)
**From**: session fe17418f, in worktree `juniper-ml/.claude/worktrees/vivid-giggling-locket`
**Predecessor**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-28_run-tests-rollout-conversions-open-held-on-ci-tools-0-10-0-release.md`.
Its remaining steps 1 and 2 are done (below). Its traps still stand.
**Memory**: `project_run_tests_rollout_2026-11-24.md`
**The plan**: § 4.3 step 5 of `notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-EXTRACTION-PROPOSAL.md`.
**The survey**: `reports/2026-11-29_run-tests-engine-gap-survey/findings.txt` (22 engine gaps, with engine and workflow
`file:line` citations against ci-tools 0.10.0).

---

## Goal

Continue § 4.3 step 5 of `notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-EXTRACTION-PROPOSAL.md` (the seven).
Two of the seven have landed. In order:

1. **juniper-cascor-worker: fix the lockfile bot.** The Overtoad approved BUILDING it on 2026-11-29; ask before merging.
2. **Engine 0.10.1** in juniper-ml: the survey's bug-class gaps, then a release-train proposal, then the Overtoad's
   Release `juniper-ci-tools-v0.10.1`.
3. **On 0.10.1:** convert juniper-data, juniper-harcot and juniper-cascor.
4. **Engine 0.11.0** for juniper-canopy and juniper-deploy: design first, then the Overtoad's ruling on the pins.
5. **Land this handoff's PR**, which carries the survey and eight scripts.

**Merge approval does not carry over.** Every merge in this session was approved by name in an AskUserQuestion. Ask
before merging anything, and before cutting any Release.

## Completed (this session)

- **The two conversions' red checks had one root cause:** `No matching distribution found for
  juniper-ci-tools<0.11.0,>=0.10.0`. The Release had never been cut.
  - With the Overtoad's approval, this session cut `juniper-ci-tools-v0.10.0` at 01:55:33Z (target `7e485e9a`).
  - The Overtoad approved its `pypi` gate. PyPI has served 0.10.0 since 02:01:59Z (publish run 46213391196).
  - `util/ad-hoc/2026-11-28_verify_ci_tools_0_10_0_published_wheel.py`: 14 of 14. PyPI and TestPyPI serve one artifact
    (sha256 `4608a2e5…`).
  - 0.9.1 -> 0.10.0 changes no existing module's behavior: it adds `run_tests.py`, and only a docstring differs elsewhere.
- **juniper-recurrence#242 MERGED** at 02:07:17Z as `1c80acf6`.
- **juniper-data-client#275 MERGED** at 02:10:24Z as `ab58d6b7`. Its 71-symbol waiver survived the squash.
- **juniper-cascor-client#208 MERGED** at 20:42:40Z as `b947e9e5`.
  - The spec is data-client's minus generator-parity.
  - 19 tests, including an exit-3 fallback test.
- **juniper-cascor-worker#239 MERGED** at 23:20:11Z as `a7314894`, with a curated squash message.
  - **The runner**, as #208 did it.
  - **torch 2.14.0 -> 2.15.0**, the Overtoad's ruling. The PR's `pyproject.toml` change made the lockfile bot regenerate
    the CUDA `requirements.lock` against PyPI's newest torch. 2.15.0 needs cuda-toolkit 13.2.2 and no curand; 2.14.0 needs
    13.0.3 with curand. The bump keeps `TORCH_VERSION`, both locks and the image on one torch. The image smoke test
    passed on amd64 and arm64.
  - **One `filterwarnings` ignore:** `Skipping device .* that does not support Metal:UserWarning`. torch 2.15 emits it on
    GitHub's macOS VMs, and the repo's `error` policy failed a training test.
- **Post-merge.**
  - Post-Merge Main Verification and CodeQL passed on all four merge commits.
  - Every push-triggered workflow passed on data-client's, recurrence's and cascor-client's merge commits.
  - cascor-worker's pipeline on `a7314894` was still running when this was written. Check it first:
    `gh run list -R pcalnon/juniper-cascor-worker --commit a7314894fb51dc9e93a6fa6a0256efab003d65e3`.
  - All four sibling worktrees were removed with the helper's `remove --merged-into main`.
- **juniper-data: an agent stopped before opening a PR**, as briefed, on two engine bugs. They are G1 and G2 in the
  survey.
- **A read-only survey** of data, harcot, cascor, canopy and deploy found 22 gaps. Its findings are the file this PR
  commits.

## Remaining work

### 1. juniper-cascor-worker: the lockfile bot (approved to build; ask before merging)

- **The defect.** `lockfile-update.yml` regenerates `requirements.lock` (CUDA) with `uv pip compile pyproject.toml
  --no-emit-package torch --upgrade`, so torch is unpinned. It derives `requirements-cpu.lock` from the Dockerfile's
  `ARG TORCH_VERSION`.
  - The result: any pyproject-touching PR after a torch release drags the CUDA lock to the newest torch.
  - CI's lock checks are name-presence only, so this goes unseen.
- **The fix.** Resolve the CUDA lock against `torch==${TORCH_VERSION}`, read from the Dockerfile as the CPU step does
  (a constraint or override file).
  - Add a test: the CUDA lock satisfies that torch's published CUDA requirements.
  - `util/ad-hoc/2026-11-29_run_tests_cascor_worker_lock_compare.py` already does the comparison. Its control against
    2.14.0 reports 5 problems.
- **Traps.**
  - Workflow edits have hidden test pins: grep `tests/` for the workflow's name.
  - The bot uses `CROSS_REPO_DISPATCH_TOKEN`.
  - A PR touching `pyproject.toml` gets the bot's `[dependabot skip]` commit, so curate the squash message.

### 2. Engine 0.10.1 (juniper-ml; fixes only, no new `RepoSpec` field)

From `reports/2026-11-29_run-tests-engine-gap-survey/findings.txt` § 1:

| Gap | What breaks | The fix |
|---|---|---|
| G1 | data's slow-tests rc-capture (`rc=0; cmd \|\| rc=$?; report-only if; exit "${rc}"`) makes every `--list` and `--dry-run` exit 2 | Read it as the command with no accepted codes |
| G2 | A lane test directory inside a package (`juniper_data/tests/unit`, cascor's conformance, canopy's) is registered as a top-level package, and the preflight refuses it | Follow pytest's import rule |
| G4 | harcot's own `path: juniper-harcot` checkout | Map it to the checkout root |
| G5 | `torch==${TORCH_VERSION}` passes the preflight vacuously | WARN as unchecked; no `$` in install hints |
| G9 | `pip install -r FILE` is never read (deploy) | Read the file relative to the step |
| G10 | A lane pinning ci-tools `<0.10.0` WARNs forever, and its install hint DOWNGRADES the engine | Never offer an install that excludes the running engine |
| G11 | A self-referencing `[all]` extra is not expanded | Expand self-references recursively |
| G12 | A job gated `if: schedule \|\| workflow_dispatch` stays in `all` | Make such a job optional |
| G16-G20 | Cosmetic and latent | As the findings say |

- **Engine suite.** Keep the refusal `juniper-ci-tools/tests/test_run_tests.py:1018` pins, and add cases beside it.
- **Proof.** Every existing repo's `--dry-run` must stay identical: juniper-ml, recurrence, data-client, cascor-client,
  cascor-worker. `util/ad-hoc/2026-11-26_run_tests_engine_equivalence.py` measures that.
- **Starting points.**
  - The data agent's trial patch: `util/ad-hoc/2026-11-29_run_tests_juniper_data_patched_engine_trial.py`, and its GAP1
    patch in the archive below.
  - The survey's probes: `util/ad-hoc/2026-11-29_run_tests_engine_gap_survey_{probe,pin_census,quick_checks}.py`.
- **Version and release.**
  - The version bump goes in a release-train proposal (`util/release_train/propose.py`), not in the engine PR.
    `propose.py` does NOT widen juniper-ml's own pins; see the memory.
  - The Release is the Overtoad's: `gh release create juniper-ci-tools-v0.10.1 …`, with the notes file archived under
    `notes/releases/`.
  - Every converted repo's `>=0.10.0,<0.11.0` takes 0.10.1 without a PR.

### 3. Conversions on 0.10.1 (one task-executor agent per repo; two at a time)

- **juniper-data.**
  - **Reuse the worktree** `/home/pcalnon/Development/python/Juniper/worktrees/juniper-data--feat--run-tests-thin-spec--20261129-0517--a0bb1558`.
    Its branch is local only, and it holds one uncommitted `[test]` edit, `>=0.10.0,<0.11.0`; move that to
    `>=0.10.1,<0.11.0`.
  - **Pins:** move `ci.yml:348`, `:503` and `:162` too.
  - **The runner suite** needs `pytestmark = [pytest.mark.unit]`; otherwise `-m "unit and not slow"` deselects it.
  - **`slow-tests`** is opt-in: it downloads MNIST from the Hugging Face Hub.
  - **Docs:** AGENTS.md has 11 characters of budget headroom. `docs/REFERENCE.md` goes 0.4.13 -> 0.4.14.
  - **Env:** `JuniperData`, through an overlay venv. Install editable with `--config-settings editable_mode=compat`,
    because the env holds a non-editable 0.17.1.
- **juniper-harcot.**
  - Private, so its CI minutes are metered.
  - Env `JuniperHarcot`. Its `[test]` extra has no ci-tools at all yet.
  - `contract-tests` is opt-in: it needs a juniper-ml checkout beside the harcot checkout.
  - `util/safe_merge.py` cannot gate it (HTTP 403, no rulesets). Read `gh pr checks N --watch`, then merge with
    `--match-head-commit`.
- **juniper-cascor.**
  - **Lanes:** two disjoint `job_lanes` strategies:
    - `ci.yml`, `conformance.yml`, `golden-regression.yml` and `scheduled-tests.yml`, by job id;
    - the package workflows, through `workflow_stem("ci-")`, in a `packages` group.
  - **opt_in:** `security`.
  - **Env:** pop `JUNIPER_CASCOR_LOG_DIR` in the thin script until 0.11.0's `unset_env`.
  - **Long lanes:** run them with `--timeout 0`.
  - **Engine requirement:** add it to `[test]`.
  - **Never edit the cascor primary** while a stack imports it.
  - **JuniperCascor1 lags cascor's floors** (observability 0.4.1 and service-core 0.7.1, and `columnar` is missing). Use
    an overlay venv, and fix nothing in the env.

### 4. Engine 0.11.0 (juniper-canopy, juniper-deploy): design, then the Overtoad

- **canopy (G3 + G7):**
  - Its unit step is `| tee` plus `PIPESTATUS` plus "134 passes only if the JUnit report shows 0 failures and 0 errors".
    No faithful spec-only workaround exists, because `Step.tolerated` is unconditional.
  - Its `util/run_tests.bash` is dead: it calls the removed env `JuniperCanopy`.
- **deploy (G8):**
  - Its `pytest tests/` POSTs to live canopy on :8050.
  - It needs `lane_env` (URLs pointed at `http://127.0.0.1:9`), a `tests-live` variant built from `publish-image.yml`'s
    `LIVE_MODULES`, and a per-lane port preflight.
  - It also needs `pyproject=False`, and the engine requirement in `requirements-test.txt`.
  - **Never run deploy's pytest locally without that.**
- **Also in 0.11.0:** G4's `siblings`, G6 `unset_env`, G5 `variables`, G13 to G15, and G21 (a public `Discovery`).
- **The pins.** "SemVer beats the consumer cap", so adopters pin `>=0.11.0,<0.12.0`. Ask the Overtoad whether the other
  repos follow now or later.

### 5. This handoff's PR, and the index

- **This PR** carries the survey's `findings.txt`, eight uncommitted agent scripts (`util/ad-hoc/2026-11-29_run_tests_*`),
  and this file. It needs the Overtoad's approval to merge.
- **`MEMORY.md`** is about 23.3 KB against its 20 KB target, and the read limit is about 24.4 KB. Retire entries; do not
  strip hooks (`feedback_memory_index_target_is_20kb.md`).

## Key context and traps (this session)

- **Agents.**
  - A `task-executor` runs in its own isolated juniper-ml worktree (`.claude/worktrees/agent-*`). Write into another
    worktree is refused, so it copies with `cp`.
  - Each repo cost about 450-630k tokens and 35-40 minutes.
  - Brief agents: never cite their own PR number; no `/tmp`; no secret or PII egress; static probes only where live
    services exist; findings as text.
  - Verify each PR independently: API state, signatures and check counts; a diff scan for `/tmp`, self-citations and
    token shapes; the spec diffed against data-client's; help examples that name real tests; the engine's public API only.
- **Lockfile bots** in cascor-worker, juniper-data and juniper-cascor regenerate locks on any pyproject-touching PR.
  Read the bot's commit before merging; it can carry unrelated drift, as #239's CUDA lock did.
- **`LD_LIBRARY_PATH` on this host points at a Rust project's libtorch**, which breaks `import torch` 2.15 locally.
  Unset it for local runs only, and never print its value.
- **torch 2.15's macOS Metal `UserWarning`** will hit any repo whose `filterwarnings = ["error"]` covers code that trains
  on macOS runners (juniper-cascor, when its torch moves).
- **No conda env holds ci-tools 0.10.0**: use overlay venvs (`--system-site-packages`). The base envs still hold 0.9.x or
  none.
- **`gh pr merge --squash --match-head-commit <sha> --subject … --body-file …`** merges a green PR at once with a curated
  message. `util/safe_merge.py` merges with the default or the armed text.

## Verification commands

```bash
git fetch origin && git log --oneline -1 origin/main      # from your own juniper-ml worktree
gh release view juniper-ci-tools-v0.10.0 -R pcalnon/juniper-ml --json publishedAt --jq .publishedAt   # 2026-11-29T01:55:33Z
curl -s https://pypi.org/pypi/juniper-ci-tools/json | python3 -c 'import json,sys; print(json.load(sys.stdin)["info"]["version"])'   # 0.10.0 (0.10.1 once released)
gh pr view 275 -R pcalnon/juniper-data-client --json state,mergeCommit --jq '.state + " " + .mergeCommit.oid[0:8]'      # MERGED ab58d6b7
gh pr view 242 -R pcalnon/juniper-recurrence --json state,mergeCommit --jq '.state + " " + .mergeCommit.oid[0:8]'       # MERGED 1c80acf6
gh pr view 208 -R pcalnon/juniper-cascor-client --json state,mergeCommit --jq '.state + " " + .mergeCommit.oid[0:8]'    # MERGED b947e9e5
gh pr view 239 -R pcalnon/juniper-cascor-worker --json state,mergeCommit --jq '.state + " " + .mergeCommit.oid[0:8]'    # MERGED a7314894
ls /home/pcalnon/Development/python/Juniper/worktrees/ | grep run-tests    # only the juniper-data worktree above
```

## Git state

- **juniper-ml**:
  - This handoff lands in its own PR, from branch `docs/handoff-run-tests-two-of-seven-landed-engine-0-10-1-next`,
    together with `reports/2026-11-29_run-tests-engine-gap-survey/findings.txt` and the eight `util/ad-hoc/2026-11-29_run_tests_*`
    scripts.
  - The worktree `vivid-giggling-locket` is at `origin/main` with those files untracked.
- **Archive** (the retention rule; venvs and wheels left out): the juniper-ml primary's
  `tmp/run-tests-seven--vivid-giggling-locket/`, 337 MB. It holds:
  - the survey's specs and probe outputs;
  - every agent's commit and PR bodies, CI logs and mutation records;
  - the data agent's patched-engine trial;
  - this session's release-phase records.
- **Sibling repos**: no open branch from this arc. The one exception is juniper-data's local-only
  `feat/run-tests-thin-spec`, in the worktree above.

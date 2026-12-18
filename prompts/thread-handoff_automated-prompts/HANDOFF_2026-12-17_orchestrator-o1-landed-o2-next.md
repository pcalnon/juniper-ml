# Orchestrator: phase O1 landed (juniper-orch, state database, five-dimension triage); phase O2 next

Continue the local-LLM orchestrator work arc with phase O2 of
`notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md` ("the orchestrator plan").
**Merge approval** for this work arc was granted by the Overtoad. Cut no release.

**Written**: 2026-12-17 by Amp thread `T-01a2846f-b748-72c3-82b8-2e0d0030aedf`
(<https://ampcode.com/threads/T-01a2846f-b748-72c3-82b8-2e0d0030aedf>), on yamaguchi. It continued
`HANDOFF_2026-12-16_orchestrator-o0-design-landed-host-state-linux-landed-o1-next.md` ("the predecessor"). Every
`HANDOFF_*` file named here is in `prompts/thread-handoff_automated-prompts/`.

## Status

| Item | PR | State |
| --- | --- | --- |
| Orchestrator design (O0) | juniper-ml#2980 | MERGED (`0c29d5c9`) |
| O0 approval: the eight questions of the orchestrator plan's §11 | none | **the Overtoad's**; unanswered (question 8 is new) |
| O1: `util/orchestrator/` (`config.py`, `db.py`, `triage.py`, `cli.py`), `conf/orchestrator/`, `tests/test_orchestrator.py` | juniper-ml#2981 | MERGED 2026-12-17 (`5b5356ab`; a second commit, `eac74519`, fixed the one CI failure) |
| O2: `sandbox.py`, `context_pack.py`, `local_attempt.py`, `gates.py`, `probe.py` | none | **next** |

## What O1 delivered (the orchestrator plan's §9.1 has the detail)

- `python3 util/orchestrator/cli.py` (`juniper-orch`): `arc add HANDOFF.md`, `arc decompose ARC --file X.yaml`,
  `task add`, `task triage ARC [--all]`, `status [--arc ARC] [--json]`. Exit 2 on an invalid config, decomposition or
  argument, an unknown arc, or a database newer than the code.
- State: `~/.local/state/juniper/orchestrator/state.db` (SQLite WAL, `PRAGMA user_version` migrations; tables `arcs`,
  `tasks`, `triages`). `--db` or `JUNIPER_ORCH_DB` overrides it. **The live database has not been created on
  yamaguchi**: O1's evidence ran against scratch databases. Create it when O2 first needs it.
- Config: `conf/orchestrator/tiers.yaml` (tiers, `shadow_route: T2`, `certified: []`), `triage.yaml` (thresholds),
  `gates.yaml` (§11's proposed values; O2's gate runner is its first reader).
- Row 1 is decomposed into nine tasks in `conf/orchestrator/decompositions/2026-12-14_lmu-followups-ml2763.yaml`. Lead
  T3 `max`; tasks 2 to 7 and 9 route to T3, task 1 (the gone-leader question) to T4, task 8 (docs) is T1 in shadow
  behind T2. That is the only shadow candidate in row 1.
- Findings O2 must respect: the orchestrator's own criticality-3 rules (`CRITICAL_TOPICS`, `CRITICAL_PATHS` in
  `util/orchestrator/triage.py`) cover process signaling and the stack scripts, which `util/local_llm/triage.py` does
  not; a documentation-only task caps complexity at 1; §4.2's T1 has no complexity cap (§11 question 8).

## What the next session does

1. Verify the state (commands below).
2. If the Overtoad has answered the orchestrator plan's §11, record the answers in §11 and its Status line, and move
   any changed value into `conf/orchestrator/*.yaml` with a test. O2 does not wait on them.
3. Build O2 (the orchestrator plan's §9 row O2; design in §4.4, §5.2, §6.1 to §6.3, §7.1) under `util/orchestrator/`
   in a worktree, one signed PR, with tests wired into `.github/workflows/ci.yml` and `docs/REFERENCE.md` (suite list,
   Test Suite and Utility Script Reference entries, both version stamps and a Version History row), the plan's §9.1
   extended with O2's result, and a CHANGELOG entry. Done when a local attempt and a three-model probe run end to end
   in sandboxes on a row 1 task (task 8 is the candidate), and the gate runner's verdicts are tested against
   known-good and known-bad diffs.
4. Merge under the arc's approval once CI is green; then stop at the O2/O3 boundary with a new handoff.

## Facts O2 needs (verified 2026-12-17)

- **Sandboxes** (§6.3): a worktree under `Juniper/worktrees/` named `sandbox--<repo>--<task>--<timestamp>`, push URL set
  to `DISABLED`, no credentials in the environment. Never bind or write the primary checkout or its `tmp/`.
- **`diff-cover` is not installed anywhere** (P5 needs it; 12.0.0 is on PyPI). Install it into the sandbox runner's
  environment, not a shared one, and record where.
- **Local models**: one loaded at a time (`OLLAMA_MAX_LOADED_MODELS=1`); load 5.2 s (`qwen2.5-coder:7b`) to 10.4 s
  (`gpt-oss:20b`), from `reports/ollama-bench/2026-12-16-fa-q8/results.jsonl`. Ollama 0.40.22 answers on
  `127.0.0.1:11434`. `juniper-local-quality` (T1's alias) does not exist yet; creating it changes
  `conf/hosts/yamaguchi/ollama.yaml`'s aliases, which `util/ollama/check_host_record.py` checks.
- **Context budget** (§5.2): parent `AGENTS.md` 40,177 B, `juniper-ml/AGENTS.md` 27,915 B, the juniper-ml memory index
  24,762 B (375 files), measured 2026-12-16. The pack is capped at `context_budget_tokens` in `tiers.yaml` (8,000 T0,
  12,000 T1) and fails if any hazard section is missing.
- **Shadow safety**: row 1's code tasks touch `util/experiment_stack.bash`'s kill paths. No local attempt, probe or
  gate run may execute the launcher's teardown or any test that signals outside the `bwrap` sandbox described in item 1
  of `HANDOFF_2026-12-14_lmu-followups-residue-ml2967-ml2968-harcot36-landed-ml2763-next.md`. Task 8 (docs) needs no
  signaling, which is why it is the O2 candidate.
- **Event subscriptions do not work for pcalnon repos**: Amp's GitHub App has a pending permission request, so
  `create_github_subscription` refuses. Watch CI with `util/safe_merge.py`, which also arms auto-merge.
- **The PR route that worked for #2981**: `/opt/miniforge3/bin/pre-commit run --files …`; the American-spelling check
  `util/ad-hoc/2026-11-30_flood4_s19_gb_spelling_check.py --dict
  <primary>/tmp/lmu-followups-20261204/s-rustling-wondering-treasure/codespell-2.4.1/dictionary_en-GB_to_en-US.txt
  BASE:NEW …` (it caught one British spelling in #2981); `util/ad-hoc/2026-10-24_sequence_safety_on_paths.py --list paths.txt
  --ci-tools juniper-ci-tools --base origin/main`; `util/ad-hoc/2026-10-05_codeql_python_prescreen.py <py files>`; the
  gate (`util/ad-hoc/2026-11-30_pre_push_gate_payload.py` with the changes **unstaged**, else it counts 0 added lines,
  then `util/ad-hoc/2026-11-15_pre_push_gate_run.bash`), accepting the three `main`-resident findings
  (`9804369ff5`, `b6121351f4`, `617fbd3a74`) after a masked read; `util/open_signed_pr.py`; a blob check; then
  `python3 -u util/safe_merge.py --pr N --repo juniper-ml --execute`.
- **Run the whole suite locally before the PR** (`python3 util/run_tests.py unittest -q --clean-env`, about 5 minutes):
  CI's regression step stops at its first failing suite, so a CI failure hides every later one. #2981's one failure
  was `tests/test_thread_handoff_archive.py`, which requires every `HANDOFF_*` name in a top-level note to be archived.
  Three suites fail locally with or without any change, because `TMPDIR` sits inside the primary checkout:
  `tests/test_workflow_script_paths.py`, `tests/test_e2e_f037_render_census.py` and
  `tests/test_replay_redrive_stack_refusal.py`. They pass in CI.
- Repo gotchas carried from the predecessor: tests build subprocess environments with `tests.redacted_env.RedactedEnv`;
  moving a test helper trips the Sequence Safety symbol screen (`Allow-Symbol-Loss:` trailer); never `pkill -f` or `pgrep -f | kill` from an
  agent shell (this session's `pgrep -f` matched its own shell and killed it; kill by a PID read with `ps -o pid,args`); the worktree has no pre-commit hook; this host's local commits are not signed (`%G?` = `E`), so land
  work through `util/open_signed_pr.py`.

## Verification commands

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml && git fetch -q origin
gh pr view 2981 --repo pcalnon/juniper-ml --json state,mergeCommit -q '.state+" "+.mergeCommit.oid'
git show origin/main:notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md | sed -n 1,8p
# from a worktree at origin/main:
python3 -m unittest tests/test_orchestrator.py
export JUNIPER_ORCH_DB=tmp/verify.db && python3 util/orchestrator/cli.py arc add prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-14_lmu-followups-residue-ml2967-ml2968-harcot36-landed-ml2763-next.md --slug row1 \
  && python3 util/orchestrator/cli.py arc decompose row1 --file conf/orchestrator/decompositions/2026-12-14_lmu-followups-ml2763.yaml \
  && python3 util/orchestrator/cli.py task triage row1 && python3 util/orchestrator/cli.py status   # lead T3; routes T2 (shadow T1) x1, T3 x7, T4 x1
curl -s http://127.0.0.1:11434/api/version
```

## Changed

- juniper-ml#2981: `util/orchestrator/__init__.py`, `util/orchestrator/cli.py`, `util/orchestrator/config.py`,
  `util/orchestrator/db.py`, `util/orchestrator/triage.py`, `conf/orchestrator/tiers.yaml`,
  `conf/orchestrator/triage.yaml`, `conf/orchestrator/gates.yaml`,
  `conf/orchestrator/decompositions/2026-12-14_lmu-followups-ml2763.yaml`, `tests/test_orchestrator.py` (all new);
  `notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md` (0.2.0: Status, §9.1,
  §11 questions 6 and 8), `docs/REFERENCE.md` (0.6.116, both stamps), `.github/workflows/ci.yml`, `CHANGELOG.md`.
- This handoff's PR: this file.

## Git state at handoff

- The primary checkout `juniper-ml/` is on `cursor/technical-documentation-upkeep-refused-result` with other sessions'
  uncommitted changes (`.amp/settings.json`, the handoff list, a paper, a prompt). Leave them alone.
- This arc's worktrees under `Juniper/worktrees/`: `juniper-ml--feature--ollama-local-llm--20261215-1801--c12120c8`,
  `juniper-ml--feature--host-state-gates-linux--20261216-0906--04ad54da`,
  `juniper-ml--feature--orchestrator-design--20261216-0922--04ad54da` and
  `juniper-ml--feature--orchestrator-o1--20261217-0838--0c29d5c9` (its `tmp/o1/` holds the PR body, commit message,
  gate payload, the `safe_merge.py` log and the scratch mutation script). All their branches are merged. Removing them
  and the merged remote branches needs the Overtoad's approval; check each `tmp/` under the retention rule first.

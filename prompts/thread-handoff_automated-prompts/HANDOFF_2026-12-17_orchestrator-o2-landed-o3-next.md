# Orchestrator: phase O2 landed (sandboxes, context packs, gates P3 to P7, local attempts, the probe); phase O3 next

Continue the local-LLM orchestrator work arc with phase O3 of
`notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md` ("the orchestrator plan").
**Merge approval** for this work arc was granted by the Overtoad. Cut no release.

**Written**: 2026-12-17 by Amp thread `T-01a285fe-4360-74ef-b3fc-6b3f84ff5ec3`
(<https://ampcode.com/threads/T-01a285fe-4360-74ef-b3fc-6b3f84ff5ec3>), on yamaguchi. It continued
`HANDOFF_2026-12-17_orchestrator-o1-landed-o2-next.md` ("the predecessor"). Every `HANDOFF_*` file named here is in
`prompts/thread-handoff_automated-prompts/`.

## Status

| Item | PR | State |
| --- | --- | --- |
| O0 design | juniper-ml#2980 | MERGED |
| O0 approval: the eight questions of the orchestrator plan's §11 | none | **the Overtoad's**; still unanswered |
| O1: state database, config, five-dimension triage | juniper-ml#2981 | MERGED |
| O2: `sandbox.py`, `context_pack.py`, `gates.py`, `local_attempt.py`, `probe.py`, CLI `attempt` / `probe` | juniper-ml#2983 | MERGED 2026-12-17 (`11367f40`; a second commit, `94a6e991`, cleared a CodeQL review thread) |
| O3: `handoff.py`, `cloud_dispatch.py`, the agent persona | none | **next** |

## What O2 delivered (the orchestrator plan's §9.2 has the detail)

- `python3 util/orchestrator/cli.py attempt ARC SEQ --model M [--base REV] [--keep]` and `probe ARC SEQ [--model M ...]`.
  Both refuse a task under a hard exclusion. Results: the primary checkout's `tmp/orchestrator/attempts/<id>/` (pack,
  reply, diff, gate logs, `result.json`) and the `attempts` / `probes` tables (schema version 2).
- **Sandboxes are `git clone --shared`, not linked worktrees.** In a linked worktree the plan's
  `git remote set-url --push origin DISABLED` writes the shared config and disables pushing from the primary checkout
  too (measured). Gate commands run under `bwrap --unshare-all` with only PATH, HOME, LANG and TMPDIR.
- The runner environment `~/.local/share/juniper/orchestrator/runner` (Python 3.14 venv: diff-cover 12.0.0, coverage
  7.13.5, pre-commit 4.5.1, PyYAML 6.0.3) supplies P3 and P5; `JUNIPER_ORCH_RUNNER` overrides it.
- The live database `~/.local/state/juniper/orchestrator/state.db` now exists: arc `row1`, nine tasks triaged, eight
  attempts and two probes on task 8.

## Findings O3 must respect

- **No local model has produced a valid change yet.** Probe 2 (the fixed parser) read difficulty 3 on task 8: the 7B
  and 8B models' SEARCH text did not match `docs/REFERENCE.md` (1.6 MB), and `gpt-oss:20b` spent its 4,096 output
  tokens reasoning and returned an empty reply in both probes. Before probing `gpt-oss:20b` again, raise its output
  budget (`OUTPUT_TOKENS` in `local_attempt.py`) or lower its reasoning effort, and record which in §9.2.
- Probe 1's single "pass" was false: an unclosed edit block swallowed the next block's markers, and pre-commit's
  `check-merge-conflict` only looks during a merge. The parser and P3 now refuse both; tests pin them.
- Task 8's committed check was markdownlint, which fails `docs/REFERENCE.md` on `main` and which the project does not
  run on `docs/` or `CHANGELOG.md`. It is now the markdown structure screen plus `juniper-check-doc-links`.
- Shadow data for certification (O5) needs tasks over small files; row 1 offers only task 8.
- **CodeQL review threads block the merge even with every check green.** #2983's first head drew an
  "unnecessary lambda" thread; `util/safe_merge.py` disarmed auto-merge and refused. A follow-up commit on an open
  PR goes through `util/push_signed_commit.py --expected-head <sha>` (`open_signed_pr.py` refuses an existing branch).

## What the next session does

1. Verify the state (commands below).
2. If the Overtoad has answered §11, record the answers in §11 and its Status line, and move changed values into
   `conf/orchestrator/*.yaml` with a test. §11 question 7 (run row 1 for real in O3) decides step 3's scope.
3. Build O3 (§9 row O3; design in §5.1, §5.3, §7.1, §7.2) under `util/orchestrator/` in a worktree, one signed PR, with
   tests wired into `.github/workflows/ci.yml` and `docs/REFERENCE.md` (suite list, Test Suite and Utility Script
   Reference entries, both version stamps, a Version History row), §9.3 of the plan, and a CHANGELOG entry. Done when a
   generated full handoff passes `prompts/agent_templates/RUBRIC.md` and launches a real Opus session on row 1, and a
   follow-up reaches the same session. Launching a real cloud session spends usage limits: confirm with the Overtoad
   before the first launch if §11 question 4 (cloud budgets) is still open.
4. Merge under the arc's approval once CI is green; then stop at the O3/O4 boundary with a new handoff.

## Verification commands

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml && git fetch -q origin
gh pr view 2983 --repo pcalnon/juniper-ml --json state,mergeCommit -q '.state+" "+.mergeCommit.oid'
git show origin/main:notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md | sed -n 1,8p
# from a worktree at origin/main:
python3 -m unittest tests/test_orchestrator.py          # 41 tests; the diff-cover and bwrap tests run on yamaguchi
python3 util/orchestrator/cli.py status                  # row1: lead T3, routes T2 (shadow T1) x1, T3 x7, T4 x1
sqlite3 ~/.local/state/juniper/orchestrator/state.db 'SELECT id, model, state FROM attempts'
ls /home/pcalnon/Development/python/Juniper/worktrees | grep -c '^sandbox--'   # 0
curl -s http://127.0.0.1:11434/api/version
```

## Facts carried from the predecessor (still true)

- The PR route: `/opt/miniforge3/bin/pre-commit run --files …`; the American-spelling check
  (`util/ad-hoc/2026-11-30_flood4_s19_gb_spelling_check.py --dict
  <primary>/tmp/lmu-followups-20261204/s-rustling-wondering-treasure/codespell-2.4.1/dictionary_en-GB_to_en-US.txt`,
  arguments `BASE_FILE:NEW_FILE` per file, not a directory); `util/ad-hoc/2026-10-24_sequence_safety_on_paths.py`;
  `util/ad-hoc/2026-10-05_codeql_python_prescreen.py`; the gate (payload with the changes unstaged, then
  `util/ad-hoc/2026-11-15_pre_push_gate_run.bash`). The three `main`-resident findings (`9804369ff5`, `b6121351f4`,
  `617fbd3a74`) carry line numbers in their keys: when a PR adds lines above one, write a fresh accept file with the
  new line after confirming the line is byte-identical to `main`'s. Then `util/open_signed_pr.py`, a blob check, and
  `python3 -u util/safe_merge.py --pr N --repo juniper-ml --execute`.
- Run the whole suite locally first (`python3 util/run_tests.py unittest -q --clean-env`, about 7.5 minutes). Three
  suites fail locally on every run and pass in CI: `tests/test_workflow_script_paths.py`,
  `tests/test_e2e_f037_render_census.py`, `tests/test_replay_redrive_stack_refusal.py`.
- A line that names the system temp directory as searched-for text needs `# tmp-path-literal: allow` (gate G-TMP).
- Event subscriptions do not work for pcalnon repos; watch CI with `util/safe_merge.py`. Never `pkill -f`. This
  host's local commits are unsigned; land work through `util/open_signed_pr.py`.

## Changed

- juniper-ml#2983: `util/orchestrator/sandbox.py`, `context_pack.py`, `gates.py`, `local_attempt.py`, `probe.py` (new);
  `util/orchestrator/__init__.py`, `cli.py`, `config.py`, `db.py`, `conf/orchestrator/gates.yaml`,
  `conf/orchestrator/decompositions/2026-12-14_lmu-followups-ml2763.yaml`, `tests/test_orchestrator.py`,
  `notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md` (0.3.0: Status, §9.2),
  `docs/REFERENCE.md` (0.6.117, both stamps), `.github/workflows/ci.yml`, `CHANGELOG.md`.
- Outside the repository: the runner venv `~/.local/share/juniper/orchestrator/runner` and the live database.
- This handoff's PR: this file.

## Git state at handoff

- The primary checkout `juniper-ml/` holds other sessions' uncommitted changes. Leave them alone.
- This arc's worktrees under `Juniper/worktrees/`: the four the predecessor lists, plus
  `juniper-ml--feature--orchestrator-o2--20261217-1555--84be1b7a` (its `tmp/o2/` holds the PR body, commit message,
  gate payload and accept file, the probe and suite logs, and the `safe_merge.py` log). Removing worktrees and merged
  remote branches needs the Overtoad's approval; check each `tmp/` under the retention rule first.

# Orchestrator: phase O3 landed (handoffs, cloud dispatch, follow-ups, the persona); the first real launch and O4 next

Continue the local-LLM orchestrator work arc of
`notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md` ("the orchestrator plan"):
first O3's real cloud launch on row 1, once the Overtoad says go, then phase O4. **Merge approval** for this work arc
was granted by the Overtoad. Cut no release.

**Written**: 2026-12-18 by Amp thread `T-01a28a8e-f94d-70c6-afe8-967a6fcdf92c`
(<https://ampcode.com/threads/T-01a28a8e-f94d-70c6-afe8-967a6fcdf92c>), on yamaguchi. It continued
`HANDOFF_2026-12-17_orchestrator-o2-landed-o3-next.md` ("the predecessor"). Every `HANDOFF_*` file named here is in
`prompts/thread-handoff_automated-prompts/`.

## Status

| Item | PR | State |
| --- | --- | --- |
| O0 approval: the eight questions of the orchestrator plan's §11 | none | **the Overtoad's**; still unanswered |
| O1, O2 | juniper-ml#2981, #2983 | MERGED |
| O3: `handoff.py`, `cloud_dispatch.py`, CLI `dispatch` / `follow-up` / `report` / `decision` / `session`, `.claude/agents/orchestrator.md` | juniper-ml#3006 | MERGED 2026-12-18 21:16Z as `0c16446d` (squash), under the arc's approval |
| O3's first real Opus launch on row 1 | none | **waits for the Overtoad's go** (it spends cloud usage; §11 question 4 is open) |
| O4: worker and watchdog services, metrics | none | after the launch |

## What O3 delivered (the orchestrator plan's §9.3 has the detail)

- `dispatch ARC [--seq N] [--dry-run]`: worktree on `feature/orch-<arc>-<task>`, a full handoff from the database that
  must pass the rubric's mechanical checks, a headless launch through `scripts/wake_the_claude.bash`. Handoff, launcher
  log and session file: the primary checkout's `tmp/orchestrator/sessions/<uuid>/`. `follow-up SESSION` resumes the same
  Claude Code session with only what changed. Every CLI command in a handoff passes `--db`.
- Row 1's lead handoff passed an independent prompt-validator review on the third round. The record is
  `tmp/o3/validation.md` in the O3 worktree (below).
- Row 1's decomposition (`conf/orchestrator/decompositions/2026-12-14_lmu-followups-ml2763.yaml`) was revised: task 2
  owns S-Q1's setsid launch change, tasks 2 to 4 are `judged_by: 5`, ml#2763's acceptance is in tasks 4 and 5, and the
  checks of tasks 5 and 6 are the full bwrap command.
- **The live database is still at schema version 2 with the old row 1 tasks.** The O3 code migrates it on first connect.

## What the next session does

1. Verify the state (commands below): `origin/main` contains `0c16446d`, #3006's merge.
2. If the Overtoad has answered §11, record the answers in §11 and its Status line, and move changed values into
   `conf/orchestrator/*.yaml` with a test (question 4 sets `gates.yaml`'s `cloud` caps).
3. With the Overtoad's go for the first launch, from a juniper-ml worktree at `origin/main`:
   `python3 util/ad-hoc/2026-12-18_orchestrator_row1_sync.py` (migrates and syncs the live arc; idempotent), then
   `python3 util/orchestrator/cli.py dispatch row1 --dry-run`, read the handoff, then `dispatch row1` (add
   `--skip-permissions` only if the Overtoad wants the headless session to run without permission prompts; without it a
   `--print` session cannot run tools that need approval; a `follow-up` needs its own `--skip-permissions`, since it
   does not inherit the dispatch's), then a `follow-up` once it exits. Record the result in a new
   §9.4 or as an addendum to §9.3.
4. Build O4 (§9 row O4; §7.5) in a new worktree as one signed PR, wired as O1 to O3 were. O4's worker runs a task's
   check itself before it accepts a `done` report (today `report --state done` self-certifies; §9.3), then stop at the O4/O5 boundary
   with a new handoff. O4's systemd user services need §11 question 5 answered first.

## Verification commands

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml && git fetch -q origin
gh pr view 3006 --repo pcalnon/juniper-ml --json state,mergeCommit -q '.state+" "+.mergeCommit.oid'
git show origin/main:notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md | sed -n 4,7p
# from a worktree at origin/main:
python3 -m unittest tests/test_orchestrator.py          # 49 tests
sqlite3 ~/.local/state/juniper/orchestrator/state.db 'PRAGMA user_version'   # 2 until the sync script runs, then 3
gh pr list --repo pcalnon/juniper-ml --state open --search orchestrator
```

## Findings to respect

- **Sixteen open PRs from other sessions harden O2** (juniper-ml#2986 to #3005: sandbox git containment, gate and dispatch
  test pins, REFERENCE notes). They touch `util/orchestrator/`, `tests/test_orchestrator.py` and `docs/REFERENCE.md`, so
  whichever lands after #3006 needs a rebase. They are not this arc's; leave them to their sessions.
- Run tests with `TMPDIR` at the **primary** checkout's `tmp/`. With `TMPDIR` inside a worktree's `tmp/`, four suites fail
  locally (`test_cleanup_open_remove_stale_worktrees`, `test_editable_install_drift_check`, `test_resident_gap_triage`,
  `test_resident_gap_scan`) and pass under the primary's; the predecessor's three local-only failures stand.
- The three `main`-resident gate findings moved: `CHANGELOG.md` line 2238 became 2250 with O3's entry; the accept file
  is `tmp/o3/payload/accept.files.txt`.
- **The CI runner has no `Juniper/AGENTS.md`**: the parent of the checkout is not the ecosystem root there. #3006's first
  run failed Regression Tests on all three Pythons because `dispatch` cited `<primary.parent>/AGENTS.md` and R3.4a checks
  that path exists. The fix (`56fc17b4`) cites the `juniper` argument's `AGENTS.md`, which the test points at a fixture.
  Any test that builds a handoff must use a fixture root, never `REPO.parent`. `tmp/o3/ci-sim` (a `git archive` of the
  branch, `git init`-ed outside the ecosystem layout) reproduced the failure locally.
- **A real launch runs `util/ad-hoc/2026-12-18_orchestrator_row1_sync.py` first.** Without it the live database keeps
  schema version 2 and row 1's old tasks, and `dispatch row1` would hand out the pre-revision decomposition.
- The predecessor's PR route and its facts (event subscriptions do not work for pcalnon repos; never `pkill -f`; land
  work through `util/open_signed_pr.py`) still hold. `pgrep -f` in a wait loop matches the loop itself.

## Changed

- juniper-ml#3006: `util/orchestrator/handoff.py`, `cloud_dispatch.py`, `.claude/agents/orchestrator.md`,
  `util/ad-hoc/2026-12-18_orchestrator_row1_sync.py` (new); `util/orchestrator/__init__.py`, `cli.py`, `config.py`,
  `db.py`, `conf/orchestrator/gates.yaml`, `conf/orchestrator/decompositions/2026-12-14_lmu-followups-ml2763.yaml`,
  `tests/test_orchestrator.py`, `.github/workflows/ci.yml`, `docs/REFERENCE.md` (0.6.118, both stamps), `CHANGELOG.md`,
  `notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md` (0.4.0: Status, §9.3).
- #3006's two follow-up commits: `56fc17b4` (the CI fix above) and `1f80f695`, which answered the automated review's eight
  threads. Arc slugs must match `[A-Za-z0-9][A-Za-z0-9._-]*` and handoff commands quote their paths; `decision add`
  records only `waiting` (granting is the operator's `decision set`); a follow-up passes `--skip-permissions` only when
  its own invocation does; relayed notes and decision texts are quoted as data. The session's inherited environment, its
  linked worktree and the bwrap check's scope stay by design (replies on the PR). A self-certified `done` is O4's to
  close (the orchestrator plan's §9.3).
- This handoff's PR: this file.

## Git state at handoff

- The primary checkout `juniper-ml/` holds other sessions' uncommitted changes and is behind `origin/main`. Leave it.
- This arc's worktrees under `Juniper/worktrees/`: the predecessor's five, plus
  `juniper-ml--feature--orchestrator-o3--20261218-1312--8a3007b5` (its `tmp/o3/` holds the PR body, commit message,
  gate payload and logs, the suite log, `safe_merge.log`, `validation.md`, the synced copy database `row1-copy.db` and
  the round-3 handoff under `results/`). Removing worktrees and merged branches needs the Overtoad's approval; check
  each `tmp/` under the retention rule first.

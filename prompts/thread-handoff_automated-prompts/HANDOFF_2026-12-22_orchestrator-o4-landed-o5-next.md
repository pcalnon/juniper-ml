# Orchestrator: O4 landed and met its done-when (48 hours under the watchdog); phase O5 next

Continue the local-LLM orchestrator work arc of
`notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md` ("the orchestrator plan")
with phase O5. **Merge approval** for this work arc was granted by the Overtoad. Cut no release.

**Written**: 2026-12-22 by Amp thread `T-01a2932d-9d37-7357-8a45-bf97f172b2a5`
(<https://ampcode.com/threads/T-01a2932d-9d37-7357-8a45-bf97f172b2a5>), on yamaguchi. It continued
`HANDOFF_2026-12-19_orchestrator-first-launch-landed-o4-next.md` ("the predecessor"). Every `HANDOFF_*` file named
here is in `prompts/thread-handoff_automated-prompts/`.

## Status

| Item | PR | State |
| --- | --- | --- |
| O3's done-when, a follow-up reaching a real session | none | DONE 2026-12-20: arc `o3-followup-check`, session 5 (orchestrator plan §9.3, "The first real follow-up"); arc closed |
| O4: the queue, the serial worker, the watchdog, metrics | juniper-ml#3028 | MERGED 2026-12-20 as `7a8838721` |
| The first deploy's migration race | juniper-ml#3029 | MERGED 2026-12-20 as `c97e74fcf`; the 48-hour run ran this commit |
| O4's done-when: 48 hours, no stuck lease, no orphaned sandbox | none | **MET** 2026-12-20 13:23 UTC to 2026-12-22 14:00 UTC (the orchestrator plan §9.4, "The 48-hour run") |
| The deployed copy's `.deployed-from`, `SuccessExitStatus=143`, §9.4's result, this handoff | this handoff's PR | merged and deployed by the session that wrote this handoff; verify below |
| Row 1 (arc `row1`) | juniper-ml#3013 | closed 2026-12-20; **decision 4 (cutting a release) still waits for the Overtoad** |
| O5: local self-checking, then shadow mode across rows 1, 10, 17, 11, 22 | none | **next** |

## What the next session does

1. Verify the state (commands below): the services active, the live database at schema version 4,
   `~/.local/share/juniper/orchestrator/app/current` at this handoff's merge commit with a `.deployed-from` naming the
   primary checkout, and the latest watchdog pass clean.
2. Build O5's first half (the orchestrator plan §9 row O5 and §11.3 item 2) in a new worktree as one signed PR, wired as
   O1 to O4 were (tests in `tests/test_orchestrator.py`, `docs/REFERENCE.md` with **both** version stamps,
   `CHANGELOG.md`, a §9.5 in the plan): a failed local attempt's result goes back to the same model for up to
   `retry.max_local_attempts` rounds (`conf/orchestrator/gates.yaml`), in the same sandbox, before the attempt is
   recorded. **Include a malformed reply**, not only a failed gate: all 15 local runs of the 48-hour run were malformed
   (the SEARCH text quoted the context pack's `...` and line numbers, or there were no edit blocks), so a loop that
   feeds back only gate logs P3 to P7 would never run.
3. Then measure shadow mode with self-checking on, across rows 1, 10, 17, 11 and 22 of the latest handoff list,
   queued through `juniper-orch queue add` so the worker runs them; certification needs data for at least two
   categories, and the go or no-go per model and category is the Overtoad's.
4. Stop at the O5/O6 boundary with a new handoff.

## Verification commands

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml && git fetch -q origin
systemctl --user is-active juniper-orch-worker.service juniper-orch-watchdog.timer     # active, active
sqlite3 ~/.local/state/juniper/orchestrator/state.db 'PRAGMA user_version'              # 4
readlink ~/.local/share/juniper/orchestrator/app/current; cat ~/.local/share/juniper/orchestrator/app/current/.deployed-from
P=~/.local/share/juniper/orchestrator
env -u ANTHROPIC_API_KEY $P/runner/bin/python $P/app/current/util/orchestrator/cli.py status   # 0 alerts; decision 4 waiting
# from a worktree at origin/main, with TMPDIR at the primary's tmp/:
python3 -m unittest tests.test_orchestrator
```

## Findings to respect

- **The services run a copy, not a checkout.** Redeploy after every merge that touches `util/orchestrator/`,
  `util/local_llm/`, `conf/orchestrator/` or the units: `env -u ANTHROPIC_API_KEY bash util/orchestrator/deploy_services.bash`
  from a checkout of `origin/main`. It restarts the worker, which puts its current job back in the queue.
- **The deployed CLI now works for `queue add`** (and `attempt`, `probe`, `dispatch`) through `.deployed-from`. Until
  this handoff's PR, the run's jobs had to be queued from a worktree's CLI with `--db`.
- **`--base` for row 1's task 8 is `84be1b7a8`**, which predates row 1's work; a later base already holds the answer.
- **The local models fail row 1's task 8 every time** (probes: difficulty 3, "no model got partway"; 7 of 8 malformed on
  2026-12-17, 15 of 15 in the run). That is certification data, not a worker fault.
- **`docs/REFERENCE.md` moves fast**: it went 0.6.127 to 0.6.133 on `main` during the run, and this handoff's PR
  rebased onto 0.6.133, took 0.6.134, lost it to juniper-ml#3064 and became 0.6.135. Rebase or update-branch before stamping, and stamp both places.
- The predecessor's findings still hold: launches run with `env -u ANTHROPIC_API_KEY` and `--skip-permissions` (both
  granted), `~/.bashrc` stays as it is, tests run with `TMPDIR` at the **primary** checkout's `tmp/`, event
  subscriptions do not work for pcalnon repos (use `gh pr checks`), and never `pkill -f`.

## Changed

- juniper-ml#3028 (O4): `util/orchestrator/{worker,watchdog}.py`, `util/orchestrator/deploy_services.bash`,
  `conf/orchestrator/services.yaml`, `util/systemd/juniper-orch-{worker.service,watchdog.service,watchdog.timer}`,
  `util/orchestrator/{cli,cloud_dispatch,config,db,handoff,local_attempt}.py`, `conf/orchestrator/gates.yaml`,
  `tests/test_orchestrator.py`, `.claude/agents/orchestrator.md`, `.github/workflows/ci.yml`,
  `conf/python_versions.yaml`, `docs/REFERENCE.md` (0.6.126), `CHANGELOG.md`, the orchestrator plan (0.7.0).
- juniper-ml#3029: `util/orchestrator/db.py`, `tests/test_orchestrator.py`, `CHANGELOG.md`.
- This handoff's PR: `util/orchestrator/{config,cli,cloud_dispatch}.py`, `util/orchestrator/deploy_services.bash`,
  `util/systemd/juniper-orch-worker.service`, `tests/test_orchestrator.py`, `docs/REFERENCE.md` (0.6.135),
  `CHANGELOG.md`, the orchestrator plan (0.8.0: Status, §9.4 "The 48-hour run") and this handoff.

## Git state at handoff

- The primary checkout `juniper-ml/` is on another session's branch with its changes. Leave it.
- This arc's worktrees under `Juniper/worktrees/`, all merged or done, waiting for the Overtoad's approval to remove:
  `juniper-ml--feature--orchestrator-o4--20261220-0520--f75357dd` (#3028, branch `feature/orchestrator-o4`),
  `juniper-ml--fix--orchestrator-migrate-lock--20261220-0655--7a883872` (#3029, branch `fix/orchestrator-migrate-lock`),
  `juniper-ml--feature--orchestrator-o4-result--20261220-1505--923e491c` (this handoff's PR, branch
  `feature/orchestrator-o4-result`) and `juniper-ml--feature--orch-o3-followup-check-t1--20261220-0524--f75357dd`
  (session 5's worktree), plus the predecessor's. Check each `tmp/` under the retention rule first.
- The primary's `tmp/` holds this arc's scratch: `orch-o4-*` (PR bodies, CI logs, the scratch database
  `orch-o4-scratch.db`, `orch-o4-app-check/`), `orch-migrate-lock-pr-body.md`, `orch-3029-watch.log`,
  `orch-batch3-watch.log`, and `orchestrator/attempts/21` to `35` (the run's local attempts).

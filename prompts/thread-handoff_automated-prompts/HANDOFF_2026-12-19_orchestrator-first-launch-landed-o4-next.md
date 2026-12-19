# Orchestrator: §11 answered, the first real launch done (row 1's task 8); phase O4 next

Continue the local-LLM orchestrator work arc of
`notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md` ("the orchestrator plan")
with phase O4. Row 1's arc is complete: juniper-ml#3013 merged on 2026-12-19. **Merge approval** for this work arc was granted by the
Overtoad. Cut no release.

**Written**: 2026-12-19 by Amp thread `T-01a28c8c-9adf-71b2-b4a1-b910a0a776c5`
(<https://ampcode.com/threads/T-01a28c8c-9adf-71b2-b4a1-b910a0a776c5>), on yamaguchi. It continued
`HANDOFF_2026-12-18_orchestrator-o3-landed-first-launch-and-o4-next.md` ("the predecessor"). Every `HANDOFF_*` file named
here is in `prompts/thread-handoff_automated-prompts/`.

## Status

| Item | PR | State |
| --- | --- | --- |
| O0: the Overtoad's answers to the orchestrator plan's §11 | juniper-ml#3012 | MERGED 2026-12-19 as `cb4344a9`; §11.1 holds the answers, §11.3 how each applies |
| §11 question 8: T1 also needs complexity at most 2 | juniper-ml#3012 | MERGED (`conf/orchestrator/triage.yaml` `tiers.T1.max_complexity`) |
| O3's first real cloud launch | none | DONE 2026-12-19: row 1's task 8, commit `d4c76e68`, now on juniper-ml#3013's branch |
| The launch findings (§9.3) and `setsid` in row 1's task 5 and 6 checks | juniper-ml#3015 | this handoff's PR; builds on #3010 |
| juniper-ml#3010 (row 1's checks in the `--unshare-all --clearenv` form) | juniper-ml#3010 | MERGED 2026-12-19 |
| Row 1 itself, juniper-ml#2763 | juniper-ml#3013 | MERGED 2026-12-19 15:00:58Z as `d5449279` by Amp thread `T-01a28e46-b930-77a6-8192-cd877cf6b115`; ml#2763 closed; tasks 1 to 9 `done` in the database |
| O3's done-when, a follow-up reaching a real session | none | **not yet run**; do it early in O4 (below) |
| O4: the worker and watchdog services, metrics | none | **next** |

## What the next session does

1. Verify the state (commands below): #3012, #3013 and #3015 merged, and the live database at schema version 3. Row 1's arc still reads `open`, because the CLI has no command to close an arc; add one in O4.
2. Run O3's missing half: send a real follow-up through `juniper-orch follow-up` to a real session. Session 3 is
   closed, so dispatch a small task first, or reopen the question with the Overtoad. Launch with
   `env -u ANTHROPIC_API_KEY` (next section) and `--skip-permissions`, both granted for this arc's launches.
3. Build O4 (the orchestrator plan's §9 row O4, §7.4 and §7.5) in a new worktree as one signed PR, wired as O1 to O3
   were (tests in `tests/test_orchestrator.py` and `.github/workflows/ci.yml`, `docs/REFERENCE.md` with **both**
   version stamps, `CHANGELOG.md`, §9.4 of the plan):
   - the `queue` table with leases (§7.4), and the serial local worker as the systemd **user** service
     `juniper-orch-worker.service` (§11 question 5: approved as needed), checking free VRAM before each task;
   - `juniper-orch-watchdog.timer` every 5 minutes (§7.5), and the Prometheus textfile;
   - the worker runs a task's check itself before it accepts `done` (today `report --state done` self-certifies);
   - §9.3's findings for O4: check a launched `claude` is still alive a few seconds later and fail the session from
     the launcher log; drop `ANTHROPIC_API_KEY` from the launch environment unless config asks for it; quote the
     latest note of each finished prerequisite task in a full handoff; a session of kind `external` for work done
     outside the orchestrator.
4. Run the worker for O4's done-when (48 hours under the watchdog, no stuck lease, no orphaned sandbox), record the
   result in §9.4, and stop at the O4/O5 boundary with a new handoff.

## Verification commands

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml && git fetch -q origin
for n in 3012 3013 3015; do gh pr view $n --repo pcalnon/juniper-ml --json state,mergeCommit -q '"'$n' "+.state+" "+(.mergeCommit.oid//"")'; done
sqlite3 ~/.local/state/juniper/orchestrator/state.db 'PRAGMA user_version'                      # 3
# from a worktree at origin/main, with TMPDIR at the primary's tmp/:
python3 util/orchestrator/cli.py status --arc row1          # tasks 1 to 9 done
python3 -m unittest tests/test_orchestrator.py
```

## Findings to respect

- **`~/.bashrc` line 157 exports `ANTHROPIC_API_KEY`**, whose API account was out of credit on 2026-12-19. Claude
  Code uses it ahead of the claude.ai login, so a launch inherits it and dies at once with "Credit balance is too
  low", while `dispatch` still records `sent`. The Overtoad granted unsetting it per launch (`env -u
  ANTHROPIC_API_KEY python3 util/orchestrator/cli.py dispatch ...`); `.bashrc` stays as it is.
- **A dispatched worktree has no `.claude/settings.local.json`** (ignored; it lives only in the primary checkout), so a
  headless session without `--skip-permissions` is refused every shell command and edit.
- **The live database's rows for row 1**: session 1 is a dry run that the operator used to record tasks 1 to 7
  (attempts 9 to 15) and task 9 (attempt 18), because the CLI has no session for outside work; session 2 is the dead launch (closed); session 3
  wrote task 8 (closed). Decision 5 is the Overtoad's gone-leader ruling (Option 1), and decision 6 is task 8's
  delivery (commit locally, no push, no PR). The pre-sync database is saved at the primary's
  `tmp/orch-row1-launch-prep/state-live-before-sync-20261219T0644.db`.
- **`docs/REFERENCE.md` carries its version twice**, at the top and in the footer. #3012 moved only the top; move both.
- **A branch cut before a `docs/REFERENCE.md` bump conflicts on the stamps.** Bring `main` in with GitHub's
  update-branch (a signed merge commit) before stamping.
- **Commits a Claude session signs show `N` locally** (its key is not in the local keyring) while GitHub verifies
  them: check `gh api repos/pcalnon/juniper-ml/commits/<sha> -q .commit.verification` before calling one unsigned.
- Event subscriptions do not work for pcalnon repos: check CI with `gh pr checks`. Never `pkill -f`.
- The predecessor's findings still hold: run tests with `TMPDIR` at the **primary** checkout's `tmp/`; a test that
  builds a handoff uses a fixture root, never `REPO.parent`.

## Changed

- juniper-ml#3012: `notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md`
  (0.5.0), `conf/orchestrator/triage.yaml`, `conf/orchestrator/gates.yaml`, `util/orchestrator/config.py`,
  `util/orchestrator/triage.py`, `tests/test_orchestrator.py`, `docs/REFERENCE.md` (0.6.119, top stamp only),
  `CHANGELOG.md`.
- juniper-ml#3013 (task 8's commit `d4c76e68`, by orchestrator session 3): `docs/REFERENCE.md` (0.6.120, both stamps),
  `CHANGELOG.md`.
- juniper-ml#3015: the orchestrator plan (0.6.0: Status, §9.3 "The first real launch"),
  `conf/orchestrator/decompositions/2026-12-14_lmu-followups-ml2763.yaml` (tasks 5 and 6's checks under `setsid`),
  and this handoff.

## Git state at handoff

- The primary checkout `juniper-ml/` is on another session's branch with its changes. Leave it.
- This arc's worktrees under `Juniper/worktrees/`: the predecessor's five, plus
  `juniper-ml--task--open-question-resolution-and-new-topics--20261219-0611--3d18800c` (#3012, merged),
  `juniper-ml--orch-row1-sync--20261219-0644--cb4344a9` (detached at `cb4344a9`; the launches ran from it),
  `juniper-ml--feature--orch-row1-t8--20261219-0713--ff2d1b0f` (task 8's session) and
  `juniper-ml--docs--orchestrator-first-launch-findings--20261219-0725--0b5d4ca5` (#3015). Removing worktrees and
  merged branches needs the Overtoad's approval; check each `tmp/` under the retention rule first.
- The primary's `tmp/` holds this arc's scratch: `orch-row1-launch-prep/` (database copies), `orch-checks/` and
  `orch-checks.txt` (the check runs behind #3015), the PR bodies `orch-answers-pr-body.md` and
  `orch-launch-findings-pr-body.md`, and `orchestrator/sessions/` (each launch's handoff, log and session file).

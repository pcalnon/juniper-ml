# LMU follow-ups residue: ml#2763 landed (juniper-ml#3013); only the Overtoad's rows are left

juniper-ml#2763 is fixed, merged and closed. Every item this arc can do without the Overtoad is done. A session
continuing it first verifies the state (commands at the end), then does only what the Overtoad has decided since.
**Merge approval** for this work arc was granted by the Overtoad. **Cut no release** without the Overtoad's word.

**Written**: 2026-12-20 ~11:05Z (`date -u`) by Amp thread `T-01a28e46-b930-77a6-8192-cd877cf6b115`
(<https://ampcode.com/threads/T-01a28e46-b930-77a6-8192-cd877cf6b115>), on yamaguchi. It continued
`HANDOFF_2026-12-14_lmu-followups-residue-ml2967-ml2968-harcot36-landed-ml2763-next.md` ("the predecessor"), Remaining
work item 1. Every `HANDOFF_*` file named here is in `prompts/thread-handoff_automated-prompts/`.

- **Durable copy**: the primary's `tmp/lmu-followups-20261204/s-amp-T-01a28e46/`, with a `SHA256SUMS` manifest (37
  files) that `sha256sum -c` passes. Its `README.md` lists the contents: the ruling, `pr3013/` (PR body as first written
  and as merged, the three commit messages, the path list, `sbx.bash`), `pr3013/evidence/` (every suite, mutation,
  census, `s8`, pre-commit, gate and `safe_merge.py` log) and `pr3013/s8/` (the probe copy that ran against the change).
- **Rulings.** New: **T-Q1** (the gone-leader case S-Q1 left open), in the durable copy's
  `rulings/2026-12-19_owner_rulings.md`: Option 1, signal a group only through a verified leader; otherwise signal
  nothing, list the service under `not_stopped`, exit 1. Unchanged: R-Q1 to R-Q4 in the primary's
  `tmp/lmu-followups-20261204/s-rustling-frolicking-wren/s-rustling/rulings/2026-12-12_owner_rulings.md` (one PR per
  issue; releases wait for the Overtoad; leave ml#2831, ml#2945 and rec#248 alone), and S-Q1 and S-Q2 in the primary's
  `tmp/lmu-followups-20261204/s-peaceful-meandering-charm/rulings/2026-12-13_owner_rulings.md`.

## Status

| Item | PR | State |
|---|---|---|
| ml#2763: each service in its own process group; teardown signals only a verified leader's group (S-Q1, T-Q1) | juniper-ml#3013 | MERGED 2026-12-19 15:00:58Z (`d5449279`, squash, GitHub-verified); ml#2763 closed |
| Row 1 of the orchestrator (`conf/orchestrator/decompositions/2026-12-14_lmu-followups-ml2763.yaml`) | same | all 9 tasks `done` in `~/.local/state/juniper/orchestrator/state.db` (schema 3) |
| Releases: model (rec#271), client MINOR 0.4.0 (rec#270), app (rec#269's README) | none | **the Overtoad's**; PyPI still serves app 0.9.0, model 0.8.0, client 0.3.1 (re-probed 2026-12-20) |
| `JuniperData` to juniper-data 0.18.0+ (a real `feature_set: log_return_range` run) | none | **the Overtoad's**; Part C of juniper-harcot's `notes/JUNIPER_2026-11-10_JUNIPER-HARCOT_PHASE-1-STUDY-DEFINITION-PLAN-AND-STATUS.md` |
| ml#2831, ml#2945, rec#248 | none | OPEN; left alone under R-Q1 |

## What juniper-ml#3013 did (`util/experiment_stack.bash` on `main`)

- **Launch.** Each leg (data, cascor, recurrence, each Grafana relay) is `( cd … && exec setsid nohup <server> … ) >log
  2>&1 &`, so `$!` is the server and the leader of its own session and group. `record_group_leader` (`:711`) writes
  `<svc>.leader.pid` and `.leader.start` before the health gate; `verify_group_leader` (`:718`, through
  `leads_own_group` `:698`) fails the leg after the gate unless that pid still leads its group with that start time
  (`setsid` forks when job control is on). A relay polls 5 s and writes `relays/<svc>.group`. `<svc>.pid` still holds
  the listener (F-6); the reaper protects the leader through `*.leader.pid`.
- **Teardown.** `stop_leader_group` (`:776`) runs in `stop_service` (`:1729`) and `bridge_down` (`:1539`) before the pid
  path, and sends `kill -- -PGID` only when the leader is alive, this uid's, at its recorded start time, still its
  group's leader and `pid_is_this_runs`. Otherwise `kill -0 -- -PGID` asks whether members remain: then `not_stopped`,
  record kept, exit 1. `group_kill_refused` (`:737`) is the bash port of `group_kill_refusal`. `stop_service` returns 2
  when it found nothing of the run's, and `teardown.json` then lists the service nowhere.
- **Docs.** `docs/REFERENCE.md` 0.6.120 gained "Process-group teardown (juniper-ml#2763)"; `CHANGELOG.md` Unreleased >
  Fixed. Written as task 8 by the orchestrator thread `T-01a28c8c-9adf-71b2-b4a1-b910a0a776c5` (commit `d4c76e68`).
- **Evidence** (in the durable copy): scenario `s8` before (`main`: own server survives both teardowns, claimed stopped)
  and after (stopped; the neighbor's server survives); 309 tests across the three launcher suites, 10 new; the mutation
  check `util/ad-hoc/2026-12-13_kill_group_mutation_check.py` 8 controls pass, 20 of 20 killed (L1-L11, C0/C1, M3-M10);
  `util/ad-hoc/2026-12-14_kill_group_linux_only_check.py` 6 of 6; census 0 and 0 on `TestHealthGateLiveness`,
  `TestDoUpFailClosedTeardown`, `TestKillGroup` (same as the "before" in the predecessor's durable copy).

## Remaining work

1. **Nothing of this arc's that a session may do alone.** Wait for the Overtoad on the releases and `JuniperData`.
   When the Overtoad cuts the client MINOR, juniper-ml's cap `juniper-recurrence-client>=0.3.0,<0.4.0`
   (`pyproject.toml`) moves alongside, in its own PR.
2. **Not filed** (R-Q1: its own issue if filed): the W1.9 `recurrence_launch.model_version` in `util/experiment_stack.bash`
   still reads the metadata; with juniper-ml#2968's preflight line only a `--skip-env-preflight` run can carry drift.
3. **Row 1 of `prompts/latest-handoff-prompts/handoff_2026-12-12_latest-handoff-prompts-list-1.md`** still points at
   the predecessor. Pointing it here is the Overtoad's edit.
4. **Worktrees** (the Overtoad's to remove; check each `tmp/` against the retention rule of
   `notes/JUNIPER_2026-10-26_JUNIPER-ECOSYSTEM_REPO-TMP-DIRECTORY-CONVENTION.md` first):
   - `Juniper/worktrees/juniper-ml--fix--2763-process-groups--20261218-1337--8a3007b5` (branch `fix/2763-process-groups`,
     merged): `tmp/` is 61 MB (`s2763/`: logs, the `s8` copies, `main-tree/`, gate payloads). Every log needed is in
     the durable copy, so it is removable; also delete the local branch. The orchestrator thread said removal needs the
     Overtoad's approval, and the idle thread `T-01a28aa3-c92c-707b-92bb-b7e1c5605c89` was told to leave it alone.
   - The four `.claude/worktrees/` the predecessor lists (`cuddly-waddling-riddle`, `refactored-herding-kettle`,
     `drifting-munching-aurora`, `peaceful-meandering-charm`), unchanged.

## Key context (lessons of this session)

- **The sandbox for anything that can signal** (`pr3013/sbx.bash` in the durable copy): `bwrap --ro-bind / / --dev /dev
  --proc /proc --unshare-all --die-with-parent --bind <worktree>/tmp <worktree>/tmp --clearenv --setenv PATH … --setenv
  HOME … --setenv TMPDIR <worktree>/tmp/<run> --chdir <worktree> -- setsid <cmd>`. **The `setsid` is required**: under
  `--unshare-pid` the runner's group is outside the namespace, `os.getpgrp()` reads 0, and `TestKillGroup`'s "another
  namespace's /proc" case passes for the wrong reason (it fails, correctly, without `setsid`). juniper-ml#3015 put it
  into row 1's task 5 and 6 check strings. The mutation check now refuses (exit 2) outside such a sandbox.
- **`s8` needs a whole `util/` tree**: the launcher finds `recurrence_env_preflight.bash` through `SCRIPT_DIR`, so a lone
  copy of `main`'s script fails. Run the "before" from `git archive origin/main util` extracted under `tmp/`. The
  after-copy of `p4_live.py` needs one guard (it read `/proc/<own>/cwd` assuming the server outlives teardown).
- **`main` is strict up-to-date and busy.** Each landing re-syncs an open PR and restarts its ~20-minute CI; #3013 went
  through five heads (about an hour) until the orchestrator thread held its PRs and asked the backup and PR-triage
  threads (`T-01a28e52-…`, `T-01a28e75-…`) to hold theirs. For a slow-CI PR, ask for a merge hold up front.
  `util/safe_merge.py` arms a pinned auto-merge net; restart it (it clamps `--timeout` to 3300 s) when the head moves.
- **`gh pr edit` fails** on GitHub's Projects (classic) deprecation; edit a PR body with
  `gh api -X PATCH repos/pcalnon/juniper-ml/pulls/N -F body=@file`. Amp GitHub subscriptions do not work for pcalnon
  repos (no webhooks); watch with `gh pr checks`.
- **Gate findings on `main`**: the three keys (`9804369ff5`, `b6121351f4`, `617fbd3a74`) still fire on a whole-file
  `CHANGELOG.md` / `docs/REFERENCE.md` upload; after #3013 they sit at `CHANGELOG.md:2277` and `docs__REFERENCE.md:4419`,
  `:7696` (lines move with every insertion; re-derive them).
- **Orchestrator side** (not this arc's): its dispatched sessions died on an `ANTHROPIC_API_KEY` in `~/.bashrc` whose
  account has no credit; the Overtoad's decision. Phase O4 started after #3013 (`HANDOFF_2026-12-18_orchestrator-o3-landed-first-launch-and-o4-next.md`).
- Unchanged from the predecessor's Key context: do not resume sessions `7de4beda…` or `407c9c78…`; do not move the
  juniper-recurrence primary (`f8536a1`) while `JuniperCascor1` imports the model editable from it.

## Carried unchanged

The "Carried unchanged" section of the predecessor stands (rec#248, rec#253's items 1 and 2, ml#2831, ml#2945, the
P3-03 / P3-09 waiver row, the Overtoad's rows), with their homes in
`HANDOFF_2026-12-12_lmu-followups-arc-closed-canopy-drift-fixed-residue-filed.md`.

## Changed

- juniper-ml#3013: `util/experiment_stack.bash`, `tests/test_experiment_stack_script.py`, `tests/process_cleanup.py`,
  `util/ad-hoc/2026-12-13_kill_group_mutation_check.py`, `util/ad-hoc/2026-12-14_kill_group_linux_only_check.py`, and
  (task 8, `d4c76e68`) `docs/REFERENCE.md` (0.6.120, both stamps, Version History row) and `CHANGELOG.md`.
- Issues: ml#2763 closed by #3013. PR description: #3013's, through the REST API (test-plan boxes ticked).
- This handoff's PR: this file,
  `HANDOFF_2026-12-20_lmu-followups-residue-ml2763-landed-pr3013-only-overtoad-rows-left.md`.
- Outside git: the durable copy (`s-amp-T-01a28e46/`, new) and the ruling file in it.

## Verify the state

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml && git fetch -q origin
gh pr view 3013 --repo pcalnon/juniper-ml --json state,mergeCommit --jq '.state+" "+.mergeCommit.oid[0:9]'   # MERGED d5449279a
gh issue view 2763 --repo pcalnon/juniper-ml --json state --jq .state                                       # CLOSED
git merge-base --is-ancestor d5449279a origin/main && echo "on main"
git show origin/main:util/experiment_stack.bash | grep -c 'exec setsid'                                       # 6
git show origin/main:docs/REFERENCE.md | sed -n 5p                                                            # 0.6.120 or later
sqlite3 ~/.local/state/juniper/orchestrator/state.db "select seq,state from tasks where arc_id=1"             # 1..9 done
(cd tmp/lmu-followups-20261204/s-amp-T-01a28e46 && sha256sum -c --quiet SHA256SUMS && echo manifest OK)
for p in juniper-recurrence juniper-recurrence-model juniper-recurrence-client; do curl -s https://pypi.org/pypi/$p/json | python3 -c "import json,sys;print('$p',json.load(sys.stdin)['info']['version'])"; done   # 0.9.0 0.8.0 0.3.1 until the Overtoad releases
```

**Git**: written in worktree `juniper-ml--fix--2763-process-groups--20261218-1337--8a3007b5`; it lands through this
handoff's PR (GraphQL, GitHub-signed), so it stays uncommitted locally. Nothing is staged.

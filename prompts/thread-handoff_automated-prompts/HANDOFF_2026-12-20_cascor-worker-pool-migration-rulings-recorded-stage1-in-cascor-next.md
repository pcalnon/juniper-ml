# Handoff: cascor worker-pool migration -- Q1-Q10 ruled and recorded; stage 1 in juniper-cascor next

**Date**: 2026-12-20 (times UTC, from `date -u` or an API)

**Arc**: the cascor worker-pool migration (ruling S24-Q2's item "Plan a migration"), split off from the Cursor flood
disposition arc at the end of flood-5 session 1. That session ran in Amp thread `T-01a28e75-cc17-7205-b55b-bfafa1fd9a20`
(<https://ampcode.com/threads/T-01a28e75-cc17-7205-b55b-bfafa1fd9a20>), in the worktree
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/hidden-scribbling-toast` (S). It continues
`prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-19_flood5-session1-flood-2026-12-18-dispositioned-s24-followups-landed-owner-questions-next.md`.

**The plan is the specification**: `notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md`
(version 0.2.0 on `main` since juniper-ml#3032, merge `3dd95483`). Its §3 table gives every row's file:line anchors at
juniper-cascor `179af142`, §4.1 the stages, §5 the ten questions with their ruling lines. The running log of the flood
arc is `tmp/flood5/session1/STATE.txt` in S (RETAIN it).

**Merge approval**: the previous session's ("Merge approval granted for this work arc.") does not carry over. The next
session needs its own before merging anything.

---

## Goal for the next session

```text
Continue the cascor worker-pool migration from
prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-20_cascor-worker-pool-migration-rulings-recorded-stage1-in-cascor-next.md.
Run its Verification block first. The specification is
notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md (0.2.0): read §3 rows 5, 6, 7 and 17,
§4.1 stage 1, §4.3 and §5 (all ten questions ruled option 1 by the Overtoad on 2026-12-20).

Done: Q1-Q10 ruled and recorded (juniper-ml#3032, 3dd95483). Stage 0 (the fork-drift guards) landed as juniper-ml#3024
(b1a71e0c). juniper-cascor main was 179af142 on 2026-12-20, the SHA the plan measured.

Do stage 1 in juniper-cascor, one PR per item, each with a test that fails on the old code:
1. Row 5 / juniper-cascor#793: the wrong-worker reject in submit_result frees nothing (keep service-core's side).
   test_worker_refused_result_release.py:472 inverts; rewrite it, keep what it pinned.
2. Row 6: _check_task_timeouts frees the assignee only while its registry slot holds THIS task, and appends to the
   queue only if the task is not queued already. No existing test inverts; add the failing-first pins.
3. Row 7: the stale-worker sweep requeues every task the coordinator assigned to the worker, not only the slot's.
   test_worker_refused_result_release.py:492 inverts.
4. Row 17: a registry heartbeat_timeout property; the coordinator stops reading the private attribute. No behaviour change.
5. juniper-cascor#792 (Q7): a cap on requeueing a refused result in cascor (R53-F1's fast_reclaims shape); the same cap
   goes into service-core in stage 2. Q6's tensor_manifest change lands with or after this cap, not before.
For each cascor change, pair a juniper-ml PR promoting the matching fork-drift guard in tests/test_service_fork_drift.py
from KNOWN_GAP to ENFORCED (see the trap below). Re-check every cited line against cascor main before editing: the
anchors are at 179af142. Then report and ask before starting stage 2 (service-core, then the 0.8.0 release).
```

## Key context (traps)

- **A cascor fix breaks juniper-ml's fork-drift gate until the guard is promoted.** `tests/test_service_fork_drift.py`
  asserts each `KNOWN_GAP` guard is still absent ("self-maintaining ledger"). The cascor-side rows of stage 1 are
  `worker-sweep-frees-only-the-holder-cascor` and `worker-sweep-queue-guard-cascor` (row 6), and any other guard whose
  sites name `juniper-cascor` and which the change closes: grep the file for `"juniper-cascor"` with `status=KNOWN_GAP`.
  The sibling-walking checks run under `GITHUB_ACTIONS=true` (the weekly `docs-full-check` job clones siblings) or locally
  with `JUNIPER_DRIFT_TEST_FORCE_LOCAL=1`. Land the juniper-ml promotion right after the cascor merge. A KNOWN_GAP marker
  only detects a fix phrased the way service-core phrased it (`active_task_id == task.task_id`,
  `not in self._unassigned_tasks`): copy that phrasing, or update the marker in the same juniper-ml PR.
- **Signed commits only.** All repos carry `required_signatures`. Land through `util/open_signed_pr.py --repo
  juniper-cascor ...` (GraphQL `createCommitOnBranch`; uploads whole files, so check that each touched file's blob on
  `main` is the one you edited from) or `util/push_signed_commit.py`. Never `--no-gpg-sign`.
- **cascor's environment is `JuniperCascor1` (Python 3.14.7)**; the unsuffixed name does not exist. The plan's mutant
  probes ran `test_worker_refused_result_release.py`, `test_worker_coordinator.py`,
  `test_coordinator_health_monitor_race.py` and `test_worker_stream.py` (under `src/tests/unit/api/`) on it. The ten
  pool-touching test files are listed in the plan's §6.2. Full suite: `cd src/tests && bash scripts/run_tests.bash`.
- **Work in a worktree**, never cascor's primary checkout: `/home/pcalnon/Development/python/Juniper/worktrees/`
  with the `<repo>--<branch>--<YYYYMMDD-HHMM>--<hash>` name. Temp files under the repo's `tmp/`, never `/tmp`.
- **`main` requires PRs up to date**, and other arcs land all day, so every merge restarts the others' CI (~20 min on
  juniper-ml). On juniper-ml, coordinate with the orchestrator arc (Amp thread `T-01a28c8c-9adf-71b2-b4a1-b910a0a776c5`)
  before arming a merge. juniper-cascor has one open PR of the Overtoad's (#798, a ci-tools ceiling); leave it alone.
- **A just-opened PR's `pull/<N>/head` ref can lag**: `util/ad-hoc/2026-12-19_flood5_lander.py` stopped on it for #3032.
  Verify the head and its signature with `gh api`, then arm auto-merge by hand.
- **`pkill -f <pattern>` kills the shell running it.** Kill by pid.

## Open items not in this arc's scope (the Overtoad's)

- juniper-ml#2985 (the Overtoad's branch; its docs commits are superseded by #2963), #2747 and #2929: never touch.
- juniper-cascor-worker#245 (heartbeat between a result's JSON and its frames): fixed in the worker, independently (Q7).
- juniper-canopy#865; and the lane questions in the floods record
  `notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CURSOR-FLOODS-2026-12-04-AND-2026-12-18-DISPOSITION.md`.

## Verification commands

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/hidden-scribbling-toast
date -u
git fetch origin main --quiet && git log --oneline -5 origin/main
git show origin/main:notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md | rg -n 'Version|Ruled 2026-12-20' | head -12
gh api repos/pcalnon/juniper-cascor/commits/main --jq '.sha[0:8]'        # 179af142 when this was written
gh api repos/pcalnon/juniper-cascor/compare/179af142...main --jq '[.files[].filename]|map(select(test("src/api/(workers|websocket)")))'
for i in 792 793; do gh issue view $i -R pcalnon/juniper-cascor --json number,state --jq '"#\(.number) \(.state)"'; done
gh pr list -R pcalnon/juniper-cascor --state open --json number,author,title --jq '.[]|"\(.number) \(.author.login) \(.title)"'
rg -n 'status=KNOWN_GAP' tests/test_service_fork_drift.py
git status --short
```

## Git status

- S: branch `worktree-hidden-scribbling-toast`, fast-forwarded to `main` at `3dd95483` (later merges on `main` are other
  arcs'). Untracked: `tmp/` (keep) and this handoff, until a PR carries it.
- No juniper-cascor worktree exists for this arc yet. Never sweep other worktrees; the orchestrator arc's are live.

## Documents created or modified in this session

- **Changed (merged)**: `notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md` (0.1.0 to
  0.2.0, juniper-ml#3032): a ruling line under each of §5's Q1-Q10, rows 4 and 13 of §3 keep the ruled side, §4.1 marks
  stage 0 done and lists what Q3, Q4, Q5 and Q9 add to stage 2, §6.3 updated.
- **Created**: this file.
- **Referenced**: `tests/test_service_fork_drift.py` (stage 0's guards, juniper-ml#3024); the flood-4 record
  `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md` (rulings S23-Q1, S24-Q1, S24-Q2); the
  previous handoff named in the header.

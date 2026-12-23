# Orchestrator: O5's shadow data is in; no pair reached the certification bar; the Overtoad's go or no-go, then O6 or a second shadow round

Continue the local-LLM orchestrator work arc of
`notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md` ("the orchestrator plan"),
at the O5/O6 boundary. **Merge approval** for this work arc was granted by the Overtoad, and so was **approval to remove
this arc's merged worktrees and branches**. Cut no release unless the Overtoad asks.

**Written**: 2026-12-23 by Amp thread `T-01a2a03f-c7d5-7689-a29d-d90434a068dc`
(<https://ampcode.com/threads/T-01a2a03f-c7d5-7689-a29d-d90434a068dc>), on yamaguchi. It continued
`HANDOFF_2026-12-22_orchestrator-o5-self-checking-landed-shadow-next.md` ("the predecessor"). Every `HANDOFF_*` file
named here is in `prompts/thread-handoff_automated-prompts/`.

## Status

| Item | PR | State |
| --- | --- | --- |
| O5 first half (self-checking) | juniper-ml#3071 | DONE (the orchestrator plan §9.5) |
| The `scope` gate | juniper-ml#3074 | DONE, deployed `60beef2f5` (written by the predecessor's thread, T-01a29f9f) |
| O5 second half: rows 10, 17, 11, 22 taken in, 46 shadow attempts, §9.6 | this handoff's PR | merged by the session that wrote this handoff; verify below |
| **The Overtoad's go or no-go per (model, category)** | none | **next: ask, do not decide** |

## What the next session does

1. Verify the state (commands below).
2. **Ask the Overtoad for the go or no-go** on each of the four pairs in §9.6's table. The data says no-go for all four:
   7 of 13 approved in docs and 5 of 10 in test-tooling for both qwen2.5-coder:7b and qwen3:8b, against 8 of 10.
3. If the Overtoad wants a second shadow round rather than O6, §9.6's closing paragraph lists what the data points at,
   in order: categories drawn by edit shape (a dict entry, a one-line text fix), the four checks that admitted rework
   (row 17's tasks 2 and 5, row 22's task 19), and an edit format that addresses a line without copying it. Each is a
   change to `util/orchestrator/` or the decompositions and needs its own PR and a redeploy.
4. O6 starts only once a pair is certified and listed in `conf/orchestrator/tiers.yaml`'s `certified`.

## Verification commands

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml && git fetch -q origin
systemctl --user is-active juniper-orch-worker.service juniper-orch-watchdog.timer     # active, active
P=~/.local/share/juniper/orchestrator
cat $P/app/current/.deployed-from; readlink $P/app/current                              # this handoff's merge commit
env -u ANTHROPIC_API_KEY $P/runner/bin/python $P/app/current/util/orchestrator/cli.py status   # queue: done 56; arcs row10, row17, row11, row22 open
sqlite3 ~/.local/state/juniper/orchestrator/state.db "select model, state, count(*) from attempts where id between 37 and 82 group by 1,2"
```

## Findings to respect

- **A check that matches a pattern the wrong text also matches admits rework.** Four gate passes would not be
  approved, each because its check accepted a garbled or incomplete sentence. Test the exact fact, not a regex near it.
- **Copying SEARCH text is the main failure** (27 rounds); a wrapped two-line sentence and the census's `curate()`
  block failed every time for both models. Round 2 rescued 3 of 21.
- **qwen3:8b costs 4.5 times qwen2.5-coder's model time for the same yield.**
- **Attempt IDs in the live database run from 37.** The predecessor's scratch database also used 36 to 43, whose
  results were moved to the primary's `tmp/orch-o5-smoke-attempt-*` first; the live `tmp/orchestrator/attempts/37` to
  `82` are this run's.
- The predecessor's findings still hold: launches run with `env -u ANTHROPIC_API_KEY`, redeploy after every merge that
  touches `util/orchestrator/`, `util/local_llm/`, `conf/orchestrator/` or the units, tests run with `TMPDIR` at the
  primary checkout's `tmp/`, and never `pkill -f`.

## Changed

- This handoff's PR: `conf/orchestrator/decompositions/{2026-11-16_python-3-15-phase-3,2026-10-03_ci-tools-reevaluation,2026-11-12_incomplete-work-arc-inventory,2026-10-03_logging-arc}.yaml`,
  `tests/test_p04_log_marker_census_tables.py`, `.github/workflows/ci.yml`,
  `util/ad-hoc/2026-12-23_orch_o5_shadow_{references.yaml,check_validation.py,intake.bash}`, `util/ad-hoc/2026-12-23_orch_o5_census_prevalidate.py`,
  `reports/orchestrator-o5-shadow-2026-12-23/` (the lead's verdicts and the check validation logs), `docs/REFERENCE.md`
  (0.6.138), `CHANGELOG.md`, the orchestrator plan (0.10.0: Status, §9.6) and this handoff.
- The live database: arcs `row10` to `row22` (ids 3 to 6) with 61 tasks triaged, queue jobs 11 to 56, attempts 37 to 82.

## Git state at handoff

- The primary checkout `juniper-ml/` is on another session's branch. Leave it.
- This arc's worktree `Juniper/worktrees/juniper-ml--feature--orchestrator-o5-shadow--20261222-1820--d08f2a6d` (branch
  `feature/orchestrator-o5-shadow`) is merged; remove it and its branch (approved) once its `tmp/orch-o5b/` is no longer
  needed: the check validation's JSON and logs are copied to `reports/`.
- The predecessor's scratch in the primary's `tmp/` (`orch-o5-scratch.db`, `orch-o5-smoke-attempt-*`, `orch-o5-*.log`)
  is cited by §9.5; keep it.

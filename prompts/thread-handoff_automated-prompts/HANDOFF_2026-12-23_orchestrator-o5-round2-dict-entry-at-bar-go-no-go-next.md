# Orchestrator: O5 shadow round 2 is in; both models clear the bar for dict-entry edits; the Overtoad's go or no-go, then O6

Continue the local-LLM orchestrator work arc of
`notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md` ("the orchestrator plan"),
at the O5/O6 boundary. **Merge approval** for this work arc was granted by the Overtoad, and so was **approval to remove
this arc's merged worktrees and branches**. Cut no release unless the Overtoad asks.

**Written**: 2026-12-23 by Amp thread `T-01a2a03f-c7d5-7689-a29d-d90434a068dc`
(<https://ampcode.com/threads/T-01a2a03f-c7d5-7689-a29d-d90434a068dc>), on yamaguchi. It continued
`HANDOFF_2026-12-23_orchestrator-o5-shadow-data-in-go-no-go-next.md` ("the predecessor"), after the Overtoad ruled
"No-go for all four; run a second shadow round with categories by edit shape". Every `HANDOFF_*` file named here is in
`prompts/thread-handoff_automated-prompts/`.

## Status

| Item | PR | State |
| --- | --- | --- |
| Round 1 (§9.6 of the orchestrator plan) and the Overtoad's no-go on its four pairs | juniper-ml#3077 | DONE; decisions 7 and 8 granted |
| The context pack shows the lines a task names (`name()` calls, quoted phrases) | juniper-ml#3080 | DONE, merged `f8a1760f`, deployed |
| Round 2: 27 tasks by edit shape, 84 attempts, §9.7 | this handoff's PR | merged by the session that wrote this handoff; verify below |
| **The Overtoad's go or no-go per (model, shape)** | none | **next: ask, do not decide** |

## What the next session does

1. Verify the state (commands below).
2. **Ask the Overtoad for the go or no-go** on each (model, shape) pair in §9.7's table. The data supports a go for
   **dict-entry** on both models (qwen2.5-coder:7b 9 of 10, qwen3:8b 10 of 10; qwen2.5-coder is the one to use, at a
   quarter of the model time), and a no-go for call-insert, line-edit and wrapped-edit on both.
3. On a go, add `{tier: T1, category: dict-entry}` (or the tier the Overtoad names) to `conf/orchestrator/tiers.yaml`'s
   `certified`, in its own PR, then redeploy. O6 then runs dict-entry tasks live with the automatic de-certification
   rule (§6.3: 3 failures in the last 10 live attempts). Live work needs tasks whose decomposition says
   `category: dict-entry`; round 2's tasks are shadow evidence, not live work.
4. Not yet authorized, but §9.7's closing paragraph lists what would move the other shapes, in order: accept a fragment
   and a wrapped sentence as a unique SEARCH match in `local_attempt.apply_edits` (measured: 10 of 26 all-malformed
   attempts become approvable), make the `scope` gate refuse edits to `optional_files`, and tell a call-insert task
   which anchor text to key by. Each is a code change with its own PR and redeploy.

## Verification commands

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml && git fetch -q origin
systemctl --user is-active juniper-orch-worker.service juniper-orch-watchdog.timer     # active, active
P=~/.local/share/juniper/orchestrator
readlink $P/app/current                                                                 # this handoff's merge commit
env -u ANTHROPIC_API_KEY $P/runner/bin/python $P/app/current/util/orchestrator/cli.py status   # queue: done 140; arc o5r2 open
python3 util/ad-hoc/2026-12-23_orch_o5_round2_tally.py --verdicts reports/orchestrator-o5-shadow-round2-2026-12-23/lead-verdicts.tsv
```

Run the last command with the runner's Python (`$P/runner/bin/python`) if the active one lacks PyYAML.

## Findings to respect

- **Round 1's call-insert 0 of 10 was the pack, not the models.** 20 of round 1's 46 packs lacked the lines the
  reference copies (`reports/orchestrator-o5-shadow-round2-2026-12-23/pack-anchor-census.txt`); juniper-ml#3080 fixed
  it, and the pack cache key now carries `PACK_VERSION`: bump it with any change to what `context_pack` selects.
- **Round 2's base `a3a34f0b6` is on no branch of origin.** The primary's local branch `orch/o5-round1-base` keeps it
  reachable, because a sandbox clones only the primary's local branches. Do not delete it while anyone may re-run a
  round-1 or round-2 task.
- **Row 22's task 4 cannot be queued**: its description names an x-api-key pattern, and `queue add` refuses it under the
  secrets hard exclusion.
- **Two gates admit rework** (§9.7): the `scope` gate passes an edit to an `optional_files` entry (attempt 137), and
  row 17's task 7's check tests only that "(Corrections 1)." survives (attempt 162).
- The lead's verdict ledger columns: attempt, arc#seq, model, state, verdict (`approve`, `rework` or `-` when a gate
  failed it), reason.

## Changed

- `notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md`: 0.11.0, §9.7 new, a
  correction in §9.6, the status line.
- `conf/orchestrator/decompositions/2026-12-23_o5-shadow-round2.yaml` (new, generated).
- `util/ad-hoc/2026-12-23_orch_o5_round2_build.py`, `_round2_references.yaml`, `_round2_controls.yaml`,
  `_round2_intake.bash`, `_round2_tally.py`, `_round2_loose_match_replay.py`, `_pack_anchor_census.py` (new; the last
  merged with juniper-ml#3080); `util/ad-hoc/2026-12-23_orch_o5_shadow_check_validation.py` (`--references`,
  `--controls`).
- `reports/orchestrator-o5-shadow-round2-2026-12-23/` (new): `validation.txt`, `lead-verdicts.tsv`, `tally.txt`,
  `loose-match-replay.txt`, `pack-anchor-census.txt`.
- `CHANGELOG.md`; this handoff.

## Git state at handoff

This handoff's PR is squash-merged from `feature/orchestrator-o5-round2`, and its worktree
(`worktrees/juniper-ml--feature--orchestrator-o5-round2--20261223-0900--b9a353ab`) is removed after merge. The live
database `~/.local/state/juniper/orchestrator/state.db` holds arc `o5r2` (id 7, open) with attempts 83 to 166; the
attempts' rounds are under the primary checkout's `tmp/orchestrator/attempts/`.

# Orchestrator: O6 is done; dict-entry runs live on qwen2.5-coder:7b; O7 or a new certification next

Continue the local-LLM orchestrator work arc of
`notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md` ("the orchestrator plan"),
after phase O6. **Merge approval** for this work arc was granted by the Overtoad, and so was **approval to remove this
arc's merged worktrees and branches**. Cut no release unless the Overtoad asks.

**Written**: 2026-12-24 by Amp thread `T-01a2a03f-c7d5-7689-a29d-d90434a068dc`
(<https://ampcode.com/threads/T-01a2a03f-c7d5-7689-a29d-d90434a068dc>), on yamaguchi. It continued
`HANDOFF_2026-12-23_orchestrator-o5-round2-dict-entry-at-bar-go-no-go-next.md` ("the predecessor"), after the Overtoad
ruled "Go for dict-entry on qwen2.5-coder:7b, no-go on the rest; certify it in tiers.yaml and start O6". Every
`HANDOFF_*` file named here is in `prompts/thread-handoff_automated-prompts/`.

## Status

| Item | PR | State |
| --- | --- | --- |
| Certify `{T1, dict-entry, qwen2.5-coder:7b, since 2026-12-23}`; live attempts; automatic de-certification | juniper-ml#3088 | DONE, merged `02e07a9ce` |
| The `scope` gate fails an edit to a read-only file (thread `T-01a29f9f`) | juniper-ml#3098 | DONE, merged `2e7e21b3d`, deployed (`app/current` → `2e7e21b3dc58`) |
| First live run: row 22's tasks 1 to 3, attempts 167 to 169, landed in one commit; plan §9.8 (0.12.0) | this handoff's PR | merged by the session that wrote this handoff; verify below |

O6's done-when is met (orchestrator plan §9.8). Row 22's tasks 1 to 3 are `done`, verified by the worker
(attempts 173 to 175). `juniper-orch status` reports the certification at 3 of 3 live attempts passed.

## What the next session does

1. Verify the state (commands below).
2. Ask the Overtoad which comes next. The plan's §9 table puts **O7** (whether the orchestrator gets its own repository,
   against §7.6's criteria) after O6. The alternative is widening live work: §9.7 lists, in the order the data points,
   a looser SEARCH match in `local_attempt.apply_edits` (fragment and wrapped-sentence rules; replay showed 10 of 26
   all-malformed attempts rescued) and call-insert anchor hints. Either is a code change with its own PR, redeploy and a
   new shadow round before any new certification. None is authorized yet.
3. Do **not** queue o5r2's tasks 1 to 3: they are round 2's evidence copies of row 22's tasks 1 to 3, which are done,
   and are in the dict-entry category, so a re-triage would route them live.

## How live work flows now (orchestrator plan §9.8)

- A task triaged to a certified (tier, category) runs live on the certification's model (not the tier's alias).
  `queue add ARC SEQ --kind attempt` with no `--model` takes it.
- A live pass leaves the task `review`, its diff under the primary's `tmp/orchestrator/attempts/<id>/round-<n>/`.
  The lead applies it in a worktree, commits it signed, then `session external ARC --cwd WORKTREE --name ...` and
  `report SESSION --seq N --state done --note ...`, which queues the worker's verify run at that worktree's `HEAD`.
- A failed or malformed live attempt escalates the task to T2 with a new triage; `dispatch` takes it.
- 3 failures in the last 10 live attempts since `since` de-certify the model. `status` says so; only a new `since` in
  `conf/orchestrator/tiers.yaml` restores it.
- Several tasks that edit one table may each carry a count-based check that holds alone and fails when they land
  together. `util/ad-hoc/2026-12-24_orch_o6_row22_dict_entry.py --step landing` shows the fix: swap in an
  order-independent check after the live attempts (the pack shows the model its check, so not before).

## Verify the starting state

```bash
P=~/.local/share/juniper/orchestrator
C="env -u ANTHROPIC_API_KEY $P/runner/bin/python $P/app/current/util/orchestrator/cli.py"
readlink $P/app/current                       # app/<sha of the deployed origin/main>
$C status | grep -E '^certified|^worker|^queue'
sqlite3 -readonly ~/.local/state/juniper/orchestrator/state.db \
  "select t.seq, t.state from tasks t join arcs a on a.id = t.arc_id where a.slug = 'row22' and t.seq <= 3"   # 1..3 done
git -C /home/pcalnon/Development/python/Juniper/juniper-ml log -3 --oneline origin/main
```

## Rules this arc follows

- Temp files in the repo's `tmp/`, never `/tmp`; ad-hoc scripts in `util/ad-hoc/`.
- Signed commits only; never `--no-gpg-sign`. Worktrees under `/home/pcalnon/Development/python/Juniper/worktrees/`.
- Orchestrator commands run with `env -u ANTHROPIC_API_KEY`. Redeploy after a merge that touches `util/orchestrator/`,
  `util/local_llm/`, `conf/orchestrator/` or the units: `env -u ANTHROPIC_API_KEY bash util/orchestrator/deploy_services.bash`
  from the primary checkout.
- Merge with `util/safe_merge.py`. While main is busy, CI (about 45 to 60 minutes with the runner queue) can fall behind
  three times and safe_merge refuses; re-arm or ask the Overtoad.
- Never `pgrep -f` or `pkill -f` with a pattern your own shell's command line contains: on 2026-12-24 a `pgrep -f`
  in a compound command matched its own shell and killed it.

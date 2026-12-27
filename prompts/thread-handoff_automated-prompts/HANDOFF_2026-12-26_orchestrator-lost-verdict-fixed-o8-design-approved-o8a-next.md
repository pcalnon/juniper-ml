# Orchestrator: the lost-verdict fix is deployed; O8's design is approved; build O8a next

Continue the local-LLM orchestrator work arc of
`notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md` ("the orchestrator plan",
0.23.0, in juniper-ml), with phase O8. **Merge approval** for this work arc was granted by the Overtoad, and so was
approval to remove this arc's merged worktrees and branches. Cut no release unless the Overtoad asks.

**Written**: 2026-12-26, and revised 2026-12-27 for the gpt-oss:20b probes and the Overtoad's ruling on them, by Amp thread `T-01a2b40a-209e-74cb-b01a-19a0da811b96`
(<https://ampcode.com/threads/T-01a2b40a-209e-74cb-b01a-19a0da811b96>), on yamaguchi. It **supersedes**
`HANDOFF_2026-12-26_orchestrator-first-live-line-edits-5-of-7-o8-next.md`, written earlier by the same thread: that
file's step 2 (ask about the lost-verdict fix) and step 3 (start O8's design) are done. The code's home and the arc's
rules are in `HANDOFF_2026-12-26_orchestrator-o7-moved-to-juniper-orchestrator-o8-next.md` ("The code moved", "Rules
this arc follows"), which still hold. Every `HANDOFF_*` file named here is in juniper-ml's
`prompts/thread-handoff_automated-prompts/`.

## Status

| Item | Where | State |
| --- | --- | --- |
| First live line edits, 5 of 7 | the orchestrator plan's §9.16; juniper-ml#3154 | landed and verified |
| Lost-verdict fix: 60 s busy timeout, a `finally` block that survives a refused verdict, the watchdog reports live attempts | juniper-orchestrator#1, merged `772b0c9` | deployed as `app/772b0c9982bf` |
| O8 design: local role agents | the orchestrator plan's §12 | **approved: the Overtoad accepted all six recommendations (§12.7)**; nothing built |
| gpt-oss:20b runs on yamaguchi and answers a checker-sized unit in 10 to 18 s | the orchestrator plan's §12.1; `util/ad-hoc/2026-12-27_orch_o8_gpt_oss_20b_runnability_probe.py`; `util/ad-hoc/2026-12-27_orch_o8_gpt_oss_20b_think_levels.py`; `reports/orchestrator-o8-gpt-oss-probe-2026-12-27/` | measured; **the Overtoad ruled on 2026-12-27 that it joins round 1 "at the maximum thinking level practicable", which the measurement puts at `medium` (the plan's §12.7)** |

Live state at writing: worker restarted on the new deployment; queue 225 done, 1 failed (job 213, the lost verdict of
2026-12-26, repaired); certifications: dict-entry 3 of 3, line-edit 5 of 7. A third line-edit failure in any of the
next four live attempts de-certifies it. The worker was in `waiting-gpu` at writing: another process held 2.3 GB of
the 8 GB card, and the floor is 5,500 MiB free. Nothing was queued.

## What the next session does

1. Verify the state (commands below).
2. **Build O8a**, the adversarial checker replayed over the labeled diffs (the orchestrator plan's §12.3 and
   §12.5, under the rulings of its §12.7), in juniper-orchestrator. The Overtoad authorized it on 2026-12-26.
   - Its first step is to test that Ollama's schema-constrained replies hold on qwen2.5-coder:7b and qwen3:8b,
     and that each model copies its quotes whole. The probe of 2026-12-27 saw every schema reply parse, and both
     models quote a fragment of the line when they answered without reasoning (4 of 4, on two units).
   - Round 1 runs three models: qwen2.5-coder:7b, qwen3:8b and gpt-oss:20b at `think: "medium"` (the plan's
     §12.7). `local_attempt.ollama_chat` sends no `think` field today, so the role runner must. Repeat the
     level measurement with O8a's own prompt before the round: `medium` was the highest of the three levels with
     no reply cut off at the 4,096-token cap on six recorded units, and `high` finished its longest unit only
     with the cap doubled (457 s). Raising the cap to run `high` is the Overtoad's choice; ask, do not assume.
   - On those six units gpt-oss:20b answered "no finding" on all three diffs the lead sent to rework (attempts
     40, 77 and 137), at every level, with the probe's prompt. Try O8a's prompt on known-defective units before
     spending a round on it.
   - Before the replay, sort the 41 attempts whose applied diff failed a gate: only a defect a reader can see in
     the diff is a control.
   - The round's bar is §12.7's: at least 30 units with at least 10 known defective, 8 of 10 defects found, at most
     2 of 10 false alarms, at most 1 reply in 10 discarded. A fresh cloud reviewer judges about 20 of the units to
     test the lead's labels. The Overtoad confirms any certification; do not add one to `tiers.yaml` without it.
   - The replay runs on recorded diffs in the orchestrator's own results directories. It touches no live
     repository and queues no live attempt.
3. Record O8a's result in the orchestrator plan as §9.17, through a juniper-ml pull request, with its ledger and
   tally under `reports/`.
4. Do **not** queue o5r2's tasks 1 to 3, `le12`'s tasks 6, 9, 10 and 11, or task 3 (hard exclusion, settled).

One suspected defect was read in the code, not tested and not fixed, outside what the Overtoad asked for:
`local_attempt.run` starts with
`state = "failed"`, so a worker stopped mid-attempt (`SystemExit`, as a redeploy sends) records a live attempt as the
model's failure and escalates its task, where the module's docstring says an error that is not the model's leaves the
task as it was. Redeploy only with the queue empty until the Overtoad rules on it.

## Verify the starting state

```bash
P=~/.local/share/juniper/orchestrator
C="env -u ANTHROPIC_API_KEY $P/runner/bin/python $P/app/current/util/orchestrator/cli.py"
readlink $P/app/current                                       # .../app/772b0c9982bf
grep -n 'BUSY_TIMEOUT_SECONDS = ' $P/app/current/util/orchestrator/db.py   # 60
$C status | grep -E '^certified|^worker|^queue|^watchdog'     # line-edit: 5 of the last 7
O=/home/pcalnon/Development/python/Juniper/juniper-orchestrator
git -C $O fetch -q && git -C $O log -2 --oneline origin/main  # 772b0c9 on top of 88e3a46
M=/home/pcalnon/Development/python/Juniper/juniper-ml
git -C $M fetch -q origin main && git -C $M log -5 --oneline origin/main
grep -n '^## 12\|^### 12' <(git -C $M show origin/main:notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md)
```

Git state at writing: juniper-orchestrator `main` at `772b0c9`, clean, no worktree of this arc. juniper-ml's primary
checkout is on `main` at `fbb17c842`, behind `origin/main`, with an uncommitted `.amp/settings.json` change this arc
did not make; leave both alone, and pass `--base origin/main` to `queue add` after a fetch when the base matters.
Two juniper-ml worktrees of this arc may remain under `Juniper/worktrees/`: `juniper-ml--docs--orch-live-line-edits--20261226-1744--48b2058e`
(sessions 7, 8 and 9's working directory in the database) and this handoff's own,
`juniper-ml--docs--orch-o8-role-agents-design--*`. Remove each once its pull request is merged, after checking its
`tmp/` against the retention rule. Scratch files of this session are in juniper-ml's `tmp/orch-live-le/` and may be
deleted.

## Rules added to the predecessors'

- After any `failed` queue job whose error is not the model's, look for an attempt left `running`
  (`SELECT id FROM attempts WHERE state = 'running'`) before reading the live record. The watchdog now reports one
  after 30 minutes.
- A landed live task needs a landing check before its `report --state done`: its attempt check compares against
  `HEAD`. `util/ad-hoc/2026-12-26_orch_live_le_landing.py` is the pattern.

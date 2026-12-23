# Orchestrator: O5's first half (self-checking) landed; its second half, shadow mode across rows 1, 10, 17, 11, 22, next

Continue the local-LLM orchestrator work arc of
`notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md` ("the orchestrator plan")
with the second half of phase O5. **Merge approval** for this work arc was granted by the Overtoad, and so was
**approval to remove this arc's merged worktrees and branches**. Cut no release unless the Overtoad asks.

**Written**: 2026-12-22 by Amp thread `T-01a29f9f-a2a0-713a-909b-24d6f7287307`
(<https://ampcode.com/threads/T-01a29f9f-a2a0-713a-909b-24d6f7287307>), on yamaguchi. It continued
`HANDOFF_2026-12-22_orchestrator-o4-landed-o5-next.md` ("the predecessor"). Every `HANDOFF_*` file named here is in
`prompts/thread-handoff_automated-prompts/`.

## Status

| Item | PR | State |
| --- | --- | --- |
| O4 and its done-when | juniper-ml#3028, #3029, #3066 | DONE (the orchestrator plan §9.4) |
| Decision 4 of arc `row1` (cut the recurrence releases) | none | **granted and already satisfied**: model 0.8.1 (rec#271), client 0.4.0 (rec#270) and app 0.9.1 (rec#269) were cut on 2026-12-20 by the LMU follow-ups arc and are on PyPI; `decision set 4 granted` recorded it on 2026-12-22 |
| The predecessor's worktrees and branches | none | removed 2026-12-22 (five worktrees, their local branches; the remote branches were already gone) |
| O5 first half: self-checking, its measurements, this handoff | juniper-ml#3071 | merged and deployed by the session that wrote this handoff; verify below |
| O5 second half: shadow mode across rows 1, 10, 17, 11, 22 | none | **next** |

## What the next session does

1. Verify the state (commands below): the services active, the database at schema version 4, `app/current` at
   #3071's merge commit with its `.deployed-from`, and the latest watchdog pass clean.
2. Take in rows 10 (Python 3.15 Integration), 17 (CI Tools Reevaluation), 11 (Incomplete Work Arcs) and 22 (Logging
   Refactor) of `prompts/latest-handoff-prompts/handoff_2026-12-12_latest-handoff-prompts-list-1.md`, matched by
   `Work Arc Name` (§11.1 answer 6), with `juniper-orch arc add` on each row's handoff; row 1 is in already as `row1`
   (closed; its current handoff is
   `HANDOFF_2026-12-22_lmu-followups-recurrence-0-9-1-pinned-parent-agents-releases-written-up.md`). Decompose each by
   hand, triage, and pick the tasks a local tier may shadow.
3. **Give each measured task a check that tests what it asks for.** §9.5's two gate passes on row 1's task 8 each
   invented a `--teardown` flag and skipped the version stamps and the CHANGELOG entry, and passed because the task's
   check is structural. Where a real check cannot be written, the lead's review is the only judge: record it.
4. Queue shadow attempts with `juniper-orch queue add ARC SEQ --kind attempt --model M --base REV` (the deployed CLI
   works for this), so the worker runs them; self-checking is on for every queued attempt. Certification is per model
   and category: 10 shadow attempts, 8 passing every gate, 8 approved by the lead without rework (§6.3, §11.1 answer
   1). O5's done-when is data for **at least two categories**. The go or no-go per model and category is the
   Overtoad's: ask, do not decide.
5. Write §9.6 of the orchestrator plan with the data, and stop at the O5/O6 boundary with a new handoff.

## Verification commands

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml && git fetch -q origin
systemctl --user is-active juniper-orch-worker.service juniper-orch-watchdog.timer     # active, active
sqlite3 ~/.local/state/juniper/orchestrator/state.db 'PRAGMA user_version'              # 4
readlink ~/.local/share/juniper/orchestrator/app/current; cat ~/.local/share/juniper/orchestrator/app/current/.deployed-from
P=~/.local/share/juniper/orchestrator
env -u ANTHROPIC_API_KEY $P/runner/bin/python $P/app/current/util/orchestrator/cli.py status   # 0 alerts; no decision waiting
grep -c 'def nearest' $P/app/current/util/orchestrator/local_attempt.py                            # 1: the deployed copy self-checks
# from a worktree at origin/main, with TMPDIR and GIT_CEILING_DIRECTORIES at the primary's tmp/:
python3 -m unittest tests.test_orchestrator tests.test_orchestrator_bounds
```

## Findings to respect

- **Telling a local model what was wrong does not change its reply; showing it the file's text does** (§9.5).
  qwen2.5-coder:7b and qwen3:8b repeated round 1 word for word under every feedback that only described the fault,
  even at temperature 0.7. A SEARCH found 0 times now quotes the file's own lines around its likeliest match, and
  qwen2.5-coder then passed the gates in round 2 in 2 of 3 runs. Anything printed right after that quote gets copied
  into the next SEARCH (a period did, attempt 40), so the feedback ends the quote with nothing after it.
- **A gate pass is weak evidence on a task with a structural check.** Certification's second bar (the lead approves
  without rework) is what judged §9.5's passes; record the lead's verdict on every pass.
- **qwen3:8b's row-1 failure is a duplicate SEARCH** (`**Version:**` appears twice in `docs/REFERENCE.md`); the new
  "add a neighbouring line" hint answers it, untested on a real run. qwen3:8b takes about 5 minutes for two rounds.
- **Round 2 costs as much as round 1, and runaway replies hit the 4,096-token cap** (3 of 7 qwen2.5-coder runs), about
  90 s a round; Ollama reloads the model when `num_ctx` grows between rounds (about 5 s). The watchdog alerts on an
  attempt past 30 minutes.
- **A scratch database shares `tmp/orchestrator/attempts/<id>/` with the live one**, keyed by attempt ID: a scratch
  run with `--db` writes where the live database's next attempt of that ID will. Move scratch results aside (this
  session's are under the primary's `tmp/orch-o5-smoke-attempt-*`). `local_attempt.run` now creates `round-<n>/` with
  `exist_ok`, so a collision overwrites instead of failing the attempt.
- **The services run a copy, not a checkout.** Redeploy after every merge that touches `util/orchestrator/`,
  `util/local_llm/`, `conf/orchestrator/` or the units: `env -u ANTHROPIC_API_KEY bash util/orchestrator/deploy_services.bash`
  from a checkout of `origin/main`.
- The predecessor's findings still hold: launches run with `env -u ANTHROPIC_API_KEY` and `--skip-permissions` (both
  granted), `~/.bashrc` stays as it is, tests run with `TMPDIR` at the **primary** checkout's `tmp/`, event
  subscriptions do not work for pcalnon repos (use `gh pr checks`), `docs/REFERENCE.md` moves fast (rebase before
  stamping, both stamps), and never `pkill -f`. G-TMP flags git's `/tmp/` exclude pattern too; the line carries
  `# tmp-path-literal: allow`.

## Changed

- juniper-ml#3071: `util/orchestrator/{local_attempt,probe,cli}.py`, `conf/orchestrator/gates.yaml`,
  `tests/test_orchestrator.py`, `tests/test_orchestrator_bounds.py`,
  `util/ad-hoc/2026-12-22_orch_o5_self_check_mutants.py`, `util/ad-hoc/2026-12-22_orch_o5_feedback_variants.py`,
  `docs/REFERENCE.md` (0.6.136), `CHANGELOG.md`, the orchestrator plan (0.9.0: Status, §9.5, §11.3 item 2) and this
  handoff.
- The live database: decision 4 set `granted`.

## Git state at handoff

- The primary checkout `juniper-ml/` is on another session's branch. Leave it.
- This arc's worktree `Juniper/worktrees/juniper-ml--feature--orchestrator-o5--20261222-1521--d8ad35f3` (branch
  `feature/orchestrator-o5`, #3071) is merged; remove it and its branch (approved), checking its `tmp/` first.
- The primary's `tmp/` holds this session's scratch: `orch-o5-scratch.db` (a copy of the live database with attempts
  36 to 43), `orch-o5-smoke-attempt-*` (those attempts' results), `orch-o5-smoke*.log`, `orch-o5-variants-qwen25.log`,
  `orch-o5-suite.log` and `orch-o5-pr-body.md`. §9.5 cites the attempt directories; keep them until §9.6 is written.

# Orchestrator: O7 is done; the code lives in juniper-orchestrator; line edits are certified; O8 or live line edits next

Continue the local-LLM orchestrator work arc of
`notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md` ("the orchestrator plan",
0.20.0, in juniper-ml), after phase O7. **Merge approval** for this work arc was granted by the Overtoad, and so was
**approval to remove this arc's merged worktrees and branches**. Cut no release unless the Overtoad asks.

**Written**: 2026-12-26 by Amp thread `T-01a2a9f5-6358-7494-a223-f70f94a76403`
(<https://ampcode.com/threads/T-01a2a9f5-6358-7494-a223-f70f94a76403>), on yamaguchi. It continued
`HANDOFF_2026-12-24_orchestrator-o6-dict-entry-live-o7-next.md` ("the predecessor"). Every `HANDOFF_*` file named here is
in juniper-ml's `prompts/thread-handoff_automated-prompts/`.

## The code moved

**The orchestrator's code, config, tests and CI now live in
[pcalnon/juniper-orchestrator](https://github.com/pcalnon/juniper-orchestrator)**
(`/home/pcalnon/Development/python/Juniper/juniper-orchestrator`), and juniper-ml keeps no copy. Code changes go
there; plan records go to juniper-ml. The orchestrator plan's §9.15 has the details.

| Lives in juniper-orchestrator | Stays in juniper-ml |
| --- | --- |
| `util/orchestrator/`, `util/local_llm/`, `conf/orchestrator/{tiers,triage,gates,services}.yaml`, `util/systemd/juniper-orch-*`, the four suites (`tests/test_orchestrator.py`, `_bounds`, `_git_containment`, `tests/test_local_llm.py`), frozen row-1 fixtures in `tests/fixtures/`, `docs/REFERENCE.md`, `AGENTS.md` | the orchestrator plan, `conf/orchestrator/decompositions/`, the persona `.claude/agents/orchestrator.md`, the launcher `scripts/wake_the_claude.bash`, the handoff directory, `util/open_signed_pr.py`, `reports/orchestrator-*` |

The code finds juniper-ml as the sibling of its own primary checkout (`cloud_dispatch.LAUNCHER`,
`sandbox.target_checkout`), and juniper-orchestrator's CI checks juniper-ml out beside it. Read
`juniper-orchestrator/AGENTS.md` before changing code there.

## Status

| Item | PR | State |
| --- | --- | --- |
| O7 assessment (plan §9.9) | juniper-ml#3103 | merged `a1fa41c2e` |
| Looser SEARCH match: unique fragment or wrapped Markdown sentence | juniper-ml#3104 | merged `d8a51dcaa` |
| Shadow round 3, line edits 9 of 12 (§9.10) | juniper-ml#3113 | merged `1c73ee792` |
| Excerpt line numbers never reach a file through a REPLACE | juniper-ml#3114 | merged `88c584504` |
| Round 4, 6 of 10; Overtoad no-go (§9.11) | juniper-ml#3115 | merged `f522ff784` |
| Tightened line-edit tasks (§9.12) | juniper-ml#3116 | merged `99b88ad9e` |
| Tightened round `le12`, 9 of 11 (§9.13) | juniper-ml#3123 | merged `664b8ecc6` |
| Certify `{T1, line-edit, qwen2.5-coder:7b, since 2026-12-25, requires: [names-line]}` | juniper-ml#3124 | merged `bc57d6630` |
| O7 step 1: `arc add --target REPO`, schema v5 (§9.14) | juniper-ml#3126 | merged `211f15ba6` |
| juniper-orchestrator created: public, rulesets `juniper-orchestrator-rules` and `juniper-no-direct-push`, first commit `88e3a46` | (new repo) | CI green; services deployed from it |
| O7 step 2: juniper-ml's copy removed (§9.15) | juniper-ml#3136 | merged `8627a6d81` |
| Backups cover juniper-orchestrator (runner list and tier-3 unit; 11 repos, 16 entries) | juniper-ml#3140 | merged `fbb17c842`; units reinstalled on yamaguchi |
| `juniper-local-llm` MCP server reinstalled from juniper-orchestrator, Amp registration restored | (host) | `util/ollama/check_host_record.py` passes every MCP line |

Live state at writing: `app/current` → `app/88e3a469f892` with `.deployed-from` naming juniper-orchestrator's
primary checkout; worker idle; queue empty (211 jobs done); watchdog 0 alerts. Certifications: dict-entry 3 of 3 live
attempts passed; **line-edit 0 of 0, not yet run live**. Open arcs: row10, row17, row11, row22, o5r2, le12, all
targeting juniper-ml.

## What the next session does

1. Verify the state (commands below).
2. Ask the Overtoad which comes next. Nothing below is authorized yet:
   - **First live line edits.** The line-edit certification has never run live. A live task must name its line
     ("line N of FILE, which reads exactly:"), or triage keeps it in shadow. Candidates would come from an open arc's
     decomposition, rewritten to name their lines.
   - **O8, local role agents** (plan §9 table and §11.3 item 3): adversarial checker, content verifier, component
     builder, researcher, link checker, each in shadow beside a cloud agent, certified like a task category.
   - **O9, the cloud budget** with Normal and High priority (§11.3 item 4), design first.
3. Do **not** queue o5r2's tasks 1 to 3 (round-2 copies of row 22's done tasks), and leave task 3's "release or publish"
   hard exclusion as it is (settled).

## Verify the starting state

```bash
P=~/.local/share/juniper/orchestrator
C="env -u ANTHROPIC_API_KEY $P/runner/bin/python $P/app/current/util/orchestrator/cli.py"
readlink $P/app/current; cat $P/app/current/.deployed-from   # .../juniper-orchestrator
$C status | grep -E '^certified|^worker|^queue|^watchdog'
O=/home/pcalnon/Development/python/Juniper/juniper-orchestrator
git -C $O fetch -q && git -C $O log -3 --oneline origin/main
gh api repos/pcalnon/juniper-orchestrator/rulesets --jq '.[].name'
git -C /home/pcalnon/Development/python/Juniper/juniper-ml log -3 --oneline origin/main
python3 /home/pcalnon/Development/python/Juniper/juniper-ml/util/ollama/check_host_record.py | grep MCP
```

Git state at writing: juniper-orchestrator `main` at `88e3a46`, clean. juniper-ml primary on `main` at `fbb17c842`
(plus this handoff's PR), with an uncommitted `.amp/settings.json` change that this arc did not make; leave it alone.
No worktree of this arc remains except this handoff's own.

## Rules this arc follows

- Temp files in the repo's `tmp/`, never `/tmp`; ad-hoc scripts in `util/ad-hoc/` of the repo they act on.
- Signed commits only; never `--no-gpg-sign`. Worktrees under `/home/pcalnon/Development/python/Juniper/worktrees/`,
  for juniper-orchestrator too.
- Orchestrator commands run with `env -u ANTHROPIC_API_KEY`. **Redeploy from juniper-orchestrator's primary checkout**
  after a merge there that touches `util/orchestrator/`, `util/local_llm/`, `conf/orchestrator/` or `util/systemd/`:
  `git pull -q --ff-only origin main && env -u ANTHROPIC_API_KEY bash util/orchestrator/deploy_services.bash`.
  After a change to `util/local_llm/`, also rerun `bash util/local_llm/install_mcp.bash` there.
- New attempt, pack and session results go to juniper-orchestrator's `tmp/orchestrator/`; results before 2026-12-26
  stay in juniper-ml's `tmp/orchestrator/`, where the database's rows name them.
- juniper-orchestrator pushes over HTTPS with `gh`'s login (no deploy key). Its required checks: `Quality Gate`,
  `Pre-commit`, `Tests (Python 3.12)` to `(3.14)`, `Analyze (python)`, `Guard PR base branch`. Merge there with
  juniper-ml's `util/safe_merge.py --repo juniper-orchestrator`.
- In juniper-ml, Sequence Safety fails a PR that deletes or renames a function, class or test method; waive an intended
  one with an `Allow-Symbol-Loss: <Class.name>` commit trailer (no wildcard). While juniper-ml's `main` is busy,
  `safe_merge.py` can fall behind three times and refuse; re-arm it.
- Never `pgrep -f` or `pkill -f` with a pattern your own shell's command line contains.
- Summaries name every document by filename and list changed files.

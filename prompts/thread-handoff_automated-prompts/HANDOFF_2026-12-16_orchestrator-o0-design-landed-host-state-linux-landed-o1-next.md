# Orchestrator: the O0 design and the Linux host-state gates landed; phase O1 next

Continue the local-LLM orchestrator work arc with phase O1 of
`notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md` ("the orchestrator plan").
**Merge approval** for this work arc was granted by the Overtoad. Cut no release.

**Written**: 2026-12-16 by Amp thread `T-01a27c11-f786-7022-a129-f37826f4d410`
(<https://ampcode.com/threads/T-01a27c11-f786-7022-a129-f37826f4d410>), on yamaguchi. Every `HANDOFF_*` file named here is
in `prompts/thread-handoff_automated-prompts/`.

## Status

| Item | PR | State |
| --- | --- | --- |
| Ollama install, benchmark, route-B MCP server, tuning | juniper-ml#2974 to #2977 | MERGED |
| yamaguchi Ollama record (`conf/hosts/yamaguchi/ollama.yaml`, `util/ollama/check_host_record.py`) | juniper-ml#2978 | MERGED (`04ad54da`) |
| Host-state gates on Linux; `conf/hosts/yamaguchi/expected.yaml` | juniper-ml#2979 | MERGED (`3b4e0828`) |
| Orchestrator design (O0) | juniper-ml#2980 | MERGED (the PR that adds this file) |
| O0 approval: the seven questions of the orchestrator plan's §11 | none | **the Overtoad's**; unanswered |
| O1: database, config, five-dimension `triage.py`, CLI `arc` / `task` / `status` | none | **next** |

## What the next session does

1. Verify the state (commands below).
2. If the Overtoad has answered the orchestrator plan's §11, record the answers in its §11 and Status line. O1 does not
   depend on them: build O1 either way, with §11's proposed values as defaults in `conf/orchestrator/*.yaml`.
3. Build O1 (the orchestrator plan's §9 row O1; design in §3, §4 and §7) under `util/orchestrator/` in a worktree, one
   signed PR, tests wired into `.github/workflows/ci.yml` and `docs/REFERENCE.md` (the "Running every suite" list and a
   Test Suite Reference entry; bump REFERENCE's version row), plus Utility Script Reference entries and a CHANGELOG
   entry. Done when row 1 (below) is taken in from its handoff file, decomposed by hand into tasks, and every task
   triaged with reasons, and the scorer's boundaries and the hard exclusions are tested with asymmetric cases.
4. Merge under the arc's approval once CI is green; then stop at the O1/O2 phase boundary with a new handoff.

## Facts the next session needs (verified 2026-12-16)

- **Row 1**, the first workload: row 1 of `prompts/latest-handoff-prompts/handoff_2026-12-12_latest-handoff-prompts-list-1.md`
  (that file is modified, uncommitted, in the primary checkout `juniper-ml/`, which is on branch
  `cursor/technical-documentation-upkeep-refused-result`, not `main`). It continues
  `HANDOFF_2026-12-14_lmu-followups-residue-ml2967-ml2968-harcot36-landed-ml2763-next.md`, whose next item is
  juniper-ml#2763's teardown (ruling S-Q1). Its process-kill code hits the hard exclusion "orphan reaper or worker kill"
  in `util/local_llm/triage.py`, so it must triage to the cloud tier.
- **Row 15** in that file is "Defect Register"; the Overtoad's list called row 15 "juniper-canopy end-to-end validation"
  (the orchestrator plan's §11 question 6).
- **Context budget**: parent `AGENTS.md` 40,177 B, `juniper-ml/AGENTS.md` 27,915 B, `juniper-cascor/AGENTS.md`
  57,109 B, the juniper-ml memory index `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/memory/MEMORY.md`
  24,762 B (375 files). Hence the context pack of the orchestrator plan's §5.2.
- **Local models**: one loaded at a time; load 5.2 s (`qwen2.5-coder:7b`) to 10.4 s (`gpt-oss:20b`), from
  `reports/ollama-bench/2026-12-16-fa-q8/results.jsonl`. Aliases: `juniper-local-fast` → `qwen2.5-coder:7b`;
  `juniper-local-quality` does not exist yet.
- **Route-B call log** `~/.local/state/juniper/local_llm/calls.jsonl` holds 1 call.
- **yamaguchi host gates** (`python3 util/host_state_check.py`): 6 of 7 adopted gates pass. G-SEC fails on two
  findings the Overtoad has not acted on: seven recovery-code files under `~/.gnupg/recovery_keys/` and `~/.ssh/`, and
  `~/.ssh/config` open to group or others. G-ALIAS and G-SIGN are not adopted (reasons in the file).
- `diff-cover` is not installed anywhere (needed in O2 for P5).
- Repo gotchas: tests build subprocess environments with `tests.redacted_env.RedactedEnv`; moving a test helper trips
  the Sequence Safety symbol screen, waived with an `Allow-Symbol-Loss: method:Class.name, ...` commit trailer; never
  `pkill -f` from an agent shell (it can kill the tool's own shell); the worktree has no pre-commit hook, so run
  `/opt/miniforge3/bin/pre-commit run --files <files>` and
  `npx --no-install markdownlint-cli2 --config .markdownlint.yaml <file>`; commits must be signed (`%G?` = `G`).

## Verification commands

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml && git fetch -q origin
gh pr view 2979 --repo pcalnon/juniper-ml --json state,mergeCommit -q '.state+" "+.mergeCommit.oid'
gh pr view 2980 --repo pcalnon/juniper-ml --json state,mergeCommit -q '.state+" "+.mergeCommit.oid'
git show origin/main:notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md | sed -n 1,12p
python3 util/host_state_check.py --section gpu --section svc --check; echo "exit $?"   # from an origin/main worktree
python3 util/ollama/check_host_record.py; echo "exit $?"
curl -s http://127.0.0.1:11434/api/version
```

## Git state at handoff

- The primary checkout `juniper-ml/` is on `cursor/technical-documentation-upkeep-refused-result` with uncommitted
  changes that belong to other sessions (`.amp/settings.json`, the handoff list). Leave them alone.
- Worktrees from this arc under `worktrees/`: `juniper-ml--feature--ollama-local-llm--20261215-1801--c12120c8`,
  `juniper-ml--feature--host-state-gates-linux--20261216-0906--04ad54da` and
  `juniper-ml--feature--orchestrator-design--20261216-0922--04ad54da`. Their branches are merged; removing them and the
  merged remote branches needs the Overtoad's approval (check each `tmp/` under the retention rule first).

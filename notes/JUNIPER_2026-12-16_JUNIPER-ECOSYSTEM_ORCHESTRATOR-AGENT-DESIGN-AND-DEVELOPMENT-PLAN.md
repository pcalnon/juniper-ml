# Orchestrator agent: design and development plan

- **Project**: Juniper ecosystem (host yamaguchi; the plan lives in juniper-ml)
- **Author**: Paul Calnon
- **Date**: 2026-12-16
- **Version**: 0.31.0 (2026-12-30)
- **Status**: O0 is approved: the Overtoad answered §11 on 2026-12-18 and 2026-12-19 (§11.1), and §11.3 records how each answer applies. O1, O2 and O3 are built and merged (§9.1 to §9.3). O3's first real cloud launch ran on 2026-12-19: a dispatched Opus session wrote row 1's task 8 (§9.3, "The first real launch"), and on 2026-12-20 a follow-up reached a real session, which met O3's done-when. O4 is built and met its done-when on 2026-12-22: 48 hours of the worker under the watchdog, 584 passes with no alert, no stuck lease and no orphaned sandbox (§9.4). O5 is built and has its data (§9.5 to §9.7). Round 1's 46 shadow attempts left no (model, category) pair at the certification bar, and the Overtoad ruled no-go on all four. Round 2 re-cut the categories by edit shape: in 84 attempts, both models clear the bar for dict-entry edits (qwen2.5-coder:7b 9 of 10, qwen3:8b 10 of 10) and no other shape does. On 2026-12-23 the Overtoad ruled go for dict-entry on qwen2.5-coder:7b and no-go on every other pair, which met O5's done-when. O6 is built and met its done-when on 2026-12-24 (§9.8): the certification is in `conf/orchestrator/tiers.yaml`, automatic de-certification is active, and the first three live dict-entry attempts (row 22's tasks 1 to 3) passed every gate and the lead's review, and are landed and verified. O7 is assessed (§9.9): none of §7.6's original criteria is met, and the move waits for the looser SEARCH match and the Overtoad's word on the new repository. The looser SEARCH match shipped and shadow round 3 ran (§9.10): qwen2.5-coder:7b's line edits reached 9 of 12 approved, one short of the bar. A fourth round, after a REPLACE line-number fix, gave 6 of 10 (§9.11), and the Overtoad ruled no-go on line edits, with the tasks tightened before any new round (§9.12). On the tightened tasks, qwen2.5-coder:7b reached 9 of 11 approved, every one on its first round, which clears the bar, and on 2026-12-25 the Overtoad certified line edits on qwen2.5-coder:7b for tasks that name their line (§9.13). O7's first step is built (§9.14): each arc names the repository it works on, and the Overtoad named the new repository `juniper-orchestrator`, with the decompositions staying in juniper-ml. O7's second step moved the code there on 2026-12-26 (§9.15): the services run from juniper-orchestrator, and juniper-ml keeps the plan, the decompositions and the persona. The first live line edits ran on 2026-12-26 (§9.16): five of seven passed every gate and the lead's review and are landed and verified, two failed and are escalated, and the certification holds at 5 of its last 7. O8's design is approved (§12; the Overtoad's answers of 2026-12-26 are §12.7); nothing of it is built. On 2026-12-27 a probe the Overtoad asked for found that gpt-oss:20b runs on yamaguchi and answers a checker-sized unit in 10 to 18 seconds (§12.1), and the Overtoad ruled the same day that it joins the checker's first round at the maximum thinking level practicable, which a measurement puts at `medium` (§12.7). O8a is built and its first round replayed the checker over 100 recorded units (§9.17): no model clears the bar; gpt-oss:20b named the defect on 10 of 39 defective units with 4 false alarms in 61, and the two qwen models flag most sound diffs. Round 2 replayed the same units with the two settings the Overtoad chose (§9.18), and neither clears the bar: qwen3-coder:30b named 9 of 39 with 19 false alarms, gpt-oss:20b at `high` under an 8,192-token cap named 3 and lost 38 replies of 100, and the three runs together name 16 of 39. On 2026-12-28 the Overtoad set gpt-oss:20b back to `medium`, had a "no break reported" filter added to the checker, and asked for a line check in code (§9.19): the first two are built and deployed, and the design of the third (§12.8) comes with a prototype that puts a finding on 30 of the 39 defective units and on none of the 61 sound ones, 27 of the 30 on diffs a gate had already failed. On 2026-12-29 the Overtoad accepted all five of §12.8's recommendations: the line check is to be built in juniper-orchestrator and run in shadow on every local attempt, held to §12.7's bar over unseen units, and the model checker stays as it is until those numbers are in. O8e built it (§9.20): since 2026-12-29 it runs in shadow on every local attempt, and replayed over the 100 units it puts a finding on 30 of the 39 defective ones and none of the 61 sound ones, as the prototype did. A stopped worker no longer records its attempt as the model's failure (juniper-orchestrator#6). The first 11 unseen units came from eleven new line-edit tasks on 2026-12-29 (§9.21): all passed every gate, the lead approved 10, and the check put a finding on 2 of the 10 sound units and none on the 1 defective one, against a bar that needs 30 units with 10 defective. Ten corrected lines landed. On 2026-12-30 the eleventh task failed under a tightened check on both models, a lead's rework began to count in a model's live record (juniper-orchestrator#7), which puts line edits on qwen2.5-coder:7b at 8 of the last 10, and the `say` rule's false alarms and miss were traced to their causes with no rule changed (§9.22). A second batch of 39 line-edit tasks then brought the unseen units to 45, of which 2 are defective against the 10 the bar needs: every gate-passing diff was the lead's reference exactly, the one new defective unit failed a gate and the check named it, and the batch's one live attempt, malformed, de-certified line edits on qwen2.5-coder:7b, so the batch ran in shadow on both models and landed nothing (§9.23). No certification is proposed.
- **Builds on**: `notes/JUNIPER_2026-12-15_JUNIPER-ECOSYSTEM_OLLAMA-LOCAL-LLM-INSTALL-AND-INTEGRATION-PLAN.md` ("the Ollama plan"): its benchmark (§5.6), routes and triage (§6), and the orchestrator sketch (§7) that this document replaces.

The orchestrator is a deterministic control plane in code, plus an agent that operates it. The control plane holds every work arc's state in a database, triages each task on five scored dimensions, and hands work to the cheapest model tier that can do it safely: a local Ollama model, Opus at a chosen effort, or Fable for the hardest work. An agent persona reads and drives it, but no decision that matters lives only in a model's context.

Local models do not touch a live Juniper repository until each passes the prerequisite gates of §6 in disposable sandboxes. Until then they run in **shadow mode**: the cloud tier does the real work, a local model attempts the same task in a throwaway checkout, and the two results are compared. That produces the quality data the gates need without risking a repository, and it starts with row 1 of the open work arcs (§8).

---

## 1. Why build it now, and what changes from the Ollama plan

The Ollama plan's §7 gated an orchestrator on 20 recorded route-B tasks. The Overtoad has now directed the work. The route-B call log, `~/.local/state/juniper/local_llm/calls.jsonl`, holds **1** call (2026-12-16), so the gate's data does not exist and cannot drive the design. This plan replaces §7's gate with the shadow-mode evidence of §6.3, which the orchestrator itself generates.

What stays from the Ollama plan: the triage's hard exclusions (§6.3 there; `util/local_llm/triage.py`), the rule that a local model never pushes, merges, signs or releases, roles named by alias rather than by model (ruling 3), and all three harnesses able to reach the local tier (ruling 4).

## 2. Two findings that shape the design (validated 2026-12-16)

### 2.1 The project's rules do not fit a local model's context as files

Prerequisites 1 and 2 (§6) ask a local model to load AGENTS.md and the memory files first. Measured on this host:

| File                                                                                                           | Bytes  | About, in tokens |
|----------------------------------------------------------------------------------------------------------------|--------|------------------|
| `Juniper/AGENTS.md` (parent)                                                                                   | 40,177 | 10,000           |
| `juniper-ml/AGENTS.md`                                                                                         | 27,915 | 7,000            |
| `juniper-cascor/AGENTS.md`                                                                                     | 57,109 | 14,000           |
| `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/memory/MEMORY.md` (index of 375 files) | 24,762 | 6,000            |

A juniper-ml task would spend about 23,000 tokens of `qwen2.5-coder:7b`'s 32,768 on context before the task text, and the benchmark measured 11.9 s of prefill at about 20,000 tokens (Ollama plan §5.6). A cascor task does not fit at all. So the orchestrator compiles a **context pack** per task (§5.2): the hazards verbatim, the conventions that apply to the files in scope, and the memory entries whose names match the task, with a token budget and a coverage check. Loading the files whole is not an option.

### 2.2 One local model is loaded at a time

`OLLAMA_MAX_LOADED_MODELS=1` (Ollama plan §6.1), and a model takes 5.2 s (`qwen2.5-coder:7b`) to 10.4 s (`gpt-oss:20b`) to load (`reports/ollama-bench/2026-12-16-fa-q8/results.jsonl`). Local work is therefore a **single serial queue**. A multi-model difficulty probe (§4.4) runs its models one after another and pays one load per model, and a training run on the GPU pauses the queue rather than sharing it.

## 3. Architecture

```diagram
┌──────────────────────── harnesses (Claude Code, Amp, Cursor, a terminal) ─────────────────────────┐
│                          juniper-orch CLI  /  juniper-local-llm MCP server                        │
└───────────────────────────────────────────────┬───────────────────────────────────────────────────┘
                                                │
┌───────────────────────────────────── control plane (util/orchestrator/) ──────────────────────────┐
│  intake ──▶ decompose ──▶ triage ──▶ plan route ──▶ dispatch ──▶ verify ──▶ review ──▶ record     │
│                                                                                                   │
│  ┌──────────────┐  ┌───────────────┐  ┌──────────────┐  ┌──────────────┐  ┌────────────────────┐  │
│  │ state.db     │  │ context packs │  │ handoff      │  │ gate runner  │  │ status / metrics   │  │
│  │ (SQLite WAL) │  │ (cache)       │  │ generator    │  │ (P3 to P7)   │  │ (CLI, JSON, prom)  │  │
│  └──────────────┘  └───────────────┘  └──────────────┘  └──────────────┘  └────────────────────┘  │
└───────┬─────────────────────────────┬────────────────────────────────┬────────────────────────────┘
        │                             │                                │
┌───────▼──────────┐        ┌─────────▼──────────────┐        ┌────────▼───────────────────┐
│ local worker     │        │ cloud sessions         │        │ watchdog (systemd timer)   │
│ (systemd user    │        │ wake_the_claude.bash   │        │ worker alive, Ollama up,   │
│  service, serial)│        │ --print --model        │        │ GPU contention, stuck      │
│ Ollama :11434    │        │ --effort; one worktree │        │ tasks, disk                │
│ sandbox worktrees│        │ per session            │        │                            │
└──────────────────┘        └────────────────────────┘        └────────────────────────────┘
```

- **Control plane in code.** Triage, routing, gate verdicts and state transitions are Python functions with tests. A model may propose (a decomposition, a difficulty estimate), and the code decides. This keeps decisions reproducible and survives the mandatory thread handoff (juniper-ml AGENTS.md § Thread Handoff), because nothing lives only in a context window.
- **One database.** `~/.local/state/juniper/orchestrator/state.db`, SQLite in WAL mode. It holds arcs, tasks, attempts, sessions, gate results, model certifications and the work queue (§7.4 explains why the queue is a table, not a broker). Under `~/.local/state/`, not `tmp/`, because other processes must find it at a fixed path (Juniper AGENTS.md § Temporary files).
- **The agent persona.** `.claude/agents/orchestrator.md` operates the CLI: it reads status, decomposes an arc when asked, reviews returned work, and writes handoff prompts through the generator. It never writes code itself and never merges; merges stay with a cloud session holding the Overtoad's approval, as today.
- **Where it lives.** `util/orchestrator/` in juniper-ml first, next to `util/local_llm/` and `util/ollama/`, with the existing test, lint and CI wiring. A dedicated repository is decided in phase O7 (§9) against stated criteria.

## 4. Triage

### 4.1 Five scored dimensions

Each task is scored 0 to 3 on the five dimensions the Overtoad named. The scorer is deterministic first: signals from the task text, the files and repositories named, the diff size of similar past tasks, and whether a mechanical check exists. A local model may suggest scores, which can only raise them.

| Dimension       | 0                          | 1                      | 2                               | 3                                                       |
|-----------------|----------------------------|------------------------|---------------------------------|---------------------------------------------------------|
| **Size**        | one function or text block | one file               | 2 to 5 files, one repo          | more than 5 files, or more than one repo                |
| **Complexity**  | mechanical                 | local logic            | interacting modules             | concurrency, state machines, cross-service protocol     |
| **Criticality** | docs, notes, scratch       | tests, tooling         | shipped library or service code | an AGENTS.md hazard, data contract, security or release |
| **Difficulty**  | known recipe               | a recipe with judgment | root cause unknown              | no prior art in the project                             |
| **Creativity**  | none                       | naming and wording     | an API or file design           | architecture or research design                         |

Hard exclusions come first and override the scores: every rule in `util/local_llm/triage.py`'s `EXCLUDED_TOPICS` and `EXCLUDED_PATHS` forces criticality 3.

### 4.2 Tiers and efforts

| Tier | Executor                                               | Chosen when                                                                             |
|------|--------------------------------------------------------|-----------------------------------------------------------------------------------------|
| T0   | `juniper-local-fast` (`qwen2.5-coder:7b`)              | every score 0 or 1, total at most 3, a mechanical check exists                          |
| T1   | `juniper-local-quality` (`gpt-oss:20b`, to be aliased) | total at most 5, criticality at most 1, complexity at most 2, a mechanical check exists |
| T2   | Opus, effort `medium` or `high`                        | criticality at most 2 and difficulty at most 2                                          |
| T3   | Opus, effort `max`                                     | criticality 3, or difficulty 2 with complexity 3                                        |
| T4   | Fable, effort `high` or `max`                          | difficulty 3, or creativity 3, or an arc-level plan, root-cause hunt or design review   |

The effort within a tier follows the highest score: `medium` for at most 1, `high` for 2, `max` for 3. T0 and T1 apply only after the model is certified for the task's category (§6.3); before that they run in shadow mode only. Model IDs are read from `conf/orchestrator/tiers.yaml`, so a paid Ollama cloud model can stand behind a role later without code changes (Ollama plan ruling 3).

### 4.3 Arc-level triage

An arc is triaged twice. First as a whole, to choose the **lead**: the tier of the session that owns the arc, holds its state, and reviews every task's result. The lead is never below T2. Then each task the lead or the decomposer produces is triaged on its own, and may go lower than the lead. The decomposition itself is an arc-level design act, so a T4 session writes it for any arc whose whole scores difficulty or creativity 3.

### 4.4 Ambiguous difficulty: the multi-model probe

When the deterministic scorer cannot place difficulty (no similar past task, or signals that disagree), the orchestrator runs a **probe**: the same task goes to two or three local models in separate sandboxes, one after another (§2.2). Each result is scored by the task's mechanical check, and the results are compared with each other. Probes run only in sandboxes and only for tasks the hard exclusions do not cover.

| Probe outcome                                                          | Read as      |
|------------------------------------------------------------------------|--------------|
| every model passes the check, and the diffs agree on the changed lines | difficulty 0 |
| some pass, or all pass with different approaches                       | difficulty 1 |
| none passes, but one gets partway (some tests green)                   | difficulty 2 |
| none gets partway, or every model fails differently                    | difficulty 3 |

This is a first-order estimate only, as the request says. Its cost is bounded: about 5 to 10 s of load per model plus generation, and a probe is capped at three models and 15 minutes. The estimate and the real outcome are both recorded, so the mapping can be recalibrated.

### 4.5 Escalation

A local attempt that fails its gates (§6.2), produces malformed output, or exceeds two attempts escalates one tier with a summary of what was tried. A cloud task escalates from T2 to T3, or T3 to T4, only when its lead asks. Nothing de-escalates mid-task.

## 5. Handoffs and session communication

### 5.1 Two kinds of handoff prompt

- **Full handoff**, for any session new to the arc. It is a compliant Juniper handoff prompt: the structure of `notes/JUNIPER_2026-02-23_JUNIPER-ML_THREAD-HANDOFF-PROCEDURE.md`, the arc's rulings and approvals, the verified state with the commands that check it, the git state, every referenced document by filename (Juniper AGENTS.md § Cross-Project Conventions), and the task's acceptance checks.
  The generator fills a template from the database and the arc's ledger, and `prompt-validator`'s rubric (`prompts/agent_templates/RUBRIC.md`) checks it before dispatch. It is archived under `prompts/thread-handoff_automated-prompts/` with the existing filename convention.
- **Follow-up**, for a session that already holds the arc's state: the task, its acceptance checks, and what changed since that session's last report. The generator chooses this form only when the database shows that session received a full handoff for the same arc and has not been handed off since.

A local model always gets a full handoff, compiled into its context pack, because it keeps no state between calls.

### 5.2 The context pack

The pack is what makes prerequisites 1 and 2 (§6.1) fit a local model. It is built per task, cached by the hashes of its inputs, and capped at a token budget (default 8,000 for T0, 12,000 for T1):

1. Every hazard section of the applicable AGENTS.md files, verbatim (juniper-ml's "Hazards (resident)" and the parent's mandatory conventions). These are never summarized.
2. The conventions that apply to the files in scope: file headers, naming, line length, test markers and coverage threshold, script placement, the `tmp/` rule.
3. The memory files whose names or descriptions match the task, by score, until the budget is reached.
4. The full handoff text for the task.

A coverage check fails the pack, and so the dispatch, if any hazard section is missing or truncated. The pack's own size and the token counts Ollama reports are recorded, so the budget can be tuned.

### 5.3 How sessions talk to each other

- **Through the database.** A session reports by writing an attempt row (result, diff path, gate verdicts, notes), and the lead reads it. This works for every harness, because each can run the CLI.
- **Cloud sessions are launched** headless with `scripts/wake_the_claude.bash --print --model <id> --effort <level>` and a `--file` handoff, one worktree per session. Its existing session-ID persistence lets the orchestrator send a follow-up to the same session.
- **Amp threads** are reached through Amp's own thread messaging when the operator runs the orchestrator from Amp; the CLI prints the message and the thread link, and the reply comes back as an attempt row.
- **The Overtoad's decisions** (merges, releases, signing, rulings) are rows in a `decisions` table with a `waiting` state. The orchestrator never makes one, and the status view lists them first.

## 6. Prerequisites before a local model works on a live repository

### 6.1 The seven requirements, made checkable

| #  | Requirement                                                | How it is enforced                                                                                                                                                                         |
|----|------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| P1 | AGENTS.md first: role, behaviour, requirements, procedures | the context pack (§5.2) with its hazard coverage check; the role preamble names the model's tier and what it may not do                                                                    |
| P2 | use and maintain the memory files                          | matching entries are in the pack; a local model may **propose** a memory entry in its result, and the lead reviews it and writes it. It never writes `~/.claude/projects/*/memory/` itself |
| P3 | formatting, standards, procedures                          | the repo's own pre-commit hooks run in the sandbox (`pre-commit run --files` on the changed files); any failure fails the attempt                                                          |
| P4 | correct, sound, secure, tested code                        | flake8, mypy and bandit through those hooks; the repo's tests for the touched modules; then the lead's review of the diff, recorded as approve or reject with a reason                     |
| P5 | 95% unit coverage                                          | `diff-cover` at 95% on the lines the attempt changed, against coverage from the repo's own test run. Repo-wide coverage stays at each repo's own threshold (80% today)                     |
| P6 | regression tests for found regressions                     | a bug-fix task must add a test that **fails on the base commit and passes on the attempt**; the gate runner checks both                                                                    |
| P7 | integration tests where appropriate                        | the task spec says whether one is required; when it does, the gate runs it                                                                                                                 |

`diff-cover` is not installed in any environment yet (12.0.0 is on PyPI); phase O2 adds it to the sandbox runner's environment.

### 6.2 The gate runner

One function runs P3 to P7 for an attempt in its sandbox and returns a verdict per gate with its log. The same runner serves shadow mode, probes, and later live work, so the certification evidence and the live checks are the same checks.

### 6.3 Shadow mode and certification

- **Sandbox only, enforced in code.** A sandbox is a worktree under `worktrees/` named `sandbox--<repo>--<task>--<timestamp>`, with its push URL set to an invalid value (`git remote set-url --push origin DISABLED`) and no credentials in its environment.
  The runner refuses to start a local attempt anywhere else until the model is certified. Sandboxes are deleted after evaluation, and their results are kept in the database and under the primary's `tmp/orchestrator/` per the `tmp/` retention rule. Nothing from a sandbox is ever pushed, PR'd or merged.
- **Shadow pairs.** For a task the cloud tier executes for real, the local tier attempts the same task in a sandbox from the same base commit. The gate runner judges both, and the lead's review compares them.
- **Certification** is per model and per task category (docstrings, unit tests, small fixes, log summaries, ...). A model is certified for a category after 10 shadow attempts in it with all of P3 to P7 passing on at least 8, and the lead approving at least 8 without rework. The Overtoad confirms each certification before live use (§11). A certified model that fails 3 of its last 10 live attempts in a category loses that certification automatically.

### 6.4 Categories as assignments

The request asks whether a local model could own a category, such as all tests for one repository. The design supports it: a category maps to a model in `conf/orchestrator/tiers.yaml`, and certification is per category. The benchmark suggests a starting hypothesis to test, not a decision: `gpt-oss:20b` for test drafting (12 of 12 tasks, the quality choice) and `qwen2.5-coder:7b` for one-shot drafts such as docstrings and commit messages (the only model meeting the one-shot bar). Shadow data decides each assignment.

## 7. Infrastructure

### 7.1 Single-purpose scripts (`util/orchestrator/`)

| Script              | Does one thing                                                                                                                    |
|---------------------|-----------------------------------------------------------------------------------------------------------------------------------|
| `triage.py`         | scores a task on §4.1 and returns tier, effort and reasons (extends `util/local_llm/triage.py`, whose hard exclusions it imports) |
| `context_pack.py`   | builds and caches a task's pack (§5.2) and checks hazard coverage                                                                 |
| `handoff.py`        | renders a full or follow-up handoff from the database (§5.1)                                                                      |
| `sandbox.py`        | creates, locks down and removes sandbox worktrees (§6.3)                                                                          |
| `local_attempt.py`  | runs one local attempt in a sandbox: pack, prompt, apply the returned diff, record                                                |
| `gates.py`          | runs P3 to P7 on an attempt (§6.2)                                                                                                |
| `cloud_dispatch.py` | launches or messages a cloud session through `wake_the_claude.bash`                                                               |

### 7.2 Orchestration scripts

- `juniper-orch` (the CLI, `util/orchestrator/cli.py`): `arc add`, `arc decompose`, `task triage`, `task dispatch`, `probe`, `shadow`, `review`, `status`, `decisions`.
- `arc_runner.py`: walks one arc's ready tasks in dependency order, dispatches each to its tier, and stops at any decision that needs the Overtoad.
- `probe.py`: the multi-model probe (§4.4), built from `sandbox.py`, `local_attempt.py` and `gates.py`.

### 7.3 Configuration

`conf/orchestrator/tiers.yaml` (tiers, model IDs and aliases, efforts, category assignments), `conf/orchestrator/triage.yaml` (score thresholds), `conf/orchestrator/gates.yaml` (coverage floor, retry budget, probe caps). Each is validated at load, and an invalid file stops the CLI with exit 2, as `util/host_state_check.py` does with `expected.yaml`.

### 7.4 Database, queue and caching

- **SQLite, WAL mode**, with a schema version and forward-only migrations in code. One host and a handful of writers do not justify a server database.
- **The queue is a table**: `queue(task_id, tier, state, leased_by, lease_expires)`. A worker leases a row in a transaction and renews the lease while it works; the watchdog returns expired leases. A broker (Redis, RabbitMQ) would add a service to run and secure for a serial local queue and a few cloud sessions; the table gives the same guarantees here. Revisit only if a second host joins (turing).
- **Caching**: context packs by input hash; Ollama keeps the current model loaded (`OLLAMA_KEEP_ALIVE`), and the worker orders queued local tasks by model to avoid reloads; triage results by task hash.

### 7.5 Services, watchdog and visibility

- `juniper-orch-worker.service`, a systemd **user** service: the serial local worker. It checks free VRAM before each task (as `util/local_llm/mcp_server.py` does) and waits while a training run holds the GPU.
- `juniper-orch-watchdog.timer`, every 5 minutes: worker alive, Ollama answering, expired leases, attempts running longer than their budget, sandboxes older than a day, free disk. It records findings in the database and can send a push notification for a stuck arc.
- **Visibility**: `juniper-orch status` (arcs, the queue, waiting decisions, per-tier counts, local tokens served and cloud sessions launched) with `--json`; a Prometheus textfile written by the watchdog with `prometheus_client`'s `write_to_textfile` (juniper-observability has no textfile helper), so existing dashboards can graph it; and per-arc ledgers rendered from the database into the arc's notes file on request.

### 7.6 A dedicated repository

The Overtoad approved moving the orchestrator to its own repository whenever convenient (§11.2 item 1), so the criteria this section once set (another host runs it, a second project uses it, or its release cadence diverges from juniper-ml's) no longer gate the move. Phase O7 makes it at a phase boundary, when no orchestrator PR is open.

### 7.7 Documentation

`docs/REFERENCE.md` gains an Orchestrator section (operation, tiers, gates, shadow mode, rollback), each script gets a Utility Script Reference entry and each test suite a Test Suite Reference entry, and this plan records each phase's result. AGENTS.md changes only if the work finds a new hazard, under its memory budget.

## 8. The first workload: row 1 of the open work arcs

Row 1 of `prompts/latest-handoff-prompts/handoff_2026-12-12_latest-handoff-prompts-list-1.md` continues `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-14_lmu-followups-residue-ml2967-ml2968-harcot36-landed-ml2763-next.md`. Its next item is juniper-ml#2763's teardown (ruling S-Q1), one PR, merge approved, no release.

- **Expected triage**: the arc's lead is T3 or T4 (process teardown is concurrency-heavy and touches the orphan-kill paths). The task itself hits the hard exclusion "orphan reaper or worker kill", so it is criticality 3 and goes to the cloud tier for real.
- **Shadow use**: the tests and docstrings around the change are category candidates. A local model attempts them in a sandbox from the same base, and the gate runner and the lead compare. Nothing from the sandbox lands.
- **What it validates**: arc intake from a handoff file, decomposition, triage with a hard exclusion, a full handoff generated for a cloud session, shadow pairs, and the status view.

The later rows the Overtoad listed (10 Python 3.15 integration, 17 CI tools reevaluation, 11 incomplete work arcs, 22 logging refactor, and the canopy end-to-end validation) follow in that order. The last is the arc the request named "juniper-canopy end-to-end validation": matched by its Work Arc Name, as §11.1 answer 6 directs, it is "Canopy End to End Validation" (session "Canopy Phase-16 Linux Host Checks Recorded Items"), row 13 in the file, not row 15 ("Defect Register").

## 9. Phases

| Phase | Delivers                                                                             | Done when                                                                                                                                                     |
|-------|--------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------|
| O0    | this design                                                                          | the Overtoad approves it, with answers to §11                                                                                                                 |
| O1    | database, config, `triage.py` (five dimensions), the CLI's `arc` / `task` / `status` | row 1 is taken in, decomposed by hand into tasks, and every task triaged with reasons; tests for the scorer's boundaries and the hard exclusions              |
| O2    | `sandbox.py`, `context_pack.py`, `local_attempt.py`, `gates.py`, `probe.py`          | a local attempt and a three-model probe run end to end in sandboxes on a row 1 task; the gate runner's verdicts tested against known-good and known-bad diffs |
| O3    | `handoff.py`, `cloud_dispatch.py`, the agent persona                                 | a generated full handoff passes the rubric and launches a real Opus session on row 1; a follow-up reaches the same session                                    |
| O4    | the worker and watchdog services, metrics                                            | 48 hours of the worker under the watchdog with no stuck lease and no orphaned sandbox                                                                         |
| O5    | local self-checking (§11.3, item 2), then shadow mode across rows 1, 10, 17, 11, 22  | certification data for at least two categories; the Overtoad's go or no-go per model and category                                                             |
| O6    | certified local work on live repos                                                   | the first certified category runs live, with the automatic de-certification rule active                                                                       |
| O7    | the move to a dedicated repository (§7.6)                                            | the orchestrator's code, config, tests and CI run from its own repository, and juniper-ml keeps no copy                                                       |
| O8    | local role agents (§11.3, item 3)                                                    | each role runs on a local model in shadow, and its findings are compared with a cloud agent's on the same work                                                |
| O9    | the cloud budget with Normal and High priority (§11.3, item 4)                       | a design the Overtoad approves; `dispatch` then enforces token shares, measured over one usage window                                                         |

Each phase lands as its own signed PR from a worktree, with tests wired into CI and the docs of §7.7. A phase that misses its done-when stops, and this plan records why.

### 9.1 O1 result (2026-12-17)

O1 met its done-when. `util/orchestrator/` holds `config.py` (loads and validates `conf/orchestrator/tiers.yaml`, `triage.yaml` and `gates.yaml`, with §11's proposed values as defaults),
`db.py` (the database of §7.4 with arcs, tasks and every triage; later phases add tables as migrations), `triage.py` (§4.1 to §4.3) and `cli.py` (`arc add`, `arc decompose`, `task add`, `task triage`, `status`). `tests/test_orchestrator.py` tests every tier threshold from both sides and every hard exclusion from a sample and a near miss. A scratch run against 18 mutants of the code (a boundary moved, a rule dropped, a raise allowed to lower, the lead's floor ignored) failed the suite for all 18.

Row 1 was taken in from its handoff file and decomposed by hand into nine tasks, committed as `conf/orchestrator/decompositions/2026-12-14_lmu-followups-ml2763.yaml`. The arc's lead is T3 at effort `max`, as §8 expected. Every task was triaged with reasons:

| # | Task                                                      | Tier and route                           | Why                                           |
|---|-----------------------------------------------------------|------------------------------------------|-----------------------------------------------|
| 1 | Settle a gone leader whose group lives                    | T4, Fable `max`                          | category `design-review`; criticality 3       |
| 2 | Prove at runtime that `setsid` did not fork               | T3, Opus `max`                           | `util/experiment_stack.bash` is a hazard path |
| 3 | Port `group_kill_refusal` to bash                         | T3, Opus `max`                           | the same                                      |
| 4 | Teardown signals the verified leader's group              | T3, Opus `max`                           | the same, and process signaling               |
| 5 | Update the launcher tests and cleanup helpers             | T3, Opus `max`                           | `tests/process_cleanup.py` is a hazard path   |
| 6 | Update the kill-group mutation checks                     | T3, Opus `max`                           | process signaling                             |
| 7 | Run the census, mutants and `s8` in the sandbox           | T3, Opus `max`                           | process signaling                             |
| 8 | Document the change (`docs/REFERENCE.md`, `CHANGELOG.md`) | T1, shadow; T2 Opus `high` does the work | total 4, criticality 0, a mechanical check    |
| 9 | Open the signed PR and merge it                           | T3, Opus `max`                           | commit signing, release wording               |

What building O1 found:

- **The route-B exclusions miss process-kill work.** `util/local_llm/triage.py` matches `reaper`, `orphan` and `KILL_WORKERS`, so a task that says "kill -- -PGID" in `util/experiment_stack.bash` passed it. `triage.py` adds its own criticality-3 rules: process signaling (`kill`, `killpg`, `setsid`, process groups), the data contract, security, and the paths `util/experiment_stack.bash`, `util/isolated_stack.bash` and `tests/process_cleanup.py`. The MCP server's rules are unchanged.
- **Word signals score a task's subject, not its work.** The docs task names the teardown it documents and first scored complexity 3. A task whose every file is documentation now has complexity at most 1.
- **Row 1 offers one shadow candidate.** Every code and test task touches a hazard path, so only task 8 can be shadowed. Shadow data for certification (O5) will come mostly from rows 10, 17, 11 and 22.
- **§4.2's T1 rule had no complexity limit**, so a complexity-3 task at criticality 0 or 1 with a total of at most 5 reached T1. §11 question 8 asked whether to cap it; the Overtoad's answer added T1's `max_complexity: 2` (§11.3).

### 9.2 O2 result (2026-12-17)

O2's machinery met its done-when; no local model has yet produced a valid change for task 8. `util/orchestrator/` gains `sandbox.py`, `context_pack.py`, `gates.py`, `local_attempt.py` and `probe.py`, the CLI gains `attempt` and `probe`, and the database gains `attempts` and `probes` (schema version 2). `tests/test_orchestrator.py` tests the gate runner against known-good and known-bad diffs, each failure landing in its own gate, plus the edit blocks, sandboxes, context pack, a scripted attempt and the probe's difficulty table (41 tests).

Five local attempts and two three-model probes ran end to end on task 8 (row 1's docs task) in sandboxes, from the live database `~/.local/state/juniper/orchestrator/state.db`, created by this phase. Results are in the primary checkout's `tmp/orchestrator/attempts/1` to `8`.

| Run                                         | `qwen2.5-coder:7b`                                       | `qwen3:8b`                                | `gpt-oss:20b` | Read as             |
|---------------------------------------------|----------------------------------------------------------|-------------------------------------------|---------------|---------------------|
| probe 1 (attempts 3 to 5)                   | no edit block (a repetition loop to the 4,096-token cap) | passed P3 and P4: a false pass, see below | empty reply   | difficulty 1, wrong |
| probe 2 (attempts 6 to 8, the parser fixed) | SEARCH text not found                                    | SEARCH text not found                     | empty reply   | difficulty 3        |

What building O2 found:

- **§6.3's sandbox does not work as written.** In a linked worktree, `git remote set-url --push origin DISABLED` writes the repository's shared config, so it disables pushing from the primary checkout and every worktree (measured). A sandbox is a `git clone --shared` instead: objects borrowed read-only, its own config, its own push URL. Its commands run under bubblewrap with no network, no credentials and nothing writable outside it.
- **Task 8's committed check failed on its base.** markdownlint fails `docs/REFERENCE.md` on `main` (MD060, MD013), and `.pre-commit-config.yaml` excludes `docs/` and `CHANGELOG.md` from it. The decomposition now runs the markdown structure screen and the link validator, which pass on the base.
- **A malformed reply passed P3 and P4.** qwen3:8b left one block unclosed; the parser folded the next block, markers and all, into the replacement, and pre-commit's `check-merge-conflict` looks only during a merge. The parser now refuses a block holding a marker, and P3 fails any added line that starts with a conflict marker. A regression test pins both.
- **gpt-oss:20b answers with nothing at a 4,096-token output cap**: it spends the cap reasoning (about 5 minutes, both probes). Before it is probed again, raise its output budget or lower its reasoning effort, and record which.
- **The small models copy excerpts back** instead of editing. A worked example and a task recap after the instructions moved the 7B model from copying to editing, but its SEARCH text still misses. The 1.6 MB `docs/REFERENCE.md` is a hard first task: a task over small files will say more about the models.
- `diff-cover` 12.0.0 is installed in the runner environment `~/.local/share/juniper/orchestrator/runner` (Python 3.14 venv with coverage 7.13.5, pre-commit 4.5.1, PyYAML 6.0.3), not a shared one. CI's regression job has neither it nor bubblewrap, so those two tests skip there.

### 9.3 O3 result (2026-12-18)

O3's machinery met its done-when against a stand-in `claude`; the first real Opus launch on row 1 waits for the Overtoad's go, because a launch spends cloud usage and §11 question 4 (cloud budgets) is unanswered. `util/orchestrator/` gains `handoff.py` and `cloud_dispatch.py`, the CLI gains `dispatch`, `follow-up`, `report`, `decision` and `session`, and the database gains `decisions`, `sessions` and `messages` (schema version 3). `.claude/agents/orchestrator.md` is the persona. `tests/test_orchestrator.py` holds 49 tests; a scratch run of seven mutants (a follow-up that starts a new session, a handed-off session still followed up, R3.4a never firing, the rubric not enforced, the running cap off by one, a running session resumed, a timestamp in place of the watermark) failed the suite for all seven.

- **A full handoff passes the rubric.** `dispatch` renders it from the database and refuses it unless `handoff.check()` passes the rubric's mechanical checks (R2.0, R2.1, R2.2, R2.6, R3.2, R3.4a of `prompts/agent_templates/RUBRIC.md`). The judged checks (R1, R4, R5) went to an independent prompt-validator review of row 1's lead handoff: FAIL with one blocker and nine majors, FAIL with four majors, then PASS with four minors. Each round's fixes went into the generator or the decomposition, not into that one file.
- **A follow-up reaches the same session.** The tests launch through the real `scripts/wake_the_claude.bash` with a stub `claude` on `PATH`: the launch runs in a new worktree with `--session-id U`, and the follow-up runs `--resume U` in the same worktree with only what changed. Claude Code keeps the id on `--resume` unless `--fork-session` is passed (`claude --help`, 2.1.348).
- **A real Opus session ran on 2026-12-19**, on row 1's task 8 rather than as the arc's lead; the next subsection records it. A follow-up to a real session has not run yet.

What building O3 found:

- **The first generated handoff was thin.** The validator's first round found that it named tasks by title only, restated the procedure as its objective, asserted that this host signs nothing (yamaguchi signs), and named a CLI without `report` at the base commit. The lead's handoff now quotes the source handoff's goal and every task's description, states the AGENTS.md signing rule instead of a host fact, and points the session at its own worktree's CLI only when the base's copy has `report`.
- **Row 1's decomposition had gaps a rubric finds and triage does not.** No task owned S-Q1's setsid launch change, ml#2763's own acceptance reached no task, the checks of tasks 2 to 6 were not runnable (`(inside the bwrap sandbox)` was prose), and tasks 2 to 4 had to pass a suite only task 5 may repair. The decomposition now fixes each; a new `judged_by` key lets task 5's check judge tasks 2 to 4. `util/ad-hoc/2026-12-18_orchestrator_row1_sync.py` updates the live arc's tasks in place (they carry O2's attempts) and records its rulings and approval as decisions.
- **Timestamps miss same-second changes.** A follow-up first listed changes with `created_at` later than its last message, and a report written in the same second was lost. Each message now stores a watermark: the last attempt id and every decision's state.
- **A handoff must name its database.** Every CLI command in a handoff passes `--db`, so a session reports where it was dispatched from.
- **Where handoffs live.** §5.1 archives handoffs under `prompts/thread-handoff_automated-prompts/`. A generated one goes to the primary checkout's `tmp/orchestrator/sessions/<uuid>/` under a canonical `HANDOFF_*` name instead, with the launcher's log and session file; committing one there is the lead's call, since writing into the primary checkout would mix with other sessions' work.
- **Cloud caps** in `gates.yaml`'s `cloud` (one running session; two T4 sessions per UTC day) stay as proposed until the cloud budget of §11.2 item 4 is designed (§11.3).
- **A review of juniper-ml#3006 found sinks a session could reach.** An arc slug now matches `[A-Za-z0-9][A-Za-z0-9._-]*`, since it becomes a branch, a directory and a shell word, and handoff commands quote their paths. `decision add` records only `waiting`; granting is the operator's `decision set`, which no handoff names. A follow-up passes `--skip-permissions` only when its own invocation does, and quotes the notes and decision texts it relays as data. A cloud session keeps the operator's environment and a linked worktree on purpose: unlike §6.3's sandbox, it pushes and opens pull requests as the operator.
- **A `done` report is self-certified until O4.** `report --state done` marks a task passed without running its check. O4's worker runs a task's check itself before it accepts `done`.

#### The first real launch (2026-12-19)

A dispatched Opus session wrote row 1's task 8, the documentation of juniper-ml#2763's teardown. The session ran at T2 (Opus, effort `high`) with `--skip-permissions`, from a handoff based on the head of juniper-ml#3013 (`ff2d1b0f`). It reported `progress` and then `done`, and left one signed commit, `d4c76e68`, which updates `docs/REFERENCE.md` and `CHANGELOG.md`. It took about five minutes. As decision 6 directed, it neither pushed nor opened a pull request. The operator checked that every function, log message, test class and anchor it documents exists in the code, then fast-forwarded the commit onto #3013's branch.

The session caught one error of the operator's: decision 6 named `bde6ef1f` as the change, which the ml#2763 session had since rebased to `0605ea37`. The session documented from its real base and said so in its first report.

The launch was not the one O3 planned:

| Planned (§9.3, O3's handoff)        | What happened                                                                                                                                                     | Why                                                                                                                                                         |
|-------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------|
| A lead session works the whole arc  | The ml#2763 session (Amp thread `T-01a28e46-b930-77a6-8192-cd877cf6b115`) did tasks 2 to 7 and owns task 9 and the merge; the orchestrator dispatched only task 8 | The Overtoad told that session to continue row 1, and ml#2763 is one pull request (ruling R-Q1), so only one session can write `util/experiment_stack.bash` |
| Task 1 goes to Fable (T4)           | The Overtoad ruled it directly (Option 1, decision 5)                                                                                                             | A ruling costs no Fable session                                                                                                                             |
| Tasks report through their sessions | The operator recorded tasks 1 to 7 from the ml#2763 session's reports, through session 1 (a dry run), and did not rerun their checks                              | The CLI has no session for work done outside the orchestrator                                                                                               |

What the launch found, for O4:

- **`dispatch` recorded a dead launch as `sent`.** The first launch exited at once with "Credit balance is too low". `~/.bashrc` exports `ANTHROPIC_API_KEY`, which Claude Code uses ahead of the claude.ai login, and that API account had no credit. `dispatch` checks only the launcher's exit, not whether `claude` survives its first seconds. The second launch ran with the variable unset (`env -u ANTHROPIC_API_KEY`), on the Overtoad's go. O4's worker should check the process a few seconds after launch and fail the session from the launcher log, and the launch environment should drop the key unless config asks for it.
- **A headless session needs `--skip-permissions` to work at all.** A dispatched worktree has no `.claude/settings.local.json`, which is ignored and lives only in the primary checkout, and the user's settings allow no tools. Without the flag, a `--print` session is refused every shell command and edit. The Overtoad granted the flag for this launch. A narrower option is a committed project allow-list that a session's worktree carries.
- **A full handoff shows task states but not report notes.** The notes saying who did tasks 2 to 7, and in which commits, reached the session only because the operator wrote them into a granted decision. The handoff should quote the latest note of each finished task that the dispatched task follows.
- **Work done outside the orchestrator needs its own session record.** `report` takes a session id, so reporting the ml#2763 session's work meant borrowing a dry-run session. O4 should give such work a session of kind `external`.
- **A task's base can predate `main`.** #3013's branch was cut before juniper-ml#3012, which moved `docs/REFERENCE.md` to 0.6.119. A docs commit stamping 0.6.120 on that base would have conflicted with `main`, so the branch first took `main` through GitHub's update-branch, a signed merge that rewrote none of its commits. `docs/REFERENCE.md` carries the version twice, at the top and in the footer: #3012 moved only the top, and task 8's commit moved both.
- **Tasks 5 and 6's checks failed on correct code.** Under `--unshare-pid`, the runner's process group lies outside the namespace, so `os.getpgrp()` is 0, and `TestKillGroup`'s "group 0" stand-in matches it. Both checks now run their command under `setsid` inside bwrap, in juniper-ml#3010's `--unshare-all --clearenv` form. Run exactly as written at #3013's head (`d4c76e68`), both checks exit 0. Without `setsid`, task 5's check fails on that one test. The ml#2763 session found this.

#### The first real follow-up (2026-12-20)

O3's done-when is met. A small arc, `o3-followup-check`, held two read-only tasks: report the CLI's subcommands, then the database's schema version. `dispatch --seq 1` launched an Opus session (T2, effort `medium`, session 5), which reported task 1 `done`. Once its process had exited, `follow-up 5 --seq 2` resumed the same Claude Code id in the same worktree. The session reported task 2 `done` and quoted task 1's count of 10 subcommands from its own context, so the follow-up reached that session rather than a new one. Both launches ran with `ANTHROPIC_API_KEY` unset and `--skip-permissions`, as granted.

The follow-up found two bugs, both fixed in O4:

- **A session counted as running when any process named its id.** `is_running` searched every command line for the id, so the operator's shell, whose command named the session's log path, refused the first follow-up with "still running". It now matches the id only right after `--session-id`, `--resume` or `--id`.
- **A source handoff outside the checkout was resolved against the wrong one.** The arc's source handoff lived under the primary checkout's `tmp/`, and `arc add` stored the relative path it was given. The full handoff resolved that path against the dispatching worktree and told the session its source was missing. `arc add` now stores such a path absolute; a path inside the checkout stays relative, since every worktree has it.

### 9.4 O4 result (2026-12-20 to 2026-12-22)

O4 is built, merged and deployed, and **it met its done-when**: 48 hours of the worker under the watchdog with no stuck lease and no orphaned sandbox ("The 48-hour run", below). `util/orchestrator/` gains `worker.py`, `watchdog.py` and `deploy_services.bash`, `conf/orchestrator/` gains `services.yaml`, `util/systemd/` gains `juniper-orch-worker.service` and `juniper-orch-watchdog.{service,timer}`, the CLI gains `queue add|list`, `worker run`, `watchdog`, `session external` and `arc close`, and the database gains `queue`, `workers`, `watchdog_runs` and `sessions.kind` (schema version 4). `tests/test_orchestrator.py` holds 87 tests; a scratch run of 22 mutants of the new code (a lease any worker could renew, verify jobs not first, the GPU floor ignoring what Ollama holds, a stop that counts against the lease limit, a check killed without its process group, a substring session match, the API key passed on, a dead launch recorded sent, prerequisite notes not followed transitively, each watchdog check muted) failed the suite for all 22. One mutant first survived: a timed-out check that kills only its shell passed, because the worker then waits for the orphaned child to close the output pipe. The test now also requires the timed-out check to return promptly.

- **The queue** (§7.4) holds three kinds of job: a local `attempt`, a `probe`, and a `verify`. A worker leases a row inside one write transaction, renews it every third of `lease_seconds`, and only the lease's holder can renew or finish it, so a worker whose lease the watchdog took back records nothing over the next holder. The watchdog returns an expired lease to the queue and fails the job after `max_leases`; a clean stop (SIGTERM) returns the job without counting it.
- **The worker** is serial, one per host (named by the host), and runs as a systemd user service (§11 question 5). Before each job it reads the GPU: free VRAM plus what Ollama already holds must reach `min_free_vram_mib` (5,500, as `util/local_llm/mcp_server.py`), or it leases only verify jobs. Among local jobs it takes the model Ollama has loaded first. Verify jobs come first of all, since they hold no model.
- **A `done` is no longer self-certified.** A `done` report on a task with a check (its own, or its `judged_by` task's) leaves the task `verifying` and queues a verify job. The worker runs the check from the session's worktree as the handoff tells the session to, notes the `HEAD` and any uncommitted change, and sets the task `done` on exit 0 or `failed` otherwise, as an attempt of kind `verify` that the session's next follow-up quotes. A check runs as the operator, outside a sandbox, because a dispatched session already runs code as the operator; the checks that need isolation carry their own bubblewrap. A task with no check still finishes on its report, for the lead's review.
- **The watchdog** runs every 5 minutes from `juniper-orch-watchdog.timer`. It alerts on a worker heartbeat older than 10 minutes, an Ollama that does not answer while local jobs wait, a local attempt running past 30 minutes, a `verifying` task with no verify job, a sandbox older than a day and less than 20 GiB free, and warns on a local job waiting over 2 hours for the GPU. Each pass is a `watchdog_runs` row and a Prometheus textfile at `~/.local/state/juniper/orchestrator/metrics/juniper_orch.prom`: the queue, tasks, attempts and sessions by state, local tokens served, the heartbeat's age, Ollama, VRAM, sandboxes and disk. An alert exits 1, so the oneshot unit reads failed too. It repairs nothing but leases. §7.5's push notification for a stuck arc is not built: a systemd unit has no channel to the operator's harness, and the unit's failed state and `status` carry the alert.
- **The services run a copy of the code.** `deploy_services.bash` unpacks a merged commit's `util/orchestrator/`, `util/local_llm/` and `conf/orchestrator/` to `~/.local/share/juniper/orchestrator/app/<sha12>/`, because the primary checkout is often on another session's branch, and a worker running that branch's code could crash-loop or run unreviewed code. Each unit's drop-in carries the deployer's `PATH`, so a verify job finds the tools a session had, and `UnsetEnvironment=ANTHROPIC_API_KEY`.

§9.3's findings for O4, each now in code:

| Finding (2026-12-19)                                         | What O4 does                                                                                                                                                       |
|--------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `dispatch` recorded a dead launch as `sent`                  | `cloud.launch_settle_seconds` (5) after the launcher returns, a session whose process is gone is `failed`, with what the launch wrote to the launcher's log        |
| An exported `ANTHROPIC_API_KEY` killed the launch            | every launch drops it unless `cloud.keep_anthropic_api_key` is true; so does every verify check, and the units unset it                                             |
| A full handoff showed task states but not report notes       | it quotes the latest note of every finished task its work follows, directly or through another task, as data, with backticks turned to quotes                       |
| Work done outside the orchestrator borrowed a dry-run session | `session external ARC --cwd DIR --name T` gives it a session of kind `external`, which reports like any other and gets no follow-up                                |
| No command closed an arc                                     | `arc close ARC`, once every task is `done`; a closed arc takes no dispatch                                                                                           |

#### The 48-hour run (2026-12-20 to 2026-12-22)

The services were deployed from `c97e74fcf` (juniper-ml#3029) at 2026-12-20 13:23 UTC and ran untouched until 2026-12-22 14:00 UTC, with linger on. Nine local jobs gave the run load near both ends: three batches of the same three jobs on row 1's task 8 at `84be1b7a8` (a shadow attempt each with qwen3:8b and qwen2.5-coder:7b, and a three-model probe), queued on 2026-12-20 at about 13:30 and 13:50 UTC and on 2026-12-22 at 02:00 UTC. The evidence is the live database's `queue` and `watchdog_runs` tables and the worker's journal.

| Check                                   | Measured over the window                                                                 |
|-----------------------------------------|------------------------------------------------------------------------------------------|
| watchdog passes                         | 584, every one with 0 alerts and 0 warnings; mean gap 300 s, largest 304 s               |
| leases                                  | all 9 jobs `done`, each on 1 lease; none failed, none still leased, none expired          |
| sandboxes                               | at most 1 during a job, never one older than `sandbox_max_age_hours`; none left at the end |
| worker                                  | one process the whole window: no restart, no crash; heartbeat at most 94 s old            |
| Ollama                                  | answered in every pass                                                                   |

Every one of the 15 local model runs (9 probe runs, 6 shadow attempts) was malformed, and each probe scored difficulty 3, "no model got partway". The same models were malformed in 7 of 8 tries on this task on 2026-12-17. That is a matter for certification (O5 and §6), not for O4: the worker ran each job to the end and cleaned up after it.

The first deploy and the run found three faults, each fixed:

- **A migration race** (juniper-ml#3029). The first deploy, from `7a8838721` at 12:54 UTC, started the worker and the watchdog together on the version-3 database. Both read version 3 and both ran migration 4, and the watchdog died on `table queue already exists`; the worker's migration stood, so no data was lost. `db.connect()` now holds an exclusive lock on `<db>.migrate.lock` while it switches the file to WAL and migrates (SQLite's own lock cannot span both, because `executescript` commits first). A test of eight processes opening one new database together failed 3 of 3 runs before the fix and passed 25 of 25 after.
- **The deployed copy could not queue work.** The copy is not a git repository, so `queue add`, `attempt`, `probe` and `dispatch` run from it failed with `no commit 'HEAD'`; the run's jobs were queued from a worktree's CLI. `deploy_services.bash` now writes the copy a `.deployed-from` file naming the primary checkout, where `config.checkout()` resolves revisions, worktrees and the launcher; configuration is still read from beside the code.
- **A clean worker stop was logged `Failed`.** The worker's SIGTERM handler exits 128 + 15 after it puts its job back, and systemd counted that as a failure on every restart, including the redeploy that started the run. The unit now sets `SuccessExitStatus=143`; a transient unit stopped the same way read `exit-code` without the setting and `success` with it.

### 9.5 O5 result, first half: self-checking (2026-12-22)

A local attempt now checks itself (§11.2 item 2). `util/orchestrator/local_attempt.py` runs up to `retry.max_local_attempts` rounds (`conf/orchestrator/gates.yaml`, 2, read as §4.5's "exceeds two attempts"). When a round's reply is malformed or fails a gate, the same model gets that reply back in the same conversation with the reason: the parse error, or each failed gate's reason and the last 3,000 characters of its log. Before the next round the host resets the sandbox to the base commit (`git reset --hard`, `git clean -ffdx -e /tmp/`), so the pack's excerpts stay true and every reply is a whole answer. An error that is not the model's (Ollama, the pack, the sandbox) ends the attempt at once. One `attempts` row records the attempt with the last round's verdict, `result.rounds` lists every round, and each round's reply, feedback, diff and gate logs go to `round-<n>/`. A probe still runs one round per model: §4.4's table reads a first reply, and three self-checking models would not fit its 15-minute cap. `tests/test_orchestrator.py` holds 92 tests, and `tests/test_orchestrator_bounds.py`'s probe fake takes the new chat signature. A scratch run of 12 mutants of the loop (`util/ad-hoc/2026-12-22_orch_o5_self_check_mutants.py`) failed the suite for all 12; among them, no reset between rounds, the first round's verdict kept, the reply left out of the history, a passing round that does not stop the attempt, and each hint removed.

**Telling the model what was wrong did not change its reply; showing it the file's own text did.** Measured on row 1's task 8 at `84be1b7a8` against a scratch copy of the live database (attempt directories under the primary's `tmp/orch-o5-smoke-attempt-*`):

| Feedback on a SEARCH block the file lacks                                                     | qwen2.5-coder:7b                                                    | qwen3:8b             |
|-----------------------------------------------------------------------------------------------|---------------------------------------------------------------------|----------------------|
| "found 0 times" and the rules again                                                           | round 2 identical to round 1 (1 of 1)                               | identical (1 of 1)   |
| plus what is wrong with it: a `...` line, line numbers                                        | identical (1 of 1)                                                  | not run              |
| the same, replayed at temperature 0.7, or with no assistant turn (`util/ad-hoc/2026-12-22_orch_o5_feedback_variants.py`) | identical (9 of 9)                         | not run              |
| plus the file's own lines around the likeliest match, to copy                                  | changed in 4 of 5 (the fifth gave no blocks in either round); **passed the gates in round 2 in 2 of the 3 runs** after the fix below | not run              |

So a SEARCH found 0 times now names its faults and quotes the file's own lines around the longest of its lines that matches exactly one line of the file, and one found more than once says to add a neighbouring line. Nothing follows the quote: a period after it was copied into the next SEARCH (attempt 40). qwen3:8b's failure was the other kind, a `**Version:**` stamp that occurs twice in `docs/REFERENCE.md`, which the second hint addresses; it was not re-run.

**The two passes are what the lead's review is for.** Both diffs add a `--teardown` flag to an `--up` example line, which the task did not ask for, and neither moves the version stamps or writes the CHANGELOG entry that task 8 names. Task 8's check is structural (the Markdown structure check and the link checker), so P4 passed. Certification counts a shadow attempt only when it passes every gate **and** the lead approves it without rework (§6.3), and these would not be approved. A gate pass on a docs task with a structural check is weak evidence. The second half should give each measured task a check that tests what it asks for where one can be written, and record the lead's verdict on every pass.

**A scope gate now fails both of those passes.** Each left `CHANGELOG.md`, one of task 8's two files, unchanged, which needs no review to see. `util/orchestrator/gates.py`'s `scope` verdict, judged before P3, fails an attempt that leaves any of the task's `files` unchanged, and names them, so the next round's feedback says which file still needs a change. A file the task only reads goes in its gate spec's `optional_files`; an entry ending in `/` is a directory, changed when anything under it is; a task that names no files skips the gate. The probe does not count a `scope` pass as getting partway (§4.4's "some tests green"). Six mutants of the gate and of that probe rule fail `tests/test_orchestrator.py` (`util/ad-hoc/2026-12-22_orch_o5_self_check_mutants.py`, 18 of 18 killed in all).

Round 2 costs as much as round 1 and sometimes more: 3 of the 7 qwen2.5-coder runs hit the 4,096-token output cap, at about 90 s a round, and Ollama reloads the model when `num_ctx` grows between rounds (about 5 s).

### 9.6 O5 result, second half: shadow mode (2026-12-23)

**No model is certified for any category.** 46 shadow attempts, by qwen2.5-coder:7b and qwen3:8b, in two categories, gave each (model, category) pair 5 of 10 or 7 of 13 attempts the lead would approve, against §6.3's bar of 8 of 10. That is the data O5's done-when asks for; the go or no-go per pair is the Overtoad's.

| Model            | Category                          | Attempts | Passed every gate | Lead approves without rework | Malformed | Failed a gate |
|------------------|-----------------------------------|----------|-------------------|------------------------------|-----------|---------------|
| qwen2.5-coder:7b | docs (single-fact edits)          | 13       | 9                 | 7                            | 3         | 1             |
| qwen2.5-coder:7b | test-tooling (census curation)    | 10       | 5                 | 5                            | 4         | 1             |
| qwen3:8b         | docs                              | 13       | 9                 | 7                            | 3         | 1             |
| qwen3:8b         | test-tooling                      | 10       | 5                 | 5                            | 2         | 3             |

Every attempt self-checked (up to 2 rounds, §9.5) and passed the `scope` gate of juniper-ml#3074 before P3. They ran on the deployed worker from `a3a34f0b6` between 02:23 and 03:33 UTC; the lead's verdict on each, with its reason, is in `reports/orchestrator-o5-shadow-2026-12-23/lead-verdicts.tsv`, and each attempt's rounds are under the primary checkout's `tmp/orchestrator/attempts/37` to `82`.

**The tasks.** Rows 10, 17, 11 and 22 of `prompts/latest-handoff-prompts/handoff_2026-12-12_latest-handoff-prompts-list-1.md` were taken in as arcs `row10`, `row17`, `row11` and `row22` from hand decompositions in `conf/orchestrator/decompositions/` (`2026-11-16_python-3-15-phase-3.yaml`, `2026-10-03_ci-tools-reevaluation.yaml`, `2026-11-12_incomplete-work-arc-inventory.yaml`, `2026-10-03_logging-arc.yaml`), 61 tasks in all, and triaged. Triage routed 22 to a local shadow, 21 of them shadowed:

- **Row 17** (ci-tools banner): 5 one-line edits to a status banner (docs).
- **Row 22** (cascor logging): 8 one-fact corrections to the logging roadmap and reconciliation notes (docs), and 8 curations of the P0.4 marker census's two tables (test-tooling): 3 add an `EXCLUDED_FILES` entry, 5 add a `curate()` call. Two exclusion tasks ran twice per model, so each model has 10 test-tooling attempts. Row 22's task 11 scores T1 too but was not shadowed: it judges tasks 1 to 10 together, so it fails on any base without them.
- **Rows 10 and 11 offer none.** Row 10's tasks edit CI workflows, rulesets and package metadata in nine repositories, all under the hard exclusions. Row 11's are research and document design.

**Each shadowed task has a check that tests what it asks for** (§9.5's lesson). A docs check requires the old text gone and the new fact present; a census check runs the census against cascor `e052ef8` and requires the anchor's row reclassified, or the file's rows gone and the exclusion count moved; both also run the structure screen and link checker, or the census tables' new suite `tests/test_p04_log_marker_census_tables.py` with P5 coverage on it. `util/ad-hoc/2026-12-23_orch_o5_shadow_check_validation.py` showed, through the real sandbox and gate runner, that each check fails on the base and that the lead's reference answer (`util/ad-hoc/2026-12-23_orch_o5_shadow_references.yaml`) passes every gate: 24 of 24, three of them again under the `scope` gate and `optional_files` (`reports/orchestrator-o5-shadow-2026-12-23/validation-*.txt`).

What the run found:

- **A gate pass is still not approval, but it is much closer.** 28 attempts passed every gate and the lead would approve 24. All four rework verdicts are docs tasks: two replies garbled the same note into "prints 1.6.0, 1.7.0 on 2026-10-03" (row 17's task 5, both models), one dropped a phrase the task said to keep, one misattributed what the consensus procedure's §4 says. Each passed because its check tested a pattern the wrong text also matched. Under §9.5's structural checks the lead would have had to read every diff to tell; here every gate failure was a real fault: a `curate()` call written into a function or dict (a SyntaxError or IndentationError), a MERGED label without its SHA, a stale clause kept.
- **Copying the SEARCH text is still the main failure.** 27 rounds across 15 malformed attempts said a SEARCH was found 0 times, even with §9.5's quote of the file's own lines. Both models failed every time on two places: a two-line sentence that wraps (row 22's task 22) and the `curate()` block of the census (12 rounds in 6 attempts; qwen3:8b's other 3 `curate()` attempts applied but wrote the call in the wrong place). No reply hit the 4,096-token cap. **Corrected 2026-12-23 (§9.7):** most of this was the context pack, not the models. 20 of the 46 packs did not show the lines the reference answer copies, among them every `curate()` attempt's (none of the census's 21 `curate(` lines was excerpted) and row 17's task 3's. The wrapped sentence of row 22's task 22 was shown; that failure stands.
- **Self-checking rescued little.** 21 of the 46 attempts went to round 2, and 3 of those passed there (2 for qwen2.5-coder, 1 for qwen3:8b). The other 18 failed again the same way.
- **The categories are too broad to certify as they stand.** Both models passed and the lead approved 10 of 10 `EXCLUDED_FILES` additions (a dict entry after a quoted neighbour) and 0 of 10 `curate()` additions (a call among long calls). "test-tooling" spans both. A category drawn by the shape of the edit (a dict entry, a one-line text fix) would certify on less data, and the same is true of docs: one-line fixes passed far more often than two-line ones.
- **qwen3:8b is 4.5 times slower for the same yield**: 103 s of model time per attempt against qwen2.5-coder's 23 s (48.5 minutes for all 46), with the same approvals in both categories. Nothing here argues for it over qwen2.5-coder.

**For the Overtoad: a go or no-go per (model, category).** The data says no-go for all four pairs. What would move them, in the order the data points: draw categories by edit shape, tighten the four checks that admitted rework, and give the edit format a way to address a line without copying it (a line number, or an insert-after anchor).

### 9.7 O5 result, shadow round 2: categories by edit shape (2026-12-23)

**Both models clear the certification bar for dict-entry edits, and nothing else.** On the Overtoad's no-go for all four round-1 pairs, a second round re-cut the categories by the shape of the edit and ran 84 attempts, 42 per model. qwen2.5-coder:7b passed every gate and won the lead's approval on 9 of 10 dict-entry attempts, and qwen3:8b on 10 of 10, against §6.3's bar of 8 of 10. Every other shape fell well short. The go or no-go per (model, shape) is the Overtoad's.

| Model            | Shape        | Attempts | Passed every gate | Lead approves without rework | Malformed | Failed a gate | Model s per attempt |
|------------------|--------------|----------|-------------------|------------------------------|-----------|---------------|---------------------|
| qwen2.5-coder:7b | dict-entry   | 10       | 9                 | **9**                        | 1         | 0             | 25                  |
| qwen2.5-coder:7b | call-insert  | 10       | 4                 | 4                            | 3         | 3             | 35                  |
| qwen2.5-coder:7b | line-edit    | 12       | 4                 | 4                            | 7         | 1             | 27                  |
| qwen2.5-coder:7b | wrapped-edit | 10       | 3                 | 3                            | 7         | 0             | 34                  |
| qwen3:8b         | dict-entry   | 10       | 10                | **10**                       | 0         | 0             | 92                  |
| qwen3:8b         | call-insert  | 10       | 3                 | 2                            | 5         | 2             | 189                 |
| qwen3:8b         | line-edit    | 12       | 6                 | 6                            | 5         | 1             | 129                 |
| qwen3:8b         | wrapped-edit | 10       | 2                 | 1                            | 6         | 2             | 180                 |

The attempts ran on the deployed worker (`app/f8a1760fde22`) between 14:14 and 17:04 UTC as attempts 83 to 166 on arc `o5r2`. The lead's verdict on each is in `reports/orchestrator-o5-shadow-round2-2026-12-23/lead-verdicts.tsv`, and `util/ad-hoc/2026-12-23_orch_o5_round2_tally.py` derives the table from the database and that ledger (`tally.txt` beside it).

**The pack was hiding the text.** Before round 2 ran, the lead checked whether each round-1 pack showed the lines its reference answer's SEARCH copies (`util/ad-hoc/2026-12-23_orch_o5_pack_anchor_census.py`, which rebuilds each pack from its attempt's base, budget, tier and memory directory). 20 of the 46 did not. None of the ten `curate()` attempts' packs held any of the census's 21 `curate(` lines, and row 17's task 3's pack held a different window of the banner than the sentence it named. The excerpt ranker in `util/orchestrator/context_pack.py` keeps only lines naming an identifier once a task names any, and it counted `curate()` and a quoted sentence as prose. juniper-ml#3080 makes a `name()` and a quoted phrase identifiers, drops the words of the file's own directory path as keys (they tied with the target on every line naming a sibling handoff), falls back to prose matches when no line names an identifier, and versions the pack cache. Rebuilt, 46 of 46 packs show the reference's lines. Round 2 ran on that build.

**The tasks.** `util/ad-hoc/2026-12-23_orch_o5_round2_build.py` writes `conf/orchestrator/decompositions/2026-12-23_o5-shadow-round2.yaml`, taken in as arc `o5r2`: 27 tasks in four shapes, all run from round 1's base `a3a34f0b6` (round 1's docs fixes have since merged; the primary's local branch `orch/o5-round1-base` keeps the commit reachable, because a sandbox clones only the primary's local branches).

| Shape | What the edit is | Tasks | Attempts per model |
|---|---|---|---|
| dict-entry | one entry added to a mapping literal, after its last entry | row 22's 1 to 3 | 10 (each run 3 or 4 times) |
| call-insert | one `curate()` call added after the last of its section's calls | row 22's 5 to 10 | 10 (four run twice) |
| line-edit | a phrase replaced inside one line | 7 from round 1, 5 new | 12 |
| wrapped-edit | a sentence a line wrap splits across two lines, rewritten | 2 from round 1, 3 new | 10 (each run twice) |

Row 22's task 4 is out: `queue add` refused it under the secrets hard exclusion, because its description names an x-api-key redaction pattern, and round 1 never shadowed it either. Round 1's tasks keep their titles and descriptions, so the packs compare like with like, except three whose checks admitted rework: row 17's task 2 now requires "this banner's PR" on the merged line, row 17's task 5 requires "printed 1.7.0 on 2026-10-03", and row 22's task 19 now asks the reply to say that the consensus procedure's §4 requires the round, and checks for it. The eight new tasks are single facts from the B-finding table of `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_logging-arc-consolidated.md` (B6, B7, B16, B18) on the roadmap as it stood at the base. Each check fails on the base and passes on the lead's reference answer (`util/ad-hoc/2026-12-23_orch_o5_round2_references.yaml`), and the tightened checks fail round 1's attempts 38, 40, 63 and 77 and pass its approved attempt 61 (`util/ad-hoc/2026-12-23_orch_o5_round2_controls.yaml`): 32 of 32 (`reports/orchestrator-o5-shadow-round2-2026-12-23/validation.txt`).

What the run found:

- **The pack fix turned call-insert from impossible into possible, not reliable.** Round 1's `curate()` attempts had no line to copy and scored 0 of 10. With the lines in the pack, qwen2.5-coder wrote the call correctly on 4 of 10, all on the a_n2 drive's tasks. The replay tasks failed on what to key: both models keyed the source expression (`text.endswith("\n")`) or an invented regex instead of the anchor the census lists. qwen3:8b re-indented the module-level line by 8 spaces in its SEARCH, and twice edited a file it should only read.
- **The line and wrapped edits now fail on copying, with the text in front of the model.** Every malformed line edit's pack held its target line. The models copied a fragment of a line where the format wants whole lines, dropped or rewrote table markup (`| P0.3 | Volume census |` for `| **P0.3** Volume census |`), left excerpt line numbers in, or joined a wrapped sentence onto one line.
- **A looser match would rescue about half of those.** `util/ad-hoc/2026-12-23_orch_o5_round2_loose_match_replay.py` resolves each all-malformed attempt's first reply by four rules, each accepted only on a unique match: line numbers stripped, a one-line fragment, whitespace ignored, and a sentence the file wraps. It then runs the real gates. 11 of the 26 would pass every gate, and the lead would approve 10 (`reports/orchestrator-o5-shadow-round2-2026-12-23/loose-match-replay.txt`). Most come from the fragment rule (5) and the wrapped-sentence rule (5), and they include the reconciliation's timestamp sentence that both models failed every time in both rounds. Counting the rescues, qwen2.5-coder would reach 7 of 12 line edits and 5 of 10 wrapped edits, and qwen3:8b 8 of 12 and 4 of 10. That is closer, and still under the bar.
- **Two gate gaps admitted rework.** qwen3:8b's attempt 137 wrote a comment into the a_n2 drive, which the task only reads: the `scope` gate admitted an edit to an `optional_files` entry. It no longer does: since 2026-12-24 an edit to a file the task only reads fails `scope`, and the prompt lists such files as ones to read but not change. Its attempt 162 dropped "An exit 0 is not proof of clean text" from row 17's task 7 and still passed, because the check tests only that "(Corrections 1)." survives. Every other gate pass was approvable, and the three tightened checks rejected every reply they were tightened against, round 2's own included (attempts 104 and 151).
- **qwen3:8b is still the slower model, now at 3.5 to 5.5 times the model time per attempt**, and its one edge (10 of 10 against 9 of 10 on dict-entry) is within one attempt. Its first output truncation at the 4,096-token cap came on a wrapped edit (attempt 159).

**For the Overtoad: a go or no-go per (model, shape).** The data supports a go for dict-entry on both models, and qwen2.5-coder:7b is the one to use, for its speed. It supports a no-go for every other pair. A go certifies the shape in `conf/orchestrator/tiers.yaml` (§6.3: the Overtoad confirms each certification before live use), and O6 can then run dict-entry tasks live. What would move the other shapes, in the order the data points: accept a fragment and a wrapped sentence as a unique SEARCH match in `local_attempt.apply_edits` (measured above; a code change with its own PR and redeploy), and tell a call-insert task which anchor text to key by.

### 9.8 O6 result: dict-entry runs live (2026-12-24)

**qwen2.5-coder:7b now does dict-entry tasks live, and its first three live attempts all landed.** On the Overtoad's go of 2026-12-23, juniper-ml#3088 certified dict-entry for that model and built the live path. Row 22's tasks 1 to 3 then ran live: each passed every gate, the lead approved each diff without rework, and the worker's run of each task's check passed on the landed commit.

What O6 built (juniper-ml#3088, deployed from `2e7e21b3d` with #3098 on top):

- **A certification names its model.** T1's alias, `juniper-local-quality`, is gpt-oss:20b, and the evidence of §9.7 is qwen2.5-coder:7b's, so `certified:` entries are now `{tier, category, model, since}`. The first is `{T1, dict-entry, qwen2.5-coder:7b, 2026-12-23}`. Triage routes a matching task live to that model, and a T1 certification covers the category's T0 tasks, run at T1 as the evidence was.
- **A live attempt is still a sandbox attempt.** §6.3's rule that nothing from a sandbox is pushed stands. A live attempt is recorded as kind `live`. A pass leaves its task `review`, and the lead lands the diff: applies it, commits it signed, and reports the task `done`, which queues the worker's run of its check. A failed or malformed live attempt escalates the task to T2 with a new triage (§4.5); an `error`, which is not the model's, leaves the task as it was.
- **De-certification is automatic.** A model that fails 3 of its last 10 live attempts in its category since `since` loses the certification. Its next live attempt is refused before any sandbox or model call, `task triage` routes the task to the cloud, and `juniper-orch status` lists each certification with its live record. Only the Overtoad's new certification, with a later `since`, restores it.

The first live run (attempts 167 to 169, from `2e7e21b3d`):

| Task (row 22) | Entry added to `EXCLUDED_FILES`                      | Rounds | Model time | Lead    |
|---------------|------------------------------------------------------|--------|------------|---------|
| 1             | `2026-09-22_p04_harness_mutation_check.py`           | 1      | 24.7 s     | approve |
| 2             | `2026-09-22_p04_reference_capture_excerpt.py`        | 2      | 39.6 s     | approve |
| 3             | `2026-09-23_logconfig_custom_level_binding_repro.py` | 1      | 24.3 s     | approve |

- **These are round 2's dict-entry tasks, on real work.** Round 2 cut o5r2 #1 to #3 from row 22's tasks 1 to 3 with the same description, check and gates, so `util/ad-hoc/2026-12-24_orch_o6_row22_dict_entry.py --step live` only moved their category from test-tooling to dict-entry, and `conf/orchestrator/decompositions/2026-10-03_logging-arc.yaml` now says so. One input did change: #3098 now lists required and read-only files apart in the prompt.
- **Self-checking earned its keep once.** Task 2's first reply copied 8 lines into its SEARCH; the feedback showed the file's own lines, and the second reply applied.
- **The lead landed the three as one commit**, `52103143`, in the docs branch of this section's PR. Attempts 167 and 169 add after the same line, so the lead merged them by hand. The census then excludes 10 files at cascor `e052ef8` and still exits 1, because row 22's tasks 4 to 10 are open.
- **The tasks needed a landing check.** Each check asks for exactly "8 excluded by rule", true for one task on its base and false for all three landed together. The context pack shows the model its check, so the live attempts kept round 2's. After them, `--step landing` gave each task a check that holds in any order: the census no longer lists its file, the seven original entries remain, nothing but the three is added, and its own entry is there. Validated before use: it fails on the base, passes on each entry alone and on all three, fails a task whose entry is missing, and rejects an unrelated extra entry. The worker's verify runs (attempts 173 to 175) passed.

`juniper-orch status` now reads "certified: T1 dict-entry with qwen2.5-coder:7b since 2026-12-23: 3 of the last 3 live attempt(s) passed".

**Next.** No other open task is in the dict-entry category except o5r2's #1 to #3, round 2's evidence copies of the three tasks now done; they hold their shadow triage and should not be queued. More live work of this shape has to come from arcs decomposed later. Widening live work needs a new certification, and §9.7 lists what would move the other shapes, starting with a looser SEARCH match. O7 (a dedicated repository) is next in §9's table.

### 9.9 O7 assessment: a dedicated repository (2026-12-24)

**None of §7.6's three original criteria is met, and the move's real cost is one assumption in the code: the repository the orchestrator lives in is the only one it works on.** The Overtoad's approval (§11.2 item 1) still stands, so the criteria do not gate the move. They do say that nothing outside the orchestrator is waiting on it, which lets the move wait for a phase boundary that suits the code. Measured at `fc1a79736` against the deployed copy (`app/beb3158e3e73`) and `state.db`.

| Criterion (§7.6, as first written) | Today | Met |
|---|---|---|
| Another host runs it | yamaguchi alone runs the worker, the watchdog and Ollama; turing has none of them, and §7.4 keeps the queue a table until a second host joins | no |
| A second project uses it | tasks name eight repositories, but every queue row's repository is a juniper-ml checkout and every one of the 175 attempts ran in a clone of juniper-ml; row 22's tasks edit juniper-ml's `util/ad-hoc/` census and only read cascor | no |
| Its release cadence diverges from juniper-ml's | it is never released: `deploy_services.bash` copies a revision of `main` to `app/<sha>`, and juniper-ml's wheel carries no `util/` | no |

What ties it to juniper-ml, in the order a move would meet it:

- **Home and target are one checkout.** `config.checkout()` returns the checkout the code sits in (or, deployed, the one named in `.deployed-from`), and the CLI and `cloud_dispatch.py` take everything from it: the revision a task is based on, the repository a sandbox clones, the primary's `tmp/orchestrator/` that holds attempts, packs and session results, the worktrees' parent, `scripts/wake_the_claude.bash`, and the Claude Code memory directory the context pack reads. In a repository of its own, each of these would point at the orchestrator's checkout instead of the repository being worked on. Splitting the two (a target repository per task, from its `repos`, defaulting to juniper-ml) is the move's one real code change. It is worth making in juniper-ml first: it is also what the "second project" criterion would need, and it can be tested where the tests already run.
- **`util/local_llm/` is shared.** `triage.py` loads `util/local_llm/triage.py` by file path for its hard exclusions, and the route-B MCP server beside it serves sessions in juniper-ml. "juniper-ml keeps no copy" (§9's done-when) means one of them owns the exclusion list and the other depends on it; moving both, with juniper-ml's `.mcp.json` pointing at the deployed copy, keeps one list.
- **The handoff generator names juniper-ml files.** `handoff.py`'s standing references (this plan, `util/open_signed_pr.py`, `prompts/thread-handoff_automated-prompts/`) are the target repository's, and stay valid once the target is a parameter; this plan, an ecosystem note, can stay in juniper-ml's `notes/`.
- **Deployment and services.** `deploy_services.bash` copies `util/orchestrator`, `util/local_llm` and `conf/orchestrator` and takes its three units from `util/systemd/`; it would deploy from the new repository's `main` instead, with `app/` and `state.db` unchanged.
- **Tests and CI.** Three suites (`tests/test_orchestrator.py`, `test_orchestrator_bounds.py`, `test_orchestrator_git_containment.py`) and `tests/test_local_llm.py`, about 2,900 lines, run in juniper-ml's `ci.yml`; the code under test is about 4,300 lines. A new repository needs its own workflow, the signed-commit and required-check rulesets the nine Juniper repositories carry, and an entry in the ecosystem map of the parent `AGENTS.md`.
- **Data that belongs to the target.** The six files in `conf/orchestrator/decompositions/` are arcs of juniper-ml work, with checks that run juniper-ml's `util/ad-hoc/` scripts, and the persona `.claude/agents/orchestrator.md` serves sessions opened in juniper-ml. Both can move with the code or stay as the target's data; the done-when should say which.

**Recommendation.** Make the move after the looser SEARCH match (§9.7) and its shadow round, since §7.6 moves at a boundary with no orchestrator PR open. Do it in two steps: first split home from target inside juniper-ml, with the tests run against a second target, then move the code, its tests and its deployment to the new repository and delete juniper-ml's copy. Creating the repository and its rulesets changes shared GitHub state, so it waits for the Overtoad's word on the name and on what stays in juniper-ml.

### 9.10 The looser SEARCH match and shadow round 3 (2026-12-24)

**The looser match more than doubled qwen2.5-coder:7b's approved line edits, to 9 of 12, one approval short of §6.3's bar; no other pair comes close.** juniper-ml#3104 made `local_attempt.apply_edits` accept a SEARCH the file lacks when it matches exactly once as a fragment of a line or, in Markdown, as a sentence the file wraps (§9.7 measured both). Round 3 then ran round 2's line and wrapped edits again with nothing else changed: the same 22 attempts per model, the same tasks, checks and base (`a3a34f0b6`), on the deployed worker (`app/d8a51dcaa0dd`), as attempts 176 to 219 between 23:17 and 00:37 UTC.

| Model            | Shape        | Attempts | Passed every gate | Lead approves without rework | Round 2's approvals (§9.7) | Approved through a loose rule | Malformed | Failed a gate | Model s per attempt |
|------------------|--------------|----------|-------------------|------------------------------|----------------------------|-------------------------------|-----------|---------------|---------------------|
| qwen2.5-coder:7b | line-edit    | 12       | 10                | **9**                        | 4                          | 4 (fragment)                  | 2         | 0             | 43                  |
| qwen2.5-coder:7b | wrapped-edit | 10       | 5                 | 5                            | 3                          | 2 (wrapped)                   | 4         | 1             | 42                  |
| qwen3:8b         | line-edit    | 12       | 7                 | 7                            | 6                          | 2 (fragment)                  | 3         | 2             | 94                  |
| qwen3:8b         | wrapped-edit | 10       | 6                 | 3                            | 1                          | 3 (wrapped)                   | 3         | 0             | 76                  |

`util/ad-hoc/2026-12-24_orch_loose_match_shadow_round.py` queued the round and derives the table from the database and the lead's ledger (`reports/orchestrator-loose-match-2026-12-24/lead-verdicts.tsv`, `tally.txt`); pointed at round 2's attempts, it reproduces §9.7's rows exactly. qwen3:8b's attempt 214 timed out, an `error` that is not the model's, so its wrapped-edit row has 9 judged attempts.

What the round found:

- **The fragment rule did what the replay predicted.** qwen2.5-coder's line edits went from 4 to 9 approvals, and 4 of the 9 applied only through the fragment rule. The other 5 were exact matches, one more than round 2; the model's sampling varies between rounds, so the gain is the rule's and partly chance's. 9 of 12 is 75% against the bar's 8 of 10; a tenth approval would have met it.
- **Wrapped edits now fail on finding the right line, not on the wrap.** The wrapped rule applied 6 passing attempts and the lead approved 5. Of the 7 malformed wrapped attempts, 4 are task 25: the roadmap cites `conftest.py:870-927` in several places, and the models quoted a table row or a paraphrase instead of §1's item 4. Task 27 has 2 (one reply with no edit block, one quoting text the file does not hold) and task 26 has 1, a SEARCH the file lacks.
- **One gate gap admitted rework.** Attempt 182 passed every gate with excerpt line numbers (`942: `) written into the file: `parse_edits` strips them from a SEARCH only, and the task's check only greps for the new sentence. A REPLACE whose lines carry an excerpt's `N: ` prefix should be malformed. The other three reworks were content errors the checks do not test for: attempt 210 dropped "An exit 0 is not proof of clean text" (the same loss as round 2's attempt 162), 211 never said milliseconds, and 215 mixed tenses and left out the 54 live pins.
- **Model time moved both ways**: qwen2.5-coder:7b went from 27 and 34 seconds per attempt (line, wrapped) to 43 and 42, and qwen3:8b from 129 and 180 to 94 and 76. This round did not measure why.

**For the Overtoad.** No pair meets the bar as written. qwen2.5-coder:7b on line edits is the one near it: certify it on this evidence (9 of 12, read as within one attempt of 8 of 10), run 10 more line-edit attempts after the REPLACE-prefix fix to settle it, or rule no-go. Every other pair is a no-go on this data.

### 9.11 Line edits, round 4: the near miss does not hold (2026-12-25)

**qwen2.5-coder:7b's line edits fell back to 6 of 10 approved, under §6.3's bar of 8, so round 3's 9 of 12 was not its steady rate.** On the Overtoad's ruling after §9.10, juniper-ml#3114 first closed the gate gap attempt 182 exposed: a REPLACE now loses excerpt line numbers alongside a numbered SEARCH, and any other REPLACE that carries them is malformed. Replaying all 219 recorded attempts through the new parser changed one that passed (182, now clean) and none the lead approved. Then 10 attempts ran on the deployed worker (`app/88c584504c02`): arc `o5r2`'s line-edit tasks 11 to 20, fixed before any ran, from round 1's base `a3a34f0b6`, as attempts 220 to 229 between 13:49 and 13:56 UTC.

| Round | Attempts | Passed every gate | Lead approves without rework | Malformed | Failed a gate | Applied through a loose rule | Model s per attempt |
|-------|----------|-------------------|------------------------------|-----------|---------------|------------------------------|---------------------|
| 2 (§9.7)  | 12 | 4  | 4  | 7 | 1 | n/a | 27 |
| 3 (§9.10) | 12 | 10 | 9  | 2 | 0 | 4   | 43 |
| 4         | 10 | 6  | **6** | 3 | 1 | 0   | 22 |

`util/ad-hoc/2026-12-25_orch_line_edit_round4.bash` queued the round and tallies it through round 3's script. The lead's verdicts are in `reports/orchestrator-line-edit-round4-2026-12-25/lead-verdicts.tsv`, the tally in `tally.txt` beside it.

- **The fix cost nothing.** No round-4 reply carried excerpt line numbers in its REPLACE, and every passing diff was approvable.
- **The failures are targeting and content, which no matching rule can fix.** Attempt 225 edited the wrong row. Attempt 228 added a closing ` |` that the real row lacks, so it is not a fragment. Attempt 221's second round quoted its own rewritten text as its SEARCH. Attempt 224 wrote MERGED without the commit the task names, and its check failed.
- **The loose rules rescued nothing this round.** Round 3's four fragment rescues came on tasks 13, 16, 19 and 21; here 13 matched exactly, and 16 and 19 missed the line outright.
- **Across rounds 3 and 4, the model's line edits are 15 of 22 approved (68%)**, against the bar's 80%.

**The Overtoad's ruling (2026-12-25): no-go for line edits on qwen2.5-coder:7b**, with the task descriptions and checks tightened before any new round (§9.12). The dict-entry certification stays the only one.

### 9.12 Tightened line-edit tasks (2026-12-25)

**The twelve line-edit tasks now name their one line and check that nothing else moved; no round has run on them.** Rounds 3 and 4 missed on targeting (a model quoted a neighbouring row, or a near copy of the right one), and every task said "Change nothing else" while no check tested it. `util/ad-hoc/2026-12-25_orch_line_edit_tightened_build.py` writes `conf/orchestrator/decompositions/2026-12-25_line-edit-tightened.yaml`: arc `o5r2`'s tasks 11 to 22, unchanged except in two places.

- **The description names the line.** It gives the line's number at round 1's base and its exact text, and says to copy that whole line as the SEARCH. The number and text come from applying the lead's reference answer, which must replace exactly one line.
- **The check tests the one line.** After the task's own tests, `git diff -U0 HEAD` of the file must be a single hunk that replaces exactly that line with one line. The test is inline shell, because the base holds no helper script, and it holds only for an attempt judged against its base: a landed task's verify run needs a landing check, as row 22's did (§9.8).

Task 17's reference is the approved round-4 attempt 226, because round 2's reference rewraps the new sentence onto two lines.

**Validated against the base, 56 of 56** (`reports/orchestrator-line-edit-tightened-2026-12-25/validation.txt`, by `util/ad-hoc/2026-12-23_orch_o5_shadow_check_validation.py`). Every tightened check fails on the base and passes on its reference. All 32 line-edit replies the lead approved in rounds 2 to 4 still pass. Each task's reference combined with another task's on the same file, a two-line change, now fails. The same 12 two-line replies pass round 2's checks (`old-check-gap.txt` beside it), so the line test is what rejects them. Attempt 182 is left out of the controls: its one rework reason, excerpt line numbers, is what juniper-ml#3114's parser now strips.

The Overtoad authorized a round on them with qwen2.5-coder:7b on 2026-12-25 (§9.13).

### 9.13 Line edits on the tightened tasks: 9 of 11 (2026-12-25)

**qwen2.5-coder:7b approved 9 of 11 tightened line edits, each on its first round and with no loose rule, which clears §6.3's bar of 8 of 10.** `util/ad-hoc/2026-12-25_orch_line_edit_tightened_intake.bash` took `conf/orchestrator/decompositions/2026-12-25_line-edit-tightened.yaml` in as arc `le12` and queued one attempt per task from round 1's base `a3a34f0b6`. The deployed worker (`app/99b88ad9e266`) ran them as attempts 230 to 240 between 22:52 and 23:01 UTC.

| Round | Attempts | Passed every gate | Lead approves without rework | Malformed | Failed a gate | Applied through a loose rule | Model s per attempt |
|-------|----------|-------------------|------------------------------|-----------|---------------|------------------------------|---------------------|
| 3 (§9.10) | 12 | 10 | 9  | 2 | 0 | 4 | 43 |
| 4 (§9.11) | 10 | 6  | 6  | 3 | 1 | 0 | 22 |
| tightened | 11 | 9  | **9** | 1 | 1 | 0 | 18 |

The lead's verdicts are in `reports/orchestrator-line-edit-tightened-round-2026-12-25/lead-verdicts.tsv`, the per-attempt tally in `tally.txt` beside it.

- **Task 3 did not run.** Its description now quotes its line, which names PyPI and GHCR, so triage raised the "release or publish" hard exclusion and `queue add` refused it. o5r2's task 13, without the quote, triaged T0 with a local shadow. The round is 11 attempts, not 12.
- **Targeting is fixed.** Every first-round reply quoted the named line as its SEARCH, and every passing diff is the single named line. Round 4 lost attempts 225 and 228 to a wrong row and a near copy (§9.11); this round lost none that way.
- **Both failures broke an explicit instruction, and the checks caught them.** Attempt 231 dropped "this banner's PR", which task 2 said to keep, and its second round quoted its own rewritten line as its SEARCH, as attempt 221 did. Attempt 233 replaced task 5's PR link with a commit link, where the task said "keeping the link".
- **Every passing diff was approvable.** Five match the reference exactly. The other four state the same fact in other words; attempt 240 names Path B's whole-second timestamps where the reference names Paths A and B, which still says what task 12 asked: B and C are separable by precision.

This is one round on tasks the lead wrote to match its own references, so it measures the model against well-specified line edits, not against the descriptions live arcs carry. **The Overtoad's ruling (2026-12-25): go for line edits on qwen2.5-coder:7b, for tasks that name their line.** `conf/orchestrator/tiers.yaml` certifies `{T1, line-edit, qwen2.5-coder:7b, since 2026-12-25}` with `requires: [names-line]`, a new optional key of a certification. Under it, triage runs a line-edit task live only when its description names one line of one of its files as these tasks do ("line N of FILE, which reads exactly:", then the line). Any other line-edit task goes to the cloud with the model in shadow, and its triage says why. Before a live attempt starts, the orchestrator reads line N of FILE at the base and refuses the attempt, before any sandbox or model call, when it is not the quoted text. Against the live database, the 11 local `le12` tasks route live and pass that check, and o5r2's 12 line edits, which name no line, stay in shadow. The certification's live record starts counting on 2026-12-25, and the usual de-certification rule applies.

### 9.14 O7, step 1: each arc names its target (2026-12-25)

**The orchestrator no longer assumes the repository it lives in is the one it works on: each arc names its target.** The Overtoad ruled on 2026-12-25 that the target is per arc, that the new repository is `juniper-orchestrator`, and that the decompositions in `conf/orchestrator/decompositions/` stay in juniper-ml.

A task's `repos` could not serve as the target, as §9.9 proposed. Of the 110 tasks in `state.db`, 83 name no repository, some of row 10's name eight, and row 22's tasks name juniper-cascor first while editing juniper-ml files. The target is therefore a column of its own:

- **`arc add --target REPO`** (default `juniper-ml`) stores `arcs.target`, schema version 5. Every existing arc migrates to `juniper-ml`, where all of its work ran.
- **Work runs in the target.** Attempts, probes, `queue add` and `dispatch` resolve the base and run in `Juniper/<target>`, the sibling of the orchestrator's own primary checkout. A name that is not a primary checkout there, or that holds a path, exits 2.
- **Results stay with the orchestrator.** Attempts, packs and session results go to the orchestrator's own primary checkout's `tmp/orchestrator/`, whichever repository the work is on.
- **A handoff for another target cites juniper-ml's files by absolute path.** The handoff names this plan, `util/open_signed_pr.py` and the handoff directory. Another target's base commit has none of them, so a relative citation would fail the rubric's path check (R3.4a). §9.9 missed this.

Tested in `tests/test_orchestrator.py` against a second scratch repository. Against a copy of the live database, the migration set all eight arcs to `juniper-ml`, and `queue add` still queued juniper-ml's primary checkout.

**Step 2 moves the code.** It creates `juniper-orchestrator` with the rulesets the other Juniper repositories carry, and moves `util/orchestrator/`, `util/local_llm/`, `conf/orchestrator/` (without the decompositions), the four test suites and the deployment there. It also points `cloud_dispatch.py`'s launcher at juniper-ml's `scripts/wake_the_claude.bash` and adds the repository to the parent `AGENTS.md`'s ecosystem map. Creating the repository changes shared GitHub state, so it waits for the Overtoad's word, as does whether the persona `.claude/agents/orchestrator.md` moves.

### 9.15 O7, step 2: the code moves to juniper-orchestrator (2026-12-26)

**The orchestrator's code, configuration, tests and CI now live in [pcalnon/juniper-orchestrator](https://github.com/pcalnon/juniper-orchestrator), and the services run from it.** On 2026-12-26 the Overtoad approved creating the repository with the standard rulesets, and ruled that the persona stays in juniper-ml.

What moved, from juniper-ml's `main` at `75b75e2ce` (nothing under these paths changed after it): `util/orchestrator/`, `util/local_llm/`, `conf/orchestrator/`'s `tiers`, `triage`, `gates` and `services` files, the three `juniper-orch-*` systemd units, the four test suites and their `docs/REFERENCE.md` entries. What stays in juniper-ml: this plan, the decompositions (`conf/orchestrator/decompositions/`), the persona (`.claude/agents/orchestrator.md`), the cloud launcher (`scripts/wake_the_claude.bash`), the handoff directory, `util/open_signed_pr.py` and `tests/redacted_env.py`, which nine other juniper-ml suites import.

Three ties to juniper-ml had to change, and one did not:

- **The cloud launcher.** `cloud_dispatch.LAUNCHER` named the orchestrator's own checkout's `scripts/wake_the_claude.bash`. It now names juniper-ml's, the sibling of the orchestrator's primary checkout.
- **The row-1 fixtures.** Two tests take in row 1's handoff and decomposition. juniper-orchestrator holds frozen copies under `tests/fixtures/`, so a later edit to a juniper-ml decomposition cannot change its tests. The test that a handoff inside the target is stored by its repository path now builds that handoff in a scratch target: the fixture sits in juniper-orchestrator, not the target, and the code stores it by absolute path, which is right.
- **The persona and the launcher in tests.** The persona test reads juniper-ml's `.claude/agents/orchestrator.md`, and the dispatch tests launch juniper-ml's real `scripts/wake_the_claude.bash`. CI checks juniper-ml out beside juniper-orchestrator, as on the host.
- **The handoff's citations did not change.** §9.14 already cites juniper-ml's plan, `util/open_signed_pr.py` and the handoff directory by absolute path for any target but juniper-ml.

Flake8 now covers `util/`, which juniper-ml's hook never did. It found two redundant exception types in `util/local_llm/mcp_server.py` and two missing blank lines, fixed in the first commit.

**The repository.** Public, because the free plan refuses rulesets on a private repository (juniper-harcot's returned 403). Its two rulesets are juniper-ml's, made by `util/ad-hoc/2026-12-26_orch_repo_rulesets.py`: `juniper-orchestrator-rules` (deletion, non-fast-forward, creation, signatures, pull requests with resolved threads, CodeQL and code quality at `errors`, and seven required checks: `Quality Gate`, `Pre-commit`, `Tests (Python 3.12)` to `(3.14)`, `Analyze (python)` and `Guard PR base branch`) and `juniper-no-direct-push`. Two differences from juniper-ml: the juniper-release-train app is not a bypass actor, because GitHub refuses an app not installed on the repository and juniper-orchestrator publishes nothing; and pushes go over HTTPS with `gh`'s credential, as juniper-harcot's and juniper-cambium's do, not over a per-repository deploy key. The first CI run passed every job, and 169 tests ran on each Python version (one skipped: no bubblewrap).

**The deployment.** `deploy_services.bash`, run from juniper-orchestrator, installed `app/88e3a469f892` with `.deployed-from` naming juniper-orchestrator's primary checkout, and the units' `TMPDIR` moved to its `tmp/`. With the queue empty (211 jobs done), the worker restarted idle and watchdog pass 1684 found no alert. From the deployed copy, the launcher resolves to juniper-ml's `scripts/wake_the_claude.bash`, an arc's default target to juniper-ml's primary checkout, and results to juniper-orchestrator's `tmp/orchestrator/`. Results before the move stay in juniper-ml's `tmp/orchestrator/`, where the database's rows name them.

**Not changed.** `util/ruleset_scope_guard.py`'s fleet is, by its test, the repositories that publish packages plus juniper-deploy, so juniper-orchestrator stays out of it. `util/juniper-backup.bash` does not back it up, as it does not back up juniper-harcot or juniper-cambium; its tier-3 lane's tests pin the ten repositories it does. `util/ollama/check_host_record.py` compares the installed MCP server with juniper-orchestrator's `util/local_llm/`. Until `install_mcp.bash` is rerun from there, it reports the installed `mcp_server.py` as different (the flake8 fix), and it already reported the Amp registration missing before the move.

O7's done-when is met once this pull request merges: the code, config, tests and CI run from juniper-orchestrator, and juniper-ml keeps no copy.

### 9.16 The first live line edits: 5 of 7 (2026-12-26)

**qwen2.5-coder:7b's first seven live line edits gave five that passed every gate and the lead's review, and two that failed; the certification holds at 5 of its last 7.** On the Overtoad's word of 2026-12-26, `le12`'s tasks 1, 2, 4, 5, 7, 8 and 12 were re-triaged, which routed each live at T1, and queued as jobs 212 to 218. The deployed worker (`app/88e3a469f892`, from juniper-orchestrator) ran them as attempts 241 to 247 between 23:40 and 23:53 UTC. `queue add` took its default base, the `HEAD` of juniper-ml's primary checkout (`fbb17c84`), which was eight commits behind `origin/main`; neither file differs between the two, and every named line read as quoted at both.

| le12 task | Real task          | File and line  | Attempt | Rounds | Model time | Result    | Lead    |
|-----------|--------------------|----------------|---------|--------|------------|-----------|---------|
| 1         | row 17 #1          | banner :352    | 241     | 1      | 32.7 s     | passed    | approve |
| 2         | row 17 #2          | banner :353    | 242     | 2      | 38.9 s     | malformed | -       |
| 4         | row 17 #5          | banner :391    | 243     | 1      | 18.4 s     | passed    | approve |
| 5         | row 22 #15         | roadmap :179   | 244     | 2      | 123.7 s    | malformed | -       |
| 7         | row 22 #19         | roadmap :943   | 245     | 1      | 31.1 s     | passed    | approve |
| 8         | row 22 #23 (B16)   | roadmap :34    | 246     | 1      | 18.2 s     | passed    | approve |
| 12        | row 22 #23 (B7)    | roadmap :147   | 247     | 1      | 27.0 s     | passed    | approve |

"Banner" is `prompts/thread-handoff_automated-prompts/HANDOFF_2026-09/HANDOFF_2026-09-11_ci-tools-0-9-0-shipped-and-every-no-owner-item-is-closed.md`, and "roadmap" is `notes/JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md`. The lead's verdicts are in `reports/orchestrator-live-line-edits-2026-12-26/lead-verdicts.tsv`, the per-attempt tally in `tally.txt` beside it.

- **The two failures are the two tasks that failed in shadow (§9.13), on the same instructions.** Attempt 242 again dropped "this banner's PR", which task 2 says to keep, and its second round again quoted its own rewritten line as its SEARCH. Attempt 244 wrote "MERGED" without "as `6276c459`"; in shadow, attempt 233 broke the same task by replacing its link. Its second round repeated one block until the reply was cut off at 4,096 tokens. Both tasks are escalated to T2 (§4.5).
- **A failed check tells the model only "exit 1".** These checks are chains of `grep -q`, which print nothing, so the second round starts without knowing which instruction the first broke. Neither failed attempt recovered.
- **The five passing diffs each replace the one named line.** Two match the reference exactly, and the other three state the same fact in other words. The lead landed them as one signed commit, `41d811893`, in this section's pull request.
- **The landed tasks needed a landing check**, as §9.12 said they would: each attempt's check ends by requiring that `git diff -U0 HEAD` is one hunk on its line, which a landed commit cannot pass. `util/ad-hoc/2026-12-26_orch_live_le_landing.py --step landing` keeps each task's content tests and replaces that last test with one against the attempts' base: the file's hunks since `fbb17c84` include this task's line and no line outside the batch. Validated before use: all five pass on the landed tree and fail on the base, tasks 1 and 4 fail when the banner's line 353 changes too, and task 8 alone fails with the roadmap's line 34 put back. The worker's verify runs (jobs 219 to 223) passed on the commit.
- **The real tasks are closed where their checks could judge it.** Row 17's tasks 1 and 5 and row 22's task 19 were reported done from the same commit, and the worker's run of each task's own check passed (jobs 224 to 226). Row 22's task 23 stays open; decision 14 records that its B16 scope-table copy and B7 are done.

**Four tasks did not run, and one never does.** Tasks 6, 10 and 11 would have written `logger.py:1085` and `:579-580`, which cascor#820 (`96a9228`) made stale: `isEnabledFor` is at `:1124` and the closures at `:583-584` on cascor's `main`. They are held (decision 11). Task 9 corrects a citation of the conftest's session-wide stub of the emit path, which cascor#834 (`2c9f6c6`) removed, so its row needs rewriting, not a line number. Both went back to row 22's lead as decision 12 on its task 23, with one question: the roadmap's header anchors its line numbers at cascor `70edfc4`, so which revision should B16's corrections follow? Task 3 stays under its hard exclusion.

**One verdict was lost to a database error, and repaired.** Job 213 ended `failed` with "OperationalError: database is locked". The model's work was complete: `result.json` for attempt 242 was written at 23:43:47 with both rounds. `local_attempt.run` then writes the verdict to the database, and that write raised. It is the first statement of the function's `finally` block, so nothing after it ran: the attempt stayed `running`, the task was not escalated, the sandbox was not removed, and the live record did not count a failure that was the model's. `util/ad-hoc/2026-12-26_orch_live_le_attempt_242_repair.py` finished the block from `result.json` with the deployed code's own functions, after which `status` read 5 of 7.

The cause is not established. The worker process holds two connections, its own and the lease keeper's, and Python's `sqlite3` gives each a 5-second busy timeout. The keeper's renewal was due at 23:43:38, the job's failure was logged at 23:44:01, no other process was found holding the database, and this session's `git fetch` and `git worktree add` on juniper-ml ran on the same filesystem in that minute. One explanation is that the keeper's commit stalled behind that I/O and held the write lock for more than 5 seconds. `util/ad-hoc/2026-12-26_orch_sqlite_commit_stall_probe.py` did not reproduce it: with a juniper-ml tree cloned and checked out twice beside a scratch database, the slowest of 124 commits took 0.84 s. Whatever the cause, two things in juniper-orchestrator would have kept the verdict: a longer busy timeout on `db.connect`, and a `finally` block whose escalation and cleanup do not depend on the verdict write succeeding.

**Both are built (juniper-orchestrator#1, `772b0c9`), with a third change the fix turned up.** A write now waits 60 seconds for another connection's lock. A verdict the database still refuses escalates its task (or puts a passed one in review), removes its sandbox and fails the job with the error, and the attempt stays `running` with its verdict in `result.json`. The watchdog's stuck-attempt check had not covered live attempts since O6, so attempt 242 would never have been reported; it now reports a live attempt still running past `attempt_budget_minutes`. Three tests fail without the change. Deployed as `app/772b0c9982bf` at 00:22 UTC on 2026-12-27, and the watchdog pass after the restart found no alert.

**Next.** The certification's margin is thin: a third failure in any of the next four live attempts de-certifies line edits. No other open task names its line, so more live line edits have to be written (tasks 6, 10 and 11 once row 22's lead answers decision 12). On 2026-12-26 the Overtoad ruled that O8 starts once these live line edits are complete.

### 9.17 O8a: the adversarial checker, replayed (2026-12-27)

**No model clears §12.7's bar. gpt-oss:20b comes closest and still misses three defects in four: it named the actual defect on 10 of 39 defective units, against the 32 the bar needs, while it kept its false alarms within the bar (4 of 61 sound units). The two qwen models fail on false alarms and on discarded replies.** O8a is built in juniper-orchestrator (juniper-orchestrator#2, `0813382`, deployed as `app/08133824daea`), and its first round replayed the checker over 100 recorded units with the three models of §12.7's ruling 4. The Overtoad confirms any certification (§12.7, ruling 3); none is proposed here, and `tiers.yaml` is unchanged.

**What was built.** `conf/orchestrator/roles.yaml` holds the role: its preamble, which asks the model to find where the change breaks an instruction and allows "no finding"; its reply schema, sent as Ollama's `format`; a 6,000-token unit budget; the 4,096-token reply cap; and the three models with their `think` settings. `util/orchestrator/role_run.py` prepares the unit (the task's title and description, and the diff one round of a recorded attempt applied), calls the model, and applies §12.2's mechanical check: a finding stays only when its `instruction` is a verbatim part of the task and its `diff_line` is one whole line of the diff. A reply is discarded when it does not parse, reaches the cap, or loses every finding it reported. Each run is an attempt of kind `role`. `juniper-orch role run` runs units or queues them as `role` jobs for the worker, and `role compare` counts each model's answers against the labels and the lead's judgments, applying §12.7's bar. Schema version 6 rebuilds the queue table to admit the new job kind.

**The first step held two of the design's assumptions and broke a third.** O8a's first step (`util/ad-hoc/2026-12-27_o8a_checker_first_step.py` in juniper-orchestrator) sent twelve recorded units (four sound, eight defective) through the role's own prompt and check. Its rows are `first-step-findings-output.jsonl` and `first-step-checks-output.jsonl` under `reports/orchestrator-o8a-checker-replay-2026-12-27/`, and its tally `first-step-tally.txt`.

- **Schema-constrained replies hold**: every reply of every model parsed.
- **Quotes are not always whole.** Of the 31 findings the findings-shaped replies reported, the check dropped 8: quotes of part of a line, of two lines as one, or of an instruction the task does not hold.
- **A context size per unit reloads the model on every call.** Ollama reloads a model whenever `num_ctx` changes, which cost qwen2.5-coder:7b 7 to 9 seconds of a 10-second call. The role uses one size, `unit_budget_tokens + reply_cap_tokens + 512`.
- **qwen3:8b with reasoning is too slow for a round**: 18 to 153 seconds a unit, and one reply in four ran to the cap with nothing but reasoning. Round 1 runs it with `think: false`.
- **gpt-oss:20b at `medium`, measured again with this prompt (§12.7):** no reply cut off on twelve units, but its longest reply used 2,581 of the 4,096 tokens (174 s), against 556 with the earlier probe's prompt. `medium` stays the highest practicable level. `high` was not re-run: it wrote two to eight times `medium`'s output in §12.1's probe, and `medium` already uses 63% of the cap here.
- **A second reply shape, one check per instruction with a `broken` flag, did worse** and was dropped: qwen2.5-coder:7b found 3 of 8 defects and flagged 3 of 4 sound units, qwen3:8b found 0 of 8, and gpt-oss:20b used 3,791 of the 4,096 tokens on one sound unit.

**The units: 100, of which 39 are defective.** `util/ad-hoc/2026-12-27_orch_o8a_checker_units.py` builds them from the database and the six verdict ledgers; `units.tsv` lists each with its label, source and reason.

- 61 sound: gate-passing attempts the lead approved.
- 10 defective: gate-passing attempts the lead sent to rework.
- 29 defective: diffs that applied and failed a gate. §12.3 asked for these to be sorted. Of the 41 attempts, 39 show a defect a reader can see in the diff (a dropped "keep" phrase, a rewritten link, a wrong key, an edit outside the named line or section, excerpt line numbers written into the file). Two do not, and are excluded: attempt 151 states what the task asks in two sentences where the check wants one, and attempt 202 keeps the link with the hash after it. The 39 give 29 units once duplicates are merged.
- Duplicates are merged: 56 attempt rounds repeat an earlier unit's task and changed lines exactly (qwen2.5-coder:7b wrote the same banner edit seven times) and count once.

**The labels hold on a blind sample: 19 of 20.** A fresh cloud reviewer (an Opus subagent given only the task and diff of ten sound and ten defective units, drawn by `util/ad-hoc/2026-12-27_orch_o8a_review_sample.py`) agreed with 19 labels (`review-verdicts.tsv`, key `review-sample-key.tsv`). It sent attempt 99's diff to rework where the lead approved it, for placing a curate() line between the OTHER section's lines rather than after them, which the task's words ask for; it named that its least certain verdict. On attempt 109 it named the real defect, excerpt line numbers written into eleven lines, which the sort had first recorded as a deletion.

**Round 1: 300 runs, every unit answered by every model.** The worker ran them as queue jobs 227 to 526 between 04:15 and about 06:00 UTC on 2026-12-27; `ledger.tsv` has one row per unit and model, with each kept finding, and `tally.txt` the counts. The lead judged each finding on a defective unit against the defect `units.tsv` records (`judgments.tsv`); a finding that points at the right line for the wrong reason counts as not naming it.

| Model | Think | Defects named (of 39) | Findings on defective units | False alarms (of 61 sound) | Replies discarded (of 100) | Findings dropped by the check | Seconds in the model | Bar |
|---|---|---|---|---|---|---|---|---|
| qwen2.5-coder:7b | (none) | at most 19 | 19 | 45 | 33 | 36 | 197 | no |
| qwen3:8b | `false` | at most 22 | 22 | 38 | 39 | 41 | 321 | no |
| gpt-oss:20b | `medium` | 10 | 15 | 4 | 11 | 13 | 4,849 | no |

- **The qwen models' findings were not judged one by one**, because no judgment could change the outcome: if every one named its defect, they would reach 19 and 22 of the 32 needed, and each fails the false-alarm limit (at most 12 of 61) and the discard limit (at most 10 of 100) on its own. Their "at most" is that ceiling.
- **The qwen models flag almost anything.** qwen2.5-coder:7b reported a finding on 45 of 61 sound diffs and qwen3:8b on 38, most of them "Change nothing else" quoted against the one line the task asked to change. A checker that flags three sound diffs in four tells the lead nothing.
- **The qwen models cannot quote.** The check dropped 36 and 41 of their findings: qwen2.5-coder:7b mostly for a `diff_line` that is not in the diff at all (23), qwen3:8b mostly for part of a line (19). A third of their replies lost every finding they made.
- **gpt-oss:20b is precise and blind.** It flagged 4 sound diffs, and two of those four (attempts 94 and 142) point at the placement "after the existing curate() lines", which the blind reviewer questioned on attempt 99 too; the other two demand a reason's words exactly where the task asks for a one-line reason. But it left 24 of 39 defective diffs without a kept finding (14 answered "no finding", 10 replies discarded), among them six of the ten the lead sent to rework (attempts 38, 40, 63, 77 and 215 "no finding", 137 discarded), and of its 15 findings on defective units, 5 name the wrong reason (a quote style, a missing period, "the rest of the line changed" where the defect is an edit in the wrong section).
- **What it catches is the defect a line shows by itself**: a missing hash, excerpt line numbers in the text, a PR link turned into a commit link, an old line left in place, a regex where the task asks for a plain string. What it misses is a defect that needs the task held against the diff: a dropped "keep" phrase (attempts 38 and 231, the failure that broke two live line edits in §9.16), an edit in the wrong section, a wrong key in a curate() call.
- **gpt-oss:20b at `medium` came within 6% of the reply cap**: its longest reply used 3,836 of the 4,096 tokens, and none was cut off. It averaged 48 seconds a unit. `high` would need the larger cap §12.7 leaves to the Overtoad, and on this evidence it would have to more than triple the defects named to clear the bar.

**Next.** No certification is proposed and `tiers.yaml` is unchanged; O8b (§12.5 item 2) would put an uncertified checker in the attempt loop, which this round does not support. Three paths are open, and choosing among them is the Overtoad's: run gpt-oss:20b at `think: "high"` with an 8,192-token cap on the same 100 units (about two to three hours, by §12.1's measurements); try `qwen3-coder:30b`, installed and untested; or narrow the role to what gpt-oss:20b does catch, a line-level check that a phrase the task names is present or absent, which code can do without a model for most tasks. The units, ledger and judgments stay as the comparison data for any of the three.

### 9.18 The checker's second round: qwen3-coder:30b, and gpt-oss:20b at `high` (2026-12-27)

**Neither run clears §12.7's bar, and all three runs together name 16 of the 39 defects, half of the 32 the bar needs. qwen3-coder:30b is the first model to pass the discard test (9 replies of 100), and it fails the other two: 9 defects named and 19 false alarms. gpt-oss:20b at `high` with an 8,192-token cap did worse than at `medium`: it named 3 defects against 10, lost 38 replies of 100, 32 of them cut off at the new cap, and took seven hours.** No certification is proposed, and `tiers.yaml` is unchanged.

The Overtoad chose two of §9.17's three paths on 2026-12-27, in this order: "probe qwen3-coder:30b on yamaguchi first, then replay the 100 units if it runs", then "raise the cap to 8,192 and replay the 100 units with gpt-oss:20b at think high". Both rounds use §9.17's 100 units (`reports/orchestrator-o8a-checker-replay-2026-12-27/units.tsv`), its prompt and its mechanical check, so the three rows below compare. This round's files are under `reports/orchestrator-o8-checker-round2-2026-12-27/`: `ledger.tsv` has one row per unit and model with each kept finding, `judgments.tsv` the lead's judgment of each finding on a defective unit, and `tally.txt` and `tally.json` the counts `role compare` printed. A finding that points at the right line for the wrong reason counts as not naming the defect, as in §9.17.

| Model | Think | Reply cap | Defects named (of 39) | Findings on defective units | False alarms (of 61 sound) | Replies discarded (of 100) | Findings dropped by the check | Seconds in the model | Bar |
|---|---|---|---|---|---|---|---|---|---|
| qwen3-coder:30b | (none) | 4,096 | 9 | 23 | 19 | 9 | 11 | 820 | no |
| gpt-oss:20b, round 1 (§9.17) | `medium` | 4,096 | 10 | 15 | 4 | 11 | 13 | 4,849 | no |
| gpt-oss:20b | `high` | 8,192 | 3 | 4 | 0 | 38 | 6 | 25,180 | no |

**qwen3-coder:30b runs on yamaguchi, and fast.** Five units went through the role directly before the round (role attempts 564 to 568; `probe-qwen3-coder-30b-output.txt`). The model is 30.5B parameters in a 17.3 GiB file. Ollama puts 4,743 MiB of it on the card and memory-maps the rest; its process held about 14 GB of system memory. It loaded in 46 seconds and then answered in 2 to 13 seconds a unit, with no reasoning tokens. §12.1 had left it untested.

**Its round: 100 units in 820 seconds of model time.** The worker ran queue jobs 527 to 626 (role attempts 569 to 668) between 19:47 and 20:02 UTC. A unit took 0.5 to 26 seconds (median 7.6), and the longest reply was 406 tokens.

- **It quotes well and flags too much.** Its 9 discarded replies are inside the limit of 10, and all nine are replies that lost every finding to the check; none failed to parse or reached the cap. Its 19 false alarms are over the limit of 12.
- **Six of its 19 false alarms say the change is correct.** On attempts 90, 184, 187, 240, 245 and 247 the finding's reason reads "correctly replaces" or "matching exactly what the task asked for": the model wrote its agreement into the findings list. Two findings on defective units do the same (attempts 77 and 159). A check that drops a finding whose reason reports no break would remove these. It is a change to the role and was not made here.
- **It names 9 defects, and they are mostly not the ones gpt-oss:20b names.** Six of the nine are a wrong key or a wrong construct in a `curate()` call (attempts 72, 95, 97, 98, 101, 140), which gpt-oss:20b at `medium` named once. The other three are a regex residue left in the text (204), a wrong wording (211) and a PR link replaced by a commit link (233). The two models share three (101, 211, 233).
- **14 of its 23 findings on defective units do not name the defect.** Most point at the changed line and give a reason the diff does not bear out. On the ten diffs the lead sent to rework it raised a finding on seven and named the defect on one (211). It answered "no finding" on attempts 38, 40 and 215. Attempt 38 is a dropped "keep" phrase, the failure that broke two live line edits in §9.16.

**gpt-oss:20b at `high` needed a change to the role.** juniper-orchestrator#3 (`3d70549`, deployed as `app/3d70549cd5b1`) lets a model's entry in `roles.yaml` carry its own `reply_cap_tokens`, and sets gpt-oss:20b to `think: high` with 8,192. The other models keep the role's 4,096 and their context size. `role compare` now counts only answers given under the model's current `think` setting and reply cap, so round 1's `medium` answers are not mixed into this round; a unit not yet answered at `high` reads as missing.

**Its round: 100 units in 25,180 seconds, and a worse result than `medium` on every count but false alarms.** The worker ran queue jobs 627 to 726 (role attempts 669 to 768) between 20:03 UTC on 2026-12-27 and 03:10 UTC on 2026-12-28. A unit took 252 seconds on average; the median was 103 seconds for a sound unit and 425 for a defective one.

- **Doubling the cap did not stop replies being cut off.** 32 of the 100 replies reached 8,192 tokens and were discarded, where `medium` had none cut off at 4,096. Nine more finished between 4,096 and 7,754 tokens. Each cut-off call ran 420 to 758 seconds, and the 32 together took 15,643 seconds, 62% of the round's model time, for nothing. Six more replies lost every finding to the check, which makes the 38.
- **It reasons longest where there is a defect, and runs out there.** 20 of the 39 defective units were cut off, against 12 of the 61 sound ones. Six of the ten defects `medium` named were cut off at `high` (attempts 50, 68, 101, 109, 210, 233), and a seventh (211) lost every finding to the check.
- **`high` named no defect that `medium` missed.** Its three (attempts 64, 157 and 182: an old line left in place twice, and excerpt line numbers written into the file) are all among `medium`'s ten. Its fourth finding on a defective unit (215) objects to two comment lines becoming one, which is not the defect.
- **It raised no false alarm.** Of the 61 sound units it answered "no finding" on 46 and lost 15 to discards. Of `medium`'s four false alarms, attempts 94 and 142 read "no finding" at `high`, and 86 and 129 were discarded.
- **The defects that need the task held against the diff stay unseen.** It answered "no finding" on 12 defective units (attempts 38, 40, 63, 77, 102, 107, 140, 144, 148, 195, 204, 244). Four of them are diffs the lead sent to rework, four of the five `medium` passed. Of those ten diffs it named the defect on one (182), passed four, lost four to discards (137, 162, 210, 211) and gave the finding on 215.

**Together the three runs name 16 defects of 39.** qwen3-coder:30b adds six to `medium`'s ten (attempts 72, 95, 97, 98, 140, 204), and `high` adds none. No run names the other 23, among them the dropped "keep" phrase on attempt 38.

**`roles.yaml` now holds the worse setting for gpt-oss:20b.** juniper-orchestrator#3 set `think: high` with 8,192 for this round, and it is still what a new `role run` uses. `medium` with 4,096 measured better on defects named, on discards and on time. Setting it back is a change in juniper-orchestrator and was not made here.

**Next.** No certification is proposed, and O8b (§12.5 item 2) stays unsupported: no local model, at any setting tried, is a checker the lead can lean on. Two of §9.17's three paths are now walked. The third is untried: narrow the role to a line-level check that a phrase the task names is present or absent, which code can do without a model for most tasks. Three smaller choices are open too, and all four are the Overtoad's.

- Set gpt-oss:20b back to `medium` and 4,096 in `roles.yaml`.
- Drop a finding whose reason reports no break. On this data it would take qwen3-coder:30b from 19 false alarms to 13, one over the limit, and leave its 9 named defects where they are. A reply that loses every finding is discarded today, so the rule would also have to count such a reply as "no finding", or the six would move from false alarms to discards.
- Stop the checker here and take O8's next role in §12.5's order: O8c, the content verifier, or O8d, the link checker, which §12.7's row 6 builds as code.

The units, both ledgers and both sets of judgments stay as the comparison data.

### 9.19 After round 2: gpt-oss:20b back at `medium`, the "no break" filter, and a code check prototyped (2026-12-28)

**The Overtoad chose three things on 2026-12-28, and the first two are built: "Revert gpt-oss:20b to medium. then design the line-level check in code. we'll decide whether to revert this based on the code-based checker's effectiveness. let's also add the "no break reported" filter." The design is §12.8. Its prototype, with no model, puts a finding on 30 of the 39 defective units and on none of the 61 sound ones.** This plan reads "revert this" as the model checker's setting: it stays as set here until the code check has been measured.

**gpt-oss:20b runs at `think: medium` under the role's 4,096-token cap again.** juniper-orchestrator#4 (`731150f`, deployed as `app/731150f84ab3`) sets it back in `conf/orchestrator/roles.yaml`. A model's own `reply_cap_tokens` stays supported and tested. `role compare` counts answers by the model's current setting, so round 1's `medium` answers are the ones it reads again.

**The checker drops a finding that reports no break.** `role_run.check_finding` drops a finding whose `why` says the change does what the task asks: outside its quoted text it holds a phrase of agreement ("correctly", "as instructed", "matching exactly", "aligns with", "fulfilling") and no word of contrast or negation ("but", "not", "instead", "only", "incorrectly" and the like). A `why` that fails either half keeps its finding, because a kept agreement costs the lead one look and a dropped break costs him the defect. A reply whose findings were all agreement is "no finding"; a reply that lost a finding to a wrong quote and kept none is still discarded. The filter changes how a new reply is judged. The verdicts the two rounds recorded stay as they are, and juniper-orchestrator's `util/ad-hoc/2026-12-28_o8_no_break_filter_rejudge.py` measured what it would have changed (`no-break-filter-rejudge-output.txt` under `reports/orchestrator-o8-line-check-prototype-2026-12-28/`):

| Model | Think | False alarms (of 61 sound) | Findings on defective units | Defects named | Replies discarded (of 100) |
|---|---|---|---|---|---|
| qwen3-coder:30b | (none) | 19 to 13 | 23 to 21 | 9 to 9 | 9 to 8 |
| qwen3:8b | `false` | 38 to 33 | 22 to 22 | not judged | 39 to 38 |
| gpt-oss:20b | `medium` | 4 to 4 | 15 to 15 | 10 to 10 | 11 to 11 |
| gpt-oss:20b | `high` | 0 to 0 | 4 to 4 | 3 to 3 | 38 to 38 |
| qwen2.5-coder:7b | (none) | 45 to 45 | 19 to 19 | not judged | 33 to 33 |

- **qwen3-coder:30b stays one false alarm over the limit of 12**, as §9.18 predicted, and no finding the lead judged to name its defect is dropped. Its two agreement findings on defective units (attempts 77 and 159) become "no finding", and its discarded reply on attempt 109 does too.
- **The rule is fitted to these replies.** Its phrases come from the fifteen findings it drops, nine of qwen3-coder:30b's and six of qwen3:8b's. It drops none of gpt-oss:20b's and none of qwen2.5-coder:7b's.

**Next.** §12.8's questions were the Overtoad's, and he answered them on 2026-12-29 (§12.8, "Answers"): the line check is built next, as O8e. O8b stays unbuilt, and no certification is proposed.

### 9.20 O8e: the line check in code, built and running in shadow (2026-12-29)

**The line check of §12.8 is built in juniper-orchestrator and runs in shadow on every round of every local attempt. Replayed over §9.17's 100 units, it puts a finding on 30 of the 39 defective units, each naming the recorded defect, and on none of the 61 sound ones: the prototype's counts. Its findings differ from the prototype's on one unit, attempt 49, where the prototype's two `key` findings were wrong and the built check does not make them. No unseen unit exists yet: no local attempt has run since the deploy.** It is juniper-orchestrator#5 (`01beed2`), deployed as `app/01beed264caa` at 09:51 UTC on 2026-12-29 with the queue empty. The Overtoad confirms any certification (§12.7); none is proposed. The `checker` role and `conf/orchestrator/tiers.yaml` are unchanged, and no release was cut.

**What was built.**

- `util/orchestrator/line_check.py` holds the prototype's rules as functions of the task (its title, description and files), the parsed diff and a reader of the task's first file at the attempt's base commit. Each rule returns findings in the checker's shape with its own name, or nothing to check.
- The role `line-check` in `conf/orchestrator/roles.yaml` has `engine: code` and one model, `code`, as §12.8 proposed, so `role run`, the role attempt record, `role compare`, the ledger and the bar apply unchanged. A run records `line_check.VERSION`, and `role compare` counts only answers given at the current version, so a rule changed after an unseen miss is not mixed with answers given before the change.
- `role compare ROLE --unseen [--verdicts FILE ...]` reports the bar over the units only the shadow saw, and the same counts for the gate-failed and the gate-passing units apart (§12.8, answer 2). A round that failed a gate is defective. A round that passed every gate takes the lead's verdict from a TSV with `attempt` and `verdict` columns, as the `lead-verdicts.tsv` ledgers have, and is reported as unjudged without one. The verdict `exclude` drops a gate failure whose defect the diff does not show, as §12.3's sort dropped attempts 151 and 202. A round that repeats an earlier diff on the same task counts once, so a model's seventh copy of one banner edit is not a new unit.
- **The record already holds the count the ruling on question 3 asks for** (§12.8, "A finding fails no attempt, for now"). Every finding carries its rule, and `role compare` prints, for each rule, the sound and the defective units it put a finding on. Over unseen units, a finding on a sound unit is a finding on an attempt that passed every gate and that the lead approved, which failing the attempt would have cost. No new field was needed.

**Three changes from §12.8's proposal, each for a reason the code gave.**

1. **The shadow runs once the attempt is recorded, not inside its round loop.** A role run reads its unit from the recorded attempt, whose results directory and rounds exist only once its verdict is written. Run there, the check cannot delay the verdict or the sandbox's removal: a database wait or a fault in the check comes after both. `local_attempt.run` calls it last, and only when no exception is propagating, so a stopped worker or a refused verdict write runs no check. It also runs on probe attempts, which are local attempts too.
2. **A fault is recorded, never raised.** A rule that raises leaves a role attempt in state `error`, and a fault outside the rules is returned in the attempt's result. The tests put a fault in each place, and the attempt's verdict and its task stay as they were.
3. **The `call` rule reads a call whole.** The prototype read an added call one line at a time. The built rule joins the added lines until they parse as one call, with Python's `ast`, and reads its arguments and the elements of a tuple or list argument. Attempts 45 and 46 key their calls by such a tuple, and a reading that skipped tuples raised a false `key` finding on each in the first comparison.

**The replay: the prototype's counts, by a different path on one unit.** The deployed CLI's `role run line-check --units reports/orchestrator-o8a-checker-replay-2026-12-27/units.tsv` recorded role attempts 769 to 868 in 29 seconds, 4.1 of them in the check. The ledger, the judgments, the tally, the run's output, the unseen report and the comparison with the prototype are under `reports/orchestrator-o8e-line-check-2026-12-29/`. The lead's judgments are the prototype's, unit for unit, since the built check's findings name the same defects (`judgments.tsv`).

| Checker | Defects named (of 39) | of the 29 that failed a gate | of the 10 the lead sent to rework | False alarms (of 61 sound) | Discarded | Time |
|---|---|---|---|---|---|---|
| The built check (O8e) | 30 | 27 | 3 | 0 | 0 | 4.1 s for all 100 |
| The prototype (§12.8) | 30 | 27 | 3 | 0 | 0 | 2 s for all 100 |

- **One unit's findings differ: attempt 49**, whose `curate()` call spans six lines inside a returned dict. The prototype reported `call`, `one-line` and two `key` findings, the task's path and its key missing; the call holds both (`path="util/ad-hoc/2026-10-04_replay_redrive.py"` and `anchor="["`). The built check reports `call` and `one-line`, which name the recorded defect. The unit's verdict does not change, so no count in the table does; the `key` rule's defective units fall from 11 to 10 (`tally.txt`).
- **The other 99 units match finding for finding**: the same rules, with the same reasons, on the same units. juniper-orchestrator's `util/ad-hoc/2026-12-29_o8e_line_check_vs_prototype.py` makes that comparison (`vs-prototype-output.txt`).
- **It stays two short of the bar** (32 of 39), as the prototype was, and misses the same nine defects of meaning: attempts 40, 63, 77, 148, 162, 204, 210, 211 and 215.
- **These counts are still a fit**, for §12.8's reason: the rules were written with the 39 defects in view.

**Unseen units: none yet.** No shadow, live or probe attempt has run since the deploy (the newest attempt is role attempt 868 of this replay), and `role compare line-check --unseen` reports 0 (`unseen.txt`). The bar needs at least 30 unseen units, at least 10 of them defective, with every gate-passing one judged by the lead. Queueing local work to produce them is outside this phase: o5r2's tasks 1 to 3 and le12's tasks 3, 6, 9, 10 and 11 stay unqueued.

**Found, not fixed: a stopped worker records an attempt as the model's failure.** `local_attempt.run` sets its state to `failed` before the first round and catches only `Exception`. The worker's SIGTERM handler raises `SystemExit`, which passes that `except`, so the `finally` records the attempt as `failed` with `passed` 0. For a live attempt it also escalates the task to the cloud tier, and the failure enters the model's live record, which de-certification counts. A scratch run, stopping the worker while round 1 waited on the model, reproduced all three. The worker then puts the job back in the queue, so the attempt runs again under a new id. Nothing was changed; the fix is the Overtoad's to order.

**Next.** Unseen units accrue as local attempts run. Once there are 30, with 10 defective and every gate-passing one judged, `role compare line-check --unseen --verdicts ...` gives the bar, and its per-rule counts give the record question 3 reopens on. No certification is proposed.

### 9.21 The first unseen units: 11, all gate-passing, with two false alarms and one miss (2026-12-29)

**Fourteen new line-edit tasks gave the line check its first 11 unseen units. All 11 passed every gate; the lead approved 10 and sent 1 to rework. The check put a finding on 2 of the 10 sound units and on none of the 1 defective one. That is 11 of the 30 units and 1 of the 10 defective ones §12.8's bar needs, so the bar is not yet measurable.** The shadow ran on every round of a real worker attempt that applied a diff and changed no verdict, which §9.20 could not verify. Ten corrected lines landed. The Overtoad confirms any certification (§12.7); none is proposed, and no rule of the check was changed.

**First, the stopped-worker fault of §9.20 is fixed** (the Overtoad, 2026-12-29: "Fix the stopped-worker bug in juniper-orchestrator with a test"). juniper-orchestrator#6 (`a617e34`), deployed as `app/a617e3404d68` at 20:00 UTC with the queue empty. An attempt that a stop or a fault outside `local_attempt.run`'s listed error types ends is recorded as an `error` whose text starts "interrupted:", so its task and triage stay as they were and the model's live record does not count it. The fault was wider than §9.20 reported: a stop in round 2 kept round 1's verdict, and any unlisted exception was recorded as the model's failure too. One test covers a stop in round 1, a stop after a failed round, a Ctrl-C after a malformed round and a `RuntimeError`, then runs the attempt again to a pass; it fails on the old code. No recorded attempt carried the fault: of the 107 failed or malformed local attempts in the database, none ends on a round without a verdict except the 22 recorded before rounds existed.

**Why new tasks.** Every local task the orchestrator held (arcs row17, row22, o5r2 and le12) is one of the edits the check's rules were fitted to (§12.8), and `unseen_units` treats a diff as a repeat only within one task, so rerunning them would have counted as unseen without being so. `util/ad-hoc/2026-12-29_orch_o8_unseen_candidates_pr_state.py` lists the lines of `notes/` and `docs/` that call a pull request or issue open, with its state on GitHub: 146 references, 134 of them merged or closed, in 32 files (`pr-state.tsv`). The lead read each in context and kept 14 present-tense status lines with one verifiable correction. The Overtoad saw the 14 and ruled: "Queue all 14, live on qwen2.5-coder:7b and shadow on qwen3:8b, and land the passes".

**The tasks** are `conf/orchestrator/decompositions/2026-12-29_unseen-units-batch1.yaml`, arc `unseen1`, in §9.12's tightened form: each names its one line and quotes it, and its check tests the stated content, the file's structure and links, and that the diff replaces exactly that line. `util/ad-hoc/2026-12-29_orch_o8_unseen_batch1_build.py` writes them from base `ec2431fb` and validates each check three ways: it fails on the base, passes with the lead's reference line, and fails when a second line also changes.

- **Three could not be queued.** Triage puts tasks 2, 3 and 8 under a hard exclusion ("release or publish", "deployment or production data", "secrets") for a word in the line each description quotes, and no local model works on such a task, even in shadow. They stay in the arc, unqueued, as le12's task 3 does (§9.12).
- **Eleven ran twice**: one live attempt by qwen2.5-coder:7b (jobs 727 to 737) and one shadow attempt by qwen3:8b (jobs 738 to 748), all from `ec2431fb`. No job failed.

| Model | Kind | Attempts | Passed every gate | Lead approves without rework | Malformed | Failed a gate | Model s per attempt |
|---|---|---|---|---|---|---|---|
| qwen2.5-coder:7b | live | 11 | 11 | 10 | 0 | 0 | 20 |
| qwen3:8b | shadow | 11 | 10 | 9 | 1 | 0 | 163 |

- **Ten live diffs equal the lead's reference line, character for character** (attempts 869, 871, 873, 875, 877, 879, 881, 883, 885 and 887; `sheet.txt`, `lead-verdicts.tsv`).
- **One live pass is defective, and the gates passed it: attempt 889, task 14.** The task said to make the line's end read "docs PR juniper-ml#768 (coverage #749), merged 2026-07-27." where it read "open docs PR juniper-ml#768 (coverage #749) when merged.". The attempt kept the stale "open". The task's check tested that the old ending was gone and the new one present, and "open docs PR …, merged 2026-07-27." satisfies both: the lead's check was too weak, and the build's validation did not try a reply that keeps a stale word.
- **qwen3:8b's ten diffs are the live attempts' diffs, byte for byte**, task 14's defect included (attempt 910), so they add no unit. Its eleventh attempt (893, task 4, a 300-character table row) returned an empty reply in both rounds after 9 and 7 minutes and has no diff. That both models made task 14's slip suggests the task's wording invites it, perhaps its "keep the start of the line"; this was not tested.

**The line check over the 11 units** (`role compare line-check --unseen --verdicts lead-verdicts.tsv`; `unseen.txt`, `unseen.json`). Its 21 shadow runs are role attempts 870 to 911, one per round that applied a diff, none in state `error`, and every attempt's verdict is the gates'.

| Units | Sound | A finding on a sound unit | Defective | Defects named | Failed a gate | Passed every gate | Repeats of an earlier diff |
|---|---|---|---|---|---|---|---|
| 11 | 10 | 2 | 1 | 0 | 0 | 11 | 10 |

- **Both false alarms are the `say` rule reading the lead's description of the present text as the result asked for.** Task 1 says the row "gives its pull request's state as "open, awaiting merge approval"", and task 4 that its row "still gives its status as "pr-open"". `say` takes a quoted text after "as" for what the result must hold, and the correct result holds neither (role attempts 870 and 872; the same finding on qwen3:8b's repeat, 892). §12.8 named this limit: the rules read the lead's phrasing. On the replay's 61 sound units `say` raised no finding.
- **The miss is a stale word left on the line.** No rule tests that a text the task quotes as what the line reads now is gone from the changed line. `say` found the new ending present and reported nothing.
- **For question 3 of §12.8** (may a finding fail an attempt, to be answered from observed behavior): 2 findings fell on attempts that passed every gate and the lead approved, both from `say`; none fell on an attempt a gate failed or the lead sent to rework. Had a finding failed an attempt, two correct live edits would have failed and the one defective edit would have passed.

**Landed and verified.** The ten approved edits are one commit, `b6855356a`, on juniper-ml's branch `docs/orch-o8-unseen-candidates`, with this section. Each task then got a landing check, as §9.16's did (`util/ad-hoc/2026-12-29_orch_o8_unseen_batch1_landing.py`: the task's content tests, then that its file's hunks since `ec2431fb` include its line and no line outside the batch), written to the database only after the last attempt, because a context pack shows the model its task's check. The lead reported each done through external session 10, and the worker's runs of the ten checks passed on that commit (attempts 922 to 931). Tasks 1, 4, 5, 6, 7, 9, 10, 11, 12 and 13 are `done`.

**Left as they are, for the Overtoad.**

- **Task 14 is in `review`, unlanded**: line 519 of `notes/JUNIPER_2026-07-22_JUNIPER-ECOSYSTEM_RELEASE-TRAIN-OPERATOR-RUNBOOK.md` still calls juniper-ml#768 an open pull request. The lead reported nothing for it: whether a lead's rejection of a live pass should mark the task failed (`report --state failed`), escalate it, or enter the model's live record is not designed. Settled on 2026-12-30: §9.22.
- **The live record counts attempt 889 as a pass.** `status` reads "10 of the last 10 live attempt(s) passed" for line-edit on qwen2.5-coder:7b: the record counts the gates' verdict, and the lead's rework does not enter it. Since the certification, 16 of 18 live line edits passed every gate and the lead approved 15. Corrected on 2026-12-30: §9.22.
- **The `say` rule is unchanged.** A rule changed after an unseen result gets a new `line_check.VERSION`, and answers given before it stop counting (§9.20), so the two false alarms would leave the unseen count with the rule that raised them.

**What these 11 units do not show.** They are one shape, a status line corrected to a stated text, written by the lead whose phrasing the rules read, and none failed a gate. The replay's 30 named defects were 27 gate failures (§12.8), and this batch has no gate failure to compare.

**Next.** The bar needs 19 more units and 9 more defective ones. Tasks like these yield about one unit each, and at this batch's rate of one defect in eleven, a rate measured on one defect, 10 defective units would take about a hundred more; the shapes on which round 2's models failed more often (§9.7) would reach it sooner. Which tasks to run is the Overtoad's choice. No certification is proposed.

### 9.22 Task 14 rerun, the lead's rework in the live record, and the `say` rule read closely (2026-12-30)

**Under its tightened check, task 14 failed on both models, in both rounds, with the line attempt 889 wrote. The live record now counts a lead's rework: line edits on qwen2.5-coder:7b read 8 of the last 10, and one more failure in the next eight live line edits de-certifies them. The `say` rule's two false alarms and its one miss each have a single cause, measured below. No rule of the line check was changed, and no certification is proposed.** The Overtoad, 2026-12-30: "Tighten task 14's check and rerun it on both models before anything else / correct the certification record / let's also investigate the `say` rule to better understand its issues / let's run a larger batch first, and then start to gradually ramp up the edit shape difficulty". This section records the first three; the batch is the next step.

**Task 14, rerun.** Its check gained one test: the file no longer holds "open docs PR juniper-ml#768". `util/ad-hoc/2026-12-29_orch_o8_unseen_batch1_build.py` now takes, per task, a text that must be gone (`gone`) and a recorded wrong line (`bad`), and validates each check a fourth way: the wrong line fails it. `util/ad-hoc/2026-12-30_orch_o8_unseen_task14_recheck.py` copied the new check to the task's row and recorded the change as a decision. Both attempts ran from `ec2431fb`, as the first ones did (jobs 759 and 760; `reports/orchestrator-o8-unseen-batch1-2026-12-29/task14-rerun-sheet.txt`).

| Attempt | Kind | Model | Round 1 | Round 2 | Model s |
|---|---|---|---|---|---|
| 932 | live | qwen2.5-coder:7b | failed P4 | failed P4 | 48 |
| 935 | shadow | qwen3:8b | failed P4 | failed P4 | 434 |

- **All four rounds wrote the line attempt 889 wrote, byte for byte** (diff `869d88ce65dbf8eb`): "open docs PR juniper-ml#768 (coverage #749), merged 2026-07-27.". The task says: "Make that end read "docs PR juniper-ml#768 (coverage #749), merged 2026-07-27." and keep the start of the line."
- **Neither model used the feedback.** After round 1 each was shown the check's command, with the test for the stale text in it. qwen2.5-coder:7b's round-2 note says the checks "have passed". qwen3:8b's says it kept the "open docs PR" prefix so that the "check for old string fails (as expected)".
- **The line check reported nothing on any of the four rounds** (role attempts 933, 934, 936 and 937). They repeat attempt 889's diff, so they are not new unseen units: the count stays at 11 units with 1 defective, and the repeats go from 10 to 14.
- **Task 14 is `escalated` and unlanded.** Attempt 932's failure routed it to T2, as a live failure does (§9.8). Line 519 of `notes/JUNIPER_2026-07-22_JUNIPER-ECOSYSTEM_RELEASE-TRAIN-OPERATOR-RUNBOOK.md` still calls juniper-ml#768 an open pull request, as le12's escalated tasks 2 and 5 still wait (§9.16).

**The certification record.** §6.3 certifies a model on the gates' passes and the lead's approvals, and §9.21 found that keeping the certification read the gates alone. juniper-orchestrator#7 (`ca8e928`), deployed as `app/ca8e928d9012` at 01:45 UTC with the queue empty, makes the lead's verdict part of the record:

- **`review ATTEMPT approve|rework --note TEXT`** records the lead's verdict on a live attempt that passed its gates (table `reviews`, schema version 7). An attempt's latest verdict is its verdict; any other attempt is refused.
- **A `rework` is a failure in the model's live record** (`db.live_record`, which `status` prints and the de-certification rule reads), as a failed gate is. It escalates the task when the task still waits in `review` on that attempt. An `approve` restores the pass and moves no task.
- **An attempt with no verdict counts by its gates**, as before. The 15 approvals of §9.16 and §9.21 are not recorded as rows, and nothing reads them.
- One test covers the rework, the approve after it, a rework of an attempt whose task has moved on, and the three refusals; it fails with the rework left out of the record. The four suites pass: 191 tests.

`review 889 rework` then corrected the record. `status` read "10 of the last 10" for line edits when §9.21 was written, 9 of 10 after attempt 932 failed, and reads **8 of the last 10** now. Since the certification of 2026-12-25, qwen2.5-coder:7b has made 19 live line edits: 16 passed every gate, the lead approved 15, and the four that count against it are attempts 242 and 244 (malformed, §9.16), 889 (rework) and 932 (a failed gate).

**The margin is one failure.** `gates.yaml` de-certifies at 3 failures in the last 10 live attempts. Attempts 889 and 932 stay in that window for the next eight live line edits, so one failure among those eight de-certifies line edits on qwen2.5-coder:7b. The worker then refuses the model's live attempts, and a re-triage routes line-edit tasks to the cloud with the model in shadow (§9.8).

**The `say` rule, read over all 111 units.** `util/ad-hoc/2026-12-30_orch_o8_say_rule_study.py` reads the 100 replay units and the 11 unseen ones with the deployed rule (`line_check.VERSION` 1) and records each text the rule takes for the wanted result, the word that made it one, and whether the added and the removed lines hold it (`reports/orchestrator-o8-say-rule-study-2026-12-30/`: `wanted-texts.tsv`, `per-unit.tsv`, `tally.txt`, `tally.json`). The script asserts that it reads what the rule reads, unit by unit.

- **What the rule does.** It takes a text in quotes or backticks after "to", "as", "begin", "read" or "say", after "agree (", or bare after "Set it to", and reports it when no added line holds it. It had a text to check on 25 of the 100 replay units and 9 of the 11 unseen ones: 40 texts.
- **Only "as" ever produced a finding.** The other lead-ins took 26 texts and every one was in the added lines.

| Lead-in | Texts taken | Missing, on a defective unit | Missing, on a sound unit |
|---|---|---|---|
| as | 14 | 2 | 2 |
| read | 9 | 0 | 0 |
| to | 7 | 0 | 0 |
| begin | 4 | 0 | 0 |
| agree ( | 4 | 0 | 0 |
| Set it to | 2 | 0 | 0 |

- **The two true findings are one instruction**: "must say MERGED as `6276c459`" (attempts 50 and 244, and `say` is the only rule with a finding on either). They are 2 of the 30 defects the check names on the replay (§9.20).
- **The false alarms: "as" has two readings, and the rule holds one.** "Cite it as "..."" and "must say MERGED as ..." give the result. "gives its pull request's state as "open, awaiting merge approval"" and "still gives its status as "pr-open"" describe the line as it is (attempts 869 and 871). Both false-alarm texts are on the removed line; neither true finding's text is.
- **The miss: the rule looks for the wanted text somewhere in the added lines, and holds nothing against the rest of the line.** Task 14's wanted ending is in the line every attempt wrote, with the stale "open" in front of it.

Two variants were counted on the same units. Both counts are fits to units the variants were written against, as §12.8 says of the rules themselves.

| Variant | Replay: finding on defective / sound | Unseen: finding on defective / sound |
|---|---|---|
| The rule as deployed | 2 / 0 | 0 / 2 |
| `not-old`: a wanted text the removed lines hold is not looked for | 2 / 0 | 0 / 0 |
| `exact`: the added line must equal the named line with the task's old text replaced by its wanted one | differs on 3 / 3 of the 7 it could run on | differs on 1 / 2 of the 9 it could run on |

- **`not-old` removes both false alarms and keeps both true findings, and it opens a gap.** Four texts in the replay are wanted and already on the line ("make the verb on the next line agree ("stub")", attempts 117, 159, 190 and 195). A model that dropped such a text would no longer be reported.
- **`exact` flags attempt 889, and it is wrong on 5 of the 12 sound units it could run on** (234, 237, 238, 873 and 877). The task's prose does not say which part of the line the wanted text replaces, so the line cannot be rebuilt from it. A task whose check holds the lead's reference can make that comparison at the gate, which is what task 14's tightened check now does for its one stale word.

**What this leaves, for the Overtoad.** Nothing was changed. Three courses, with what each costs:

1. **Change `say`** (for instance, `not-old` for "as" alone). That is `line_check.VERSION` 2: the 11 unseen answers stop counting (§9.20), and rerunning those units under a rule fitted to them would not make them unseen again.
2. **Leave the rule and keep the present text out of an "as" phrase** when the lead writes a task. The unseen numbers would then measure tasks written for the check.
3. **Leave the rule, and close the miss at the gate**: each new task's check also tests that the text the task calls stale is gone (the build script's `gone`). A stale word left behind then fails P4, and the unit counts as defective for the line check through a gate the model failed.

The lead's recommendation is 3 for the next batch, with the rule unchanged until the bar's 30 units are in: the ruling that a finding fails no attempt (§12.8) keeps the two false alarms harmless, and a rule change now would spend the only unseen answers there are.

**Next.** The larger batch of line edits, each with a check that tests its stale text gone, live on qwen2.5-coder:7b and in shadow on qwen3:8b; then harder edit shapes, in steps. The pool §9.21 drew on is nearly dry in `notes/`: the references batch 1 left unused, read again on 2026-12-30, are almost all dated records or name the pull request without calling it open. `docs/REFERENCE.md` holds about a dozen "open juniper-ml#N" coverage lines of tasks 12 and 13's shape, left out of batch 1 because a change to that file moves its version stamp, which the lead can do once when the batch lands.

### 9.23 The second unseen batch: 34 more units, one defective, and line edits de-certified on qwen2.5-coder:7b (2026-12-30)

**Thirty-nine tasks that each correct one stale handoff path gave the line check 34 more unseen units, 45 in all. Every one of the 61 gate-passing diffs is the lead's reference line exactly. One unit is defective, a gate failed it, and the check named it. The bar's 30 units are in; its 10 defective ones are not: there are 2. The batch's one live attempt was malformed, which de-certified line edits on qwen2.5-coder:7b, so both models ran the batch in shadow and no line landed.** The Overtoad, 2026-12-30: "let's run a larger batch first, and then start to gradually ramp up the edit shape difficulty". This section records the larger batch. No rule of the line check was changed, and no certification is proposed.

**The tasks** are `conf/orchestrator/decompositions/2026-12-30_unseen-units-batch2.yaml`, arc `unseen2`, written from base `578f884d` by `util/ad-hoc/2026-12-30_orch_o8_unseen_batch2_build.py`. The handoffs of August and September 2026 moved from `prompts/thread-handoff_automated-prompts/` into its monthly directories, and lines of `notes/` still name them by the old path. A line became a task when it holds exactly one such path, once, and is at most 600 characters long (`reports/orchestrator-o8-unseen-batch2-2026-12-30/candidates.tsv`): 39 tasks, and 3 longer lines kept for the harder batches.

- **Two shapes**: 27 `path` tasks, where the line names the handoff in backticks only, and 12 `label` tasks, where the line is a Markdown link whose target already has the new path and only its text is stale.
- **Each check closes §9.22's miss at the gate**, as §9.22 recommended. It tests that the old path is gone from the line and the new one present, then that the SHA-256 of the whole line equals the reference line's, then the file's structure and links and that the diff replaces exactly that line. The digest stands in for the reference because a context pack shows the model its task's check.
- **The build validated every check four ways**: it fails on the base, passes with the reference line, fails when the next line also changes, and fails with one stray word on the line.
- **Three could not be queued.** Triage puts tasks 9, 14 and 37 under a hard exclusion for a word in the line each quotes, as it did three of the first batch (§9.21).

**The live attempt, and the de-certification.** Task 1 ran live on qwen2.5-coder:7b first (attempt 938). Both rounds were malformed: the model's SEARCH copied the task's line with a ")" added before its final comma, so it matched nothing. With attempts 889 (the lead's rework) and 932 (a failed gate) that is 3 failures in the model's last 10 live line edits, `gates.yaml`'s limit, which §9.22 had put one failure away.

- `status` reads "7 of the last 10 live attempt(s) passed; DE-CERTIFIED" for line edits on qwen2.5-coder:7b. Since the certification of 2026-12-25 the model has made 20 live line edits: 16 passed every gate and the lead approved 15.
- **The worker refused the other 35 live jobs** (762 to 796), each with the de-certification as its reason, and attempted none.
- **A re-triage routed the arc to the cloud with a local model in shadow** (§9.8): `T2 (shadow T0)` for 32 tasks, `T2 (shadow T1)` for 4, and T3 for the 3 excluded. Task 1 is `escalated`; the other 38 are `triaged`. Both models then ran in shadow: qwen3:8b on all 36 tasks (jobs 797 to 832) and qwen2.5-coder:7b on the 35 it had not attempted (jobs 833 to 867).

**The attempts** (`sheet.out`, `tally.txt`; the sheet is not a `.txt` because it quotes the tasks' Markdown links, which the link checker would read as links of its own). The lead's ledger, `lead-verdicts.tsv`, is written by `util/ad-hoc/2026-12-30_orch_o8_unseen_batch2_results.py`, which does not take the gate's word: it reads each passing attempt's own diff and approves only one that removes the reference's old line and adds its new one, and nothing else.

| Model | Kind | Attempts | Passed every gate | The reference exactly | Malformed | Failed a gate | Error | Model s per attempt |
|---|---|---|---|---|---|---|---|---|
| qwen2.5-coder:7b | live | 1 | 0 | 0 | 1 | 0 | 0 | 38 |
| qwen3:8b | shadow | 36 | 33 | 33 | 2 | 0 | 1 | 74 |
| qwen2.5-coder:7b | shadow | 35 | 28 | 28 | 4 | 2 | 1 | 18 |

By shape, qwen3:8b passed 24 of 24 `path` tasks and 9 of 12 `label` tasks; qwen2.5-coder:7b passed 21 of 24 `path` tasks, its live attempt among them, and 7 of 12 `label` tasks. The longest line, 534 characters (task 39), passed on both.

**The eleven attempts that did not pass have five causes.**

- **Three tasks are harder than the batch meant, and the build did not see it.** The line of tasks 11 and 12 occurs twice in its file, whole, and task 24's line is also the end of a list item further down. A SEARCH of the task's line alone matches twice, so a correct reply needs a neighbouring line. The lead's own reference block for each of the three would be refused the same way: the build validated the checks by line number and never ran the references through the reply format.
  - qwen3:8b solved task 24 in its second round by adding the line before (attempt 978), the only attempt of the batch that a second round turned into a pass. On tasks 11 and 12 it left the line's final full stop out of its SEARCH, twice each (957, 958).
  - qwen2.5-coder:7b copied each line correctly and was told it matched twice. On tasks 11 and 12 its second round sent the same block twice (1024, 1025); on task 24 it sent the same reply again (1045).
- **A wrong line of two that name the same handoff: attempt 1014, task 5, the batch's one defective unit.** Lines 1426 and 1465 of `notes/JUNIPER_2026-08-14_JUNIPER-ECOSYSTEM_DEFECT-REGISTER.md` name one handoff; line 1426 is task 4's and ends with a comma. The task names line 1465 and quotes it. Round 1 aimed at line 1426 with the wrong indent and matched nothing. The worker's hint then showed the nearest text in the file, which was line 1426, and round 2 changed it. P4 failed.
- **Miscopied punctuation**: attempt 938 added a ")" (above), and attempt 1057 (task 31) left the backticks off the path, twice.
- **A reply that changes nothing**: attempt 1048 (task 26, `label`) sent a SEARCH and REPLACE that are the same text, in both rounds, with a note that the path was updated.
- **The context pack refused task 23 on both models** (attempts 977 and 1044, "no room for an excerpt"): no model was asked. At tier T0's budget of 8,000 tokens the rules and the task leave less room than the file's first twelve lines take (390 tokens), and `context_pack.excerpt` returns those lines even when they are over its budget. The same task packs at T1 (8,024 of 12,000 tokens). The Overtoad, 2026-12-30: "Fix the context-pack head overflow in juniper-orchestrator with a test, after batch 2 is judged".

**The line check over the unseen units** (`role compare line-check --unseen` with both batches' ledgers and `judgments.tsv`; `unseen.txt`, `unseen.json`). Its shadow ran on every round of this batch that applied a diff: role attempts 940 to 1071, 62 runs, 61 with no finding and 1 with one, none in state `error`.

| | Units | Sound | A finding on a sound unit | Defective | A finding on a defective unit | Defects named | Failed a gate | Repeats of an earlier diff |
|---|---|---|---|---|---|---|---|---|
| This batch | 34 | 33 | 0 | 1 | 1 | 1 | 1 | 28 |
| Both batches | 45 | 43 | 2 | 2 | 1 | 1 | 1 | 42 |

- **The 33 sound units are qwen3:8b's passing diffs.** qwen2.5-coder:7b's 28 passes are the same diffs, byte for byte, so they add no unit, as in §9.21.
- **The one finding is true.** Rule `place` reported on attempt 1014's second round that "the task quotes text at line(s) 1465 of the file, and the change removes none of it" (role attempt 1015), which is the defect. A gate had already failed that attempt.
- **No false alarm in this batch.** The two on the sound units are the first batch's, both from `say` (§9.22). No task of this batch gives the `say` rule an "as" phrase to misread.
- **Against §12.8's bar**: 45 of the 30 units, with every gate-passing one judged; 2 of the 10 defective ones; a finding on 2 of 43 sound units, inside the limit of 2 in 10; no reply discarded. The defect rate, 1 named of 2, rests on two units and is not a measurement.
- **For question 3 of §12.8** (may a finding fail an attempt): the three findings on unseen units so far are two on attempts that passed every gate and the lead approved, and one on an attempt a gate had already failed. Had a finding failed an attempt, it would have failed two correct edits and changed nothing else.

**What this batch does not show.**

- **It is one shape again, and a mechanical one**: put a directory into a path. Its check compares the whole line with the reference, so a gate-passing attempt cannot be defective, and the only defects the line check can meet here are ones a gate has already failed.
- **At this difficulty the models fail by sending a reply that cannot be applied.** Seven of the nine failures a model was asked for are malformed and one changes nothing, and neither leaves a diff, so neither is a unit. One defective unit in 34 came of it. Ten defective units will not come from this shape.
- **The shadow runs certify nothing by themselves.** §6.3 certifies a model on 10 shadow attempts in a category with at least 8 passing every gate and approved by the lead, and the Overtoad confirms it. Here qwen2.5-coder:7b passed 28 of 35 and qwen3:8b 33 of 36, on one shape. Three of qwen2.5-coder:7b's seven misses and two of qwen3:8b's three are the tasks whose line is not unique, and one of each is the pack's refusal.

**Left as they are, for the Overtoad.**

- **No line of this batch landed.** The 42 stale paths the build found (the 39 tasks' and the 3 long lines') are still in `notes/`. For 33 of them a shadow diff equal to the reference exists; a shadow attempt's sandbox is deleted and nothing from it is pushed (§6.3).
- **Line edits on qwen2.5-coder:7b stay de-certified.** Certifying again is §6.3's procedure and the Overtoad's decision.
- **The line check's rules and `tiers.yaml` are unchanged.**

**Next.** The context-pack fix, then the first step up in difficulty. This batch names three shapes one step harder than a unique line of prose, each with stale paths still in `notes/` to draw on: a line that is not unique in its file (tasks 11, 12 and 24, which no model has solved in one round), a line over 600 characters (the 3 left out), and one of two lines that name the same thing (task 5). The build needs one more validation before any of them: that each reference, sent as a reply, applies. Which shapes to run, and on which model now that every local attempt is a shadow, is the Overtoad's choice.

## 10. Risks

| Risk                                          | Likelihood | Effect                                          | Mitigation                                                                                                                  |
|-----------------------------------------------|------------|-------------------------------------------------|-----------------------------------------------------------------------------------------------------------------------------|
| The context pack drops a rule a task needed   | medium     | a local attempt breaks a convention             | hazards verbatim with a coverage check; P3's hooks catch the mechanical rest; shadow review measures it before any live use |
| Local results look right and are wrong        | high       | review cost, or a bad merge                     | certification thresholds; P6's fails-on-base check; the lead reviews every diff; local work never merges itself             |
| The scorer misroutes                          | medium     | wasted cloud limits, or weak work on hard tasks | reasons recorded for every decision; escalation; recalibration from recorded outcomes                                       |
| GPU contention with cascor training           | medium     | the local queue stalls                          | VRAM check, the queue waits, the watchdog reports a long stall                                                              |
| Cloud usage limits                            | high       | arcs stall mid-task (row 1 stopped this way)    | per-tier session budgets in config; the status view shows usage; T2 before T3 before T4                                     |
| State divergence between the database and git | low        | wrong reports                                   | attempts store commit SHAs; `status --verify` re-reads git for each open task                                               |

## 11. Questions for the Overtoad

1. **Certification thresholds** (§6.3): 10 shadow attempts per model and category, 8 passing every gate and approved without rework. Accept, or set others?
2. **P5's scope** (§6.1): 95% on changed lines (`diff-cover`), with each repo's own repo-wide threshold unchanged. Or 95% on each touched file?
3. **Memory writes** (§6.1 P2): local models only propose entries and the lead writes them. Accept?
4. **Cloud budgets**: how many concurrent cloud sessions, and any cap on Fable (T4) sessions per day?
5. **systemd user services** (§7.5): may the worker and watchdog run as user services on yamaguchi?
6. **Row 15**: the file names "Defect Register"; the request named "juniper-canopy end-to-end validation". Which arc is meant? In the same file, row 13 is "Canopy End to End Validation" (its handoff is in a worktree, not on `main`), so the request may mean row 13.
7. **Row 1 itself**: run it for real under the orchestrator in O3 (a cloud session does the work under the arc's merge approval, with shadow pairs), or hold it until O3 is built?
8. **T1 and complexity** (§9.1): should T1 also require complexity at most 2, so concurrency work never reaches a local model by its low criticality alone?

### 11.1. Answers to Open Questions

1. Accepted.
2. `95%` on changed lines.
3. Accepted.
4. Token management for cloud-based models is complex topic that hasn't yet been rigorously analyzed. For an initial analysis, refer to section 11.2., item 4, below.
5. Approved, as needed.
6. To disambiguate, refer to the `Work Arc Name` and `Session Name` columns in the juniper-ml/prompts/latest-handoff-prompts/handoff_2026-12-12_latest-handoff-prompts-list-1.md file rather than the `Number` column.
7. Let's wait until O3 is complete before actually running the orchestrator with live tasks. A concurrent, cloud only, session is currently working on that work arc. Coordinate with that session when ready to perform this task.
8. Yes for now. T1 should also require complexity <= 2. If accuracy of local models improves over time, this should be revisited.

### 11.2. Additional Considerations

These issues can be added to the end of the existing development path, or integrated throughout, as practicable.

1. We can move the orchestrator to its own repo whenever convenient; the repo migration has been approved.
2. To what extent if any has the documented validation procedure been incorporated into the local models' work?
    - Incorporating the validation procedure into local models' workflows would allow the local models to "self correct" to some, as yet undetermined, extent.
    - This approach seems likely to improve the accuracy and effectiveness of local model contributions prior to hand-off to external model orchestration for certification.
    - Better local contributions would, in turn, reduce load and thus token use on external, cloud-based models.
3. Would defining custom agents to run on local models be helpful?
    - Distinct agent types could be tailored to and assigned specific work-arc roles.
    - Custom agents should also enable the independent agent types used in the documented validation procedure that could include, but not necessarily limited to, the following:
      - adverserial checker
      - content verifyer
      - component builder
      - researcher/resource-seeker
      - link-checker/librarian
4. Cloud Budge, token management for cloud-based models, is a complex, and as yet unexplored problem space for the Juniper project; the bullet points listed below should be considered, at best, first-draft design concepts.
    - As an initial approach, we should consider two task priority levels: `Normal` and `High` priorities.
    - Unless a thread is explicitly labeled as "High Priority", it should be assumed, by default, to be of `Normal` priority.
    - If all running threads have been assigned a `Normal` priority, cloud budget should attempt to divide tokens evenly among running threads.
    - If possible, throttle token use such that all running threads consume tokens at a rate that exhausts available tokens by a pre-set time period prior to usage token reset.
    - If a running thread has been labled `High` priority, the a pre-set percentage of the available, cloud based models' tokens should be dedicated to running the `High` priority thread.
    - Initially, at least, only a single thread should be labled `High` priority among the cohort of currently running threads.

### 11.3 How the answers apply

| Question                | Answer applied                                                                                                   | Where                                                                 |
|-------------------------|------------------------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------|
| 1 Certification         | 10 shadow attempts, 8 passing every gate, 8 approved without rework                                              | `gates.yaml` `certification`, unchanged                               |
| 2 P5's scope            | 95% on changed lines (`diff-cover`)                                                                              | `gates.yaml` `coverage`, unchanged                                    |
| 3 Memory writes         | local models propose, the lead writes                                                                            | `gates.yaml` `memory`, unchanged                                      |
| 4 Cloud budgets         | O3's caps stay (one running session, two T4 sessions per UTC day), confirmed 2026-12-19                          | `gates.yaml` `cloud`; the budget itself is O9                         |
| 5 systemd user services | approved as needed                                                                                               | O4's worker and watchdog                                              |
| 6 The canopy arc        | "Canopy End to End Validation", row 13 of `handoff_2026-12-12_latest-handoff-prompts-list-1.md`, matched by name | §8                                                                    |
| 7 Row 1                 | launch only after O3 merged (it did, juniper-ml#3006), coordinated with the concurrent cloud session             | O3's first launch                                                     |
| 8 T1 and complexity     | T1 also needs complexity at most 2, until local accuracy justifies a review                                      | `triage.yaml` `tiers.T1.max_complexity`; `tests/test_orchestrator.py` |

§11.2's items, against what the orchestrator does today:

1. **The repository move** is phase O7 (§7.6), done on 2026-12-26 (§9.15).
2. **Self-checking.** Built in O5's first half (§9.5): a malformed or failed round goes back to the same model with its reason, and for a SEARCH the file lacks, the file's own text, for up to `max_local_attempts` rounds. The rubric and prompt-validator review of §9.3 still apply only to cloud handoffs. O5's second half measures shadow results with self-checking on, so certification judges the workflow that will run live.
3. **Role agents.** `.claude/agents/` holds ten Claude Code personas (among them `prompt-validator`, `auditor`, `planner` and `task-executor`); none runs on a local model. O8 gives local models the roles §11.2 lists (adversarial checker, content verifier, component builder, researcher, link checker), each with its own context pack and gates, and certifies each role like a task category.
4. **The cloud budget** is phase O9: Normal and High priority, even shares among Normal sessions, a pace that spends the window's tokens a set time before reset, and a fixed share for at most one High session. It needs a measured view of cloud usage first, which `status` does not have.

## 12. O8 design: local role agents (approved 2026-12-26)

**A local role agent judges one small unit that the orchestrator's code prepared, and returns a finding that code can check against the unit. Its findings are leads for the lead, never verdicts.** The Overtoad accepted the design's six recommendations on 2026-12-26 (§12.7). O8a is built, and its first round is §9.17. O8e, the line check in code, is built and runs in shadow (§9.20).

### 12.1 What the local models can and cannot do

- **No tools, and no state.** A local model gets one prompt and returns text (`local_attempt.ollama_chat`). It cannot open a file, run a command or follow a link, so a role cannot ask it to "go and verify". Code must fetch the evidence and put it in the prompt.
- **A small prompt.** The budget is 8,000 tokens at T0 and 12,000 at T1 (§5.2), and yamaguchi's card holds 8 GB, so one model is loaded at a time (§2.2). `gpt-oss:20b` (13.8 GB) is larger than the card and runs anyway, split between the card and system memory ("gpt-oss:20b on yamaguchi", below).
- **They follow an instruction that names its target, and drop one that says what to keep.** Line edits passed 9 of 11 in shadow and 5 of 7 live once each task named its line; all four failures broke a "keep this" or "add this" instruction (§9.13, §9.16).
- **A gate pass is not approval.** Of the 117 gate-passing diffs the lead has judged, 10 needed rework (§9.6, §9.7, §9.10).

The roles come from `notes/JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md` ("the consensus procedure"). Three of its rules bind this design: a reviewer is prompted to refute, not to check; "no artifact" must be an allowed answer; and an instrument that cannot return a different answer has measured nothing.

**gpt-oss:20b on yamaguchi (measured 2026-12-27).** This section first said the model does not fit the card, and question 4 of §12.6 left it out of round 1 for that reason. The Overtoad asked for the claim to be tested. It was wrong as a reason: the model runs, and on a small unit it answers.

- **How it runs.** Ollama puts 4,756 MiB of the model's 13,138 MiB of weights on the card and memory-maps the rest. While it answered, its process held 5,286 MiB of the card and about 11 GB of the host's 92 GB of memory, and used about four and a half cores.
- **How fast.** It writes 12 to 16 tokens a second, against 70 for qwen2.5-coder:7b and 29 to 32 for qwen3:8b. On a checker-shaped unit of 427 prompt tokens it took 9.7 to 17.6 seconds a call once loaded. qwen2.5-coder:7b took 0.8 seconds, and qwen3:8b 2.8 seconds without reasoning and 10 to 12.5 with it. Loading it took 47.7 seconds here, and 10 to 34 in earlier runs (§2.2 and the five attempts below).
- **Why its five earlier attempts returned nothing.** Attempts 5, 8, 23, 28 and 33 (2026-12-17 to 2026-12-22; §9.2 records the first two) each sent an edit pack of about 11,950 tokens. Each wrote to the 4,096-token output cap in about five minutes and left an empty `reply.txt`: every output token was reasoning. `local_attempt.ollama_chat` sends no `think` field and reads only the answer. On the small unit the model stopped by itself after 190 to 630 characters of reasoning, with `think` unset, `"low"` and `"medium"`. So those five say nothing about whether it can do a role's work.
- **What two units showed.** The units were the diff attempt 241 landed and the same diff with two digits of its commit hash transposed. All eight gpt-oss:20b replies parsed, gave the right verdict and quoted the added line exactly. qwen2.5-coder:7b, and qwen3:8b without reasoning, gave the right verdict four times of four and quoted only a fragment of the line each time, which §12.2's mechanical check discards. qwen3:8b with reasoning quoted it exactly, twice of twice. All ten schema-constrained replies parsed. Two units measure no model's accuracy. They do say what O8a's first step must watch: whether a model copies the quote whole.
- **What it costs to use.** In a replay, 30 units take under ten minutes. In the attempt loop (O8b) it would cost a model swap each way on every attempt, because the editing model is qwen2.5-coder:7b and one model loads at a time. It is no candidate for editing until its attempts set a reasoning effort or a larger output budget (§9.2).

- **Its three thinking levels, on six recorded units.** For each of the lead's two verdicts, the smallest, the median and the largest gate-passing diff went to the model with its task's description (610 to 1,400 prompt tokens), once per level, under the orchestrator's 4,096-token reply cap.

  | Level    | Seconds per unit | Output tokens | Cut off at the cap | Replies that parsed | Findings on the 3 sound units | Findings on the 3 defective units |
  |----------|------------------|---------------|--------------------|---------------------|-------------------------------|-----------------------------------|
  | `low`    | 4 to 10          | 48 to 146     | 0 of 6             | 6 of 6              | 0                             | 0                                 |
  | `medium` | 8 to 33          | 128 to 556    | 0 of 6             | 6 of 6              | 0                             | 0                                 |
  | `high`   | 17 to 250        | 267 to 4,096  | 1 of 6             | 5 of 6              | 0                             | 0                                 |

  At `high` the largest unit (attempt 240's) ran to the cap in 250 seconds and left an empty answer, as the five edit attempts had. With the cap doubled to 8,192 the same unit finished at `high`, once of once: 6,693 output tokens in 457 seconds, and "no finding", which is the lead's verdict. So `high` needs a larger cap than the orchestrator's, and with it a 30-unit round would take about an hour, against about nine minutes at `medium`.
- **No level reported a finding.** The three defective units are attempts 40, 77 and 137, which the lead sent to rework (§9.6, §9.7). The model answered "no finding" on each, at every level, with this probe's prompt. The same model said "rework" to a transposed hash in the two-unit probe above, so it can answer otherwise. Six units and one prompt measure no accuracy, but O8a should try its prompt on known-defective units before it spends a round: an instrument that returns one answer has measured nothing.

`qwen3-coder:30b` (18.6 GB) is installed and was not tested here; §9.18's probe of 2026-12-27 found that it runs, at 2 to 13 seconds a checker unit. The probes are `util/ad-hoc/2026-12-27_orch_o8_gpt_oss_20b_runnability_probe.py` and `util/ad-hoc/2026-12-27_orch_o8_gpt_oss_20b_think_levels.py`; their output is in `reports/orchestrator-o8-gpt-oss-probe-2026-12-27/` (`probe-output.jsonl`, `think-levels-output.jsonl`, `think-levels-cap-8192-output.jsonl`).

### 12.2 Every role has the same five parts

A role is a unit, what code prepares for it, what the model returns, a mechanical check on that reply, and what the reply is compared with in shadow.

| Role | Unit | Code prepares | The model returns | Mechanical check on the reply | Compared with, in shadow |
|------|------|---------------|-------------------|-------------------------------|--------------------------|
| Adversarial checker | one task description and one diff an attempt produced | the description, the diff, the changed lines' surroundings | findings, each quoting the instruction it says is broken and the diff line that breaks it; or "no finding" | both quotes exist verbatim, in the description and in the diff | the lead's verdict on that attempt |
| Content verifier | one claim from a document, with the probe that reads its source | the probe's output, run read-only in a sandbox | confirmed, contradicted or untraceable, with the value quoted from the output | the quoted value is in the probe's output | a cloud agent's verdict on the same unit |
| Researcher | one question about a repository | search hits for terms the model proposed in a first call | up to five citations: path, line, the line's text, why it bears on the question | each quoted line is at its path and line | a cloud agent's citations for the same question |
| Link checker | one citation: a path and line, a quoted text, a commit or a pull request | whether it resolves, and where the quoted text is now | only for a citation that moved: which candidate the sentence means | the chosen candidate is one of those offered | the lead's choice |
| Component builder | one task | (the existing attempt path) | edit blocks | gates P3 to P7 (§6.2) | the lead's review |

- **The mechanical check is what makes a small model's finding usable.** A finding whose quotes are not in the unit is discarded and counted against the model, so a fabricated citation costs the lead nothing.
- **The link checker is mostly not a model's job.** Whether `logger.py:1085` still holds `isEnabledFor` is a `git show` and a comparison. Today's held tasks (§9.16) were found that way. The proposal is to build it as code, and to call a model only to choose among several places a moved quote now appears.
- **The component builder already exists.** It is the attempt path of O2 to O6, certified by category (§6.3). O8 gives it the name and no new mechanism; `call-insert` and `wrapped-edit` stay uncertified.
- **The researcher takes two calls.** The model proposes search terms, code runs each as a fixed-string search of the target checkout at the base commit, and the model cites from the hits. The terms reach the search as arguments, never as a command line.

### 12.3 The checker comes first, because its comparison data exists

The adversarial checker reads what the lead reads: a task and a diff. The database and the six verdict ledgers under `reports/orchestrator-*/` already hold that judgment for 202 attempts by qwen2.5-coder:7b and qwen3:8b.

| Label | Diffs | From |
|-------|-------|------|
| Sound: passed every gate, lead approved | 107 | `lead-verdicts.tsv`, verdict `approve` |
| Defective: passed every gate, lead sent to rework | 10 | `lead-verdicts.tsv`, verdict `rework` |
| Defective: applied, then failed a gate | 41 attempts | `attempts.result`, a round that applied and failed |

So a first round needs no cloud session and no live repository: replay the checker over these diffs and count what it catches. It also aims at the open problem of §9.16. A failed check tells the model only "exit 1"; a checker's finding that quotes the broken instruction is the feedback that round lacked.

Three limits on that data. The labels are one judge's, the lead's. The tasks are ones this plan wrote, most of them docs edits. And the 41 gate failures include diffs that are wrong in ways a reader cannot see from the diff, such as a failed test, so each needs sorting before it counts as a control.

### 12.4 What shadow measures, and a certification bar

For the checker and the verifier, the two errors differ in cost. A **miss** (no finding on a defective unit) lets a defect through to the lead as if checked. A **false alarm** (a finding on a sound unit) costs a wasted round. Every round includes known-defective units, so a model that always answers "no finding" scores zero, not perfect.

Proposed bar, per role and model, on the pattern of §6.3: at least 30 units of which at least 10 are known defective; a finding on at least 8 of every 10 defective units that names the actual defect; a finding on at most 2 of every 10 sound units; and no more than 1 reply in 10 discarded by the mechanical check. The Overtoad confirms each certification.

What certification allows is narrow:

- **A certified checker runs after the gates on every local attempt.** A finding goes back to the model as the feedback for one more round, and to the lead with the diff. "No finding" changes nothing: the lead still reviews every diff, and a live task still lands only through the lead.
- **A certified verifier or researcher writes leads to the database.** The consensus procedure's §5 already says a lone finding is a lead, not a fact. A local finding does not count as one of that procedure's lane agents.

### 12.5 Build order

1. **O8a, the checker, replayed.** `conf/orchestrator/roles.yaml` (per role: preamble, reply schema, unit budget), `util/orchestrator/role_run.py`, attempts of kind `role` with their findings in `attempts.result`, `juniper-orch role run` and `role compare`, and the worker's `role` job kind. Its first step tests whether Ollama's schema-constrained replies hold on these models, and whether each model copies its quotes whole. The design assumes both; §12.1's probe saw ten of ten schema replies parse and four fragment quotes in fourteen, on two units. Then the replay, a ledger and a tally under `reports/`.
2. **O8b, the checker in the attempt loop**, in shadow: its findings recorded beside each attempt, not yet fed back.
3. **O8c, the content verifier.** Its units need probes, written by the lead. The first set comes from the claims rows 17 and 22 already list as stale, with as many true claims beside them.
4. **O8d, the link checker as code, and the researcher.**

All of it lands in juniper-orchestrator, with this plan recording each result.

### 12.6 Questions for the Overtoad

1. **Standing.** Are a certified local role's findings leads only (recommended), or may they count as a lane agent under the consensus procedure for low-criticality work?
2. **The checker's comparison.** Is the lead's recorded verdict an acceptable stand-in for "a cloud agent on the same work" in the first round (recommended), with a fresh cloud reviewer on a sample of about 20 units to test the labels?
3. **The bar.** 30 units with 10 defective, 8 of 10 defects found, at most 2 of 10 false alarms, at most 1 in 10 discarded (§12.4): accepted, or other numbers?
4. **Models.** Round 1 on qwen2.5-coder:7b and qwen3:8b, the two with shadow history (recommended)? `gpt-oss:20b` is T1's named model. As first put, this question said it does not fit the 8 GB card, which §12.1 has since corrected; `qwen3-coder:30b` (18.6 GB) is installed and untested.
5. **Order.** The checker first, then the verifier (recommended)?
6. **The link checker as code**, with a model only for a moved quote (recommended)?

### 12.7 Answers (2026-12-26)

The Overtoad accepted all six recommendations.

| Question     | Ruling                                                                                                                                         | Where it applies                          |
|--------------|------------------------------------------------------------------------------------------------------------------------------------------------|-------------------------------------------|
| 1 Standing   | a certified local role's findings are leads only; they never count as a lane agent under the consensus procedure                               | §12.4; every role                         |
| 2 Comparison | the checker's first round is compared with the lead's recorded verdicts, and a fresh cloud reviewer judges a sample of about 20 units          | O8a's replay (§12.3)                      |
| 3 The bar    | at least 30 units with at least 10 known defective; 8 of 10 defects found; at most 2 of 10 false alarms; at most 1 reply in 10 discarded       | §12.4; the Overtoad confirms each         |
| 4 Models     | round 1 runs qwen2.5-coder:7b and qwen3:8b, and, by the ruling of 2026-12-27 below, gpt-oss:20b at `think: "medium"`                           | O8a                                       |
| 5 Order      | the checker first, then the content verifier                                                                                                   | §12.5                                     |
| 6 Links      | the link checker is built as code, with a model only to choose among the places a moved quote now appears                                      | O8d                                       |

**gpt-oss:20b joins round 1 (ruled 2026-12-27).** Row 4 first answered a question that said the model does not fit the card. After §12.1's probe the Overtoad ruled: "Add gpt-oss:20b to O8a's round 1 at the maximum thing level practicable", where "thing" is read as "thinking". This plan reads "practicable" as two tests: no reply cut off at the reply cap, and a time per unit that lets a round of 30 or more units finish in one sitting. On §12.1's six units `medium` is the highest level that passes both: no reply was cut off, and 30 units would take about nine minutes. `high` failed the first test on one unit of six, which alone is more than the one discarded reply in ten that row 3 allows. With the cap doubled to 8,192, `high` finished that unit using 82% of the cap, so a round at `high` is possible at about an hour for 30 units and with little margin on the largest units. That is a change to the orchestrator's limit, so it is the Overtoad's to choose. Until he does, round 1 runs gpt-oss:20b at `think: "medium"`. O8a's first step repeats the measurement with its own prompt and may lower the level if that prompt's replies are cut off. `local_attempt.ollama_chat` sends no `think` field today; the role runner must.

**`high` with 8,192, chosen and measured (2026-12-27).** After round 1 the Overtoad chose it: "raise the cap to 8,192 and replay the 100 units with gpt-oss:20b at think high". juniper-orchestrator#3 gave the model its own reply cap, and §9.18 records the round: 32 of 100 replies were cut off at 8,192 tokens, and it named 3 defects against `medium`'s 10. By this paragraph's two tests `medium` remains the highest practicable level. On 2026-12-28 the Overtoad set it back to `medium` under the role's cap (§9.19).

### 12.8 The line check in code (design, 2026-12-28)

**A check written as code, which reads the task, the diff and the file as the attempt found it, puts a finding on 30 of the 39 defective units of §9.17, each naming the recorded defect, and on none of the 61 sound ones. The best model run named 10, and all three model runs together 16. Two things limit what that number says: the rules were written with these 39 defects in view, and 27 of the 30 are diffs that had already failed a gate. Of the ten gate-passing diffs the lead sent to rework it names three.** The Overtoad asked for this design on 2026-12-28 (§9.19). It is built as O8e (§9.20); the numbers in this section come from a prototype, `util/ad-hoc/2026-12-28_orch_o8_line_check_prototype.py`, whose ledger, judgments and tally are under `reports/orchestrator-o8-line-check-prototype-2026-12-28/`.

**What code has that the model's unit lacked.** The model saw the task and the diff. Code can also open the file at the attempt's base commit, so it can find where the task's quoted text stands and compare that with where the diff changed the file. And code compares exactly: `"Z"` is in the added line or it is not. The models' misses in §9.17 and §9.18 were of that kind, an instruction held against a line.

**The rules.** Each reads a phrase the lead's task descriptions already use, and reports a finding in the role's shape: the task's words it rests on, the diff line it points at, and one sentence. "Checked on" counts the units that gave the rule something to check. A unit can have findings from several rules, so the column of defective units adds to more than 30.

| Rule | What it reads in the task | What it reports | Checked on (sound, defective) | Defective units with a finding | Sound units with a finding |
|---|---|---|---|---|---|
| `file` | the task's first file | the change writes another file | 61, 39 | 2 | 0 |
| `residue` | nothing | an added line begins with an excerpt's line number | 61, 39 | 2 | 0 |
| `place`, `extent` | the quoted current text, found in the base file across line breaks, or the named line | the change removes none of the quoted lines, or removes lines outside them | 38, 24 | 7 | 0 |
| `untouched` | a quote that is one whole line of the file | the change leaves that line as it was | 15, 14 | 2 | 0 |
| `keep`, `keep-link` | the words after "keep" or "keeping"; every link in a removed line | a kept word or quote, or a link, that the removed line held and the added lines do not | 13, 16 | 4 | 0 |
| `say` | a text in quotes or backticks after "to", "as", "say", "read" or "begin", and "Set it to" | no added line holds the text | 15, 10 | 2 | 0 |
| `call`, `one-line`, `key`, `section` | "Add a NAME() call", "under the S section", "keyed by the path and KEY" | no NAME( call at the top level beside another; more than one line added; the path or the key is not in the call as written | 23, 15 | 14 | 0 |

**What it measured, against the three model runs on the same units.** The lead judged each finding on a defective unit as in §9.17 (`judgments.tsv`); all 30 name the recorded defect.

| Checker | Defects named (of 39) | of the 29 that failed a gate | of the 10 the lead sent to rework | False alarms (of 61 sound) | Discarded | Time |
|---|---|---|---|---|---|---|
| The code prototype | 30 | 27 | 3 | 0 | 0 | 2 s for all 100 |
| gpt-oss:20b at `medium` (§9.17) | 10 | 7 | 3 | 4 | 11 | 4,849 s |
| qwen3-coder:30b (§9.18) | 9 | 8 | 1 | 19 | 9 | 820 s |
| The three model runs together | 16 | 13 | 3 | | | |
| Code and the models together | 33 | 28 | 5 | | | |

- **It is two short of §12.7's bar** (32 of 39 named), and inside it on false alarms and discards.
- **The nine it misses are defects of meaning.** Attempts 40, 63 and 148 put "1.7.0 on 2026-10-03" on the line without saying it was printed then. Attempt 77 gives a wrong reason, and 215 mixes tenses and leaves out a count. Attempts 162 and 210 drop a sentence the task does not name as kept. Attempt 204 copies a regex into prose. Attempt 211 leaves out `,mmm`, which the task gives in its explanation and not in its instruction; reading explanations as instructions named it and raised two false alarms (attempts 187 and 247), so the rule does not. A model named three of the nine: gpt-oss:20b at `medium` attempts 210 and 211, qwen3-coder:30b 204 and 211.
- **On gate-passing diffs it is no better than the best model: 3 of 10** (attempts 38, 137 and 182, against gpt-oss:20b's 182, 210 and 211). Attempt 38 is the dropped "keep" phrase that no model run named.
- **On gate-failed diffs it names 27 of 29 without the task's own check.** Each task's check is a shell command the lead wrote for it; these rules are the same for every task. The two it misses are attempts 148 and 204.

**Limits.**

- **The numbers are a fit, not a forecast.** The rules were written after reading the 39 defects. No labeled diff is left to test them on: the 100 units are every distinct diff §9.17 could label. The two rounds it excluded as showing no defect (attempts 151 and 202, round 2) get no finding, which is the only check on input the rules were not written against.
- **The units are narrow**: 51 tasks, many of them one edit cut several ways, on four files of one repository.
- **The rules read the lead's phrasing.** A task that says "retain" where these say "keep" gets no `keep` check. That fails safe, as no finding, and it is why "checked on" is reported.
- **The prototype reads one line at a time.** On attempt 49, whose call spans six lines, its `call` finding is right and its `key` finding is wrong. The built check parses the call.

**How it is built.** In juniper-orchestrator: `util/orchestrator/line_check.py` holds the rules as functions of the task, the parsed diff and a reader for the base file, each returning findings or "nothing to check". It runs as a role, `line-check`, whose engine is code and whose one "model" is `code`, so that `role run`, the `role` attempt record, `role compare`, the ledger and §12.7's bar apply unchanged. A finding carries its rule's name. The tests take each rule's defect from a recorded diff, and for each rule a sound diff with that defect put into it and taken out again.

**How its effectiveness is measured.** The check costs milliseconds, so it runs in shadow on every round of every local attempt from the day it is deployed, after the gates, feeding nothing back. Each new attempt is unseen. The gates and the lead's verdict label it, as in §12.3, and `role compare` reports the bar over the unseen units alone, with the gate-passing diffs counted apart. The Overtoad's decision on the model checker's setting waits for that number (§9.19).

**What a certified code check would do** is what §12.4 gives a certified checker: its finding goes back to the local model as the feedback for one more round, and to the lead with the diff. Today a failed gate sends the model the gate's log, a `grep` that did not match; "the call does not hold the key "Z" as the task writes it" says what to fix. Both live line edits that failed in §9.16 (attempts 242 and 244) failed a gate on a first-round diff whose defect the prototype names: the dropped "keep" phrase and the missing `6276c459`.

**Questions for the Overtoad.**

1. **Build it** in juniper-orchestrator as above, in shadow from its first deploy (recommended)?
2. **Its bar.** §12.7's bar over at least 30 unseen units of which at least 10 are defective, with the gate-passing diffs reported apart (recommended), or other numbers?
3. **After the bar is met**, do its findings go to the local model as round feedback (recommended, as §12.4 has it), and may a finding also fail the attempt as a gate does?
4. **The tasks' wording.** Should a task state its kept and wanted texts in fields of its own, so the check does not rest on phrasing? Recommended: not yet. Measure the prose-reading rules first, and add fields when a miss on an unseen attempt traces to phrasing. Attempt 211 is the one such miss in the recorded units.
5. **The model checker's remaining job.** The nine misses are defects of meaning, and no model run named more than two of them. Recommended: leave the model checker as it is until the code check's shadow numbers are in, then decide whether to give a model only the units the code check passes, with a prompt about meaning.

**Answers (2026-12-29).** The Overtoad: "Accept all five as recommended, and build the line check in a new thread".

| Question | Ruling | Where it applies |
|---|---|---|
| 1 Build it | built in juniper-orchestrator as this section describes, and run in shadow on every round of every local attempt from its first deploy | the build, O8e |
| 2 Its bar | §12.7's bar, over at least 30 unseen units of which at least 10 are defective, with the gate-passing diffs reported apart | `role compare`; the Overtoad confirms a certification |
| 3 After the bar | its findings go to the local model as the feedback for one more round, and to the lead with the diff, as §12.4 has it; a finding fails no attempt (ruled the same day, below) | after certification, not before |
| 4 Wording | no fields for kept and wanted texts yet; they are added when a miss on an unseen attempt traces to phrasing | the decompositions |
| 5 The model checker | left as it is until the code check's shadow numbers are in | `roles.yaml`'s `checker` |

**A finding fails no attempt, for now (ruled 2026-12-29).** Question 3 asked two things and recommended one: whether a finding may also fail an attempt as a gate does carried no recommendation. Asked, the Overtoad ruled: "let's assume that feedback only is right for now: a finding doesn't fail an attempt. after certification, we can revisit this question with the additional information available. this answer should be factual, based on observed behavior." So the question reopens after certification, and it is answered from what the shadow record shows: for each rule, how many findings fell on attempts that passed every gate and the lead approved, where failing the attempt would have cost a sound diff, and how many fell on attempts a gate failed or the lead sent to rework. O8e's record has to hold that count.

The build is phase O8e, after §12.5's four. It runs in a thread of its own and records its result in §9.

---

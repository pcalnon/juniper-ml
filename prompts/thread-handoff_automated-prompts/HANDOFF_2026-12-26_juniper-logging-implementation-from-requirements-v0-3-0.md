# HANDOFF 2026-12-26 — Juniper logging: implement the ruled requirements

- **From**: thread T-01a2a678-3b17-7293-8d34-c1aeae2d3da5 (the cascor logging arc: requirements, cascor#814 fix, follow-ups)
- **Requirements**: `notes/JUNIPER_2026-12-24_JUNIPER-ECOSYSTEM_LOGGING-REQUIREMENTS.md` v0.3.0 (below: REQ). 64 requirements; all 11 conflicts ruled (REQ §5.1).
- **Earlier work order**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-24_cascor-logging-requirements-and-model-copy-level-bug.md` (below: HANDOFF-1224)
- **cascor#573 arc documents**: `notes/JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md` (ROADMAP), `notes/JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-CURRENT-STATE-RECONCILIATION.md` (RECON), `notes/JUNIPER_2026-08-29_JUNIPER-CASCOR_LOGGING-REDESIGN-DESIGN.md` (DESIGN), `notes/JUNIPER_2026-09-09_JUNIPER-CASCOR_LOGGING-PER-LOGGER-LEVELS-DESIGN.md` (P4-DESIGN), all in juniper-ml

---

## Goal statement (paste as the new thread's first prompt)

> Implement Juniper's logging requirements across the ecosystem, starting from
> `juniper-ml/notes/JUNIPER_2026-12-24_JUNIPER-ECOSYSTEM_LOGGING-REQUIREMENTS.md` (v0.3.0, every conflict ruled in §5.1)
> and this handoff, `juniper-ml/prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-26_juniper-logging-implementation-from-requirements-v0-3-0.md`.
>
> 1. Re-measure first. Bring the requirements note to v0.3.1: re-probe each requirement's state at current `origin/main`
>    and the published wheels, since cascor#814's fix and three releases moved several (§2 below), and correct §6 and §7.
> 2. Write an implementation plan as a juniper-ml note: the phases in §3 below (or a better order, with the reason),
>    the PRs per repo, which releases each phase needs, and the check that proves each requirement. Name every
>    requirement ID a PR closes. Stop for the Overtoad's approval of the plan before changing code.
> 3. Then execute the approved plan phase by phase: signed PRs, CI green before merge, releases only when the Overtoad
>    approves each one.
>
> Read §4 (traps) before touching any repo. Do the work yourself; do not create other threads unless the Overtoad asks.

---

## 1. What the requirements say, in one screen

REQ §3 and §4 are authoritative; this is a map, not a substitute.

- **Two modes** (LR-01 to LR-07). *Custom*: local log directory plus console, decorated on a TTY console only (C2). *12-factor*: stdout only, one line per record, the same fields as custom, plain text, no file (LR-02, LR-03); infrastructure redirects stdout to `/var/log/juniper/<service>.log` through systemd `StandardOutput=append:` with `LogsDirectory=`, compose logging drivers, or the k8s runtime (LR-04). Mode and format (text or JSON) are separate settings; 12-factor defaults to text; custom is the on-host default, 12-factor the default under compose, k8s and systemd (C3).
- **One level table** (LR-10 to LR-16): TRACE 1, VERBOSE 5, DEBUG 10, INFO 20, **STATUS 22** (C6), WARNING 30, ERROR 40, CRITICAL 50, FATAL 60, defined once in a shared package (juniper-observability is the proposed owner), registered with `addLevelName`; AUDIT stays 25; unknown names fail loudly; cascor#679 (VERBOSE/TRACE lost through `LogConfig`) is LR-16.
- **Interfaces** (LR-20 to LR-23): class emitters plus a class setter and getter per parameter; per-instance object loggers that bind a child of their named parent (C4); one level state read by guard and filter; LR-23's juniper-cambium contract.
- **Precedence** (LR-30 to LR-37, C1): object setter or argument > class setter or argument > `JUNIPER_<APP>_LOG_<PARAM>` > `JUNIPER_LOG_<PARAM>` > application config file > project config file > application constant > project constant. Resolved when used, never at import (LR-32). Env outranks config files in every repo, so **juniper-recurrence's YAML-over-env order changes**. One table-driven precedence test per implementation, run against every distributed form, the built wheel included (LR-33).
- **Destinations** (LR-40 to LR-47): never inside an env, site-packages or `/tmp`; best-effort sinks that fall back to the console with one stderr notice (C7); **each process its own file with the PID in its name** (C5); one rotation owner per file; cascor's rotating Path C handler off in 12-factor (C8); the console can be turned off (C9).
- **Format** (LR-50 to LR-53): cascor's file record stays compatible with its consumers; **timestamps are ISO 8601 UTC with milliseconds in parentheses, `(2026-09-01T10:35:59.045Z)`, in every repo and both modes; cascor changes its file timestamp in the same PR that updates all six of its parsers, with a test per parser** (C10).
- **Performance, one source, verification, libraries, audit, docs**: LR-60 to LR-65, LR-70 to LR-73, LR-80 to LR-82, LR-85 to LR-95. Audit retention is 30 days in development, 90 in production (C11).
- **Contexts** LR-C1 to LR-C8 (REQ §4): compose, k8s, on-host user space, systemd, on-host GPU, external CPU and GPU hosts, and LAN compute (Intel macOS, Raspberry Pi ARM cluster, accelerator boards). Each row names what must not happen and the check that proves it.

## 2. What changed since REQ v0.3.0 was measured (re-verify each)

REQ's states were measured at juniper-cascor `2cd89ac` and the 0.1.0 wheel. Since then:

- **cascor#814 is fixed and released.** cascor#820 made `src/`'s file write best-effort (C7: console fallback, one stderr notice, training continues). cascor#821 re-extracted the logger into `juniper-cascor-model` as a pure copy, deleted `_INTENTIONAL_DIVERGENCE` and its test, made an installed copy log to `$XDG_STATE_HOME/juniper/juniper-cascor/logs`, and runs the #814 cases against the built wheel in CI. cascor#822 released **juniper-cascor-model 0.1.1** (PyPI 2026-12-25). Likely moved: LR-22, LR-40 (installed copy only), LR-42, LR-70, LR-71, LR-72, LR-73. Not claimed by that session: LR-15, LR-33's full precedence table, LR-21 (the level is still class-wide), LR-64, LR-65.
- **The worker follows its host's level.** juniper-cascor-worker#255 passes the worker's effective level (from `--log-level`) to `CandidateUnit__log_level_name`; #253 moved both locks to model 0.1.1; **juniper-cascor-worker 0.7.0** (PyPI 2026-12-26) floors `juniper-cascor-model>=0.1.1`. Likely moved: LR-36, LR-86 for the worker. The worker still has no log-level environment variable and accepts only the stdlib names plus those in `CANDIDATE_UNIT_LOG_LEVELS`.
- **juniper-cascor 0.16.0** (PyPI 2026-12-26) shipped the worker-pool stage 5 work from another session; check whether it touched logging before relying on REQ's cascor rows.
- **REQ §6 and §7 are stale.** The reseeding finding is filed as cascor#817 (open, out of scope here). Both systemd units now name `JuniperCanopy1` / `JuniperCascor1` (juniper-canopy#879, juniper-cascor-worker#254). The 305 MB log in `JuniperCascor1` was deleted. Canopy's `util/run_tests.bash` and `util/run_all_tests.bash` were fixed (juniper-canopy#881, #882).

## 3. Suggested phases (the plan may reorder them, with reasons)

1. **Shared foundation, in juniper-observability** (juniper-ml repo): the level table and registration (LR-10 to LR-14), unknown-name rejection (LR-15), the precedence resolver (LR-30 to LR-35), mode and format settings, a 12-factor stdout handler, the parenthesized UTC timestamp (LR-53), JSON `level`/`level_no` (LR-14), best-effort sinks (LR-42), per-PID file naming (LR-43). A minor release, which the Overtoad approves. Consider whether AUDIT's single definition (LR-91) moves here from juniper-service-core.
2. **juniper-cascor**: adopt the shared table and resolver in `src/`, then re-extract into `juniper-cascor-model` as a pure copy (the byte gate requires it). Modes, Path C off in 12-factor (C8), per-PID files replacing the shared file (C5), cascor#679 (LR-16), the timestamp change with all six parsers in one PR (C10), removing the session-wide `_log_at_level` stub (LR-80, `src/tests/conftest.py`), docs fixes (LR-95: `docs/source/REFERENCE.md:604-612`, `MANUAL.md:231`). Releases: cascor and model.
3. **The other services and libraries**: juniper-canopy (its `CascorLogger` family, import-time file handler, audit logger never configured), juniper-data, juniper-recurrence (env above YAML, C1), juniper-cascor-worker (a `JUNIPER_CASCOR_WORKER_LOG_LEVEL` and the full level set), juniper-service-core, `NullHandler` in client libraries (LR-85).
4. **Deployment and contexts**: systemd units (`StandardOutput=append:`, `LogsDirectory=`, `ReadWritePaths`), compose logging drivers with rotation and one volume per service instance (today `juniper-cascor` and `juniper-cascor-demo` share `juniper-cascor-logs`), Helm defaults and template tests, and each LR-C row's check (LR-82). The macOS, Raspberry Pi and accelerator rows may need the Overtoad to say which hosts exist to test on.

## 4. Traps

- **Signing.** Every repo requires signed commits (`required_signatures`). Commit on yamaguchi, which signs, or land through `juniper-ml/util/open_signed_pr.py --repo <bare-repo-name> ...`. Its `--repo` takes `juniper-canopy`, not `pcalnon/juniper-canopy`. It refuses a branch that already has an open PR; to add a commit to such a branch, call its `create_signed_commit(owner, repo, branch, message, additions, expected_head_oid)` directly. Never `--no-gpg-sign`.
- **No `/tmp`.** Scratch goes under the repo's `tmp/` (`TMPDIR` points at the primary checkout's). Logging probes set the log directory under `tmp/` too (LR-81).
- **The import trap.** A probe must print the `__file__` it imported: `JuniperCascor1` imports `candidate_unit` from site-packages (now model 0.1.1), not from a checkout. Use the env interpreter with `-s` when checking what the env itself holds (root `AGENTS.md`, `JuniperCascor1` note).
- **The byte gate.** `juniper-cascor/juniper-cascor-model/` is generated from `src/` and gated both ways (`test_drift.py`). Change `src/`, then re-extract; never edit the copy alone. ROADMAP §2.2 trap 2 serializes work in the four byte-gated trees, and other sessions are active in juniper-cascor (worker-pool stages): check open PRs there before starting.
- **The timestamp is a compatibility surface.** Cascor's six timestamp parsers silently skip lines whose timestamp changes shape (RECON N-4). The envelope harness (cascor#680) enforces LR-50. Change shape and parsers in one PR, with a test per parser.
- **`GIT_DIR` in canopy shell scripts.** canopy's `conf/common.conf` exports `GIT_DIR`; any new canopy script that runs tests must unset it, or tests that build scratch repos write into the real repository (found 2026-12-25; fixed in the two runners).
- **canopy local test runs** show six collection errors from a libtorch build on yamaguchi's `LD_LIBRARY_PATH` (`_PyObject_NextNotImplemented`); plain pytest hits them too. They are not yours.
- **Releases go through the release train.** `gh workflow run release-train.yml -R pcalnon/juniper-ml -f mode=propose -f packages=<pypi-name>` opens the version-bump PR; after it merges, `-f mode=ceremony` archives the notes (a juniper-ml PR), cuts the GitHub Release and verifies TestPyPI. The Overtoad approves each `pypi` gate. **The ceremony halts if the latest completed `ci.yml` run on the target's main was cancelled**, which happens when two merges land close together; wait for the newest run to pass and run the ceremony again, then close the halt issue it filed. A floor raise the proposal needs can be added to the release branch with `create_signed_commit`.
- **Sessions in parallel.** Seven to eight sessions run at once. Name every document a summary references or changes (root `AGENTS.md`).

## 5. Loose ends you may fold in or leave (ask the Overtoad)

- `juniper-cascor-worker/scripts/juniper-cascor-worker.service:36` sets `CPUQuota=400%%`, which systemd rejects and ignores.
- `/opt/miniforge3/envs/JuniperCascor1/lib/python3.14/logs/juniper_cascor.log` (118 KB, last written 2026-12-25 09:02, before the env moved to model 0.1.1). Deleting it needs the Overtoad's approval.
- cascor#817 (CandidateUnit reseeds the process): out of scope; changing it changes results.
- LR-64 / LR-65 (four INFO records per candidate epoch; `display_frequency` ignored) and REQ §2.3's catalogue defects (`JR-ML-OBS-020`'s wrong source row, `JR-ML-ARCH-231` still "proposed").

## 6. Verify your starting state

```bash
cd /home/pcalnon/Development/python/Juniper
for r in juniper-ml juniper-cascor juniper-canopy juniper-data juniper-recurrence juniper-cascor-worker juniper-deploy; do git -C $r fetch -q origin && echo "$r $(git -C $r rev-parse --short=8 origin/main)"; done
for p in juniper-cascor juniper-cascor-model juniper-cascor-worker juniper-observability juniper-service-core; do curl -s https://pypi.org/pypi/$p/json | python3 -c "import json,sys;print('$p', json.load(sys.stdin)['info']['version'])"; done
/opt/miniforge3/envs/JuniperCascor1/bin/python -s -c "import importlib.metadata as m, candidate_unit; print(m.version('juniper-cascor-model'), m.version('juniper-cascor-worker'), candidate_unit.__file__)"
gh issue list -R pcalnon/juniper-cascor --state open --search "logging OR logger in:title"
gh pr list -R pcalnon/juniper-cascor --state open
```

Expected at handoff: PyPI juniper-cascor 0.16.0, juniper-cascor-model 0.1.1, juniper-cascor-worker 0.7.0; `JuniperCascor1` holds model 0.1.1 and worker 0.7.0 from site-packages; open logging issues cascor#573 and cascor#679.

## 7. Git state at handoff (2026-12-26)

`origin/main`: juniper-ml `211f15ba`, juniper-cascor `cdad021c`, juniper-canopy `41611c18`, juniper-data `0ac18b76`, juniper-recurrence `62fc62b1`, juniper-cascor-worker `38fad3e0`, juniper-deploy `6a4443c9`. No uncommitted work from this arc; its worktrees are removed. Open from this arc: juniper-ml#3127 (worker 0.7.0 release notes) and juniper-ml#3128 (cascor 0.16.0 release notes, from another session), both release-train archive PRs with auto-merge on. This handoff lands as its own juniper-ml PR.

# run_tests engine 0.11.0: what juniper-canopy and juniper-deploy need before they adopt the shared runner

**Project**: Juniper (ecosystem-wide). The engine is juniper-ml's `juniper-ci-tools/juniper_ci_tools/run_tests.py`, published as juniper-ci-tools
**Repository**: pcalnon/juniper-ml (the engine and this document). The consumers are every repo's thin `util/run_tests.py`
**Author**: Paul Calnon (authored via Claude Code)
**Document Type**: Design (nothing in it is built)
**Status**: Proposal -- the pin question RULED B by the Overtoad on 2026-11-30 (§ 9.4); the open questions (§ 10) await the Overtoad's ruling when 0.11.0 work starts
**Date**: 2026-11-29
**Measured at**:
- the engine: juniper-ci-tools 0.10.0 `run_tests.py`, sha256 `007a78b0…`, identical to juniper-ml `main` at `8e27da33`;
- each sibling's `origin/main`, fetched 2026-11-30 about 00:20Z: canopy `c3c05af8`, deploy `b4fc8b41`, cascor `5e3d9801`, harcot `dd3b0bd3`, cascor-worker `c10169a0`, recurrence `1c80acf6`, data-client `ab58d6b7`, cascor-client `b947e9e5`, data `f3f4a58d`.

Engine line numbers (`:NNN`) are 0.10.0's. 0.10.1 will shift them, so every engine reference names the function first.

**Related**:
- the design-of-record this extends: `notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-EXTRACTION-PROPOSAL.md` (the proposal: § 4 the engine, `RepoSpec`, versions and rollout; § 5 the Overtoad's rulings);
- the evidence: `reports/2026-11-29_run-tests-engine-gap-survey/findings.txt` (the survey: § 1 the 22 gaps, § 2 the candidate specs, § 3 the pin census, § 4 the release plan);
- the rollout's state: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-29_run-tests-rollout-cascor-client-and-worker-landed-engine-0-10-1-next.md` (the 11-29 handoff);
- how 0.10.0 was released: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-27_run-tests-rollout-ci-tools-0-10-0-proposal-and-notes-landed-release-cut-next.md` (the 11-27 handoff).

---

## 1. What is decided, and why 0.11.0 is a MINOR

### 1.1 The decisions this document asks for

1. **The pin question** (§ 9; **ruled B on 2026-11-30**). This is the decision the document exists to frame. It is time-sensitive: juniper-data,
   juniper-harcot and juniper-cascor convert on 0.10.1 next, and each of their conversion PRs writes a pin.
2. **The scope** (§ 1.3). It includes two items the survey did not list: G23, a gap found while writing this design
   (§ 3.10), and the "named only" lane state that § 6's safety argument needs.
3. **The release shape**: one release, 0.11.0 (§ 8.1).

Merge approvals, the Release cut and its `pypi` gate remain separate decisions, each asked for when it is due. The
11-29 handoff states the rule: "Merge approval does not carry over."

### 1.2 Why 0.11.0 is a MINOR

0.11.0:

- adds 10 names to `run_tests.__all__`, which has 20 today (`:125-146`; § 5.1);
- adds keyword-only fields to three public records (`RepoSpec`, `Lane`, `Step`), and one keyword-only parameter to
  `discover()`;
- reads three workflow shapes that 0.10.x refuses, and adds behaviors a spec opts into;
- changes no existing name, default, output or exit code for a spec written for 0.10.x (§ 2, § 7).

An additive public-API change is a feature, and a pre-1.0 feature is a MINOR bump. That is the Overtoad's ruling of
2026-09-05 ("SemVer beats the consumer cap"), made for exactly this case: a cap in a consumer is never a reason to
number a feature as a patch.

A spec written for 0.11.0 cannot run on 0.10.x, because `RepoSpec(lane_settings=...)` raises `TypeError` there. So
canopy and deploy pin `juniper-ci-tools>=0.11.0,<0.12.0`. § 4's thin scripts check the engine's version before they
build the spec, so a 0.10.x engine gives exit 3 and the install command rather than a traceback.

### 1.3 Scope

| Gap | What 0.11.0 adds | Needed by | § |
|---|---|---|---|
| G3 | Reads `CMD 2>&1 \| tee FILE` with `VAR=${PIPESTATUS[0]}`, and an exit code that passes only when the JUnit report is clean | canopy (required: no faithful workaround) | 3.1 |
| G7 | Rewrites report paths in kept and gate steps (the report map, which G3 shares) | cascor's scheduled lanes | 3.2 |
| G8 | Lane settings (local env, preflight checks, timeout), variant lanes, the named-only state | deploy (required); canopy's ui-tests | 3.3 |
| G4 | `RepoSpec.siblings`, with a preflight existence check | harcot | 3.4 |
| G6 | `RepoSpec.unset_env` | cascor | 3.5 |
| G5b | `RepoSpec.variables`, two value sources, local version labels | cascor-worker | 3.6 |
| G15 | `timeout-minutes` | cascor | 3.7 |
| G14 | The `<lane>:<path>` selector | cascor | 3.8 |
| G13 | Exclusion globs, and a refusal when two strategies claim one job | cascor | 3.9 |
| G23 (new) | Lanes whose pytest step names several test directories | canopy | 3.10 |
| G21 | A public `Discovery` and a documented strategy protocol | every custom strategy | 5.4 |
| G22 (optional) | UNREADABLE lanes | the next workflow that outruns the engine | 3.11 |

### 1.4 Non-goals

- **Redesigning 0.10.1's fixes.** G1, G2, G4's own-checkout mapping, G5a, G9, G10, G11, G12 and G16-G20 are being
  built in parallel as a patch; § 1.5 says what this design assumes of them.
- **Any change a 0.10.x spec can see** (§ 2, rule R1).
- **Installing or starting anything.** The engine still installs nothing and starts no service. Every new check only
  reads.
- **A bare `pytest tests/` in juniper-deploy.** The runner cannot guard a command that bypasses it (§ 6.5).
- **Splitting `run_tests.py` into submodules.** The proposal's § 4.1 allows it later; it would make this release's
  diff harder to review.

### 1.5 What this design assumes 0.10.1 has landed

The survey's § 4 defines 0.10.1. This design treats these behaviors as landed and refers to them by function:

- `exit_rule()` reads G1's init idiom: `rc=0`, `CMD || rc=$?`, report-only `if` blocks, `exit "${rc}"`. The
  uninitialised `CMD || rc=$?` stays refused, as `juniper-ci-tools/tests/test_run_tests.py:1018` pins.
- `lane_from_job()` registers a lane directory as a package only by pytest's prepend rule (G2).
- `lane_from_job()` walks the job's `actions/checkout` steps and maps the job's own `path:` to the checkout root (G4,
  the own-checkout half).
- A requirement still holding `$` or `${{` is "unchecked", never "ok", and is kept out of install commands (G5a).
- `parse_pip_install()` reads `pip install -r FILE` (G9).
- No install command or hint excludes the running engine (G10).
- Self-referencing extras are expanded (G11).
- A job whose `if:` names only non-gating events is optional (G12).
- G16-G20, the minor and latent fixes.

If 0.10.1 lands differently, the sections that build on it are revised before their PRs: § 3.1 builds on G1, § 3.4
on G4's checkout walk, § 3.6 on G5a, and deploy (§ 4.5) on G9 and G10.

---

## 2. Rules every feature follows

- **R1, identity for 0.10.x specs.** A spec that declares none of 0.11.0's fields, on workflows that 0.10.1 reads,
  selects, plans and runs the same commands with the same environment, statuses and exit codes. Its `--help`,
  `--list` and `--dry-run` output is byte-identical. § 7 says how that is proven.
- **R2, no new command-line option and no new built-in group.** Two converted repos' runner suites already pin both,
  and they would fail the moment their environment held 0.11.0:
  - `test_every_option_is_documented` requires every option `build_parser()` lists to appear in the repo's docs section
    (juniper-data-client `tests/test_run_tests.py:256`; juniper-cascor-worker `:274`);
  - `test_every_lane_and_group_is_documented_in_the_reference_and_the_help` does the same for every group in
    `SPEC.groups` (data-client `:261`; worker `:279`).

  So `<lane>:<path>` is a selector, not an option. Named-only lanes are a lane state, not a group. `--timeout`'s help
  text does not change.
- **R3, new record fields are keyword-only.** `RepoSpec`, `Lane` and `Step` gain a `dataclasses.KW_ONLY` marker after
  their 0.10.x fields (ci-tools requires Python 3.11: `juniper-ci-tools/pyproject.toml:10`). A strategy that builds a
  `Lane` positionally, as the survey's harcot workaround does with 13 of its 14 fields, keeps working, and no later addition
  can shift that order.
- **R4, a spec name that names nothing is a usage error**, as `opt_in` (`discover()`, `:1222-1224`) and `keep`
  (`JobLanes.discover()`, `:1097-1099`) are today. This applies to every new mapping: `lane_settings`, `variants`,
  `siblings` and `variables`.
- **R5, a workflow shape the engine cannot read stays a usage error by default.** That is the proposal's deliberate
  choice: a workflow the runner cannot read fails that repo's own PR. G22 changes only what `main()` does with such a
  job; `discover()` still raises.
- **R6, summary.json stays schema 1 and gains keys only where a feature is in use.** No key is removed, renamed or
  retyped. A 0.10.x spec's summary.json differs only in the `engine.version` it already records (`_main`,
  `:2850-2870`).
- **R7, nothing the spec did not declare is printed.** Each new value the engine prints comes from the spec or the
  workflow: lane settings, variables and checks. The engine still prints only the variables it sets, never one it
  inherits. A spec must never put a secret in any of them, and the docstrings say so.

---

## 3. The features

Each subsection gives the problem, the API, the engine change, how the preflight, the plan and summary.json report it,
the tests to add, and the compatibility argument. The tests go in `juniper-ci-tools/tests/test_run_tests.py`. They use
its in-process `Repo` harness (`:743-837`), which gains new fake shapes beside `ml`, `dc` and `rec` (`WORKFLOWS`
`:646-650`, `FILES` `:651`, `SPECS` `:698`):

- **`cp`**: canopy's unit-step shape;
- **`dp`**: deploy's shape, with no `[project]` table;
- **`cs`**: cascor's shape: two `job_lanes()` strategies, a JUnit check step, `timeout-minutes`, shared directories;
- **`hc`**: harcot's shape: its own checkout `path:` and a sibling directory;
- **`wk`**: the worker's shape: a Dockerfile `ARG` and a `${VAR}` install.

New stub behaviors are opt-in through new `FAKE_*` variables, added to `FAKE_KEYS` (`:699-720`). That way every
existing test function passes unmodified, which is part of § 7's proof.

### 3.1 G3: canopy's unit step (tee, PIPESTATUS, and an exit code that passes only on a clean JUnit report)

**Problem.** canopy's required unit gate is ci.yml's "Run Unit Tests with Coverage Gate" (`:246-299` at `c3c05af8`):

- `set +e` (`:258`);
- pytest over four directories (`:274-286`), its output piped through `2>&1 | tee reports/junit/pytest-unit.log`
  (`:287`);
- `PYTEST_EXIT=${PIPESTATUS[0]}` (`:288`);
- a nested block (`:292-297`): `if [ "$PYTEST_EXIT" -eq 134 ] && [ -f reports/junit/junit-unit.xml ]; then`, then
  `if grep -q 'failures="0"' … && grep -q 'errors="0"' …; then`, an echo, `exit 0`, and two `fi`s;
- `exit $PYTEST_EXIT` (`:299`).

The comment at `:290-291` says why: Python 3.12 may abort with SIGABRT (134) during interpreter cleanup after every
test has passed.

Under 0.10.0 this step cannot be read:

- `exit_rule()` returns early when no line holds `$?` (`:688-689`);
- so `lane_from_job()` hands every line to its command loop, and `shell_need()` (`:333-342`) refuses the pytest line
  on `>&` (`:908-910`);
- `discover()` therefore raises, and every canopy invocation exits 2 (survey § 1, G3).

Even a hand-built lane falls short, because `Step.tolerated` (`:723`) is unconditional (`Engine.run_step()`,
`:2215-2216`). `tolerated=(134,)` would pass a 134 that has failures, which CI does not.

**API.** A spec declares nothing; `rt.job_lanes()` reads the step. The record gains one engine-populated field:

```python
@dataclasses.dataclass
class Step:
    ...                                              # the 0.10.x fields, unchanged and in order
    _: dataclasses.KW_ONLY
    tolerated_if_junit_clean: tuple[int, ...] = ()   # exit codes that pass only when the step's JUnit report is clean
```

**Engine change.**

- `exit_rule()` (internal) returns a small internal record instead of a pair: the commands, `tolerated`,
  `tolerated_if_junit_clean`, and the tee target. It reads this grammar, and refuses anything else with the existing
  message ("write it in that shape, or teach the engine this one"):

  ```
  step     := [VAR=0] command capture block* final
  command  := CMD                                  0.10.0
            | CMD || VAR=$?                        0.10.1 (G1: with VAR=0 first)
            | CMD [2>&1] | tee [-a] FILE           0.11.0: only with the PIPESTATUS capture below
  capture  := VAR=$?                               0.10.0: refused after a tee, where it is tee's status
            | VAR=${PIPESTATUS[0]}                 0.11.0: the status of the pipeline's first command
  block    := if CODE; then exit 0; fi             0.10.0: exit N passes
            | if CODE; then fi                     0.10.1 (G1): a block that only reports (its echo lines dropped)
            | if CODE [&& [ -f FILE ]]; then       0.11.0: exit N passes only when the JUnit report FILE
                if JUNIT; then exit 0; fi                  shows no failure and no error
              fi
  CODE     := the [ "$VAR" -eq N ] forms exit_rule() already reads (:694)
  JUNIT    := grep -q 'failures="0"' FILE && grep -q 'errors="0"' FILE     (in either order)
  final    := exit "$VAR" | exit $VAR | exit "${VAR}"
  ```

- **What engages the reader.** A capture line in any of its three forms engages it. A step with none of them keeps
  0.10.x's early return, so no step 0.10.x read is read any differently.
- **Why a tee needs the PIPESTATUS capture.** A `| tee` with any other capture, or with none, stays refused. Without
  `pipefail`, a step's exit status is tee's, so `CMD | tee log` passes in CI when `CMD` fails. The engine would have to
  model the step's `shell:` to know CI's verdict. `${PIPESTATUS[0]}` is unambiguous; `$?` after a tee is not.
- **Where the tee output goes.** The dropped tee target is recorded as the step's tee report. The engine already
  writes every step's output to its own log (`Engine.run_step()`, `:2155-2162`), and G7's report map (§ 3.2) maps the
  tee target to that log.
- **The report the block reads.** The block's FILE must be the step's `--junitxml` / `--junit-xml` target, after both
  are normalized against the step's cwd. Otherwise it is a usage error naming both paths.
- **Where the code goes.** `lane_from_job()` puts the block's code into `Step.tolerated_if_junit_clean`.
- **Planning.** `plan_job()` gives `Planned` (internal) the run-directory JUnit path, which `pytest_argv()` already
  computes (`:1871-1877`), and the step's codes.
- **Running.** `Engine.run_step()` gains one branch after `rc in planned.tolerated` (`:2215`) and before FAIL:
  - every `<testsuite` start tag in the report has `failures="0"` and `errors="0"`: PASS, with the detail "exit 134,
    which the workflow accepts when the JUnit report shows no failure or error (0 failures, 0 errors in N tests)";
  - otherwise FAIL, with one of "exit 134; the JUnit report shows 3 failures and 0 errors", "…; there is no JUnit
    report", or "…; the JUnit report has no `<testsuite>` element".

  The engine reads the start tags with a regular expression; no XML parser is needed, and the engine still imports only
  the standard library and PyYAML (module docstring, `:91-93`).
- **How this predicate relates to CI's.** CI's two greps pass when the strings appear anywhere in the file; the engine
  reads the `<testsuite>` element's own attributes. pytest's junitxml writes a single `<testsuite>`, so the two agree
  on every report pytest writes. They differ only when a test's own name or message contains the text
  `failures="0"`, and there the engine is the stricter (Q6 in § 10).

**Reporting.**

- `--list` shows the step's rule: `(in .; exit 134 passes when the JUnit report shows 0 failures and 0 errors)`,
  beside the existing `; exit 5 passes` form (`print_list()`, `:2511`).
- `--dry-run` shows the pytest command without the tee tail.
- A run carries the step's detail in the job's detail, as `summarize()` already does for a step that passed with a
  detail (`:2292`).
- In summary.json, when this rule decided the step, the step's record gains `"rule": "junit-clean"` and
  `"junit": {"tests": N, "failures": 0, "errors": 0, "skipped": K}`. Otherwise neither key appears (R6). The existing
  rule for codes that pass unconditionally gains no key, so data-client's integration lane's records are unchanged.

**Tests.**

- `test_the_rc_capture_rule` (`:1013-1020`) gains the PIPESTATUS capture, the tee tail (with and without `2>&1`, and
  with `-a`), and the JUnit block (with and without `[ -f ]`, and both grep orders). It also gains refusals for:
  - `| tee` followed by `VAR=$?`;
  - a tee with no capture;
  - `${PIPESTATUS[1]}`;
  - a block whose FILE is not the step's report.

  Every existing assertion stays.
- A `cp` shape whose ci.yml copies canopy's step. `PYTEST_STUB` (`:432-476`) gains `FAKE_JUNIT_FAILURES` and
  `FAKE_JUNIT_ERRORS`, which write a pytest-shaped XML report to the `--junitxml` target. The cases:

  | Exit, report | Status and exit code |
  |---|---|
  | rc 134, clean report | PASS (exit 0), with `rule` in summary.json |
  | rc 134, `failures="2"` | FAIL (exit 1) |
  | rc 134, no report | FAIL |
  | rc 1 | FAIL |
  | rc 0 | PASS, with no `rule` |

  The tee target never lands in the checkout: `assert_checkout_clean()` gains `reports/junit/pytest-unit.log`.
- `util/ad-hoc/2026-11-26_run_tests_engine_mutation_check.py` gains three mutants: accept 134 unconditionally, ignore
  `errors=`, and accept a block that names another file.

**Compatibility.** Every shape added here was refused by 0.10.x: `shell_need()` refuses `|` and `>&`, and
`exit_rule()` refuses an unknown capture. So no workflow that a 0.10.x spec reads contains one, and the new reader
engages only on a line 0.10.x refused.

### 3.2 G7: report paths for kept and gate steps (the report map)

**Problem.** Three of cascor's scheduled lanes end in a JUnit check (`scheduled-tests.yml` at `5e3d9801`):

- slow-integration-tests, `:183-184`;
- long-running-tests, `:252-253`;
- performance-smoke, `:327-328`.

Each is `python util/check_junit_executed.py reports/junit/junit-<lane>.xml --lane "<Lane>"`.
`util/check_junit_executed.py` fails a lane whose report shows no executed test. Its docstring gives the reason: pytest
exits 5 only when nothing is collected, so a lane whose every pick is skipped exits 0.

The engine cannot run that check where CI does:

- `pytest_argv()` moves the JUnit report into the run directory (`:1871-1877`);
- `plan_job()` rewrites a step's arguments only for a coverage gate, through `gate_argv()` (`:1942-1947`), and
  `gate_argv()` knows only `--coverage-json` (`:1892-1906`).

So `keep=("Check the lane executed its tests",)` would point the check at a file that never exists. Left out, as it is
today, the check lets a lane whose every test skipped pass locally where CI fails it (survey § 1, G7).

**API.** Nothing new. `keep=` (0.10.0) now works for a step that reads a report:

```python
rt.job_lanes(workflows=("*.yml", "*.yaml", "!ci-*.yml"), keep=("Check the lane executed its tests",))   # cascor
```

**Engine change.**

- **The report map (internal).** `plan_job()` computes, from the job's pytest step, every report the step writes. Each
  is keyed by the workflow's path resolved against the step's cwd, and maps to its run-directory path:
  - the `--junitxml` / `--junit-xml` targets;
  - the file kinds of `--cov-report` (`_COV_FILE_REPORTS`, `:1847`);
  - G3's tee target, which maps to the step's log.

  `pytest_argv()` rewrites through the same map, so the two can never disagree.
- **Kept and gate steps.** Each argument that equals a mapped path (resolved against that step's cwd) is rewritten, and
  so is the value of an `--option=PATH` argument. `gate_argv()`'s unconditional `--coverage-json` rewrite stays as it
  is, so every 0.10.x gate's argv is unchanged.
- **Report readers.** A kept step that names a mapped report is a report reader, and it is SKIPPED in two cases:
  - when this run does not write that report: a coverage report under `--no-coverage` or a partial run, with the
    coverage gates' reason (`plan_job()`, `:1944-1945`);
  - when the lane's pytest step ended NO-TESTS, with "the lane's pytest step ran no test".

  The second case keeps `-k nomatch` at NO-TESTS (exit 5) rather than turning it into the checker's FAIL. SKIPPED is
  the right status: `summarize()` ignores it, while a NOT-RUN record would make the job NOT-RUN, which `exit_code()`
  counts as passing (`:2608-2621`).

**Reporting.**

- `--list` prints the kept step as the workflow writes it, followed by `(reads the lane's JUnit report)`.
- `--dry-run` prints the rewritten path.
- summary.json already records the argv as run, so nothing is added.

**Tests.** A `cs` shape with a kept checker step that records its argv and whether its report exists:

- the argv names the run directory, and the report exists;
- under `-k nomatch` the checker is SKIPPED, the job is NO-TESTS, and the run exits 5;
- a narrowed run that executed tests still runs the checker;
- a kept step that names an unmapped path keeps its argv.

**Compatibility.** The only kept step any 0.10.x spec declares is juniper-ml's `"Check the installed sentry-sdk is
3.x"` (juniper-ml `util/run_tests.py:74`), and it names no report. recurrence, data-client, cascor-client and the
worker keep nothing. `gate_argv()` is unchanged.

### 3.3 G8: lane settings, variant lanes and preflight checks (deploy; canopy's browser)

**Problem.** juniper-deploy's `tests` job (ci.yml `:416-474` at `b4fc8b41`) runs `pytest tests/ -v --tb=short`
(`:474`). Its comment (`:411-415`) says the `require_*` fixtures auto-skip the live tests when Docker isn't running.

The fixtures decide that from three URLs:

- `tests/conftest.py` reads `JUNIPER_TEST_{DATA,CASCOR,CANOPY}_URL` (`:53-55`);
- the defaults are `http://localhost:8100`, `:8201` and `:8050` (`tests/constants.py:26-28`, `:34-36`);
- a fixture skips only when `GET /v1/health` fails (`:201-210`, `:216-242`).

So on a host with a stack up, the naive spec's `tests` lane, which is in `all`, drives that stack:
`test_canopy_recurrence_equities_smoke.py` POSTs to canopy's `/api/model/select`, `/api/stage_dataset` and
`/api/train/start` (survey § 1, G8). `--clean-env` makes it worse, because it strips any `JUNIPER_TEST_*_URL` the user
set (`CLEAN_ENV_PREFIXES`, `:191`).

0.10.x has none of the three pieces deploy needs:

- **per-lane env:** `lane_env()` (`:1739-1745`) applies only the workflow's and the job's `env:` blocks;
- **variant lanes:** there are none;
- **checks:** the preflight checks only requirements and package origins (`preflight()`, `:1748-1795`).

canopy's ui-tests job has a related gap. It needs `playwright install --with-deps chromium` (ci.yml `:484-486`), in a
step titled "Install…", so `lane_from_job()` reads its pip lines and lists nothing else (`:886-890`).

**API.**

```python
@dataclasses.dataclass(frozen=True)
class LaneSettings:
    """How a lane runs locally beyond what the workflow says: declared by the spec, applied last."""
    env: Mapping[str, str] = dataclasses.field(default_factory=dict)   # set for every step of the lane
    checks: tuple[Any, ...] = ()       # the preflight's: port_open(), port_closed(), playwright_browser()
    timeout: float | None = None       # seconds per step (0: none); None: the rule in § 3.7

@dataclasses.dataclass(frozen=True)
class Variant:
    """A lane made from a discovered pytest lane: the same job, other test paths; optional and named only."""
    name: str                          # "tests-live"
    of: str                            # the discovered lane it copies: "tests"
    why: str                           # what --list and the preflight say about it
    paths: Sequence[str] | Callable[[Path], str] = ()   # replace the pytest step's test paths; a callable's text splits on whitespace
    settings: LaneSettings = dataclasses.field(default_factory=LaneSettings)

def port_open(port: int, *, host: str = "localhost", why: str = "", refuse: bool = False): ...   # WARN (or refuse) when nothing answers
def port_closed(port: int, *, host: str = "127.0.0.1", why: str = ""): ...                     # refuse when something answers
def playwright_browser(browser: str = "chromium"): ...                                         # refuse when the browser is not installed

# RepoSpec, after its KW_ONLY marker:
#     lane_settings: Mapping[str, LaneSettings] = {}      lane name -> settings
#     variants: tuple[Variant, ...] = ()
```

The field is named `lane_settings`, not the survey's `lane_env`, for two reasons: the engine already has an internal
function `lane_env()` (`:1739`), and one record carries the env, the checks and the timeout together.

- **(a) `LaneSettings.env` is applied last.** It goes on top of the user's environment, `--clean-env`'s removals, and
  the workflow's, job's and step's `env:` blocks. So neither the shell nor `--clean-env` can change it.
  - It may not name a variable the engine owns: `PYTHONPATH`, `PYTHONHOME`, `COVERAGE_FILE`, `TMPDIR`,
    `GIT_CEILING_DIRECTORIES`, `DBUS_SESSION_BUS_ADDRESS`, `PYTHONUNBUFFERED`, `PATH`. Naming one is a `ValueError`.
  - Its values are printed (R7).
- **(b) A `Variant` copies a discovered lane.** The base lane, `of`, must be a pytest lane with exactly one pytest
  step. In that step, the positional arguments that name an existing path under its cwd are replaced by `paths`, in
  place of the first one. That is the rule narrowing already uses (`pytest_argv()`, `:1884-1885`).
  - Each of `paths` must exist; one that does not is a usage error, so a rename in `tests/` or in the workflow value
    fails loudly.
  - A variant is always optional and named only.
  - It inherits the base lane's requirements, installs and workflow env, but not the base lane's settings: it has its
    own.
  - It is not built from `Job.targets`, because selecting a lane by name clears its targets (`Picker.whole()`,
    `:1301-1304`).
- **(c) Checks**, run by the preflight for each selected lane:
  - `port_open` and `port_closed` connect with a socket (`socket.create_connection`, one-second timeout), never with
    `ss`, because a missing `ss` reads every port free (survey § 1, G8). A refused connection means closed, and a
    completed one means open. A timeout means unknown: `port_closed` WARNs, and `port_open` WARNs (or refuses with
    `refuse=True`).
  - `playwright_browser` runs a probe in the lane's interpreter and environment, as `_PROBE` does (`:1667-1714`). It
    asks Playwright which browser executable it expects, and checks that it exists. If it is missing, the lane is
    REFUSED, with the install command: `<python> -m playwright install chromium`. If Playwright itself is not
    importable, the check WARNs "not checked"; the requirement line already names the install.
- **Named only** (a new `Lane.named_only` field). No group selects such a lane: not `all`, not `optional`, and not a
  spec group.
  - `--changed` never chose an optional lane anyway: `jobs_for_changes()` takes only the gating lanes (`:1502`).
  - `--failed` skips a named-only lane with a note (Q9).
  - Typing its name, an alias, or `<lane>:<path>` runs it.

**Engine change.**

| Function | What it does differently |
|---|---|
| `discover()` | builds variants and applies `lane_settings` after the strategies and `opt_in`, with R4's stale-name refusals |
| `group_lanes()` | leaves named-only lanes out of `optional` (`:1235-1236`); `all` and spec groups already leave optional lanes out |
| `lane_env()`, `plan_job()` | apply the settings env after the step's own env (`:1934-1936`), and to the preflight probe too |
| `preflight()` | runs the checks after the requirement probe |
| `print_list()` | prints the new lines below |
| `_main()` | makes `--failed` skip named-only lanes (`:2668-2684`) |

**Reporting.**

- `--list`, under the lane: `  locally: JUNIPER_TEST_DATA_URL=http://127.0.0.1:9 …` and `  checks: …`. A named-only
  lane's header says `named only: runs only when named by itself (<why>)`. The groups line ends with
  `; named only: tests-live` when such lanes exist. These lines appear only for a spec that declares the feature.
- Preflight: one line per check (`ok`, `WARN` or `REFUSED`).
- summary.json: `preflight[lane].checks`, a list of `{check, status, detail}`, appears only when checks are declared.
  The settings env appears in each step's existing `env` record.

**Tests.** A `dp` shape: deploy's `tests` and `gitleaks` jobs, and a `publish-image.yml` with an `env:` value naming
two test files.

- Validation: an unknown `lane_settings` name; a variant `of` an unknown lane, or of a non-pytest lane; a variant path
  that does not exist; a name collision; an engine-owned env name.
- Checks: `port_open` and `port_closed` against an ephemeral listening socket and an ephemeral closed one;
  `playwright_browser` with a fake interpreter, in the style of `test_the_preflight_refuses_a_lane_that_would_test_other_code`
  (`:1715-1734`), reporting a path that exists and one that does not.
- The safety tests, § 6.3.

**Compatibility.** Nothing here applies unless a spec declares it. `group_lanes()`'s new exclusion affects only
named-only lanes, which only variants create.

### 3.4 G4: siblings (harcot's juniper-ml checkout)

**Problem.** harcot's contract-tests job (ci.yml `:246-295` at `dd3b0bd3`) checks harcot out at `path: juniper-harcot`
(`:252-256`) and `pcalnon/juniper-ml` at `path: juniper-ml` (`:259-266`).

- Its tests look for `juniper-ml/util/experiments/run_suite.py` beside the checkout, or one level up for a worktree
  (`tests/test_runner_contract.py:69`).
- They fail when `HARCOT_REQUIRE_CONTRACT` is set (`:73`, `:87-96`), and the step sets it (ci.yml `:286-287`).

0.10.1 maps harcot's own path to the checkout root (§ 1.5), but nothing checks the sibling. Locally, a missing
juniper-ml fails every contract test, which is a confusing way to report a missing checkout. Only harcot checks out a
second repository: a census of `repository:` in every repo's workflows at `origin/main` finds only harcot's ci.yml
`:262`.

**API.**

```python
siblings={"pcalnon/juniper-ml": ("../juniper-ml", "../../juniper-ml")},   # beside a primary; one level up from a worktree
```

`RepoSpec.siblings: Mapping[str, tuple[str, ...]]` maps a repository to its candidate directories, relative to the
checkout and tried in order.

**Engine change.**

- `lane_from_job()` reuses 0.10.1's checkout walk. For each checkout step whose `repository:` is not this repo, it
  records `Lane.siblings[repository]` (a new field): where CI puts it relative to the job's own path, here
  `../juniper-ml`.
- `discover()` refuses a `spec.siblings` key that no lane's job checks out (R4).
- `preflight()` checks each lane whose job checks out a declared sibling. It takes the first candidate that is a
  directory.
  - Found: `ok`, with that checkout's state from `git_state()` (`:1559-1567`: branch, head, uncommitted). The
    difference survey § 2 names, that CI takes juniper-ml's `main` and a local run takes whatever that checkout holds,
    becomes visible in the preflight.
  - Not found: REFUSED, "needs a pcalnon/juniper-ml checkout beside this one (looked in ../juniper-ml, ../../juniper-ml;
    CI checks it out at juniper-ml)".
- The engine never clones or fetches.

**Reporting.** The preflight line above. summary.json's `preflight[lane].siblings` (`{repository: {path, branch,
head, uncommitted}}`, or `null` when none was found) appears only when siblings are declared.

**Tests.** An `hc` shape whose checkout sits at `base/hc/checkout`, with the sibling created at `base/hc/juniper-ml`
or not:

- sibling present: `ok`, with its git state;
- sibling absent: REFUSED, and a run exits 3;
- a stale `siblings` key: a usage error;
- the same shape with no `siblings`: no new output.

**Compatibility.** `Lane.siblings` is recorded for every lane, but nothing prints or checks it unless the spec declares
the repository.

### 3.5 G6: `RepoSpec.unset_env` (cascor's `JUNIPER_CASCOR_LOG_DIR`)

**Problem.** Six of cascor's unit tests assert the fallback for an unset `JUNIPER_CASCOR_LOG_DIR`
(`src/tests/unit/api/test_q6_log_dir_override.py:43`, `TestServiceTierOverride` at `:69`, and `test_service_launcher.py`'s
`TestResolveLogDir`: survey § 1, G6). The engine passes the variable through:

- `build_base_env()` (`:1631-1660`) removes only `ALWAYS_REMOVED` (`:190`) and, with `--clean-env`,
  `CLEAN_ENV_PREFIXES` (`:191`);
- `RepoSpec` (`:1155-1183`) has no field for it;
- `EnvFlag` (`:1141-1152`) can only set a variable.

cascor's 0.10.1 conversion pops the variable in its thin script (the 11-29 handoff, step 3), which the header never
shows.

**API.** `unset_env: tuple[str, ...] = ()`, for example `RepoSpec(..., unset_env=("JUNIPER_CASCOR_LOG_DIR",))`. Each
name must be an identifier and not an engine-owned name (§ 3.3); otherwise it is a `ValueError`.

**Engine change.** `build_base_env()` takes the spec's names: each one present is removed from every child, and listed
in the header's `removed` (`_main`, `:2724`) and in summary.json's `env.removed` (`:2867`). A workflow `env:` block
that sets the name still sets it, because `lane_env()` applies `lane.env` after the base environment: CI's values win
over the shell's.

**Tests.**

- set in the shell: removed, and listed in the header and summary.json;
- not set: not listed;
- set by an `env:` block: present in the child.

`test_the_child_environment` (`:1660-1675`) is the model.

**Compatibility.** The default is empty, so the output is identical.

### 3.6 G5b: `RepoSpec.variables` (the worker's `TORCH_VERSION`)

**Problem.** The worker's install step computes `TORCH_VERSION="$(sed -n 's/^ARG TORCH_VERSION=//p' Dockerfile)"`
(ci.yml `:303` at `c10169a0`; `Dockerfile:48` is `ARG TORCH_VERSION=2.15.0`). It then installs
`"torch==${TORCH_VERSION}"` on macOS (`:311`) or `"torch==${TORCH_VERSION}+cpu"` on Linux (`:313`).

`expand()` (`:390-429`) knows only `env:` blocks:

- 0.10.0 passed the requirement vacuously (survey § 1, G5: "13 of 13 requirements satisfied" with torch 2.11.0
  installed, where the Dockerfile then pinned 2.14.0);
- 0.10.1 makes it "unchecked" (G5a), but nothing can supply the value.

The worker's own thin script documents the gap (`util/run_tests.py:41-43`).

**API.**

```python
variables={"TORCH_VERSION": rt.dockerfile_arg("TORCH_VERSION")},
```

- `variables: Mapping[str, str | Callable[[Path], str]]` maps a name to a value, or to a callable on the checkout.
- `rt.dockerfile_arg(name, dockerfile="Dockerfile")` reads the first `ARG NAME=VALUE` line, as ci.yml `:303`'s sed
  does. A missing or empty value is a usage error, as ci.yml `:304-307` makes it a CI error.
- `rt.workflow_env(workflow, name)` reads a workflow's top-level `env:` value. A missing name, or one only CI can
  evaluate (`${{ … }}`), is a usage error. Deploy's variant uses it too (§ 4.5).

**Engine change.**

- `discover()` resolves each variable once, into `Discovery.variables`.
- `expand()` fills `$NAME` / `${NAME}` from it, where no `env:` block in scope names the variable.
- A spec variable that an `env:` block in a read job also names is a usage error: the spec may not shadow the
  workflow, and the two could disagree silently.
- A variable no command uses is a usage error (R4).
- A value outside `_SAFE_VALUE` (`:207`) is a usage error, since substituting it would change how the line splits.
- **The local-label rule** (in `_PROBE`). A `==V+local` requirement is satisfied by any installed build of V, with the
  note "have 2.15.0; CI installs the +cpu build". Install hints name the bare `==V` once.

  The worker needs this because the engine reads both branches of its shell `if`/`else` (`:309-314`). Without the rule,
  a local CUDA build of the right version would be "unsatisfied", with an install hint that replaces it.

**Reporting.** `--list` shows the expanded commands, and the preflight checks the expanded requirement. summary.json
gains a top-level `variables` map (`{name: value}`) when variables are declared. The values come from the repository,
never from a secret (R7).

**Tests.** A `wk` shape (a Dockerfile `ARG` and the two install lines):

- the requirement is expanded and checked;
- a missing `ARG`, a shadowed name, an unused variable and an unsafe value are each a usage error;
- a `_PROBE` test runs with `PYTHONPATH` naming a scratch directory that holds a fake `*.dist-info` (`Version: 2.15.0`),
  checked against `==2.15.0+cpu`.

**Compatibility.** The default is empty. The local-label rule applies only to `==V+local` requirements, and the only
one in any lane job of any repo is the worker's ci.yml `:313`: a census of `==…+…` pins in every repo's workflows at
`origin/main` finds only it, beside two `lockfile-update.yml` lines that are no lane. It stays unexpanded until the
worker declares the variable.

### 3.7 G15: `timeout-minutes`

**Problem.** Every step gets the 900-second default (`DEFAULT_TIMEOUT`, `:164`; the timer in `Engine.run_step()`,
`:2170-2185`), and `Step` has no timeout field.

- cascor's performance-smoke step sets `timeout-minutes: 30` (scheduled-tests.yml `:301`), so locally the default kills
  it at 15 minutes.
- cascor's long-running-tests job (`:198`) sets none, and runs `--timeout=600` per test (`:248`) under GitHub's job
  default.

**API.**

- `Step.timeout_minutes: float | None` (keyword-only, populated by the engine).
- `LaneSettings.timeout` (§ 3.3). For example, cascor sets
  `lane_settings={"long-running-tests": rt.LaneSettings(timeout=6 * 3600)}`, GitHub's 360-minute job default, since
  that job sets none.

**Engine change.**

- `lane_from_job()` reads the step's `timeout-minutes`, else the job's. Only a number counts; an expression is ignored.
- `plan_job()` sets each `Planned.timeout`, in this order of precedence:
  1. `--timeout`, when given (0 means none);
  2. else `LaneSettings.timeout`;
  3. else the larger of the default and `timeout-minutes` × 60.

  `timeout-minutes` only ever raises the default. CI's limit is a ceiling, and a dev box may be slower, so lowering the
  default would add false TIMEOUTs.
- `Engine.run_step()` uses `planned.timeout`.
- `build_parser()` gives `--timeout` a sentinel default, so the engine can tell "not given" from 900. Its help text is
  unchanged (R2).

**Reporting.**

- The header's mode line gains `(30m00s for performance-smoke: its timeout-minutes)`, only when a selected step's
  timeout differs from the run's.
- summary.json: a step's `timeout_s` appears only when it differs from `options.timeout_s`.

**Tests.** In the `cs` shape:

- a step with `timeout-minutes: 30` is planned at 1800 seconds;
- `--timeout`, when given, wins;
- the settings value wins over `timeout-minutes`;
- a lower `timeout-minutes` is ignored, and so is an expression.

**Compatibility.** No lane job of any 0.10.x repo sets `timeout-minutes`. A census across every repo's `origin/main`
finds only:

- `pr-budget-alarm.yml`'s 10-minute job, in every repo, which runs no pytest;
- juniper-ml ci.yml `:2886`, which belongs to `host-tooling-macos`, a job no lane reads.

### 3.8 G14: the `<lane>:<path>` selector

**Problem.** In cascor, golden-regression (golden-regression.yml `:116-119`), quick-integration-tests (ci.yml
`:467-468`) and integration-tests (`:528-529`) all name `src/tests/integration`.

- `lane_files()` gives each file to the first lane that holds it (`setdefault`, `:1275`). So the golden file narrows
  quick-integration-tests, whose `-m "integration and not slow"` deselects it, and the run reports NO-TESTS (survey
  § 1, G14).
- An optional lane cannot be narrowed by path at all: `lane_files()` and `resolve_selector()`'s path branch use the
  gating lanes only (`package_lanes()`, `:1228-1230`).

**API.** A selector, `<lane>:<path>[::<node>]`, where `<lane>` may also be an alias. No option (R2). cascor's epilog
documents `golden-regression:src/tests/integration/test_golden_trajectory.py`.

**Engine change.** `resolve_selector()`, before its path branch:

- A token whose text before its first single `:` names a lane or an alias is a lane selector.
- The lane must be a pytest lane, and the path must lie under one of its test paths (G23, § 3.10). Otherwise it is a
  usage error.
- The token narrows that lane's job.
- `Job.select` records the `<lane>:<path>` form, so `--failed` resolves the token to the same lane.
- `path::node` tokens are unaffected, because the text after the first `:` then starts with `:`.

**Tests.**

- the selector narrows the named lane, even where another lane holds the file first;
- a path outside the lane's test paths is a usage error, and so is a non-pytest lane;
- `--failed` re-runs a failed `<lane>:<path>` job in the same lane;
- the form also works for an optional lane, and for a named-only one.

**Compatibility.** In 0.10.x such a token was a usage error (no such file, and no lane of that name), so no working
0.10.x invocation changes.

### 3.9 G13: exclusion globs, and a job two strategies claim

**Problem.** cascor's package workflows `ci-cascor-model.yml` and `ci-protocol.yml` each have a `test` job (`:98`,
`:41`). `job_lanes()`'s default workflows (`("*.yml", "*.yaml")`) read them too, so two lanes are named `test`, and
`discover()` refuses the collision (`:1215-1216`). `Discovery.matching()` takes include globs only (`:970-973`), so
cascor's spec must list its other four workflows by name, and keep that list current by hand (survey § 2).

**API.** `workflows=("*.yml", "*.yaml", "!ci-*.yml")`: a glob that starts with `!` excludes. A tuple of exclusions
only is a `ValueError` in `job_lanes()`.

**Engine change.**

- `Discovery.matching()` keeps a workflow that matches an include and no exclude.
- `JobLanes.discover()` registers each (workflow, job) it turns into a lane. A second claim on the same job is a usage
  error that names both lanes and suggests disjoint workflows: "give each `job_lanes()` disjoint workflows, for
  example with an exclusion glob".

**Tests.**

- an exclusion glob drops its workflows;
- a tuple of exclusions alone is refused;
- a double claim names both lanes;
- cascor's three-strategy spec (sketched in § 3.2) yields its 13 lanes (survey § 2).

**Compatibility.** No 0.10.x spec uses a `!` glob, and none declares two `job_lanes()` strategies.

### 3.10 G23 (found by this design): lanes whose pytest step names several test directories

**Problem.** canopy's unit step names four directories: `src/tests/unit/ src/tests/regression/ src/tests/contract/
src/tests/performance/` (ci.yml `:276`). `_lane_dir()` returns the first directory pytest names (`:816-826`), so the
lane's `package_dir` is `src/tests/unit`. Three functions see only that directory:

- `lane_files()`;
- `resolve_selector()`'s path branch (`:1394-1406`);
- `touches_lane()` (`:1457-1464`).

So `python3 util/run_tests.py src/tests/regression/test_x.py` is refused: "not a suite a lane runs, a command of one,
or a path under a gating lane's directory" (`:1410`). And a change under `src/tests/regression/` does not select the
lane for `--changed`. The survey did not list this.

**API.** None for a spec. `Lane.test_paths: tuple[Path, ...]` (keyword-only, populated by the engine) holds every
path the pytest step names that exists under its cwd, in order. `package_dir` is unchanged (the first directory), so
the aliases are unchanged.

**Engine change.**

- `lane_files()` and `resolve_selector()` scan `package_dir` plus every test-path directory outside it.
- `touches_lane()` counts every one of them.
- `<lane>:<path>` accepts a path under any test path.

**Tests.** A `cp`-shape lane that names two directories:

- a file in the second directory narrows the lane;
- a change there touches it for `--changed`;
- the aliases are unchanged.

**Compatibility.** Every converted repo's pytest steps name one test path or none. A census of their `origin/main`
pytest steps finds `tests/`, one test file, or no path at all in recurrence's working-directory lanes. juniper-ml's
package lanes declare `directory="juniper-{name}"`, which already contains their test directories, so their file
scans are unchanged.

### 3.11 G22 (optional): UNREADABLE lanes

**Problem.** Discovery is all or nothing. `_main()` calls `discover()` first (`:2647`), so one unreadable job disables
every lane, `--list` included. That has happened three times, in juniper-data (G1), juniper-harcot (G4) and
juniper-canopy (G3), and each time the cure was an engine release.

**API.** `discover(checkout, spec, *, unreadable: str = "raise")`:

- `"raise"`, the default, is 0.10.x's behavior, which every repo's runner suite relies on: data-client calls
  `discover()` directly (`tests/test_run_tests.py:113`, `:262`).
- `main()` passes `"lane"`.

**Engine change.** In `"lane"` mode, a `job_lanes()` job whose reading raises a `UsageError` becomes a lane with
`Lane.unreadable` set to the error text.

- `--list` shows it as `UNREADABLE: <reason>`.
- It keeps its group membership: a gating job's lane stays in `all`.
- Selecting it makes its job UNAVAILABLE, so the run exits 3 (INCOMPLETE). It never silently passes.
- The other strategies keep raising.

**Tests.**

- an unreadable job: `--list` exits 0 and shows it; `all` exits 3, and the other lanes run;
- `rt.discover()` called directly still raises.

**Compatibility.** No 0.10.x repo's workflows hold an unreadable job, so nothing changes for them. If one appears
later, the repo's runner suite still fails on it, because `discover()`'s default still raises: R5's safety net holds.

---

## 4. canopy and deploy on 0.11.0

### 4.1 canopy's `util/run_tests.py`

```python
#!/usr/bin/env python3
"""
Project:     Juniper
Sub-Project: juniper-canopy
Application: util
Author:      Paul Calnon
Version:     0.1.0
License:     MIT License

Run any subset of juniper-canopy's tests locally, with the commands CI runs.

Related: juniper_ci_tools.run_tests in juniper-ci-tools 0.11 (the engine); .github/workflows/ci.yml and
scheduled-tests.yml (the jobs it reads); src/tests/unit/test_run_tests.py (this spec against the real workflows and
the docs); docs/REFERENCE.md § Running Tests Locally (the operator documentation).
"""

from __future__ import annotations

import re
import shlex
import sys

# The juniper-ci-tools releases this spec is written for. The [test] extra, and every later juniper-ci-tools install
# in a job that installs .[test], ask for exactly this (the runner suite checks both).
ENGINE_REQUIREMENT = "juniper-ci-tools>=0.11.0,<0.12.0"


def _unavailable(why: str) -> None:
    sys.stderr.write(f"run_tests.py: {why}\n")
    sys.stderr.write(f"  install it: {shlex.join([sys.executable, '-m', 'pip', 'install', ENGINE_REQUIREMENT])}\n")
    raise SystemExit(3)  # the engine's EXIT_UNAVAILABLE: nothing failed, and nothing could run


try:
    from juniper_ci_tools import run_tests as rt
except ImportError as exc:  # no juniper-ci-tools, or one older than 0.10 (no run_tests module)
    _unavailable(f"the test runner's engine, juniper_ci_tools.run_tests, cannot be imported ({exc})")


def _release(text: str) -> tuple[int, ...]:
    return tuple(int(part) for part in re.findall(r"\d+", text)[:3])


# A 0.10 engine imports but rejects 0.11's RepoSpec fields with a TypeError: say so, and exit 3 instead.
_FLOOR, _CEILING = re.fullmatch(r"juniper-ci-tools>=([\d.]+),<([\d.]+)", ENGINE_REQUIREMENT).groups()
if not _release(_FLOOR) <= _release(getattr(rt, "ENGINE_VERSION", "")) < _release(_CEILING):
    _unavailable(f"this spec needs {ENGINE_REQUIREMENT}; the installed engine is {getattr(rt, 'ENGINE_VERSION', 'unknown')}")

# The lanes a pull request's CI gates on that `all` leaves out, and why. A name here that is no lane is a usage error.
OPT_IN = {
    "ui-tests": "the Playwright UI sub-suite: needs the [ui-test] extra and Playwright's chromium, which the preflight checks",
    "security": "needs the gitleaks binary on PATH (or GITLEAKS_BIN): GITLEAKS_PARITY_REQUIRED makes its skip a failure",
}

_DESCRIPTION = """..."""  # --help's text, which the runner suite pins against docs/REFERENCE.md
_EPILOG = """..."""

SPEC = rt.RepoSpec(
    project="juniper-canopy",
    script=__file__,
    lanes=(rt.unittest_lane(), rt.job_lanes()),
    opt_in=OPT_IN,
    strip_suffix="-tests",
    docs="docs/REFERENCE.md, 'Running Tests Locally'",
    description=_DESCRIPTION,
    epilog=_EPILOG,
    lane_settings={"ui-tests": rt.LaneSettings(checks=(rt.playwright_browser("chromium"),))},
)

if __name__ == "__main__":
    raise SystemExit(rt.main(SPEC))
```

The import fallback follows the worker's merged spec (`util/run_tests.py:57-66` at `c10169a0`). The version guard is
new, and works on a 0.10.x engine too, because `ENGINE_VERSION` has been a module attribute since 0.10.0 (`:261`).

### 4.2 What canopy's lanes run

This is predicted from ci.yml at `c3c05af8` and the engine rules above; it was not measured, since nothing in it is
built.

| Lane | In | What runs |
|---|---|---|
| `unit-tests` (`unit`, `src/tests/unit`) | `all` | the pytest step, then `juniper-coverage-gap-map --coverage-json <run>/unit-tests/coverage.json --enforce` (`:320`) |
| `integration-tests` (`integration`) | `all` | `-m "integration and not requires_cascor and not requires_server and not slow" src/tests/integration --timeout=120 --maxfail=3`, JUnit to the run directory (`:431-437`) |
| `ui-tests` (`ui`) | optional (`OPT_IN`) | `JUNIPER_CANOPY_DEMO_MODE=1 … -m "ui and not slow" src/tests/ui …` (`:492-506`); preflight: Playwright's chromium |
| `security` | optional (`OPT_IN`) | `GITLEAKS_PARITY_REQUIRED=1`, the two gitleaks regression files (survey § 2) |
| `slow-or-integration-tests` | optional (scheduled) | `-m "slow or integration" --tb=short --maxfail=10`, JUnit to the run directory (survey § 2) |

More on `unit-tests`:

- **The pytest step** is `CASCOR_BACKEND_AVAILABLE=0 RUN_SERVER_TESTS=0 ENABLE_SLOW_TESTS=0 python -m pytest -m "not
  requires_cascor and not requires_server and not slow"` over the four directories, with `--cov-fail-under=80`. Its
  JUnit and coverage reports go to `<run>/unit-tests/`, its tee output to the step's log, and exit 134 passes only on a
  clean JUnit report.
- **Left out, listed:** "Preflight - Environment Floor-Drift Check" (`:230-238`). The engine's preflight reports the
  same drift as a WARN, without stopping the lane.

The workflow `env:` (`ENV_NAME`, `PYTHON_TEST_VERSION`, `COVERAGE_FAIL_UNDER`: `:62-65`) applies to every lane, as on
the runner. The empty `unittest` lane is in no group, so the groups line reads: `all = unit-tests integration-tests;
optional = ui-tests security slow-or-integration-tests`.

### 4.3 Retiring canopy's `util/run_tests.bash`

It is dead:

- `:66` runs `/opt/miniforge3/envs/JuniperCanopy/bin/python`, an environment that no longer exists (only
  `JuniperCanopy-DEPRECATED` and `JuniperCanopy1` do, per `Juniper/CLAUDE.md`, Conda Environments);
- `:59` sets `SRC_DIR` to `util/src`, which does not exist;
- `:50` sources `conf/init.conf` relative to the caller's directory.

At `c3c05af8`, no reference to it appears in `AGENTS.md`, `README.md`, `.pre-commit-config.yaml` or `docs/REFERENCE.md`.
The survey counts six `notes/` files that mention it ("Not engine gaps").

Canopy's conversion PR deletes it in the same signed commit as the new script (`util/open_signed_pr.py --delete
util/run_tests.bash`, `:197`). The mentions in dated `notes/` records stay, as history. If any of them is a Markdown
link, `juniper-check-doc-links` fails on it, and the link is retargeted to `util/run_tests.py`. A shim that `exec`s the
runner is not offered (Q11): the old script passed its arguments to pytest, while the runner's arguments are selectors
and options, so `bash util/run_tests.bash -k x -v` would change meaning. `util/run_all_tests.bash` runs pytest itself
and is not affected.

### 4.4 The rest of canopy's conversion PR

- **The engine requirement.** `ENGINE_REQUIREMENT` goes in the `[test]` extra (`pyproject.toml:183`), which the unit,
  integration and UI jobs install (ci.yml `:210`, `:415`, `:482`).
- **ci.yml `:237` and `:319` move to the same range. This is required.**
  - `:237`, in the floor-drift step, reinstalls `juniper-ci-tools>=0.9.0,<0.10.0` after `.[test]` and before pytest
    (survey § 3, trap 1b). CI's runner suite would then import a 0.9.1 with no `run_tests` module.
  - Locally, `:237` is also a requirement of the `unit-tests` lane, because a left-out step's installs count
    (`lane_from_job()`, `:886-887`).
  - `:319` names the engine in a gate step's hint.

  Moving `:890` and `:1027`, and `CI_TOOLS_PIN` in main-verify.yml `:97` and sequence-safety.yml `:96`, is for
  consistency only.
- **The runner suite** goes in `src/tests/unit/test_run_tests.py`, collected by `unit-tests`. That lane's selector is
  negative, so an unmarked test is selected (canopy's own comment, ci.yml `:271-273`). It holds canopy's real-workflow
  and docs tests, as data-client's does, including "no job that installs .[test] installs another engine".
- **The docs.** `docs/REFERENCE.md` has no "Running Tests Locally" section yet (it has "Testing Reference", `:185`), so
  the PR adds one.
- **Equivalence** is not applicable: canopy has no earlier runner. The PR shows its `--list all optional` and its
  `--dry-run` instead.

### 4.5 deploy's `util/run_tests.py`

```python
# (The header docstring, ENGINE_REQUIREMENT = "juniper-ci-tools>=0.11.0,<0.12.0", the import fallback and the version
#  guard are canopy's, § 4.1.)

# tests/constants.py: the variable each require_* fixture in tests/conftest.py reads, and its default
# (ENV_*_URL / DEFAULT_*_URL, constants.py:26-28 and :34-36). tests/test_run_tests.py holds this table equal to them.
SERVICES = {
    "JUNIPER_TEST_DATA_URL": ("localhost", 8100),
    "JUNIPER_TEST_CASCOR_URL": ("localhost", 8201),
    "JUNIPER_TEST_CANOPY_URL": ("localhost", 8050),
}
# Where nothing listens, so every require_* fixture skips, as on a CI runner, which has no stack (ci.yml:411-415).
REFUSED_HOST, REFUSED_PORT = "127.0.0.1", 9
HERMETIC = {name: f"http://{REFUSED_HOST}:{REFUSED_PORT}" for name in SERVICES}

GITLEAKS_WHY = "needs the gitleaks binary on PATH (or GITLEAKS_BIN): GITLEAKS_PARITY_REQUIRED makes its skip a failure"
LIVE_WHY = (
    "drives whatever answers on localhost:8100, :8201 and :8050 -- the equities smoke POSTs to canopy's "
    "/api/model/select, /api/stage_dataset and /api/train/start: run it only against a stack you own"
)

SPEC = rt.RepoSpec(
    project="juniper-deploy",
    script=__file__,
    lanes=(rt.unittest_lane(), rt.job_lanes()),
    pyproject=False,  # pyproject.toml holds only [tool.pytest.ini_options] (:1-20): no [project] table
    opt_in={"gitleaks": GITLEAKS_WHY},
    docs="docs/REFERENCE.md, 'Running Tests Locally'",
    description=_DESCRIPTION,
    epilog=_EPILOG,
    lane_settings={
        "tests": rt.LaneSettings(
            env=HERMETIC,
            checks=(rt.port_closed(REFUSED_PORT, host=REFUSED_HOST, why="the tests lane's service URLs point here"),),
        ),
    },
    variants=(
        rt.Variant(
            "tests-live",
            of="tests",
            why=LIVE_WHY,
            paths=rt.workflow_env("publish-image.yml", "LIVE_MODULES"),
            settings=rt.LaneSettings(checks=tuple(rt.port_open(port, host=host, why=f"{name}'s default") for name, (host, port) in SERVICES.items())),
        ),
    ),
)
```

`LIVE_MODULES` is publish-image.yml's workflow `env:` value (`:82-92`), the five modules that talk to live services.
deploy's `tests/test_live_suite_wiring.py` keeps that list equal to `Dockerfile.test`'s CMD (publish-image.yml
`:84-86`). So `tests-live` runs exactly what the published test-runner image runs: `pytest <the five> -v --tb=short`
(`Dockerfile.test:93-99`).

`JUNIPER_TEST_INTERNAL_DATA_URL` (`constants.py:37`) needs no hermetic value. It names the address cascor uses inside
the compose network (`conftest.py:57-58`, `:114-117`), not one the tests contact.

### 4.6 What deploy's lanes run

This is predicted from ci.yml and publish-image.yml at `b4fc8b41`.

| Lane | In | What runs | Local env |
|---|---|---|---|
| `unittest` | `all` | `<python> -m unittest -v util/test_workflow_script_paths.py` (`:488-496`) | none |
| `tests` | `all` | `<python> -m pytest tests/ -v --tb=short` (`:474`); preflight: nothing listens on 127.0.0.1:9 | `PYTHON_VERSION=3.12` (workflow `env:`, `:50-51`) and the three URLs at `http://127.0.0.1:9` |
| `gitleaks` | optional (`opt_in`) | the two `GITLEAKS_PARITY_REQUIRED=1` pytest steps (`:321-332`, `:334-351`) | as CI |
| `tests-live` | named only (a variant) | `<python> -m pytest tests/test_health.py tests/test_availability.py tests/test_data_service.py tests/test_full_stack.py tests/test_canopy_recurrence_equities_smoke.py -v --tb=short`; preflight: WARN for each of localhost:8100, :8201 and :8050 that does not answer | `PYTHON_VERSION=3.12`; the URLs come from your shell or the defaults |

The groups line reads: `all = unittest tests; optional = gitleaks; named only: tests-live`.

`tests-live`'s keys come from your environment, through conftest's `*_FILE` indirection (`constants.py:44-51`). The
engine never prints them. `--clean-env` removes them with every other `JUNIPER_*` variable, so run `tests-live`
without it.

### 4.7 The rest of deploy's conversion PR

- **The engine requirement goes in `requirements-test.txt`,** which both pytest jobs install (`:316-319`, `:460-465`).
  With 0.10.1's G9, the preflight reads it. This puts `juniper-ci-tools` and `packaging` into the test-runner image
  (`Dockerfile.test:31-32`), whose CMD never imports them (Q8).
- **ci.yml `:520` moves to `ENGINE_REQUIREMENT`. This is required.** It sits in the `tests` job, which also runs the
  unittest suite (`:496`), and the unittest lane merges every such job's Install steps. So it is a requirement of both
  the `unittest` and `tests` lanes (survey § 3, trap 2). main-verify.yml `:138` and sequence-safety.yml `:126` move for
  consistency only.
- **`tests/test_run_tests.py`**, collected by `pytest tests/`, holds deploy's real-workflow and docs tests and § 6.4's
  safety pins.
- **`docs/REFERENCE.md`** gains a "Running Tests Locally" section; it has none (its sections run from "Project
  Overview Reference" to "Secret Scan (Gitleaks)").

---

## 5. The public API review

### 5.1 `__all__` in 0.11.0

The 20 names of 0.10.x stay, unchanged. 0.11.0 adds 10:

| Name | What it is | § |
|---|---|---|
| `Discovery` | what a lane strategy reads (documented fields and methods below) | 5.4 |
| `LaneStrategy` | a `typing.Protocol`, the strategy contract | 5.4 |
| `ENGINE_VERSION` | the engine's version string; it has existed since 0.10.0 (`:261`), and is now covered by SemVer | 4.1 |
| `LaneSettings` | a lane's local env, checks and timeout | 3.3 |
| `Variant` | a lane made from a discovered one | 3.3 |
| `port_open`, `port_closed`, `playwright_browser` | the three preflight checks | 3.3 |
| `dockerfile_arg`, `workflow_env` | value sources for `variables` and `Variant.paths` | 3.6 |

`test_the_public_api_is_what_all_names` (`:873-876`) checks only that each listed name exists. 0.11.0 adds a test that
pins the exact set, so any later addition is a deliberate one.

### 5.2 New fields on public records (all keyword-only, R3)

| Record | 0.11.0 fields | Set by |
|---|---|---|
| `RepoSpec` | `unset_env`, `variables`, `siblings`, `lane_settings`, `variants` | the spec |
| `Lane` | `named_only`, `test_paths`, `siblings`, `settings`, `unreadable` | the engine (a custom strategy may set them) |
| `Step` | `tolerated_if_junit_clean`, `timeout_minutes` | the engine |

`discover()` gains the keyword-only `unreadable` parameter (G22, § 3.11).

### 5.3 What stays private

Everything else stays private, and the module docstring keeps saying so ("Every other name is internal and may change
in any release", `:41-42`). That includes:

- **the reading and planning machinery:** `exit_rule()` and its grammar, `lane_from_job()`, `expand()`, `env_block()`,
  the report map, `pytest_argv()`, `gate_argv()` and `plan_job()`;
- **the preflight internals:** `preflight()`, `LaneCheck` and `_PROBE`;
- **running and selection:** `Engine`, `Picker` and `resolve_selector()`;
- **the check objects' class.**

The three strategy classes, `UnittestLane`, `StepLane` and `JobLanes`, are built through their factories, and their
attributes are not API.

`expand()` stays private on purpose. Reading fixes such as G1 and G19 are patches; a public `expand()` would turn each
into a breaking change. A custom strategy that needs expansion should wrap `job_lanes()` instead.

### 5.4 The strategy protocol (G21)

This is the text the module docstring gains. It makes the survey's wrapper strategies covered by SemVer.

> A lane strategy is any object with `discover(found: Discovery) -> list[Lane]`; it may also have a `groups` attribute
> (a tuple of group names; `RepoSpec.groups` reads `getattr(strategy, "groups", ())`, `:1203`). `RepoSpec` checks only
> that `discover` is callable (`:1193-1195`). The contract:
>
> 1. `discover()` is called once per run, in the spec's order, with one shared `Discovery`.
> 2. Read workflows with `found.workflow(path)` (parsed once per run) and choose them with `found.matching(globs)`
>    (`!` excludes). `found.paths` is every workflow file, sorted; `found.checkout` is the checkout root;
>    `found.variables` is the spec's resolved `variables`. `found.parsed` is a cache, not API.
> 3. Number every `Job` with `next(found.counter)`, so `--list` and `-j 1` keep discovery order.
> 4. Return `Lane`s whose names are unique across the spec: `discover()` refuses a collision with another lane or a
>    group (`:1215-1216`).
> 5. A strategy may wrap another: call `inner.discover(found)` and edit the `Lane`s it returns.
> 6. Raise `UsageError` for a workflow shape you cannot read, naming the workflow, the job and the step.
> 7. The engine applies `opt_in`, `variants` and `lane_settings` after every strategy has run, so they work on a custom
>    strategy's lanes too.

---

## 6. Safety: deploy's live services

### 6.1 The hazard

The hazard is in § 3.3's problem. In short: deploy's `pytest tests/` (ci.yml `:474`) contacts whatever answers on
localhost:8100, :8201 and :8050, because its fixtures skip only when nothing does (`tests/conftest.py:201-210`). One
of its modules POSTs training requests to canopy. The naive spec puts that lane in `all`, and `--clean-env` strips the
user's own URL overrides (survey § 1, G8). It was observed on 2026-11-15: a local run's first POST to a live canopy got
HTTP 401, and authentication was all that stopped a training run (session memory
`reference_deploy_pytest_drives_live_local_services.md`).

### 6.2 How the design rules it out: four properties

1. **The `tests` lane is hermetic, as CI's runner is.**
   - It is the only lane in deploy's `all` that runs `tests/`, and it runs with the three service URLs at
     `http://127.0.0.1:9`.
   - `LaneSettings.env` is applied after every other source: the user's shell, `--clean-env`'s removals, and the
     workflow's, job's and step's `env:` blocks (§ 3.3, a). A user who exports
     `JUNIPER_TEST_CANOPY_URL=http://localhost:8050` gets the hermetic value anyway, and `--clean-env` cannot remove it.
   - Every `require_*` fixture's health GET is then refused, and the fixture skips, exactly as on CI's runner, where
     nothing listens (ci.yml `:411-415`).
2. **The hermetic address is checked.** The preflight's `port_closed(9)` refuses the `tests` lane if anything accepts
   a connection on 127.0.0.1:9, so that address can never quietly be a live one.
3. **Only a named-only lane keeps the live defaults.** `tests-live` is a variant, and every variant is named only.
   - No group selects it: not `all`, not `optional`, and not a spec group.
   - `--changed` never selects an optional lane, and `--failed` skips a named-only one with a note.
   - It runs only when the user types `tests-live`, an alias of it, or `tests-live:<path>`.
4. **Narrowing a live module stays hermetic.** `python3 util/run_tests.py tests/test_full_stack.py` narrows `tests`,
   the gating lane that holds the file (`lane_files()` uses gating lanes only, `:1272`). The lane's settings apply to
   the narrowed job, so the module skips.

So by default, which here means deploy's shipped spec on 0.11.0:

- no selection that names no live lane can reach :8050;
- no environment variable can re-point one that does;
- a 0.10.x engine cannot run the spec at all, because the version guard exits 3 (§ 4.1).

### 6.3 The engine's tests that prove it (`dp` shape)

The fake pytest stub (`FAKE_DIAL`, a new opt-in key) does what the conftest fixture does: it reads
`JUNIPER_TEST_CANOPY_URL` and attempts a TCP connection to its host and port. The test owns a listening socket on
127.0.0.1 at an ephemeral port, the "live canopy", and sets the user's `JUNIPER_TEST_CANOPY_URL` to point at it.

- `python3 util/run_tests.py` (`all`), `all optional`, `optional`, `--clean-env all` and `tests/test_x.py` (a narrowed
  `tests`): the listener accepts **zero** connections, and the stub records a refused connection.
- `tests-live`: the listener accepts at least one connection.
- After a failed `tests-live` run, `--failed` does not select `tests-live`, and its note says so.
- `group_lanes(group)` leaves `tests-live` out for every group of the spec.
- `--list` with no selector, and `--list all optional`, do not list `tests-live`. `--list tests-live` lists it, with
  its `named only` reason.
- `port_closed`: with the spec's hermetic port pointed at a second listening socket, the `tests` lane is REFUSED, and a
  run exits 3 without starting the stub.

`util/ad-hoc/2026-11-26_run_tests_engine_mutation_check.py` gains the mutants these must kill:

- `named_only` dropped from `group_lanes()`;
- the settings env applied before the user's environment;
- `--failed` re-selecting a named-only lane;
- `port_closed` reading a timeout as closed.

### 6.4 deploy's own tests (`tests/test_run_tests.py`)

These pin the spec:

- `SERVICES` equals `tests/constants.py`'s `ENV_*_URL` / `DEFAULT_*_URL` pairs, so a fourth service URL added to
  conftest without the spec fails deploy's own CI;
- `rt.discover()` gives the `tests` lane settings that set every one of those variables to an address on a closed
  port;
- `tests-live` is named only, and its paths are publish-image.yml's `LIVE_MODULES`.

### 6.5 What this does not cover

- **A bare `pytest tests/`** bypasses the runner and still drives a live stack. Making deploy's live modules opt-in in
  `tests/conftest.py` itself would close that route. That is a deploy change outside this design (Q12).
- **A test that reaches a service by some route other than the three URLs.** On a green `main` such a test either
  skips or mocks: CI's runner has no stack, so a test that really contacted one would fail there.
  `tests/test_script_regressions.py` is the pattern: its own mock server on an ephemeral port, and a stub `docker`
  (`:54`, `:67-91`).

---

## 7. Backward compatibility: the proof

### 7.1 What "identical" means

R1 holds for every repo on a 0.10.x spec when 0.11.0 is built:

- juniper-ml, juniper-recurrence, juniper-data-client, juniper-cascor-client and juniper-cascor-worker;
- juniper-data, juniper-harcot and juniper-cascor, if their 0.10.1 conversions have landed by then.

For each of them, the `--help`, `--list` and `--dry-run` output of the 0.10.1 engine and of the 0.11.0 candidate is
byte-identical, case by case.

### 7.2 The equivalence procedure (`util/ad-hoc/2026-11-26_run_tests_engine_equivalence.py`)

For each repo R, into the session's own gitignored `tmp/` (never the system temp directory):

```bash
E=util/ad-hoc/2026-11-26_run_tests_engine_equivalence.py
python3 $E export  --repo R --dest tmp/eq-0.11.0/R                                   # R's origin/main, fetched first
python3 $E capture --runner tmp/eq-0.11.0/R/util/run_tests.py --checkout tmp/eq-0.11.0/R \
                   --cases tmp/eq-0.11.0/cases_R.txt --out tmp/eq-0.11.0/R-0.10.1 \
                   --pythonpath <a tree holding juniper-ci-tools 0.10.1>/juniper-ci-tools
python3 $E capture --runner tmp/eq-0.11.0/R/util/run_tests.py --checkout tmp/eq-0.11.0/R \
                   --cases tmp/eq-0.11.0/cases_R.txt --out tmp/eq-0.11.0/R-0.11.0 \
                   --pythonpath <the 0.11.0 worktree>/juniper-ci-tools
python3 $E compare tmp/eq-0.11.0/R-0.10.1 tmp/eq-0.11.0/R-0.11.0                     # must print IDENTICAL for every case and exit 0
```

- **Why the two captures differ only by the engine.** The engine removes `PYTHONPATH` from its children, so both
  captures' preflight probes run in the same interpreter. Nothing else varies.
- **The cases.** They extend the 0.10.0 lists (`cases_dc.txt` and `cases_rec.txt`, kept in the juniper-ml primary's
  `tmp/run-tests-engine--agile-purring-pixel/`, per the 11-27 handoff):
  - `--help`, `--list`, and `--list all optional`;
  - `--dry-run all`, `--dry-run all optional`, and `--dry-run <lane>` for every lane;
  - `--dry-run --clean-env all`, and `--dry-run --no-coverage <lane>`;
  - one path selector, one `::node`, one glob and one `-k`;
  - an unknown selector.

  A `<lane>:<path>` case is left out of the identity set, because it is an error on 0.10.1 by design (§ 3.8).
- **juniper-ml itself.** Its thin script loads the engine by path (`util/run_tests.py:50-64`), so its two captures run
  two exports of juniper-ml: `main` at 0.10.1, and the 0.11.0 branch (`export --ref`).
- **When.** The proof runs on every engine PR (S1-S7 in § 8.2), and once more on the release-train proposal's merge
  commit.

### 7.3 The engine suite and the mutation check

- Every one of the 0.10.1 suite's test functions passes unmodified against 0.11.0: 93 at 0.10.0, plus 0.10.1's. Only
  the fixtures grow (§ 3, intro).
- Each feature's new tests are listed in its § 3 subsection.
- `util/ad-hoc/2026-11-26_run_tests_engine_mutation_check.py` (41 of 41 mutants killed at 0.10.0, per the 11-27
  handoff) gains the mutants § 3.1 and § 6.3 name, and every mutant must be killed.

### 7.4 Before the `pypi` gate

The TestPyPI wheel goes into an overlay venv (`--system-site-packages`; the 11-29 handoff notes that no conda
environment holds ci-tools 0.10.0). Each 0.10.x repo's runner suite and its `--dry-run all` then run against it.

Under § 9's option B this is mandatory, not a courtesy: those repos' CI installs 0.11.x the moment PyPI serves it. A
library release can redden the CI of every consumer that installs the newest version: juniper-observability 0.4.3 would
have failed canopy's CI, and canopy#847 had to land first (session memory
`reference_library_release_breaks_consumer_ci_that_installs_newest.md`). So the check comes before the gate, not after
it.

---

## 8. Release and rollout

### 8.1 One release

Ship everything as one MINOR, 0.11.0:

- **Each release costs approvals.** Every release needs the Overtoad's Release cut and `pypi` approval. The proposal's
  § 4.4: "Batching engine features per release keeps that to a few."
- **Each MINOR costs consumers.** Every adopter moves its pin once per MINOR (§ 9).
- **There is nothing to split for.** Two MINORs, one for canopy (G3, G7, G23) and one for deploy (G8), would double
  both costs and buy nothing, because neither half blocks the other's PRs.
- **G22 can be dropped.** It is independent; if it is not ready by S9, it is dropped from 0.11.0, which defers it to
  the next minor, since a new behavior cannot ship in a patch (Q2).

### 8.2 The roadmap

Each step is one work unit with its own verification.

| Step | What | Verified by | Needs |
|---|---|---|---|
| S0 | 0.10.1 released, and juniper-data, juniper-harcot and juniper-cascor converted on it (in flight) | its own proof | the Overtoad (in flight) |
| S1 | API scaffolding (G21): `KW_ONLY` markers, public `Discovery` and `LaneStrategy`, `ENGINE_VERSION` in `__all__`, the exact-`__all__` test | engine suite; equivalence (no behavior change at all) | merge approval |
| S2 | Environment and values: `unset_env` (G6); `variables`, `dockerfile_arg`, `workflow_env`, local labels (G5b) | suite (`wk`); equivalence | merge approval |
| S3 | Exit rules and the report map: G3, G7 | suite (`cp`, `cs`); equivalence; canopy dry-run trial | merge approval |
| S4 | Lane settings, variants, named only, checks (G8); timeouts (G15) | suite (`dp`, § 6.3); equivalence; deploy dry-run trial | merge approval |
| S5 | Siblings (G4) | suite (`hc`); equivalence; harcot dry-run | merge approval |
| S6 | Selection: G13, G14, G23 | suite; equivalence | merge approval |
| S7 | UNREADABLE lanes (G22), optional | suite; equivalence | merge approval |
| S8 | The mutation check re-run; canopy's and deploy's § 4 specs tried against their `origin/main` | `util/ad-hoc/2026-11-26_run_tests_engine_mutation_check.py`; `util/ad-hoc/2026-11-29_run_tests_engine_gap_survey_probe.py` | none |
| S9 | The release-train proposal `release/juniper-ci-tools-v0.11.0` (`util/release_train/propose.py --execute`: `pyproject.toml`, `_version.py`, CHANGELOG), plus the fix-up `util/ad-hoc/2026-11-26_widen_ci_tools_pin_ceilings.py --old 0.11.0 --new 0.12.0 --write` (juniper-ml's 14 pins in 10 workflows and its recipe line) | ci.yml, including `test_ml_own_workflow_pins_admit_current` (`tests/test_env_drift_check_drift.py:144`); equivalence on the merge commit | merge approval |
| S10 | Notes archive: `notes/releases/RELEASE_NOTES_juniper-ci-tools_v0.11.0.md` (`util/release_train/ceremony.py --dry-run`, `util/ad-hoc/2026-09-12_ceremony_notes_preview.py`, `util/release_train/archive_guard.py`) | `archive_guard.py` OK | merge approval |
| S11 | The Release; TestPyPI; § 7.4; the `pypi` gate; the published-wheel check | `publish-ci-tools.yml`; a 0.11.0 copy of `util/ad-hoc/2026-11-28_verify_ci_tools_0_10_0_published_wheel.py` | the Overtoad: the Release cut and the `pypi` gate |
| S12 | The pin PRs, per § 9's ruling (under option B they can land before S11) | each repo's CI | merge approvals |
| S13 | canopy's conversion (§ 4.1-4.4), pinned `>=0.11.0,<0.12.0` | its CI; its runner suite; a local `all` | merge approval |
| S14 | deploy's conversion (§ 4.5-4.7) | its CI; § 6.4's tests | merge approval |
| S15 | Later, each when its maintainers want it: cascor (`unset_env`, the kept JUnit check, the exclusion glob, timeouts, `<lane>:<path>` in its epilog), the worker (`variables`), harcot (`siblings`); each raises its floor to 0.11.0 in that PR | each repo's CI | merge approvals |

S1-S7 can be grouped into four PRs: S1+S2, S3, S4+S5 and S6+S7 (Q1). Each engine PR:

- adds its own CHANGELOG `[Unreleased]` lines;
- carries its own equivalence proof;
- probes the Sequence Safety screens before upload with `util/ad-hoc/2026-11-26_probe_sequence_safety_screens.py`.

### 8.3 The Release, as 0.10.0 was cut

The 11-27 handoff records 0.10.0's sequence, and 0.11.0 repeats it:

1. **The engine PRs merge.**
2. **The train's proposal (S9).** `propose.py` does not widen juniper-ml's own ci-tools pins, so the proposal's first
   CI run fails `test_ml_own_workflow_pins_admit_current` until the widen fix-up lands in the same PR, as #2684's
   fix-up `ed8a3271` did. The widen script is replay-proven, and on `main` today it finds 14 + 1 pins for
   `--old 0.11.0 --new 0.12.0`.
3. **The notes archive PR (S10).** `ceremony.py --execute` performs every action the ceremony plans
   (`util/release_train/ceremony.py:88`), and 0.10.0's plan was "this exact PR, then the Release" (the 11-27 handoff).
   So only `--dry-run` is used here, with the notes preview for the body.
4. **The Overtoad's Release:**

   ```bash
   gh release create juniper-ci-tools-v0.11.0 --repo pcalnon/juniper-ml --target <the proposal's merge commit> \
       --title "juniper-ci-tools v0.11.0" --notes-file tmp/RELEASE_NOTES_juniper-ci-tools_v0.11.0.md --latest=false
   ```

   It fires `publish-ci-tools.yml` (`release: published`, tag prefix `juniper-ci-tools-v`: `:68`, `:78`): build,
   TestPyPI, an install check, then the `pypi` environment gate, which the Overtoad approves. A waiting gate can expire
   at day 30, so a handover states both dates.
5. **Then verify the published wheel, not a checkout.**

The meta-package needs no co-change: its `[tools]` extra pins `juniper-ci-tools>=0.1.0` with no ceiling
(`pyproject.toml:94`).

### 8.4 Order: canopy, then deploy

canopy goes first, for three reasons:

- it has no faithful workaround on 0.10.x (survey § 4: "required, there is no faithful workaround");
- its conversion exercises G3, G7 and G23 against a required gate;
- deploy's conversion carries § 6's hazard, so it is better landed after 0.11.0's reading changes have been through
  one real conversion.

deploy also depends on 0.10.1's G9 and G10. The proposal's § 4.3, step 5, already orders canopy sixth and deploy
seventh.

---

## 9. The pin question, for the Overtoad

### 9.1 The facts that decide it

1. **Adopters pin `>=0.11.0,<0.12.0`** (§ 1.2).
2. **Every converted sibling's runner suite asserts that the installed engine lies inside its `ENGINE_REQUIREMENT`.**
   The test is `test_the_installed_engine_is_in_the_specs_range`, at:
   - juniper-recurrence `tests/test_run_tests.py:201`;
   - juniper-data-client `:209-213`;
   - juniper-cascor-client `:227-231`;
   - juniper-cascor-worker `:218-222`.
3. **One environment holds one juniper-ci-tools, and the ecosystem shares environments.** The client libraries and
   deploy have no environment of their own (`Juniper/CLAUDE.md`, Conda Environments), and the survey ran deploy and the
   worker in `JuniperCascor1` (findings, header).
4. **A 0.11.0 spec cannot run on a 0.10.x engine.** § 4.1's guard turns that into exit 3.
5. **The release train proposes only from `main`** (`util/release_train/propose.py:2281`; `execute_proposal()`'s
   docstring, `:2162-2164`). A 0.10.2 cut after `main` reaches 0.11.x would need a hand-built maintenance branch.
6. **juniper-ml widens under every option.** Its 14 workflow pins and its recipe line (`>=0.9.0,<0.11.0`) must widen in
   the 0.11.0 proposal PR (S9). It loads the engine by path, so it always runs `main`'s engine.
7. **No lockfile moved in the repos checked.** juniper-cascor-worker's and juniper-cascor-client's `requirements.lock`
   each have no line naming ci-tools, so their pin edits touch no lock. But a `pyproject.toml` edit still triggers
   the lockfile bots in juniper-cascor-worker, juniper-data and juniper-cascor, and their commit must be read before
   merging (the 11-29 handoff).
8. **CI runs the engine in a converted repo only through its runner suite.** Every lane CI runs, it runs with pytest
   directly. So a 0.11.0 regression can redden only that one suite, though in a required job:
   - data-client's `unit-tests` collects it with the rest of `tests/` (its `docs/REFERENCE.md:1145`), and cascor-client's
     and the worker's `unit-tests` jobs share that shape (`pytest tests/`: their ci.yml `:271-272` and `:330-331`);
   - recurrence's is the required `Local test runner suite` (the proposal's § 5, ruling 3).

### 9.2 The engine pins, per repo

| Repo (`origin/main`) | Pin | Carriers | Lines |
|---|---|---|---|
| juniper-ml (`8e27da33`) | the in-repo engine; 14 workflow pins `>=0.9.0,<0.11.0` and one recipe line | `util/ad-hoc/2026-11-26_widen_ci_tools_pin_ceilings.py` finds 14 + 1 | 15, under every option (S9) |
| juniper-recurrence (`1c80acf6`) | `>=0.10.0,<0.11.0` | `ci-tooling.yml:66`; `util/run_tests.py:52`; `README.md:283`; and the two unittest-lane screen pins `main-verify.yml:139` and `sequence-safety.yml:122` (`>=0.9.0,<0.11.0`, widened by its conversion for exactly this reason: the 11-28 handoff, `:54-57`) | 5, in 5 files |
| juniper-data-client (`ab58d6b7`) | `>=0.10.0,<0.11.0` | `pyproject.toml:52`; `util/run_tests.py:50`; ci.yml `:301`, `:622`; `docs/REFERENCE.md:1087` | 5, in 4 files |
| juniper-cascor-client (`b947e9e5`) | `>=0.10.0,<0.11.0` | `pyproject.toml:56`; `util/run_tests.py:53`; ci.yml `:308`, `:556`; `docs/REFERENCE.md:989` | 5, in 4 files |
| juniper-cascor-worker (`c10169a0`) | `>=0.10.0,<0.11.0` | `pyproject.toml:88`; `util/run_tests.py:57`; ci.yml `:370`, `:623`; `docs/REFERENCE.md:508`, `:673`, `:763` | 7, in 4 files |
| juniper-data, juniper-harcot, juniper-cascor | none yet: their 0.10.1 conversion PRs write it | survey § 3 lists the lines each moves | set in each conversion |

The other `<0.10.0` pins in these repos (docs jobs, screens) are not engine pins, and stay as they are under every
option. They already exclude 0.10.x, so whatever they do with a 0.10.x engine, they do with a 0.11.x one.

### 9.3 The options

- **A. Move now.** At the release, every converted repo pins `>=0.11.0,<0.12.0`, one PR each.
- **B. Widen now, raise later (recommended).**
  - Every converted repo keeps its floor and widens its ceiling: `>=0.10.0,<0.12.0`.
  - juniper-data, juniper-harcot and juniper-cascor write `>=0.10.1,<0.12.0` in their 0.10.1 conversion PRs, so they
    need no PR later.
  - A repo raises its floor to 0.11.0 in the PR whose spec first uses a 0.11.0 field (S15).
  - canopy and deploy pin `>=0.11.0,<0.12.0`.
- **C. Later.** No PR now. Each repo moves to `>=0.11.0,<0.12.0` when it first needs a 0.11.0 feature, and stays on the
  0.10.x line until then.

| | A: move now | B: widen now | C: later |
|---|---|---|---|
| PRs for the four converted siblings | 4, after PyPI serves 0.11.0 (a floor at an unpublished version resolves nothing) | 4, any time, the Release included (a ceiling that admits an unpublished version breaks nothing) | 0 now, 4 eventually |
| juniper-data, juniper-harcot, juniper-cascor | 3 more PRs after their 0.10.1 conversions, or the conversions wait | none: one pin, written in the conversion | 0 now, 3 eventually |
| juniper-ml | the S9 widening (every option) | the same | the same |
| Lines per PR | recurrence 5, data-client 5, cascor-client 5, worker 7 | the same lines | none now |
| One environment, a 0.11.0 adopter and a 0.10.x repo | works: one line | works: both admit 0.11.x | **breaks** (see below) |
| A fix released as 0.11.x reaches | every repo | every repo, through `pip install -U` and CI, which installs the newest admitted | only the adopters; a fix the others need is a 0.10.x backport, which the train cannot propose (fact 5) |
| Engine lines to support | one | one | two |
| Where a 0.11.0 regression shows | each repo's bump PR (its CI is the test) | every widened repo's runner suite at publish (fact 8: that suite only), and caught before the gate by § 7.4 | nowhere for the 0.10.x repos |
| Floors | all at 0.11.0 | 0.10.x until a repo uses a 0.11.0 field | 0.10.x |

How C breaks a shared environment:

- the environment holds one engine (fact 3);
- once it holds 0.11.x, the 0.10.x repo's runner suite fails fact 2's test, and its preflight WARNs about its own pin;
- reinstalling that repo's extra downgrades the environment, and canopy's and deploy's runners then exit 3 (fact 4).

### 9.4 Recommendation

Choose **B**. It gives what A gives:

- one supported engine line;
- every 0.11.x fix reaching every repo;
- no environment in which a 0.11.0 adopter and a 0.10.x repo fight.

It does that at the same four-PR cost, and it saves A's three follow-ups, because juniper-data, juniper-harcot and
juniper-cascor write the widened ceiling once, in conversion PRs they are opening anyway. Its PRs can land before the
Release, which follows the "SemVer beats the consumer cap" order: widen the consumer's ceiling first, raise a floor
only when the consumer needs the feature, and only after the wheel is on PyPI.

B is also consistent with that ruling's substance. 0.11.0 is numbered for what it changes, and a widened 0.10.x spec
claims only what § 7's proof establishes: that it runs unchanged on 0.11.x.

B's one real cost is exposure. At publish, every widened repo's CI starts running 0.11.0's engine, but only inside its
runner suite (fact 8). § 7.4 exists to catch that before the gate.

C saves PRs today, but pays for them three ways:

- with shared-environment failures of a kind the rollout has already hit (the unittest-lane trap in
  juniper-recurrence: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-28_run-tests-rollout-conversions-open-held-on-ci-tools-0-10-0-release.md:54-57`);
- with a second engine line;
- with backports that have no train path.

**The Overtoad chooses one:**

- **A.** Move every converted repo to `>=0.11.0,<0.12.0` after publish: 7 PRs.
- **B.** Widen every ceiling to `<0.12.0` now, and raise floors when a repo first uses a 0.11.0 field: 4 PRs, plus
  `<0.12.0` in the three 0.10.1 conversions. Recommended.
- **C.** Leave the 0.10.x repos alone until they need 0.11.0: 0 PRs now, and two engine lines.

**Ruled 2026-11-30: B** (the Overtoad, in an AskUserQuestion answered by 09:44:19Z). The three 0.10.1
conversions write `>=0.10.1,<0.12.0`. The four converted siblings widen their ceilings to `<0.12.0`, one PR each,
before 0.11.0's Release. A floor rises to 0.11.0 only in the PR whose spec first uses a 0.11.0 field. The same
dialog merged this document as a proposal; the open questions in § 10 remain open.

---

## 10. Open questions, each with a recommended answer

| # | Question | Recommended answer |
|---|---|---|
| Q1 | S1-S7 as seven PRs, or four (S1+S2, S3, S4+S5, S6+S7)? | **Four.** Each keeps one theme, its own equivalence proof and its own CHANGELOG lines, and the merge approvals halve. |
| Q2 | G22 (UNREADABLE lanes) in 0.11.0? | **Yes, as the last PR, and droppable.** If it is not ready by S9 it goes in the next minor; it cannot ship in a patch. |
| Q3 | G23 (multi-directory lanes, found here) in 0.11.0? | **Yes.** canopy's file selectors need it (§ 3.10), and it changes nothing for a 0.10.x spec. |
| Q4 | canopy's `ui-tests`: in `all`, or opt-in? | **Opt-in.** It needs an extra and a browser that `[test]` does not install. The new check makes a missing browser a clear refusal when the lane is named. |
| Q5 | harcot's `contract-tests`: in `all` once siblings exist, or opt-in? | **Opt-in.** Its result depends on a second checkout's state: CI takes juniper-ml's `main`, and a local run takes whatever that checkout holds. |
| Q6 | The JUnit rule: CI's grep semantics (anywhere in the file), or the `<testsuite>` attributes? | **The attributes.** They agree with CI on every report pytest writes, and are stricter only where a test's own text contains the pattern (§ 3.1). |
| Q7 | A public protocol for custom preflight checks? | **No: built-ins only in 0.11.0.** Revisit at the third kind of check; a gitleaks-binary check for the five `security` lanes is the likely one. |
| Q8 | deploy's engine requirement: `requirements-test.txt` (the test-runner image gains `juniper-ci-tools` and `packaging`, which its CMD never imports), or a separate file the image does not install? | **`requirements-test.txt`.** It is the one place deploy keeps its test dependencies; G9 makes the preflight read it, and pip-audit already audits it (ci.yml `:669`). Name the image change in the PR. |
| Q9 | `--failed` after a failed named-only lane: re-run it, or skip it with a note? | **Skip it, with a note.** `--failed` is the command people run without reading; naming the lane again is one word. |
| Q10 | `tests-live`'s port checks: WARN, or refuse, when nothing answers? | **WARN.** A partial stack is legitimate: `tests-live:tests/test_data_service.py` needs only juniper-data. |
| Q11 | canopy's `util/run_tests.bash`: delete it, or keep a shim that `exec`s the runner? | **Delete it** (§ 4.3). |
| Q12 | Also make deploy's live modules opt-in in `tests/conftest.py`, so that a bare `pytest tests/` cannot drive a stack? | **Yes, as a separate deploy PR.** It is the one route § 6 does not close. |
| Q13 | Should `opt_in` be able to mark a discovered lane named only? | **Not in 0.11.0.** Only variants need it today. |

---

## 11. Risks

| Risk | Mitigation |
|---|---|
| The rc-capture grammar grows a reader per shape, and each one is new surface | Exact-shape recognition, refusal of everything else, a test per production, and mutants (§ 3.1) |
| 0.10.1 lands with different internals than § 1.5 assumes | Every reference names the function; § 3.1, § 3.4 and § 3.6 are revised before their PRs if needed |
| Under option B, a 0.11.0 regression reddens the widened repos' CI at publish | § 7.4 runs their runner suites against the TestPyPI wheel before the gate; fact 8 bounds the impact to that one suite |
| The Playwright check probes the wrong executable: recent Playwright headless runs may use a separate headless shell | S8's trial checks it against canopy's pinned `playwright>=1.45` (`pyproject.toml:266`); the check WARNs rather than refuses on any probe error |
| A port check misreads the port: a firewall that drops packets, or `localhost` resolving to IPv6 first | `create_connection` tries every address the name resolves to; a timeout reads as unknown (WARN), never as closed |
| The public API grows by 10 names | The exact-`__all__` test; keyword-only fields; built-in checks only (Q7) |
| deploy's safety rests on its spec | deploy's own tests pin the spec (§ 6.4); the engine's tests pin the mechanism (§ 6.3); bare pytest is named as uncovered (§ 6.5, Q12) |

**Cross-validation.** This is a high-stakes design, because it touches one other repo's safety and every repo's pins.
Before it is treated as ratified, an independent two-lane review should check it, per
`notes/JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md`. The review should cover
§ 3.1's grammar, § 6's properties and § 9's facts.

---

## 12. Evidence

- **The engine.** `juniper-ci-tools/juniper_ci_tools/run_tests.py`, read in full (2,874 lines, the 0.10.0 file), and
  `juniper-ci-tools/tests/test_run_tests.py` (2,049 lines, 93 tests).
- **The sibling files**, read at the `origin/main` shas in the header, through
  `util/ad-hoc/2026-11-25_run_tests_rollout_sibling_worktree.py show` after a `status` fetch. Its `show` subcommand
  does not fetch by itself.
- **The censuses** used `util/ad-hoc/2026-11-26_run_tests_ci_tools_census.py --grep` over every repo's workflows at
  `origin/main`, for each of:
  - the `juniper-ci-tools` pins;
  - `timeout-minutes`;
  - `repository:`;
  - `==…+…` pins;
  - pytest test paths.
- **The candidate specs** were read, not changed, in the juniper-ml primary's
  `tmp/run-tests-seven--vivid-giggling-locket/run-tests-gap-survey/specs/`: `juniper-canopy_run_tests.py`,
  `juniper-deploy_run_tests.py`, `juniper-cascor_run_tests.py`, `juniper-harcot_run_tests.py`,
  `juniper-cascor-worker_run_tests.py` and `juniper-data_run_tests.py`.
- **Nothing was run** that executes a test or contacts a service.

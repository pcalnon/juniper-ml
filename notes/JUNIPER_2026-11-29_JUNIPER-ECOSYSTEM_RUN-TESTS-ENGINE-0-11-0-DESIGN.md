# run_tests engine 0.11.0: what juniper-canopy and juniper-deploy need before they adopt the shared runner

**Project**: Juniper (ecosystem-wide). The engine is juniper-ml's `juniper-ci-tools/juniper_ci_tools/run_tests.py`, published as juniper-ci-tools
**Repository**: pcalnon/juniper-ml (the engine and this document). The consumers are every repo's thin `util/run_tests.py`
**Author**: Paul Calnon (authored via Claude Code)
**Document Type**: Design (nothing in it is built)
**Status**: Proposal, revised after rounds 1 and 2 of its independent review (§ 13). The pin question was RULED B by the Overtoad on 2026-11-30 (§ 9.4). All 13 of § 10's recommended answers were ACCEPTED the same day, on the condition that § 11's two-lane review runs before any code (§ 10). Round 3 of that review is planned. § 13.13 lists what awaits the Overtoad.
**Date**: 2026-11-29; revised 2026-11-30 (rounds 1 and 2)
**Measured at**:
- the engine: juniper-ci-tools 0.10.0 `run_tests.py`, sha256 `007a78b0…`, identical to juniper-ml `main` at `8e27da33`;
- each sibling's `origin/main`, fetched 2026-11-30 about 00:20Z: canopy `c3c05af8`, deploy `b4fc8b41`, cascor `5e3d9801`, harcot `dd3b0bd3`, cascor-worker `c10169a0`, recurrence `1c80acf6`, data-client `ab58d6b7`, cascor-client `b947e9e5`, data `f3f4a58d`;
- round 1's corrections (2026-11-30): the engine at 0.10.1 (`run_tests.py` sha256 `bf46d58c…`, juniper-ml `main` at `7765643b` and `5d8db105`), and each sibling's `main` at 12:21Z: canopy `16cba617`, deploy `74a80119`, cascor `2519ffb4`, harcot `dd3b0bd3`, cascor-worker `caca0615`, recurrence `f8536a1f`, data-client `65da1d52`, cascor-client `a6a182ff`, data `f3f4a58d`, plus juniper-data#555 at `10376691` and juniper-harcot#29 at `721acef8`.

Engine line numbers (`:NNN`) are 0.10.0's. 0.10.1 shifts them, so every engine reference names the function first.
- Round 1's and round 2's corrections cite 0.10.1's lines as `0.10.1 :NNNN`. The label also covers the bare lines
  that follow it inside the same parenthesis or table cell (`0.10.1 :2548, :2579`), and nothing beyond that.
- A line of `juniper-ci-tools/tests/test_run_tests.py` is 0.10.0's unless marked "on `main`".
- A sibling line they cite names its sha when it is not the header's first set.

Before round 2 some corrections left a 0.10.1 line bare after a labeled one, which the first rule above reads as
0.10.0's (Lane A-1 #4).

**Related**:
- the design-of-record this extends: `notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-EXTRACTION-PROPOSAL.md` (the proposal: § 4 the engine, `RepoSpec`, versions and rollout; § 5 the Overtoad's rulings);
- the evidence: `reports/2026-11-29_run-tests-engine-gap-survey/findings.txt` (the survey: § 1 the 22 gaps, § 2 the candidate specs, § 3 the pin census, § 4 the release plan);
- the rollout's state: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-29_run-tests-rollout-cascor-client-and-worker-landed-engine-0-10-1-next.md` (the 11-29 handoff);
- how 0.10.0 was released: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-27_run-tests-rollout-ci-tools-0-10-0-proposal-and-notes-landed-release-cut-next.md` (the 11-27 handoff).

---

## 1. What is decided, and why 0.11.0 is a MINOR

### 1.1 The decisions this document asks for

1. **The pin question** (§ 9; **ruled B on 2026-11-30**). This is the decision the document exists to frame. It was
   time-sensitive because juniper-data, juniper-harcot and juniper-cascor convert on 0.10.1, and each conversion PR
   writes a pin. As of 2026-11-30, juniper-data#555 and juniper-harcot#29 are open and each writes
   `juniper-ci-tools>=0.10.1,<0.12.0`. juniper-cascor's conversion is built but not yet opened or pushed. It sits in
   a local worktree (`worktrees/juniper-cascor--feat--run-tests-thin-spec--20261130-0444--2519ffb4`), whose
   `util/run_tests.py:74` writes the same range (round 2, Lane A-1 #7).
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
- changes no existing name, default, output or exit code for a spec written for 0.10.x (§ 2, § 7), apart from R1's
  three named exceptions: shapes 0.10.x reads differently from CI, which no workflow a 0.10.x spec reads holds (§ 2).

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
| G15 | `timeout-minutes`, for a spec that opts in (`workflow_timeouts`) | cascor | 3.7 |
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

The survey's § 4 defines 0.10.1. This design treats these behaviors as landed and refers to them by function. They
have landed on `main`: 0.10.1's GitHub Release was cut on 2026-11-30 (tag `juniper-ci-tools-v0.10.1`, `81f4e22e`,
whose `run_tests.py` equals `main`'s), TestPyPI has served it since 09:45:29Z, and at 12:30Z its publish run
(46393421667) was still waiting at the `pypi` gate, so PyPI's latest was 0.10.0.

- `exit_rule()` reads G1's init idiom: `rc=0`, `CMD || rc=$?`, report-only `if` blocks, `exit "${rc}"`. The
  uninitialized `CMD || rc=$?` stays refused, as `juniper-ci-tools/tests/test_run_tests.py:1018` pins (`:1167` on
  `main`).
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
  - **Three deliberate exceptions** (round 1, amended in round 2). Each is a shape that 0.10.x reads differently from
    CI, where 0.10.x can pass a step that CI fails.
    1. a `VAR=$?` capture whose command runs with errexit on is refused (B2). Errexit is on when the step's shell
       starts with it and no `set +e` (or `set +o errexit`, or a `+` flag group holding `e`) comes before the command
       (§ 3.1; amended in round 2, R2B-3);
    2. a capture that is not the line right after its command is refused (B7);
    3. a child killed by signal N meets every exit-code rule as 128+N, as bash reports it (B1). No 0.10.x step
       tolerates a code of 128 or more. A death that no rule accepts keeps 0.10.x's FAIL detail, `exit -N` (round 2,
       R2B-5).
  - **The census behind them.** Round 1's census, which round 2 rebuilt from the raw workflow trees with two other
    instruments, covered every rc-capturing step that a 0.10.x spec's lanes read, and those of juniper-data#555,
    juniper-harcot#29, juniper-cascor and juniper-canopy. It finds none of the three shapes, so no workflow a 0.10.x
    spec reads today is read differently (§ 3.1).
  - "A step a lane reads" is the census's scope, not "a step in a job that runs tests". juniper-ml's
    `docs-full-check.yml` job `full-validation` runs `python3 -m unittest` (`:139`, `:247`, `:264`, `:383`) and holds
    two `rc=$?` captures with no `set +e` (`:201`, `:319`), but no lane of any spec reads that workflow (Lane A-2;
    § 13.12 records what those captures do in CI).
  - The Overtoad has not yet ratified the exceptions, which postdate ruling B (§ 13.13).
- **R2, no new command-line option and no new built-in group.** Runner suites pin both, and they would fail the moment
  their environment held 0.11.0:
  - `test_every_option_is_documented` requires every option `build_parser()` lists to appear in the repo's docs section
    (juniper-data-client `tests/test_run_tests.py:256`; juniper-cascor-worker `:274`; juniper-cascor-client `:284`;
    juniper-recurrence `:242`; juniper-ml's own `tests/test_run_tests.py:144`);
  - `test_every_lane_and_group_is_documented_in_the_reference_and_the_help` does the same for every group in
    `SPEC.groups` (data-client `:261`; worker `:279`; cascor-client `:289`).
  - The two open conversions pin both, too: juniper-data#555 (`juniper_data/tests/unit/test_run_tests.py:373`,
    `:378`) and juniper-harcot#29 (`tests/test_run_tests.py:315`, and `:320`, whose test names the README).

  So five suites pin the option test and three on `main` pin both, plus the two open conversions. Before round 2 this
  rule named three suites, leaving out juniper-ml's own and the open conversions that R1's census includes (Lane A-2,
  Lane A-1 X10). The lines are the same at the header's shas and at round 1's.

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
- `discover()` therefore raises, and every canopy invocation but `--help` exits 2 (survey § 1, G3). `--help` exits 0,
  because `main()` parses the arguments (0.10.1 `:3016-3017`) before `_main()` calls `discover()` (0.10.1 `:3035`).
  On 0.10.1 this step is the only blocker. With its whole tail removed, from the tee through `exit $PYTEST_EXIT`
  (`:287-299`), `--list` exits 0. With only the tee and PIPESTATUS lines removed it still exits 2, because the nested
  block's `$PYTEST_EXIT` then needs a shell (`shell_need()` reads "shell expansion in '$PYTEST_EXIT'"). Before round 2
  this said the tee and PIPESTATUS lines alone (Lane A-1 #31).

Even a hand-built lane falls short. `Step.tolerated` (`:723`) is unconditional (`Engine.run_step()`, `:2215-2216`),
so `tolerated=(134,)` would pass a 134 that has failures, which CI does not. Nor would it see a real abort's 134. The
engine starts pytest without a shell (`subprocess.Popen(argv)`, 0.10.1 `:2548`; `rc = proc.wait()`, `:2579`), and
Python reports a child that SIGABRT killed as `-6`. bash reports the same death as 134, in `$?` and in
`${PIPESTATUS[0]}` alike (round 1 measured both, with a child that calls `os.abort()`; finding B1).

**API.** A spec declares nothing; `rt.job_lanes()` reads the step. The record gains one engine-populated field:

```python
@dataclasses.dataclass
class Step:
    ...                                              # the 0.10.x fields, unchanged and in order
    _: dataclasses.KW_ONLY
    tolerated_if_junit_clean: tuple[int, ...] = ()   # exit codes that pass only when the step's JUnit report is clean
```

**Engine change.**

- `exit_rule()` (internal) returns a subclass of the pair it returns today. The subclass compares equal to 0.10.x's
  `(commands, tolerated)` pair, and carries `tolerated_if_junit_clean` and the tee target as attributes. So the seven
  assertions that compare its result to a pair (`juniper-ci-tools/tests/test_run_tests.py:1164-1166`, `:1175`,
  `:1177-1179` on `main`) stay as they are (round 1, B11). It reads this grammar, and refuses anything else with the
  existing message (0.10.1's wording: "Write it in one of those shapes, or teach the engine this one."):

  ```
  step     := [VAR=0] [errexit-off] command [capture] block* final
  errexit-off := set +e | set +o errexit | set +FLAGS (FLAGS holding e)    a logical line of its own (round 2)
  command  := CMD                                  0.10.0: needs errexit off and the $? capture (round 1, B2)
            | CMD || VAR=$?                        0.10.1 (G1: with VAR=0 first): needs neither
            | CMD [2>&1] | tee [-a] FILE           0.11.0: needs errexit off, bash, and the PIPESTATUS capture
  capture  := VAR=$?                               0.10.0: refused after a tee, where it is tee's status
            | VAR=${PIPESTATUS[0]}                 0.11.0: the status of the pipeline's first command
                                                   either capture is the command's next line (round 1, B7)
  block    := if CODE; then exit 0; fi             0.10.0: exit N passes
            | if CODE; then fi                     0.10.1 (G1): a block that only reports (its echo lines dropped)
            | if CODE [&& [ -f FILE ]]; then       0.11.0: exit N passes only when the JUnit report FILE
                if JUNIT; then exit 0; fi                  shows no failure and no error
              fi
  CODE     := the [ "$VAR" -eq N ] forms exit_rule() already reads (:694)
  JUNIT    := grep -q 'failures="0"' FILE && grep -q 'errors="0"' FILE     (in either order)
  final    := exit "$VAR" | exit $VAR | exit "${VAR}"
  ```

  Quiet lines (`echo`, `printf`, `true`, `:`, a `mkdir` of a report directory, and any `set` the two rules below do
  not name) may stand anywhere except between the command and its capture.
- **Errexit off at a captured command (round 1, B2; amended in round 2).** A step that captures with `VAR=$?` or
  `VAR=${PIPESTATUS[0]}` must have errexit off when its command runs. The `CMD || VAR=$?` form needs nothing, because
  `||` exempts `CMD` from errexit.
  - **Why.** Without it, CI's own shell decides whether the capture runs at all. Round 1 measured both of GitHub's
    bash commands with a stand-in command that exits with a set code. Under `bash -e`, a `CMD` that exits 5 ends the
    step at 5 before `rc=$?` runs, where 0.10.x applies the workflow's tolerated 5. Under `-eo pipefail`, a
    `CMD 2>&1 | tee FILE` whose command exits 134 ends the step at 134 before the PIPESTATUS capture runs.
  - **The starting state comes from the step's shell.** `lane_from_job()` reads the step's effective `shell:`: the
    step's own, else the job's `defaults.run.shell`, else the workflow's. 0.10.1 reads none of them.
    - A shell that is unspecified, `bash` or `sh` starts with errexit on. GitHub's workflow syntax runs them as
      `bash -e {0}`, `bash --noprofile --norc -eo pipefail {0}` and `sh -e {0}` (the `shell` table, read 2026-11-30).
    - A custom shell (`bash -l {0}`, `bash {0}`) starts with errexit on only if its own flags hold `-e`.
  - **Turning it off.** The command must be preceded by a logical line of its own whose words, after any trailing
    comment, are `set` and flag words only.
    - The words may be `set +e`, `set +o errexit`, or a `+` flag group holding `e` (`set +eu`).
    - No later `set` may turn errexit back on before the capture: `-e`, `-o errexit`, or a `-` flag group holding `e`.
    - A `set +e` that is one segment of a longer line does not count. `( set +e )` changes only its subshell, and
      `echo x || set +e` never runs it. 0.10.1's `_quiet_line()` reads both as a quiet line with a `set +e` segment,
      so the check works on logical lines, not segments (round 2, R2B-4).
    - The grammar already admits no `if`, loop or function line before the command, so "top level" needs no rule of
      its own.
  - **PIPESTATUS needs bash.** Under `sh`, a `${PIPESTATUS[0]}` capture is refused, because POSIX `sh` has no
    PIPESTATUS. Round 2 measured dash, this host's `/bin/sh` as Ubuntu's, rejecting it as a bad substitution.
  - **What round 2 changed.** Before round 2 the rule demanded a literal `set +e`. That refused three shapes that CI
    and 0.10.1 read the same way, which round 2 measured under bash: a shell without `-e` (`bash -l`), `set +o errexit`,
    and `set +eu`. Each reaches the capture (R2B-3). Round 2 also found the real `set +e # comment` shape in
    recurrence's `sequence-safety.yml:150` at `f8536a1f`, a step no lane reads today, which is why a trailing comment
    is allowed (Lane A-2).
- **The capture is the command's next line (round 1, B7).** Apart from blank lines and comments, which run nothing,
  no line may stand between them. bash resets `$?` and `PIPESTATUS` after every command. Round 1 put an `echo`
  between a command that exited 3 and its `rc=$?`, and the step captured 0.
- **Where these two rules are checked.** `lane_from_job()` drops quiet lines, `set` among them, before it calls
  `exit_rule()` (`_IGNORED_COMMANDS`, 0.10.1 `:207`; the call, `:1210`). So `lane_from_job()` checks both rules on the
  step's raw logical lines first, with the step's effective shell. `exit_rule()` keeps its 0.10.x input, the lines
  with the quiet ones dropped, and its unit tests, which pass it lines without `set +e`, keep passing.
- **What engages the reader.** A capture line in any of its three forms engages it. A step with none of them keeps
  0.10.x's early return, so it is read exactly as 0.10.x read it.
- **Why a tee needs the PIPESTATUS capture.** A `| tee` with any other capture, or with none, stays refused. Without
  `pipefail`, a step's exit status is tee's, so `CMD | tee log` passes in CI when `CMD` fails. The engine reads the
  step's `shell:` only for errexit (above) and does not model `pipefail`. `${PIPESTATUS[0]}` is unambiguous; `$?`
  after a tee is not. It is unambiguous only once the capture line runs, and errexit off guarantees that under both of
  GitHub's bash commands.
- **Where the tee output goes.** The dropped tee target is recorded as the step's tee report. The engine already
  writes every step's output to its own log (`Engine.run_step()`, `:2155-2162`), and G7's report map (§ 3.2) maps the
  tee target to that log.
- **The report the block reads.** The block's FILE must be the step's `--junitxml` / `--junit-xml` target, after both
  are normalized against the step's cwd. Otherwise it is a usage error naming both paths.
- **Where the code goes.** `lane_from_job()` puts the block's code into `Step.tolerated_if_junit_clean`.
- **Planning.** `plan_job()` gives `Planned` (internal) the run-directory JUnit path, which `pytest_argv()` already
  computes (`:1871-1877`), and the step's codes.
- **Running.** `Engine.run_step()` changes in two places.
  - **The return code, as bash reports it (round 1, B1).** Before any rule, a negative `rc` (a child killed by signal
    N) is matched as 128+N, so a SIGABRT death meets the workflow's 134. This comes after the interrupt and TIMEOUT
    checks (0.10.1 `:2593-2596`), so a step that the timer killed stays TIMEOUT. The step's record keeps the raw `rc`
    (R6). It applies to `tolerated` too; no 0.10.x step tolerates a code of 128 or more (R1).
    - 128+N is used only to match a rule (round 2, R2B-5). A death that no rule accepts keeps 0.10.x's FAIL detail,
      `exit -N` (0.10.1 `:2604`), so a 0.10.x spec's details and summary.json are unchanged (R6), and § 7.5 compares
      them as IDENTICAL.
    - A death that a rule accepts, by `tolerated` or by the JUnit rule below, says "killed by SIG<NAME> (128+N in
      bash)" where a plain exit says "exit 128+N".
    - Before round 2 the detail of an unaccepted signal death was unspecified (R2B-5, Lane A-1 X8, Lane A-2 O5).
  - **One new branch,** after `rc in planned.tolerated` (`:2215`) and before FAIL. The JUnit report it reads is the
    one this attempt wrote: before a step with `tolerated_if_junit_clean` starts, the engine deletes its run-directory
    report. A re-run (`plan_job(..., suffix=".rerun")`, 0.10.1 `:3218`) renames only the log (0.10.1 `:2311`), and
    pytest writes the report to the same path (`pytest_argv()`, 0.10.1 `:2254-2260`). Without the delete, a re-run that dies before
    pytest writes its report would be judged on the first attempt's (round 1, B10). The branch's outcomes:
    - every `testsuite` element in the report has `failures="0"` and `errors="0"`: PASS, with the detail "exit 134,
      which the workflow accepts when the JUnit report shows no failure or error (0 failures, 0 errors in N tests)". A
      signal death reads "killed by SIGABRT (134 in bash)" where that detail says "exit 134". A `testsuite` element is
      the start tag `<testsuite` followed by a space or `>`. pytest 9 wraps its one `<testsuite>` in a
      `<testsuites name="pytest tests">` root, which carries neither attribute and is not one
      (`_pytest/junitxml.py:672-675` in pytest 9.0.3; round 1, B8);
    - the elements count no test (`tests="0"`) in a filtered run (a path, a node id or `-k`): NO-TESTS, as exit 5 is
      in a filtered run (0.10.1 `:2599-2600`), so `-k nomatch` stays NO-TESTS on a host that aborts at exit (round 1,
      B9);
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
- A `cp` shape whose ci.yml copies canopy's step. `PYTEST_STUB` (`:432-476`) gains three opt-in keys:
  - `FAKE_JUNIT_FAILURES` and `FAKE_JUNIT_ERRORS` write a report to the `--junitxml` target in pytest 9's shape, a
    `<testsuites name="pytest tests">` root around one `<testsuite>` (B8);
  - `FAKE_ABORT` makes the stub kill itself with `os.kill(os.getpid(), signal.SIGABRT)` after it writes its report
    (B1). The stub otherwise ends through `sys.exit(rc)` (`:466-475`), which is a normal exit with status 134, not the
    death a cleanup abort is.

  In the table, "SIGABRT" is that death. The cases:

  | Exit, report | Status and exit code |
  |---|---|
  | SIGABRT, clean report | PASS (exit 0), with `rule` in summary.json |
  | `sys.exit(134)`, clean report | PASS (exit 0) |
  | SIGABRT, `failures="2"` | FAIL (exit 1) |
  | SIGABRT, no report | FAIL |
  | SIGABRT, a clean report that counts 0 tests, under `-k nomatch` | NO-TESTS (exit 5) |
  | rc 1 with a clean report, then a re-run that dies by SIGABRT before it writes a report | FAIL |
  | SIGABRT, in the `dc` shape's integration step, which tolerates 5 only | FAIL, detail `exit -6`, as 0.10.1 (round 2, R2B-5) |
  | rc 1 | FAIL |
  | rc 0 | PASS, with no `rule` |

  The tee target never lands in the checkout: `assert_checkout_clean()` gains `reports/junit/pytest-unit.log`.
- Workflow-level refusals, read through `lane_from_job()`, where B2's and B7's rules are checked. Each is canopy's
  step with one change, and each exits 2:
  - its `set +e` removed;
  - its `set +e` replaced by `( set +e )`, and by `echo x || set +e` (round 2, R2B-4);
  - a `set -e` added after it;
  - an `echo` between the pytest pipeline and `PYTEST_EXIT=${PIPESTATUS[0]}`;
  - `shell: sh` added to the step (PIPESTATUS needs bash).
- Workflow-level acceptances (round 2, R2B-3). Each is canopy's step with one change, read as the unchanged step is:
  - its `set +e` replaced by `set +o errexit`, by `set +eu`, and by `set +e # a comment`;
  - its `set +e` removed and `shell: bash -l {0}` added, a shell that starts with errexit off.
- `util/ad-hoc/2026-11-26_run_tests_engine_mutation_check.py` gains eight mutants:
  - accept 134 unconditionally;
  - ignore `errors=`;
  - accept a block that names another file;
  - match the raw `rc`, with no 128+N reading;
  - accept a capture with no errexit off;
  - accept a `set +e` segment of any quiet line (round 2, R2B-4);
  - ignore the step's `shell:` (round 2);
  - keep the first attempt's report across a re-run.

**Compatibility.** Every shape added here was refused by 0.10.x: `shell_need()` refuses `|` and `>&`, and
`exit_rule()` refuses an unknown capture. So no workflow that a 0.10.x spec reads contains one, and the new reader
engages only on a line 0.10.x refused.

The two rules round 1 added (B2, B7) and the 128+N reading (B1) also reach 0.10.x's own shapes: they are R1's three
exceptions (§ 2). Round 1's census of every rc-capturing step that a lane reads at round 1's shas, the open
conversions included, found nothing they change. Round 2 rebuilt it from the raw trees, with two other instruments,
and found the same:
- each runs `set +e` first: data-client's and cascor-client's integration and scheduled steps, the worker's
  integration step, and canopy's unit step;
- or each uses the `||` form: juniper-data's slow-tests;
- no step has a line between its command and its capture;
- the only tolerated code of 128 or more is canopy's 134.

Every `run:` step involved has no `shell:` at step, job or workflow level, so it runs under `bash -e {0}`, and
reading `shell:` changes nothing for it (round 2's census of all 61 lane jobs found no `shell:` in any).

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

  `plan_job()` decides the first case. The second is known only at run time, so `Engine.run_job()` gains the branch:
  it skips a report reader when an earlier pytest step's record is NO-TESTS. Today `run_job()` goes on to the next
  step after a NO-TESTS record (0.10.1 `:2621`; round 1, B16).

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
- **checks:** the preflight checks requirements and package origins, and, for a lane of commands only, that its
  programs are on PATH (`preflight()`, `:1748-1795`; the PATH check, `:1754-1759`). None of these is a port or a
  browser check.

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
#     lane_settings: Mapping[str, LaneSettings] = {}      lane name or glob -> settings
#     variants: tuple[Variant, ...] = ()
```

The field is named `lane_settings`, not the survey's `lane_env`, for two reasons: the engine already has an internal
function `lane_env()` (`:1739`), and one record carries the env, the checks and the timeout together.

**Keys (round 1, B3; merged field by field since round 2, R2B-2).** A `lane_settings` key is a lane name or an
`fnmatch` glob.
- **A discovered lane merges every key that matches it, field by field.** The order is: the strategy's own
  `Lane.settings` first, then every matching glob in the mapping's order, then the lane's own name's key.
  - `env` is the union, and a later key wins for a variable two keys set;
  - `checks` are concatenated, an equal check kept once;
  - `timeout` is the last one set.
- **So a name key added for one field keeps everything a glob gave the lane.** Before round 2 a name key replaced the
  glob's settings. A later `{"*": HERMETIC, "tests": LaneSettings(timeout=1800)}` would then have stripped `tests` of
  its hermetic env and its check, and R4 refused neither key (R2B-2).
  - Only a key that re-points one of the variables can take a lane's hermetic value away, and § 6.4's pin catches
    that.
  - Because every matching glob contributes, no glob is ever silently shadowed by an earlier one (R2B-10).
- A variant never takes `lane_settings`; it has its own (b).
- R4 applies. A key is a usage error if it names or matches no lane, or if it names a variant ("set the variant's
  own `settings`"; R2B-10).
- The glob lets a spec deny by default. deploy gives every discovered lane the hermetic settings with `"*"` (§ 4.5),
  so a lane that a later workflow adds is hermetic from its first run. A key naming `tests` alone would leave such a
  lane out (§ 6.2).

- **(a) `LaneSettings.env` is applied last.** It goes on top of the user's environment, `--clean-env`'s removals, and
  the workflow's, job's and step's `env:` blocks. So neither the shell nor `--clean-env` can change it.
  - It may not name a variable the engine owns: `PYTHONPATH`, `PYTHONHOME`, `DISPLAY` and `WAYLAND_DISPLAY` (the four
    `ALWAYS_REMOVED` always removes, `:190`), `COVERAGE_FILE`, `TMPDIR`, `GIT_CEILING_DIRECTORIES`,
    `DBUS_SESSION_BUS_ADDRESS`, `PYTHONUNBUFFERED`, `PATH`. Naming one is a `ValueError`. (Before round 1 the list
    left out `DISPLAY` and `WAYLAND_DISPLAY`; Lane A #81.)
  - Nor may it name a variable that one of the spec's `EnvFlag`s sets (0.10.1 `:2016-2018`). The settings env would
    silently override the option's value; naming one is a `ValueError` too (round 2, Lane A-2 O6).
  - Its values are printed (R7).
- **(b) A `Variant` copies a discovered lane.** The base lane, `of`, must be a pytest lane with exactly one pytest
  step.
  - In that step, every positional argument that names an existing path under its cwd is dropped, and `paths` are
    appended after the step's remaining arguments.
  - Narrowing drops the same arguments (`pytest_argv()`, `:1884-1885`) but appends its targets later still, after `-k`
    and the passthrough arguments (`:1889`). pytest reads a path wherever it stands, as narrowing's end-of-argv targets
    already rely on. (Before round 1 this said the paths go "in place of the first one", as narrowing does; narrowing
    does not; Lane A #82.)
  - **A variant runs with coverage off, as a narrowed run does** (`plan_job()`, 0.10.1 `:2304`; round 2, R2B-8). Its
    coverage options are dropped with their values, and its coverage floor and gate are SKIPPED with the coverage
    gates' reason.
    - Running a lane's floor and gate on a subset of its tests fails on coverage, not on tests. In data-client, the
      unit lane's `--cov=juniper_data_client` (ci.yml `:269`) feeds `coverage report --fail-under` (`:283`) and
      `juniper-coverage-gap-map --enforce` (`:302`).
    - It also removes a hazard of appended paths (R2B-7). pytest-cov's `--cov` takes an optional value (`nargs='?'`),
      so a base step ending in a bare `--cov` would make it swallow the variant's first path as its source.
    - Round 1 had a variant keep coverage and skip the coverage options' values instead.
  - Another option that takes a path as a separate word (`--rootdir tests`) would lose its value, as it does under
    narrowing today. deploy's step, `pytest tests/ -v --tb=short`, has none.
  - Each of `paths` must exist; one that does not is a usage error, so a rename in `tests/` or in the workflow value
    fails loudly.
  - A variant is always optional and named only.
  - It inherits the base lane's requirements, installs and workflow env, but not the base lane's settings: it has its
    own.
  - It is not built from `Job.targets`, because selecting a lane by name clears its targets (`Picker.whole()`,
    `:1301-1304`).
- **(c) Checks**, run by the preflight for each selected lane:
  - **Where they run (round 1, Lane A #77; corrected in round 2).** `preflight()`'s per-lane `check()` has five
    exits at 0.10.1:
    - a lane of commands only, after its PATH check (0.10.1 `:2133`);
    - a lane with nothing to ask the interpreter (0.10.1 `:2141`);
    - a probe that cannot run (0.10.1 `:2149`);
    - a probe that ran but printed no JSON, such as an interpreter whose startup writes to stdout (0.10.1 `:2155`).
      0.10.1 then reports the lane `ok` with the note "preflight could not run (…); nothing was checked";
    - the end of the function (0.10.1 `:2175`).

    So the declared checks run after the existing verdict on every one of these exits. A lane's kind never skips
    them, and neither does a noisy interpreter. Before round 2 this named three early returns and missed `:2155`, so
    deploy's `port_closed(9)` would have been skipped under an `ok` (R2B-6, both Lane A lanes).
  - `port_open` and `port_closed` connect with a socket (`socket.create_connection`, one-second timeout), never with
    `ss`, because a missing `ss` reads every port free (survey § 1, G8; the observation rests on the survey and on
    session memory). The mechanism is the idiom's: `ss -ltn | grep -q :PORT` exits 1 when `ss` is absent, exactly as
    when nothing listens, which round 1 showed with a stand-in for an absent `ss`. A refused connection means closed,
    and a completed one means open. A timeout means unknown: `port_closed` WARNs, and `port_open` WARNs (or refuses
    with `refuse=True`).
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
| `discover()` | builds variants and applies `lane_settings` (names, then globs) after the strategies and `opt_in`, with R4's stale-key refusals |
| `group_lanes()` | leaves named-only lanes out of `optional` (`:1235-1236`); `all` and spec groups already leave optional lanes out |
| `lane_env()`, `plan_job()` | apply the settings env after the step's own env (`:1934-1936`), and to the preflight probe too |
| `preflight()` | runs the declared checks after the existing verdict, on every path out of its per-lane `check()` (c) |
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

- Validation: an unknown `lane_settings` name, a glob that matches no lane, and a key that names a variant; a variant
  `of` an unknown lane, or of a non-pytest lane; a variant path that does not exist; a name collision; an engine-owned
  env name, `DISPLAY` included; a settings env name that one of the spec's `EnvFlag`s sets.
- Keys (round 2): a name key with only a timeout keeps the `"*"` glob's env and checks; two matching globs both
  contribute; for a variable both set, the later key wins; a variant takes no `lane_settings`.
- Variants (round 2): a variant of a coverage-gated lane runs with coverage off, its floor and gate SKIPPED with the
  coverage gates' reason, and a base step ending in a bare `--cov` still collects every one of the variant's paths.
- Checks: `port_open` and `port_closed` against an ephemeral listening socket and an ephemeral closed one;
  `playwright_browser` with a fake interpreter, in the style of `test_the_preflight_refuses_a_lane_that_would_test_other_code`
  (`:1715-1734`), reporting a path that exists and one that does not. A declared check still runs on a command lane,
  on a lane with no requirements, and under an interpreter whose probe prints something other than JSON (round 2).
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
`TestResolveLogDir`: survey § 1, G6). The count of six rests on a 2026-09-22 measurement recorded in session memory
(`reference_cascor_log_dir_env_fails_six_tests.md`). Round 1 confirmed the anchors at `5e3d9801` but ran no test,
and two of the named tests set or delete the variable themselves (`:78`, `:83`). The engine passes the variable
through:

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

- `RepoSpec.workflow_timeouts: bool = False` (keyword-only; round 1, B5). Only a spec that sets it gets rule 3 below.
  - The rule must be opt-in because of cascor. Its 0.10.1 conversion pins `>=0.10.1,<0.12.0` under ruling B, and its
    performance-smoke step sets `timeout-minutes: 30` (scheduled-tests.yml `:301` at `2519ffb4`, as at `5e3d9801`).
  - Read for every spec, that line would plan the unchanged spec's step at 1800 seconds on 0.11.0 instead of 900. Its
    `--dry-run` header would gain the note below, and R1 would break for a repo § 7.1 includes.
- `Step.timeout_minutes: float | None` (keyword-only, populated by the engine for every spec; only a spec that sets
  `workflow_timeouts` uses it).
- `LaneSettings.timeout` (§ 3.3). For example, cascor sets
  `lane_settings={"long-running-tests": rt.LaneSettings(timeout=6 * 3600)}`, since that job sets none. That is
  GitHub's job default: "Default: 360" minutes (GitHub's workflow syntax, `jobs.<job_id>.timeout-minutes`, read
  2026-11-30).

**Engine change.**

- `lane_from_job()` reads the step's `timeout-minutes`, else the job's. Only a number counts; an expression is ignored.
  Only `job_lanes()` builds lanes through `lane_from_job()` (its one caller, 0.10.1 `:1429`), so a `step_lane()` or
  `unittest_lane()` lane keeps the default whatever its job sets (round 2, Lane A-2 O4).
- `plan_job()` sets each `Planned.timeout`, in this order of precedence:
  1. `--timeout`, when given (0 means none);
  2. else `LaneSettings.timeout`;
  3. else, when the spec sets `workflow_timeouts`, the larger of the default and `timeout-minutes` × 60;
  4. else the default, as in 0.10.x.

  `timeout-minutes` only ever raises the default. CI's limit is a ceiling, and a dev box may be slower, so lowering the
  default would add false TIMEOUTs.
- `Engine.run_step()` uses `planned.timeout`.
- `build_parser()` gives `--timeout` a sentinel default, so the engine can tell "not given" from 900. Its help text is
  unchanged (R2). summary.json's `options.timeout_s` (0.10.1 `:3255`) keeps recording the run's timeout, 900 when
  `--timeout` is not given (R6).

**Reporting.**

- The header's mode line gains `(30m00s for performance-smoke: its timeout-minutes)`, only when a selected step's
  timeout differs from the run's.
- summary.json: a step's `timeout_s` appears only when it differs from `options.timeout_s`.

**Tests.** In the `cs` shape:

- with `workflow_timeouts=True`, a step with `timeout-minutes: 30` is planned at 1800 seconds;
- without it, the same step is planned at 900 seconds, and the header and summary.json are unchanged;
- `--timeout`, when given, wins;
- the settings value wins over `timeout-minutes`;
- a lower `timeout-minutes` is ignored, and so is an expression.

**Compatibility.** G15 is opt-in. A spec that does not set `workflow_timeouts` plans every step's timeout as 0.10.x
does, and `LaneSettings.timeout` needs `lane_settings`. Before round 1 this paragraph said that no lane job of any
0.10.x repo sets `timeout-minutes`. That census left out cascor, which ruling B puts on a 0.10.x spec that admits
0.11.x (B5).

Round 1's census of `timeout-minutes` covered every repo's workflows at round 1's shas (corrected; Lane A #123). It
finds one in a job that runs pytest: cascor's performance-smoke step (scheduled-tests.yml `:301`, 30 minutes), which
is why the rule is opt-in. The rest are in jobs that run no pytest:
- `pr-budget-alarm.yml`'s 10-minute job, in every repo but juniper-harcot, which has no such workflow;
- juniper-ml ci.yml `:2894` at `5d8db105` (`:2886` at `8e27da33`), in `host-tooling-macos`;
- juniper-ml release-train.yml `:155`, `:384` and `:594` (30, 15 and 30 minutes);
- canopy's `juniper-data-schema-drift.yml:96` (20);
- juniper-data's `notify-consumers.yml:73` (10).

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
or a path under a gating lane's directory" (`:1410`; 0.10.1's wording is "src/tests/regression/test_x.py is not a
suite any lane runs"). And a change under `src/tests/regression/` does not select the lane for `--changed`. The
survey did not list this.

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
pytest steps finds, per step, one of:
- `tests/`;
- one test file, such as the security jobs' `tests/test_gitleaks_pr_scan.py` or recurrence's
  `tests/test_readouts_mlp.py`;
- `bench/`, in recurrence's `ci-recurrence-bench.yml`;
- `juniper-service-core/tests/`, in juniper-ml's `ci-service-core.yml`;
- no path at all: recurrence's working-directory lanes, juniper-ml's other package jobs and the scheduled
  slow-or-integration-tests jobs.

Before round 1 the list stopped at the first two and recurrence's no-path lanes (Lane A #141). juniper-ml's package
lanes declare `directory="juniper-{name}"`, which already contains their test directories, so their file scans are
unchanged.

### 3.11 G22 (optional): UNREADABLE lanes

**Problem.** Discovery is all or nothing. `_main()` calls `discover()` first (`:2647`), so one unreadable job disables
every lane, `--list` included. That has happened three times, in juniper-data (G1), juniper-harcot (G4) and
juniper-canopy (G3), and each time the cure was an engine release.

**API.** `discover(checkout, spec, *, unreadable: str = "raise")`:

- `"raise"`, the default, is 0.10.x's behavior, which every repo's runner suite relies on: data-client calls
  `discover()` directly (`tests/test_run_tests.py:113`, `:262`).
- `main()` passes `"lane"`.

**Engine change.** In `"lane"` mode, a `job_lanes()` job whose reading raises a `UsageError` becomes a lane with
`Lane.unreadable` set to the error text. The lane holds one placeholder job, which `plan_job()` plans UNAVAILABLE.
A lane with no job would break both guarantees below (round 1, B17). `group_lanes()` keeps a lane in `all` only when
it has jobs (0.10.1 `:1578`), so `all` would drop it and exit 0, and `resolve_selector()` refuses a jobless lane by
name ("the … lane is empty", 0.10.1 `:1712-1713`).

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
- **ci.yml `:237`, `:319` and `:890` move to the same range. This is required.**
  - `:237`, in the floor-drift step, reinstalls `juniper-ci-tools>=0.9.0,<0.10.0` after `.[test]` and before pytest
    (survey § 3, trap 1b). CI's runner suite would then import a 0.9.1 with no `run_tests` module.
  - Locally, `:237` is also a requirement of the `unit-tests` lane, because a left-out step's installs count
    (`lane_from_job()`, `:886-887`).
  - `:319` names the engine in a gate step's hint.
  - `:890` is in `dependency-docs` (`:852`). That job installs `.[test,juniper-data,juniper-cascor,observability]`
    (`:879`) and then the 0.9.x engine, so the runner suite's rule below requires the move. Before round 1 this
    section called `:890` a consistency move (B15). The lines are the same at `c3c05af8` and `16cba617`.

  Moving `:1027`, and `CI_TOOLS_PIN` in main-verify.yml `:97` and sequence-safety.yml `:96`, is for consistency only.
- **The runner suite** goes in `src/tests/unit/test_run_tests.py`, collected by `unit-tests`. That lane's selector is
  negative, so an unmarked test is selected (canopy's own comment, ci.yml `:271-273`). It holds canopy's real-workflow
  and docs tests, as data-client's does, including "no job that installs the `[test]` extra installs another engine".
  canopy's version matches the `test` extra among others (`.[test,`), because every canopy install of the `[test]`
  extra names several extras (ci.yml `:210`, `:415`, `:482`, `:879`). Only `security-scan.yml:27` installs a single
  extra, `.[dev]`; before round 2 this sentence said every canopy install names several (Lane A-1 #91).
  data-client's matches the literal `.[test]` (its `tests/test_run_tests.py:224`), so a verbatim port would
  check no canopy job (B15).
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
    pyproject=False,  # pyproject.toml holds only [tool.pytest.ini_options] (:1-28): no [project] table
    opt_in={"gitleaks": GITLEAKS_WHY},
    docs="docs/REFERENCE.md, 'Running Tests Locally'",
    description=_DESCRIPTION,
    epilog=_EPILOG,
    lane_settings={
        # Every discovered lane, not `tests` alone: a job a later workflow adds is hermetic from its first run (§ 6.2).
        "*": rt.LaneSettings(
            env=HERMETIC,
            checks=(rt.port_closed(REFUSED_PORT, host=REFUSED_HOST, why="every lane's service URLs point here"),),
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

`LIVE_MODULES` is publish-image.yml's workflow `env:` value (`:82-92`), the five modules of the published live suite.
Four of them dial a service URL. The fifth, `tests/test_availability.py`, dials only `http://localhost:1` (`:38`), and
its own comment says it always passes, "regardless of whether Docker services are running" (`:20`). Before round 2
this sentence called all five modules that talk to live services, against § 6.5 (Lane A-2).

**S13a's opt-in (round 2, R2B-1).** Once Q12's PR lands (S13a, § 8.2), the live modules run only with its opt-in set.
So `tests-live`'s `settings` also set that variable in `env`, and the `"*"` settings do not, which leaves every other
lane skipping them, as CI's `tests` job does. The variable's name is S13a's to choose.
deploy's `tests/test_live_suite_wiring.py` keeps that list equal to `Dockerfile.test`'s CMD (publish-image.yml
`:84-86`). So `tests-live` runs the tests the published test-runner image runs, `pytest <the five> -v --tb=short`
(`Dockerfile.test:93-99`). The engine puts the five after `-v --tb=short` (§ 3.3, b), and pytest reads both orders
the same way.

**Assigned to S4 (round 1, B13).** Two gaps remain in `tests-live` as written above.
- Its `port_open` checks probe the defaults, not the URLs the tests will use. With
  `JUNIPER_TEST_CANOPY_URL=http://localhost:18050` exported for the stack the user owns, the preflight reports on
  :8050, which may be another session's stack.
- `tests-live --clean-env` strips the user's URLs and keys (`CLEAN_ENV_PREFIXES` holds `JUNIPER_`, 0.10.1 `:196`). That
  silently re-points the named live lane at the default ports.

S4 must close both. The checks read each URL as the lane's environment will hold it, and fall back to the default.
`--clean-env` must not re-point `tests-live`: either the combination is refused, or the lane keeps its
`JUNIPER_TEST_*` variables across `--clean-env`. S4 chooses which, and § 6.3 gains the test.

`JUNIPER_TEST_INTERNAL_DATA_URL` (`constants.py:37`) needs no hermetic value. It names the address cascor uses inside
the compose network (`conftest.py:57-58`, `:114-117`), not one the tests contact.

### 4.6 What deploy's lanes run

This is predicted from ci.yml and publish-image.yml at `b4fc8b41`.

| Lane | In | What runs | Local env |
|---|---|---|---|
| `unittest` | `all` | `<python> -m unittest -v util/test_workflow_script_paths.py` (`:488-496`); preflight: nothing listens on 127.0.0.1:9 | the three URLs at `http://127.0.0.1:9` |
| `tests` | `all` | `<python> -m pytest tests/ -v --tb=short` (`:474`); preflight: nothing listens on 127.0.0.1:9 | `PYTHON_VERSION=3.12` (workflow `env:`, `:50-51`) and the three URLs at `http://127.0.0.1:9` |
| `gitleaks` | optional (`opt_in`) | the two `GITLEAKS_PARITY_REQUIRED=1` pytest steps (`:321-332`, `:334-351`); preflight: nothing listens on 127.0.0.1:9 | as CI, plus the three URLs at `http://127.0.0.1:9` |
| `tests-live` | named only (a variant) | `<python> -m pytest -v --tb=short tests/test_health.py tests/test_availability.py tests/test_data_service.py tests/test_full_stack.py tests/test_canopy_recurrence_equities_smoke.py`; preflight: WARN for each of localhost:8100, :8201 and :8050 that does not answer | `PYTHON_VERSION=3.12`; the URLs come from your shell or the defaults |

The groups line reads: `all = unittest tests; optional = gitleaks; named only: tests-live`. Every lane but
`tests-live` carries the hermetic settings, because deploy's spec keys them `"*"` (§ 4.5; round 1, B3).

`tests-live`'s keys come from your environment, through conftest's `*_FILE` indirection (`constants.py:44-51`). The
engine never prints them. `--clean-env` removes them with every other `JUNIPER_*` variable, so run `tests-live`
without it; S4 turns that advice into a rule (B13, § 4.5).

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
- **`docs/REFERENCE.md`** gains a "Running Tests Locally" section; it has none. Its sections run from "Project
  Overview Reference" to "Test Configuration" (`:1093` at `b4fc8b41`), and its "Testing Reference" (`:1013`) holds
  the bare `pytest tests/` lines named below. (Before round 1 this said the sections ended at "Secret Scan
  (Gitleaks)"; Lane A #190.)
- **The documented commands move to the runner (round 1, B4).** deploy's documentation prescribes a bare
  `pytest tests/`, the one route § 6 does not close, in five files at `74a80119`:
  - `AGENTS.md:70` (`CLAUDE.md` is a link to it), in its "Integration Tests" block, which first waits for a running
    stack;
  - `README.md:314`;
  - `docs/REFERENCE.md:1023-1026`;
  - `docs/DEVELOPER_CHEATSHEET.md:181`;
  - `docs/testing/TESTING_QUICK_START.md`, seven times (`:67-94`).

  The conversion PR retargets each line. One meant to drive a stack (AGENTS.md's block, the marker filters, and the
  quick start's URL and key examples) becomes `python3 util/run_tests.py tests-live`, with a marker filter after `--`.
  The rest become `python3 util/run_tests.py`.

  **The pin (its predicate and scope specified in round 2, R2B-12).** `tests/test_run_tests.py` then pins that no
  command line in deploy's documentation runs a bare `pytest tests/`. A command line is a line inside a fenced code
  block, outside the runner's own section. Three choices make the pin pass on exactly the lines above:
  - **The predicate.** Split the line with `shlex`, skip its leading `NAME=value` words, and match `pytest` or
    `python -m pytest` whose positional argument is exactly `tests` or `tests/`.
    - Skipping the assignments catches the quick start's `:82`, `:88` and `:94`, which begin with `NAME=value`. A
      literal `pytest tests/` match misses them.
    - Matching the positional argument exactly leaves the gitleaks lane's own commands alone (`docs/REFERENCE.md:994`,
      `:995`, each naming a single test file).
  - **The scope.** Markdown files outside `notes/` and `CHANGELOG.md`, with symlinks not followed, so `CLAUDE.md` is
    not read a second time as `AGENTS.md`.
    - Two dated records under `notes/` hold three more fenced lines: `notes/HARDCODED_VALUES_REFACTOR_PLAN.md:87`,
      and `notes/THREAD_HANDOFF_PROCEDURE.md:143` and `:187` (inside handoff templates).
    - They stay as history, as § 4.3 leaves canopy's dated notes.
    - Before round 2 the scope was all of deploy's Markdown, so the pin would have failed at the conversion PR on
      lines its list did not name (Lane A-2 C4, Lane A-1 #81 and X3).
  - Prose that describes what CI runs, such as `docs/REFERENCE.md:989` and the quick start's `:47`, is not fenced
    and stays.

  The order (round 2, R2B-1): Q12's PR, S13a, lands first and closes the route (§ 8.2). In the same change it makes
  these same commands set its opt-in, so none of them passes with every live test skipped before S14. S14 then
  replaces them with the runner, as above.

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
| `RepoSpec` | `unset_env`, `variables`, `siblings`, `lane_settings`, `variants`, `workflow_timeouts` (round 1, B5) | the spec |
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

1. **Every lane is hermetic unless it is named live, as CI's `tests` job is (round 1, B3).**
   - deploy's spec keys the hermetic settings `"*"` (§ 4.5), so every discovered lane runs with the three service
     URLs at `http://127.0.0.1:9`. Only a variant has other settings, and the only variant is `tests-live`.
   - Hermetic is what CI's `tests` job is, not what every CI job must be (round 2, R2B-11). A later CI job that
     brings a stack up before its pytest would run locally against 127.0.0.1:9, so every live test would skip and
     the lane would pass having tested nothing, which § 3.2 calls a vacuous pass.
     - Round 2's census finds no such job today: none of deploy's jobs that run pytest starts a stack.
     - § 6.4's new pin makes the PR that adds one decide, by naming the lane or by making it a variant.
   - Today `tests` is the only lane in deploy's `all` that runs `tests/`, but the property no longer rests on that.
     Round 1 ran the 0.10.1 engine on deploy's real workflows, with two jobs a later PR could add. A gating job that
     runs `pytest tests/` (`tests-py315`) landed in `all`, and a scheduled job that runs two live modules landed in
     `optional`. Under a key naming `tests` alone both would run against the live defaults; under `"*"` both are
     hermetic.
   - `LaneSettings.env` is applied after every other source: the user's shell, `--clean-env`'s removals, and the
     workflow's, job's and step's `env:` blocks (§ 3.3, a). A user who exports
     `JUNIPER_TEST_CANOPY_URL=http://localhost:8050` gets the hermetic value anyway, and `--clean-env` cannot remove it.
   - Every `require_*` fixture's health GET is then refused, and the fixture skips, exactly as on CI's runner, where
     nothing listens (ci.yml `:411-415`).
2. **The hermetic address is checked.** The preflight's `port_closed(9)` refuses any lane that carries it if anything
   accepts a connection on 127.0.0.1:9, so that address can never quietly be a live one.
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
- a lane that a later workflow adds is hermetic unless the spec re-points one of the three variables by name. Keys
  merge field by field (§ 3.3), so a name key added for a timeout, a check or another variable keeps the lane
  hermetic (round 2, R2B-2);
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
- Drift (round 1, B3): add two jobs to the `dp` shape, a gating `tests-py315` that runs `pytest tests/` and a scheduled
  job that runs two live modules. `all` and `optional` still make zero connections, and both new lanes carry the
  hermetic settings.

`util/ad-hoc/2026-11-26_run_tests_engine_mutation_check.py` gains the mutants these must kill:

- `named_only` dropped from `group_lanes()`;
- the settings env applied before the user's environment;
- `--failed` re-selecting a named-only lane;
- `port_closed` reading a timeout as closed;
- `lane_settings` applied by exact name only, its globs ignored;
- a name key replacing the glob's settings instead of merging with them (round 2, R2B-2);
- the declared checks skipped when the probe prints no JSON (round 2, R2B-6).

### 6.4 deploy's own tests (`tests/test_run_tests.py`)

These pin the spec:

- `SERVICES` equals `tests/constants.py`'s `ENV_*_URL` / `DEFAULT_*_URL` pairs, so a fourth service URL added to
  conftest without the spec fails deploy's own CI;
- every lane `rt.discover()` returns that is not a variant has settings that set every one of those variables to an
  address on a closed port, with a `port_closed` check on that address. Before round 1 this pin covered the `tests`
  lane alone, and it would still pass while a new lane drove the stack (B3).
- `tests-live` is named only, and its paths are publish-image.yml's `LIVE_MODULES`.
- no module under `tests/` other than `constants.py` names a `localhost`, `127.0.0.1` or `[::1]` URL on port 8100,
  8201 or 8050 (round 1, B12).
  - The host and port must be written together (`localhost:8050`, `127.0.0.1:8201`, `[::1]:8100`), with or without a
    scheme.
  - A looser reading, both on one line, would fail today on `test_compose_bind_posture_attestation.py:128`. That is a
    docstring quoting `${BIND_HOST:-127.0.0.1}:8201:8200` (round 2, Lane A-2).
  - At `74a80119` only `constants.py:26-28` match.
  - A broader pin, on any `:8050`, would fail today on `test_compose_ws_origin_env_wired.py:85`. That test compares
    a compose hostname, `http://juniper-canopy:8050`, with a configuration default.
- a discovered lane whose job starts a stack must be named, either by an exact-name `lane_settings` key or by being a
  variant's base (round 2, R2B-11). A job starts a stack when a left-out step runs `docker compose up`, `make up` or
  `scripts/wait_for_services.sh`.
  - Such a lane passes locally having tested nothing under the hermetic settings, so the PR that adds the job decides
    what it should do.
  - At `74a80119` no job matches, so the pin passes today.

### 6.5 What this does not cover

- **A bare `pytest tests/`** bypasses the runner and still drives a live stack. Making deploy's live modules opt-in in
  `tests/conftest.py` itself closes that route. That is a separate deploy PR (Q12, accepted on 2026-11-30), scheduled
  as S13a (§ 8.2).
  - S13a lands before deploy's conversion, S14.
  - In the same change it makes deploy's documented integration commands set its opt-in, so none of them passes with
    every live test skipped in the time before S14.
  - S14 then retargets those commands to the runner (§ 4.7; round 1, B4).
  - Before round 2 this item said the conversion PR retargets the documentation "until it lands", which inverted the
    order of the two PRs (R2B-1, Lane A-1 X9).
- **A test that reaches a service by some route other than the three URLs.** The hermetic settings re-point only
  those three variables, and green CI does not rule such a test out. A test that contacts a service and skips when it
  is unreachable passes on CI's stack-less runner; that is exactly the `require_*` fixtures' pattern
  (`tests/conftest.py:201-210`).
  - Round 1 found no such test in deploy's `tests/` at `74a80119`. The only service URLs are `constants.py`'s, and
    `test_availability.py` dials `localhost:1`. `tests/test_script_regressions.py` runs its own mock server on an
    ephemeral port, with a stub `docker` (`:54`, `:67-91`).
  - § 6.4's last pin keeps it so.
  - Before round 1 this item said such a test would fail on CI's runner (Lane A #203, B12).

---

## 7. Backward compatibility: the proof

### 7.1 What "identical" means

R1 holds for every repo on a 0.10.x spec when 0.11.0 is built:

- juniper-ml, juniper-recurrence, juniper-data-client, juniper-cascor-client and juniper-cascor-worker;
- juniper-data, juniper-harcot and juniper-cascor, if their 0.10.1 conversions have landed by then.

For each of them, the `--help`, `--list` and `--dry-run` output of the 0.10.1 engine and of the 0.11.0 candidate is
byte-identical, case by case (§ 7.2). Each also runs the same way under both, as § 7.5's run leg shows: the same
statuses, exit codes, `--changed` and `--failed` selections, and summary.json.

cascor belongs in this set once ruling B lands its conversion. Its performance-smoke step sets `timeout-minutes: 30`,
and it stays identical only because G15 is opt-in (§ 3.7; round 1, B5).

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

- Every one of the 0.10.1 suite's test functions passes unmodified against 0.11.0: 93 at 0.10.0, and 114 at 0.10.1.
  Only the fixtures grow (§ 3, intro).
- Each feature's new tests are listed in its § 3 subsection.
- `util/ad-hoc/2026-11-26_run_tests_engine_mutation_check.py` (41 of 41 mutants killed at 0.10.0, per the 11-27
  handoff) gains the mutants § 3.1 and § 6.3 name, and every mutant must be killed.

### 7.4 Before the `pypi` gate

The TestPyPI wheel goes into an overlay venv (`--system-site-packages`; the 11-29 handoff notes that no conda
environment holds ci-tools 0.10.0). Each 0.10.x repo's runner suite and its `--dry-run all` then run against it, and
so does § 7.5's run leg, on every repo whose pin admits 0.11.x.

Under § 9's option B this is mandatory, not a courtesy: those repos' CI installs 0.11.x the moment PyPI serves it. A
library release can redden the CI of every consumer that installs the newest version: juniper-observability 0.4.3 would
have failed canopy's CI, and canopy#847 had to land first (session memory
`reference_library_release_breaks_consumer_ci_that_installs_newest.md`). So the check comes before the gate, not after
it.

### 7.5 The run leg: statuses, `--changed`, `--failed` and summary.json (round 1, B6)

§ 7.2 compares what the engine lists and plans, and it cannot see what the engine does when it runs.
- `--dry-run` returns before an `Engine` exists (0.10.1 `:3148`), so no step runs and no status is computed.
- The export is not a git checkout, so `--changed` refuses (`changed_files()`, 0.10.1 `:1813-1814`).
- `--failed` has no earlier run to read.
- No summary.json is written (`write_summary()`, 0.10.1 `:3260`).

The 0.11.0 changes that act only there are these:
- G3's `run_step()` branch and B1's 128+N reading;
- G7's `run_job()` skip (B16);
- G15's `Planned.timeout` and its sentinel default;
- G23's `touches_lane()`, which only `--changed` reads;
- G14's `Job.select` and Q9's `--failed` skip, which only `--failed` and summary.json see.

A regression in any of them would pass § 7.2 and § 7.4 alike, and under ruling B it would reach every widened repo at
publish. So the leg runs, per repo R and per engine (0.10.1, and the candidate), into scratch directories under the
session's `tmp/`:

1. **Statuses and summary.json.** Every lane of R runs with `--python STUB --no-coverage --log-dir
   <scratch>/<engine>/runs` (`--python`, 0.10.1 `:2829`; `--log-dir`, `:2841`).
   - STUB is an executable that answers `-m pytest` and `-m unittest` from a script, writing the output and the
     JUnit report a real run would. It never runs a test.
   - It hands every other invocation, the preflight's probe included, to the real interpreter.
   - **Why `--no-coverage` (round 2, R2B-9).** A coverage floor written `python -m coverage report` also runs under
     STUB, because the engine runs every `python` command with the selected interpreter (`resolve_program()`, 0.10.1
     `:2215-2216`).
     - STUB hands it to the real interpreter, which has no coverage data, so the floor would FAIL under both engines
       and no coverage-gated job could PASS.
     - With `--no-coverage` the gates are SKIPPED with the coverage gates' reason, and a job can reach PASS.
     - The gates' own argv stay compared by § 7.2's `--dry-run <lane>` cases.
   - The scripted outcomes: exit 0; exit 1 with a failing report; exit 5; a code the workflow tolerates; a death by
     SIGABRT after a clean report; and a sleep past `--timeout 2`.
   - **The SIGABRT case (round 2, R2B-5).** For a 0.10.x spec no rule accepts a signal death, because no 0.10.x step
     tolerates 128 or more. So both engines report FAIL with 0.10.x's detail, `exit -6` (§ 3.1), and the case compares
     IDENTICAL. Before round 2 that detail was unspecified, and a 0.11.0 that printed `exit 134` would have failed
     its own leg on every repo.
   - The cases: `all`, `all optional`, each lane alone, one narrowed path, and one `-k nomatch`.
   - Compared: the exit code, the result lines, and summary.json. These are masked: timings, stamps, run-directory
     paths, `engine.version`, and the `--log-dir` value in summary.json's recorded argv, which differs per engine by
     design (round 2, R2B-9).
2. **`--changed`.** R's export becomes a scratch git repository: one commit of the export, then one commit that
   touches one file under each lane's test paths. `--dry-run --changed --base <the first commit>` must print the same
   plan under both engines.
3. **`--failed`.** Each engine's `--log-dir` is seeded with the same summary.json, the 0.10.1 run of case 1 with one
   lane failed. `--dry-run --failed` must print the same plan under both engines.

For a 0.10.x spec, each case must compare IDENTICAL, as in § 7.2. The leg needs no network, no service and no real
test. It is built in S1's PR, as new subcommands of the equivalence script or a sibling script under `util/ad-hoc/`,
so that every engine PR carries it (§ 8.2). It runs again against the TestPyPI wheel in § 7.4, before the `pypi`
gate.

What it cannot show is a real test run under 0.11.x. § 7.4's runner suites are the nearest check, and each repo's own
CI after publish is the first real one.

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
| S0 | 0.10.1 released, and juniper-data, juniper-harcot and juniper-cascor converted on it. In flight on 2026-11-30: the Release is cut and waits at its `pypi` gate (§ 1.5); juniper-data#555 and juniper-harcot#29 are open; cascor's conversion is built in a local worktree but not yet opened (§ 1.1) | its own proof | the Overtoad (in flight) |
| S1 | API scaffolding (G21): `KW_ONLY` markers, public `Discovery` and `LaneStrategy`, `ENGINE_VERSION` in `__all__`, the exact-`__all__` test; § 7.5's run leg, built here so every later engine PR carries it | engine suite; equivalence and the run leg (no behavior change at all) | merge approval |
| S2 | Environment and values: `unset_env` (G6); `variables`, `dockerfile_arg`, `workflow_env`, local labels (G5b) | suite (`wk`); equivalence | merge approval |
| S3 | Exit rules and the report map: G3, G7 | suite (`cp`, `cs`); equivalence; canopy dry-run trial | merge approval |
| S4 | Lane settings, variants, named only, checks (G8); timeouts (G15) | suite (`dp`, § 6.3); equivalence; deploy dry-run trial | merge approval |
| S5 | Siblings (G4) | suite (`hc`); equivalence; harcot dry-run | merge approval |
| S6 | Selection: G13, G14, G23 | suite; equivalence | merge approval |
| S7 | UNREADABLE lanes (G22), optional | suite; equivalence | merge approval |
| S8 | The mutation check re-run; canopy's and deploy's § 4 specs tried against their `origin/main` | `util/ad-hoc/2026-11-26_run_tests_engine_mutation_check.py`; a 0.11.0 copy of `util/ad-hoc/2026-11-29_run_tests_engine_gap_survey_probe.py` (see below the table) | none |
| S9 | The release-train proposal `release/juniper-ci-tools-v0.11.0` (`util/release_train/propose.py --execute`: `pyproject.toml`, `_version.py`, CHANGELOG), plus the fix-up `util/ad-hoc/2026-11-26_widen_ci_tools_pin_ceilings.py --old 0.11.0 --new 0.12.0 --write` (juniper-ml's 14 pins in 10 workflows and its recipe line) | ci.yml, including `test_ml_own_workflow_pins_admit_current` (`tests/test_env_drift_check_drift.py:144`); equivalence on the merge commit | merge approval |
| S10 | Notes archive: `notes/releases/RELEASE_NOTES_juniper-ci-tools_v0.11.0.md` (`util/release_train/ceremony.py --dry-run`, `util/ad-hoc/2026-09-12_ceremony_notes_preview.py`, `util/release_train/archive_guard.py`) | `archive_guard.py` OK | merge approval |
| S11 | The Release; TestPyPI; § 7.4; the `pypi` gate; the published-wheel check | `publish-ci-tools.yml`; a 0.11.0 copy of `util/ad-hoc/2026-11-28_verify_ci_tools_0_10_0_published_wheel.py` | the Overtoad: the Release cut and the `pypi` gate |
| S12 | The pin PRs, per § 9's ruling (under option B they can land before S11). Done on 2026-11-30 for the four converted siblings: juniper-recurrence#244, juniper-data-client#277, juniper-cascor-client#209 and juniper-cascor-worker#243 merged | each repo's CI | merge approvals (given) |
| S13 | canopy's conversion (§ 4.1-4.4), pinned `>=0.11.0,<0.12.0` | its CI; its runner suite; a local `all` | merge approval |
| S13a | Q12 (round 1, B4; revised in round 2, R2B-1): deploy's live modules opt-in in `tests/conftest.py`, a separate deploy PR. It needs no engine release and lands before S14. In the same change, every documented command that drives a stack sets the opt-in: `AGENTS.md:67-70`, `docs/REFERENCE.md:1017-1026` and `docs/testing/TESTING_QUICK_START.md:63-94`. Without that, each would pass with every live test skipped until S14 retargets it. The opt-in is set where a command that replaces the image's CMD still inherits it: `Dockerfile.test`'s `ENV`, or the compose `test-runner` service's `environment:` (`docker-compose.yml:1124`, whose `:1142-1144` already set the URLs). It is never set in the CMD alone, because the W1.11 smoke's step 5 replaces the CMD (`scripts/test_canopy_recurrence_smoke.sh:586`) and judges by pytest's exit status alone (`:587-590`). `tests-live`'s settings (§ 4.5) set it too | deploy's CI; a bare `pytest tests/` skips the live modules; each documented command, and the smoke's step 5, still runs them against a stack | merge approval |
| S14 | deploy's conversion (§ 4.5-4.7), its documentation retargeted to the runner (§ 4.7) | its CI; § 6.4's tests | merge approval |
| S15 | Later, each when its maintainers want it: cascor (`unset_env`, the kept JUnit check, the exclusion glob, `workflow_timeouts=True` with its long-running lane's settings timeout, `<lane>:<path>` in its epilog), the worker (`variables`), harcot (`siblings`); each raises its floor to 0.11.0 in that PR | each repo's CI | merge approvals |

S1-S7 can be grouped into four PRs: S1+S2, S3, S4+S5 and S6+S7 (Q1). Each engine PR:

- adds its own CHANGELOG `[Unreleased]` lines;
- carries its own equivalence proof, § 7.5's run leg included;
- probes the Sequence Safety screens before upload with `util/ad-hoc/2026-11-26_probe_sequence_safety_screens.py`.

**Trials before S9 (round 1, B14).** § 4.1's guard needs `ENGINE_VERSION` 0.11.0 or later, and `_version.py` stays
0.10.1 on `main` until S9 bumps it.
- So S3's canopy trial, S4's deploy trial and S8 copy the candidate spec into the session's `tmp/` with its floor
  lowered to `>=0.10.1`, and never commit that copy.
- S3's canopy copy also drops § 4.1's `lane_settings` line (round 2, Lane A-1 X6). `rt.LaneSettings` and
  `rt.playwright_browser` arrive with S4, so at S3 that line would fail at import. The ui-tests browser check is
  then tried at S4 and S8. deploy's spec needs `rt.workflow_env` from S2, which lands before S4.
- A dev version on `main` is not a way round the guard. `0.11.0.dev0` is outside juniper-ml's own `<0.11.0` pins under
  PEP 440 (round 1 checked with `packaging`). `test_ml_own_workflow_pins_admit_current` requires those pins to admit
  the current version (`tests/test_env_drift_check_drift.py:144`, `:157`).
- S8's instrument cannot be the gap-survey probe as it stands. It refuses every engine but 0.10.0's sha256 (`:52`,
  `:60-61`), and it loads the candidate spec outside any `try` (`:228`), so the guard's exit 3 would end it. S8 uses a
  copy that takes its pin from the candidate and loads the spec inside a `try`.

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
   - GitHub's Actions limits page lists "Gate approval time | 30 days | A workflow may wait for up to 30 days on
     environment approvals" (https://docs.github.com/en/actions/reference/limits, read 2026-11-30).
   - On the same page, "Workflow run time" is 35 days per run, a period that includes the time spent waiting for
     approval.
   - Round 1 read only the deployment-environments page, whose 30 days is the wait timer's maximum. On that basis it
     wrongly marked this fact as resting on session memory (round 2, Lane A-1 #106 and #107).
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
7. **No lockfile moved in the repos checked.** juniper-cascor-worker's `requirements.lock` has no line naming
   ci-tools, and juniper-cascor-client has no lock file at all: its root holds none, at `b947e9e5` or `a6a182ff`
   (before round 1 this fact gave it a `requirements.lock`; Lane A #229). So their pin edits touch no lock. But a
   `pyproject.toml` edit still triggers the lockfile bots in juniper-cascor-worker, juniper-data and juniper-cascor,
   and their commit must be read before merging (the 11-29 handoff).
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

**Since ruling B (2026-11-30).** The table records the pins at the header's shas. Under ruling B the four converted
siblings widened every engine pin it lists to `<0.12.0`, on the same lines: juniper-recurrence#244 (its two screen
pins now read `>=0.9.0,<0.12.0`), juniper-data-client#277, juniper-cascor-client#209 and juniper-cascor-worker#243.
All four merged on 2026-11-30, and round 1 read the widened lines at `f8536a1f`, `65da1d52`, `a6a182ff` and
`caca0615`. juniper-data#555 and juniper-harcot#29, both open, write `>=0.10.1,<0.12.0` (`util/run_tests.py:60` at
`10376691`; `:59` at `721acef8`). juniper-cascor's conversion is built but not yet opened.

The other `<0.10.0` pins in these repos are not engine pins, and stay as they are under every option.
- They sit in docs jobs and screens, and in the coverage-gate steps of package test jobs.
  - Four of recurrence's: `ci-recurrence-app.yml:171`, `ci-recurrence-client.yml:157`, and `ci-recurrence-model.yml:164`
    and `:271`.
  - Two of cascor's: `ci-cascor-model.yml:157` and `ci-protocol.yml:90` at `2519ffb4`. cascor's built conversion reads
    both `test` jobs as lanes (its `util/run_tests.py:106`, `:210`, in the local worktree of § 1.1).
  - Before round 1 this list named only docs jobs and screens (Lane A #238). Before round 2 it missed cascor's two
    (Lane A-1 #114).
- **How the engine meets them** (corrected in round 2, Lane A-1 #115). A `pip install` line inside a step that runs a
  lane command is that step's install hint, not a lane requirement (`lane_from_job()`, 0.10.1 `:1216-1226`).
  - `_withheld()` marks a range that would downgrade the engine as not offered (0.10.1 `:643`, applied at `:1221`).
  - So neither the preflight nor any install command names these pins. The plan shows them only when the gate's own
    program is missing, as an UNAVAILABLE hint ("not offered: …").
  - Before round 2 this said the preflight reports them as `pinned`, which it does only for an Install step's pins.
  - 0.11.x keeps both rules.
- All of them already exclude 0.10.x, so whatever they do with a 0.10.x engine, they do with a 0.11.x one.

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
| Where a 0.11.0 regression shows | each repo's bump PR (its CI is the test) | every widened repo's runner suite at publish (fact 8: that suite only), and caught before the gate by § 7.4 and § 7.5's run leg | nowhere for the 0.10.x repos |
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
claims only what § 7's proof establishes.
- § 7.2 shows that 0.11.x lists and plans the spec byte for byte as 0.10.1 does.
- § 7.5's run leg, once S1 builds it, will show with a stub interpreter that 0.11.x runs the spec the same way: the
  same statuses, exit codes, `--changed` and `--failed` selections, and summary.json. It does so with the coverage
  gates SKIPPED, whose argv § 7.2 compares instead.
- Neither runs a real test under 0.11.x; § 7.4's runner suites are the nearest check.

Before round 1 this sentence said the proof shows that the spec "runs unchanged on 0.11.x", which § 7 as then written
could not show (B6). Before round 2 it said the run leg "shows" this, though the leg is specified, not built (Lane
A-1 X7; § 13.8).

B's one real cost is exposure. At publish, every widened repo's CI starts running 0.11.0's engine, but only inside its
runner suite (fact 8). § 7.4 and § 7.5 exist to catch that before the gate.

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
dialog merged this document as a proposal. § 10's questions were answered later the same day (§ 10).

The ruling's record is that dialog, which lives in no repository but in this host's Claude Code session transcript.
- The file is `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/5a2fc6aa-b9a9-4103-8f06-c492985bd7c7.jsonl`.
- Its record 3433, stamped 2026-11-30T09:44:04.761Z, answers the pin question "B: widen now (Recommended)".
- The same answer merges this document "as a proposal".
- Round 2 opened it (Lane A-1 #116). Round 1 had called the record unreadable (Lane A #239).

The PRs that followed are consistent with it:
- The four widenings merged on 2026-11-30: juniper-recurrence#244, juniper-data-client#277,
  juniper-cascor-client#209 and juniper-cascor-worker#243 (§ 9.2).
- juniper-data#555 and juniper-harcot#29 are open, and each writes `>=0.10.1,<0.12.0`.
- juniper-cascor's conversion is built in a local worktree but not yet opened (§ 1.1).

---

## 10. Open questions, each with a recommended answer

**Ruled 2026-11-30: all 13 recommended answers ACCEPTED** (the Overtoad, in an AskUserQuestion answered by
10:07:30Z). The acceptance holds on one condition: § 11's two-lane review runs before any code.
- The record is that dialog, in this host's Claude Code session transcript, not in a repository.
  - The file is `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml--claude-worktrees-twinkly-bubbling-gem/9d035f2c-a8ab-4087-9021-ab0e9801d325.jsonl`.
  - Its record 467, stamped 2026-11-30T10:07:24.611Z, answers "Accept all 13 (Recommended)".
  - That option reads "Build 0.11.0 on the design's recommended answers, after the § 11 two-lane review" (round 2,
    Lane A-1 #118).
- Round 1 of the review ran the same day (§ 13), and its corrections change no answer below. Q7's count of `security`
  lanes is corrected. Q12's PR is now scheduled, as its answer asks (S13a, § 8.2). Q6's predicate now names the
  `testsuite` element exactly (§ 3.1).
- Round 2 changes no answer either. Q12's PR, S13a, now also carries deploy's documented integration commands
  (§ 8.2), and Q9's and Q10's behaviors are unchanged.
- Round 3 is planned (§ 13).

| # | Question | Recommended answer |
|---|---|---|
| Q1 | S1-S7 as seven PRs, or four (S1+S2, S3, S4+S5, S6+S7)? | **Four.** Each keeps one theme, its own equivalence proof and its own CHANGELOG lines, and the merge approvals halve. |
| Q2 | G22 (UNREADABLE lanes) in 0.11.0? | **Yes, as the last PR, and droppable.** If it is not ready by S9 it goes in the next minor; it cannot ship in a patch. |
| Q3 | G23 (multi-directory lanes, found here) in 0.11.0? | **Yes.** canopy's file selectors need it (§ 3.10), and it changes nothing for a 0.10.x spec. |
| Q4 | canopy's `ui-tests`: in `all`, or opt-in? | **Opt-in.** It needs an extra and a browser that `[test]` does not install. The new check makes a missing browser a clear refusal when the lane is named. |
| Q5 | harcot's `contract-tests`: in `all` once siblings exist, or opt-in? | **Opt-in.** Its result depends on a second checkout's state: CI takes juniper-ml's `main`, and a local run takes whatever that checkout holds. |
| Q6 | The JUnit rule: CI's grep semantics (anywhere in the file), or the `<testsuite>` attributes? | **The attributes.** They agree with CI on every report pytest writes, and are stricter only where a test's own text contains the pattern (§ 3.1). |
| Q7 | A public protocol for custom preflight checks? | **No: built-ins only in 0.11.0.** Revisit at the third kind of check; a gitleaks-binary check is the likely one, for the six `security` lanes (canopy, cascor, cascor-client, cascor-worker, data-client, data) and deploy's `gitleaks` lane. (Before round 1 this said "the five `security` lanes"; Lane A #242.) |
| Q8 | deploy's engine requirement: `requirements-test.txt` (the test-runner image gains `juniper-ci-tools` and `packaging`, which its CMD never imports), or a separate file the image does not install? | **`requirements-test.txt`.** It is the one place deploy keeps its test dependencies; G9 makes the preflight read it, and pip-audit already audits it (ci.yml `:669`). Name the image change in the PR. |
| Q9 | `--failed` after a failed named-only lane: re-run it, or skip it with a note? | **Skip it, with a note.** `--failed` is the command people run without reading; naming the lane again is one word. |
| Q10 | `tests-live`'s port checks: WARN, or refuse, when nothing answers? | **WARN.** A partial stack is legitimate: `tests-live:tests/test_data_service.py` needs only juniper-data. |
| Q11 | canopy's `util/run_tests.bash`: delete it, or keep a shim that `exec`s the runner? | **Delete it** (§ 4.3). |
| Q12 | Also make deploy's live modules opt-in in `tests/conftest.py`, so that a bare `pytest tests/` cannot drive a stack? | **Yes, as a separate deploy PR.** It is the one route § 6 does not close. Scheduled as S13a, before deploy's conversion (§ 8.2; round 1, B4). |
| Q13 | Should `opt_in` be able to mark a discovered lane named only? | **Not in 0.11.0.** Only variants need it today. |

---

## 11. Risks

| Risk | Mitigation |
|---|---|
| The rc-capture grammar grows a reader per shape, and each one is new surface | Exact-shape recognition, refusal of everything else, a test per production, and mutants (§ 3.1) |
| 0.10.1 lands with different internals than § 1.5 assumes | Every reference names the function; § 3.1, § 3.4 and § 3.6 are revised before their PRs if needed |
| Under option B, a 0.11.0 regression reddens the widened repos' CI at publish | § 7.4 runs their runner suites against the TestPyPI wheel before the gate, with § 7.5's run leg; fact 8 bounds the impact to that one suite |
| R1's three exceptions (§ 2) change how 0.10.x's own shapes are read | Each fixes a shape 0.10.x reads differently from CI, and rounds 1 and 2 find none in any step a 0.10.x spec's lanes read. Round 2 narrowed exception 1 to errexit as the step's shell and `set` lines leave it, so it no longer refuses shapes CI and 0.10.1 agree on (R2B-3). § 7.2 and § 7.5 compare every 0.10.x repo on each engine PR and before the gate, so a repo where one bites shows as a difference for a reviewer to judge. The exceptions await the Overtoad's ratification (§ 13.13) |
| The Playwright check probes the wrong executable: recent Playwright headless runs may use a separate headless shell | S8's trial checks it against canopy's pinned `playwright>=1.45` (`pyproject.toml:266`); the check WARNs rather than refuses on any probe error |
| A port check misreads the port: a firewall that drops packets, or `localhost` resolving to IPv6 first | `create_connection` tries every address the name resolves to; a timeout reads as unknown (WARN), never as closed |
| The public API grows by 10 names | The exact-`__all__` test; keyword-only fields; built-in checks only (Q7) |
| deploy's safety rests on its spec | deploy's own tests pin the spec (§ 6.4); the engine's tests pin the mechanism (§ 6.3); every lane but a variant is hermetic by default, so a job a later workflow adds cannot drive a stack (`"*"`, § 4.5); bare pytest is named as uncovered and closed by Q12's PR (§ 6.5, S13a) |
| A round's corrections are themselves wrong: the procedure (§ 4) calls the fix pass the least trustworthy part of a document | Each next round is briefed on the previous round's corrections alone. Round 2 found errors in round 1's (§ 13.9-13.10); round 3 is briefed on round 2's (§ 13.4) |

**Cross-validation.** This is a high-stakes design, because it touches one other repo's safety and every repo's pins.
Before it is treated as ratified, an independent two-lane review should check it, per
`notes/JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md`. The review should cover
§ 3.1's grammar, § 6's properties and § 9's facts. The Overtoad's acceptance of § 10's answers is conditioned on it
running before any code. Rounds 1 and 2 ran on 2026-11-30, and their corrections are in this revision (§ 13). Round
3, briefed on round 2's corrections alone, is planned.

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
- **Round 1's evidence** is § 13's, and its scripts and outputs are archived beside the lanes' (§ 13.1).

---

## 13. Review record

This is the minimum record that § 7 of
`notes/JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md` (the procedure) asks for,
after rounds 1 and 2 of § 11's two-lane review, both run on 2026-11-30.
- § 13.1-13.8 record round 1, corrected in place where round 2 found them wrong, each correction marked.
- § 13.9-13.12 record round 2.
- § 13.13 lists, in one place, what awaits the Overtoad.

### 13.1 Lanes, entry points and agents

| Lane | Agents | Entry point | Output |
|---|---|---|---|
| A, measurement re-creation | 1 | the design's citations, each traced to its artifact | `lane_a/findings.txt`: 247 claims graded |
| B, adversarial analysis of § 3.1, § 6 and § 7 | 1 | the design's text, then the 0.10.1 engine source it modifies, then execution | `lane_b/findings.txt`: 17 findings |
| Reconciler (procedure § 5) | 1, the session that revised this document | each finding re-derived by a command or a `repo@sha path:line` read, never from the finding's own words | this revision and this section |

The juniper-ml primary's gitignored `tmp/run-tests-conversions--twinkly-bubbling-gem/review-0-11-0/` holds both
rounds' files:
- round 1: the lanes' outputs with their scripts (`lane_a/`, `lane_b/`), the reconciler's (`reconciler_round1/`) and
  round 2's brief (`round2_brief.txt`);
- round 2: the three agents' outputs (`round2_a1/`, `round2_a2/`, `round2_b/`), the reconciler's
  (`reconciler_round2/`) and round 3's brief (`round3_brief.txt`).

**Pool size.** Procedure § 3 puts this work in its high-criticality column: a document of record that gates a release,
every repo's pins and one repo's safety.
- Its uncertainty is medium at least, because the conclusions derive from measurement and several rest on one
  session.
- That cell asks for 2 Lane A agents and 1-2 Lane B. Round 1 ran 1 agent per lane, which is below it.
- Round 2 met it, with two Lane A entry points and one Lane B (§ 13.9).

### 13.2 Instruments, and whether each could have produced a different answer

- **Lane A** used the real 0.10.0 and 0.10.1 engines on fake checkouts that hold each repo's real workflow files,
  `--list` and `--dry-run` only.
  - It also used line reads at each cited sha, censuses over every repo's workflows, and the widen script in
    report-only mode.
  - Every behavior probe had a flip that produced the other answer.
  - It ran no test, so anything that needs a real run could not have come out differently: cascor's six tests,
    canopy's exit 134, and live-service effects.
- **Lane B** used the real 0.10.1 engine (`bf46d58c…`), with Python 3.14.7, pytest 9.0.3, pytest-xdist 3.8.0 and GNU
  bash, on one Linux host.
  - Its fake checkouts hold deploy's and canopy's real workflows.
  - It ran real pytest only on its own fake tests, and simulated a cleanup abort with `os.abort()` in `atexit`, after
    the report is written.
  - Its experiments show both outcomes, for example a step with and without `set +e`.
- **The reconciler** used these instruments:
  - B1: a child that calls `os.abort()`, under `subprocess.Popen` (`-6`) and under bash (`$?` and `PIPESTATUS[0]`,
    134). The orchestrating session's brief reported measuring the same independently. That is a process claim with
    no artifact, which round 2 could not trace (Lane A-1 #136).
  - B2 and B7: a stand-in command with a scripted exit code, under `bash -e` and under
    `bash --noprofile --norc -eo pipefail`, each with a flip (with and without `set +e`). Also engine reads (0.10.1
    `:207`, `:1210`) and GitHub's `shell` table.
  - B3: the real 0.10.1 engine's `--list` on three fake deploy checkouts built from `74a80119`'s real workflows, with
    the reconciler's own builder and spec. The unmodified checkout is the flip (`all = unittest tests`).
  - B4: line reads of deploy's five documents at `74a80119`, and its tree (`CLAUDE.md` is mode `120000`).
  - B5 and Lane A #123: a census of `timeout-minutes` over every repo's workflows at round 1's shas, the open
    conversions included. The orchestrating session's brief reported reading cascor's `:301` independently.
  - B6: reads of the equivalence script, and of the engine (0.10.1 `:1813-1814`, `:2829`, `:2841`, `:3148` and
    `:3260`).
  - Lane A #77 and #82: 0.10.0 and 0.10.1 source reads. #82 also needed `plan_job()`'s coverage rule.
  - The MINORs: source reads (B8 in pytest 9.0.3's own `junitxml.py`), censuses (B12, B15) and a `packaging` check
    (B14).
  - R1: a census of every rc-capturing step in every workflow, recording `set +e`, the lines between command and
    capture, the tolerated codes and `shell:`.

  Each census could have produced a different answer, and each did turn something up: cascor's `timeout-minutes`,
  two `rc=$?` captures with no `set +e` (in juniper-ml's `docs-full-check.yml`, a workflow no lane reads), and
  canopy's 134.
- **GitHub's documentation** (workflow syntax, read 2026-11-30) was fetched by a sub-agent and quoted verbatim, for
  the `shell` table and the 360-minute job default.
  - It also supplied, wrongly, "the absence of a stated limit on a reviewer's approval". The sub-agent read only the
    environment pages.
  - Round 2 found the limit on GitHub's Actions limits page, "Gate approval time | 30 days" (§ 8.3; Lane A-1 #131).
    The reconciler fetched that page itself.

### 13.3 Sample sizes

- Lane A: 247 claims, of which 226 HOLDS, 1 MOVED, 11 DIFFERS, 4 NO ARTIFACT, 2 UNTRACEABLE and 3 STALE-BY-DESIGN.
- Lane B: 17 findings, of which 0 BLOCKER, 6 MAJOR (B1-B6) and 11 MINOR (B7-B17).
- The reconciler checked all 17 of Lane B's findings and all 21 of Lane A's non-HOLDS claims. It re-derived each one
  except three that it judged no artifact could settle: #99, #221 and #239. #99 needs a cascor test run.
  - Round 2 settled the other two from artifacts round 1 had not opened (Lane A-1 #106, #116, #132).
  - GitHub's Actions limits page states #221.
  - #239's dialog is in this host's session transcript.
- The orchestrating session's brief reported re-deriving B1 and B5 as well.
- The censuses read the workflows of 10 repos at round 1's shas and of 2 PR heads: 130 workflow files fetched, plus
  juniper-ml's own. B12 read the 44 Python files in deploy's `tests/` (40 `test_*.py` modules).
- Each experiment ran once, on one host.

### 13.4 Iterations

There have been two rounds (iterations = 2).
- **Round 1** produced 44 corrections, all of which `round2_brief.txt` lists, each with its section. Its brief puts
  procedure § 4's charge as "These 44 changes were made in response to round 1. Find what they broke." Before round 2
  this paragraph quoted it in a lower-case paraphrase (Lane A-1 #135).
- **Round 2** ran on those corrections (§ 13.9) and produced 36 more. It found real defects in them, two of them
  MAJOR: R2B-1 and R2B-2.
- **Round 3** is required, because round 2 changed mechanisms the design specifies, among them the `lane_settings`
  merge, B2's errexit model, a variant's coverage and S13a's scope. `round3_brief.txt` lists round 2's corrections
  only, and round 3 should run on this revision before any 0.11.0 code.

### 13.5 Dispositions

"Re-derived" names what the reconciler opened or ran. A section name means FIXED there.

| Finding | Kind | Re-derived by | Disposition |
|---|---|---|---|
| B1 | MAJOR | an `os.abort()` child: `-6` from `Popen`, 134 from bash; 0.10.1 `:2548`, `:2579`, `:2601` | FIXED (§ 3.1 Problem and Running; § 2 R1). Lane B's fix adopted, placed after the interrupt and TIMEOUT checks |
| B2 | MAJOR | bash under both of GitHub's commands; 0.10.1 `:207`, `:1210`; GitHub's `shell` table | FIXED (§ 3.1 grammar and rules; § 2 R1). Lane B's fix adopted, checked in `lane_from_job()` so that `exit_rule()`'s unit assertions stay |
| B3 | MAJOR | 0.10.1 `--list` on fake deploy checkouts: a new gating job lands in `all`, a scheduled one in `optional` | FIXED (§ 3.3 keys; § 4.5; § 4.6; § 6.2-6.4). Lane B's fix adopted |
| B4 | MAJOR | deploy@`74a80119`: `AGENTS.md:70`, `README.md:314`, `docs/REFERENCE.md:1023-1026`, `docs/DEVELOPER_CHEATSHEET.md:181`, `docs/testing/TESTING_QUICK_START.md:67-94` | FIXED (§ 4.7; § 6.5; § 8.2 S13a and S14; § 10 Q12). Both of Lane B's fixes adopted. It counted eight quick-start invocations; the file holds seven commands, and `:47` describes CI |
| B5 | MAJOR | the `timeout-minutes` census; cascor@`2519ffb4` `scheduled-tests.yml:301` | FIXED (§ 3.7, an opt-in `RepoSpec.workflow_timeouts`; § 5.2; § 7.1; § 8.2 S15). Lane B's first fix adopted |
| B6 | MAJOR | the equivalence script's docstring; 0.10.1 `:1813-1814`, `:3148`, `:3260` | FIXED (§ 7.5, new; § 7.1; § 7.4; § 8.2 S1; § 9.3; § 9.4) |
| B7 | MINOR | bash: an `echo` between the command and `rc=$?` captures 0 | FIXED (§ 3.1; § 2 R1) |
| B8 | MINOR | pytest 9.0.3 `_pytest/junitxml.py:672-675` | FIXED (§ 3.1) |
| B9 | MINOR | 0.10.1 `:2599-2600`; the zero-test abort itself is Lane B's simulation | FIXED (§ 3.1) |
| B10 | MINOR | 0.10.1 `:2254-2260`, `:2311`, `:3218` | FIXED (§ 3.1) |
| B11 | MINOR | `juniper-ci-tools/tests/test_run_tests.py:1164-1166`, `:1175`, `:1177-1179` on `main` | FIXED (§ 3.1: a pair subclass) |
| B12 | MINOR | deploy@`74a80119` `tests/` census | FIXED (§ 6.4; § 6.5). Pin narrowed: Lane B's, on any service port or host literal, would fail today on `test_compose_ws_origin_env_wired.py:85` |
| B13 | MINOR | 0.10.1 `:196`, and § 4.5's spec | ASSIGNED (S4; § 4.5 states what S4 must close) |
| B14 | MINOR | the probe's `:52`, `:60-61`, `:228`; `packaging` on `0.11.0.dev0` | FIXED (§ 8.2). Lane B's dev-version option rejected: `0.11.0.dev0` is outside juniper-ml's own `<0.11.0` pins |
| B15 | MINOR | canopy@`c3c05af8` and `16cba617` `ci.yml:852`, `:879`, `:890`; data-client `tests/test_run_tests.py:224` | FIXED (§ 4.4) |
| B16 | MINOR | 0.10.1 `:2615-2622` | FIXED (§ 3.2) |
| B17 | MINOR | 0.10.1 `:1578`, `:1712-1713` | FIXED (§ 3.11) |
| #5 | STALE-BY-DESIGN | `gh`: juniper-data#555 and juniper-harcot#29 open | FIXED (§ 1.1) |
| #22 | DIFFERS | the four runner suites, at the header's shas and at `main` | FIXED (§ 2 R2) |
| #42 | DIFFERS | 0.10.1 `:3016-3017`, `:3035` | FIXED (§ 3.1) |
| #77 | DIFFERS (mechanism) | 0.10.0 `:1754-1761`; 0.10.1 `:2128-2175` (round 2: round 1 stopped at `:2149` and missed the exit at `:2155`) | FIXED (§ 3.3 Problem and (c), engine table, tests): the new checks run on every path out of `check()`, not "after the requirement probe" |
| #81 | DIFFERS | 0.10.0 `:190`; 0.10.1 `:195` | FIXED (§ 3.3 a) |
| #82 | DIFFERS (mechanism) | 0.10.0 `:1884-1889`; 0.10.1 `:2267-2268` (the drop), `:2272` (the return), `:2304` (round 2 corrected round 1's `:2269-2274`; Lane A-1 #134) | FIXED (§ 3.3 b; § 4.5; § 4.6): paths are appended. Round 1 had the drop skip the coverage options' values; round 2 replaced that with a variant run coverage-off (R2B-8) |
| #85 | UNTRACEABLE | the idiom, with a stand-in for an absent `ss` | FIXED (§ 3.3 c): marked as resting on the survey and session memory; the mechanism is shown |
| #99 | UNTRACEABLE | not re-derived: it needs a cascor test run | FIXED (§ 3.5): the count marked as resting on session memory |
| #121 | NO ARTIFACT | GitHub's workflow syntax, `jobs.<job_id>.timeout-minutes` | FIXED (§ 3.7): re-cited |
| #123 | DIFFERS | the `timeout-minutes` census | FIXED (§ 3.7) |
| #141 | DIFFERS | the pytest-path census | FIXED (§ 3.10) |
| #174 | MOVED | deploy@`b4fc8b41` `pyproject.toml`: 28 lines, one table | FIXED (§ 4.5) |
| #190 | DIFFERS | deploy@`b4fc8b41` `docs/REFERENCE.md` headings | FIXED (§ 4.7) |
| #203 | NO ARTIFACT | with B12 | FIXED (§ 6.5) |
| #221 | NO ARTIFACT | round 1: GitHub's environment pages state no limit on a reviewer's approval. Round 2: the Actions limits page does, a "Gate approval time" of 30 days | FIXED (§ 8.3): round 1 marked it as resting on session memory, wrongly; round 2 re-cited it to GitHub (Lane A-1 #106) |
| #229 | DIFFERS | cascor-client's tree at `b947e9e5` and `a6a182ff`: no lock file | FIXED (§ 9.1) |
| #237 | STALE-BY-DESIGN | `gh` PR states; `util/run_tests.py` at both PR heads | FIXED (§ 9.2) |
| #238 | DIFFERS | recurrence@`1c80acf6`'s four coverage-gate lines | FIXED (§ 9.2) |
| #239 | NO ARTIFACT | round 1: the dialog is in no repository. Round 2: it is in this host's session transcript `5a2fc6aa-….jsonl`, record 3433 | FIXED (§ 9.4): round 1 marked it as resting on the dialog; round 2 cited the transcript (Lane A-1 #116) |
| #240 | STALE-BY-DESIGN | `gh`: the four PRs merged on 2026-11-30 | FIXED (§ 9.4; § 8.2 S12) |
| #242 | DIFFERS | census: six `security` jobs, and deploy's `gitleaks` job | FIXED (§ 10 Q7) |

Lane A's notes on claims it graded HOLDS were applied as well:
- 0.10.1's publish state (#1, § 1.5);
- 0.10.1's wording of two messages (#45 in § 3.1, #139 in § 3.10);
- 0.10.1's 114 test functions (#208, § 7.3);
- the widened pins (#233-#236, § 9.2).

Nothing is UNCONFIRMED, REJECTED or OPEN.
- Each of Lane B's findings re-derived.
- Of Lane A's 21, round 1 could not re-derive three from an artifact: #99, #221 and #239.
  - Round 2 re-derived #221 and #239 from artifacts round 1 had not opened (§ 13.10).
  - #99 still rests on memory.
- #85's mechanism was shown, and its observation marked.

### 13.6 Measurement disputes and interpretation disputes

- **Measurement disputes**, settled by opening the artifact. B4's count of quick-start invocations (eight, against
  seven commands in the file). B12's proposed pin, which the census showed would fail today.
- **Interpretation disputes**, settled by judgment:
  - Whether B1's, B2's and B7's rules should reach 0.10.x's own shapes. They do, as both lanes' evidence supports,
    and R1 names them as exceptions.
  - Whether B3 and B4, which describe future or bypassing routes rather than a failure today, are MAJOR. They stay
    MAJOR, because each left a safety property resting on something no test pinned.

### 13.7 Unresolved dissent

- **Between the lanes: none.** Where they overlap, Lane B's "what held up" agrees with Lane A's HOLDS, for example on
  the canopy and deploy citations and on § 6.2's property 4.
- **Departures from a lane's proposed fix:** three, all recorded in § 13.5. B2's check sits in `lane_from_job()`,
  B12's pin is narrower, and B14 rejects the dev version. None disputes a measurement.
- **One judgment for the Overtoad to see:** R1's three deliberate exceptions. Round 2 debated them, and § 13.13 now
  carries the decision with round 2's amendment.

### 13.8 What the evidence cannot support

- Nothing of 0.11.0 is built. Every 0.11.0 behavior here, the corrections included, is argued from this text against
  the 0.10.1 code it modifies.
- Lane B could not run any of these:
  - the 0.11.0 engine;
  - a macOS runner;
  - Playwright's executable probe;
  - port checks behind a firewall that drops packets;
  - a real Python 3.12 cleanup abort, which it simulated with `os.abort()` after the report was written.
- Lane A did no real test run, so cascor's six tests (§ 3.5), canopy's exit 134 and any live-service effect are
  unmeasured. The reconciler ran no test either.
- Every measurement ran once, on one Linux host.
- The rulings of 2026-11-30 (§ 9.4, § 10) live in this host's Claude Code session transcripts. A reviewer on this
  host can open them, as round 2 did, but they are in no repository and on no other machine. Before round 2 this
  line said no reviewer could open them (Lane A-1 #133).
- § 7.5's run leg is specified, not built. Until S1 builds it, § 7 proves only what § 7.2 proves.
- Round 1's corrections were reviewed by round 2 (§ 13.9-13.11). Round 2's own corrections are not yet reviewed, and
  round 3 exists for them.

### 13.9 Round 2: lanes, entry points, instruments and sample sizes

Round 2 ran on 2026-11-30 against juniper-ml#2737's head `9b1be5e8`, round 1's revision. Following procedure § 4, it
was briefed on round 1's 44 corrections alone (`round2_brief.txt`). It used three agents, one per entry point, and the
reconciler.

| Lane | Agents | Entry point | Output and counts |
|---|---|---|---|
| A, entry point 1 | 1 | the corrections' new citations, each traced to its artifact | `round2_a1/findings.txt`: 136 checked, of which 120 HOLDS, 2 MOVED, 13 DIFFERS and 1 UNTRACEABLE; and 11 contradictions (X1-X11) |
| A, entry point 2 | 1 | the raw workflow trees, the engine source, and git and PR history, not the design's text. Its four censuses were written before the brief or the design was opened | `round2_a2/findings.txt`: 53 graded, of which 45 HOLDS, 5 DIFFERS, 1 NO ARTIFACT and 2 UNTRACEABLE; and 6 observations (O1-O6) |
| B, adversarial | 1 | the corrections' diff, then the 0.10.1 engine, then execution. It attacked the mechanism corrections C1-C7, C21, C23 and C38, with an opposing brief for C38 | `round2_b/findings.txt`: 12 findings, of which 0 BLOCKER, 2 MAJOR (R2B-1, R2B-2) and 10 MINOR (R2B-3 to R2B-12); and the C38 debate |
| Reconciler (procedure § 5) | 1, the session that revised this document | every single-lane finding re-derived by a command or a read before any action | this revision; `reconciler_round2/` |

**Instruments, and whether each could have produced a different answer:**
- **Lane A-1**:
  - line reads at each cited sha;
  - bash probes, each with a flip (with and without `set +e`, with and without an `echo` between command and capture);
  - a fake canopy on 0.10.1, with three variants of its unit step;
  - this host's two session transcripts, and GitHub's Actions limits page.
- **Lane A-2**:
  - four censuses: rc captures, `timeout-minutes`, deploy's live reach, and the engine's return-code and environment
    sites;
  - each cross-checked by a second instrument and by planted cases, all of which it found: 20 of 20, 2 of 2, 3 of 3,
    and 9 of 9 (5 environment and 4 return-code shapes);
  - the 0.10.1 engine's own `discover()` on deploy's real workflows, with a canopy control that raises.
- **Lane B**:
  - the real 0.10.1 engine on fake checkouts, and on data-client's real spec, with stub interpreters;
  - GNU bash 5.3.9, and pytest 9.0.3 with pytest-cov 7.1.0;
  - a model of § 3.3's text for R2B-2 and R2B-10, since 0.11.0 is unbuilt.
- **The reconciler**:
  - line reads of the engine and of the fetched sibling files at round 1's shas and the PR heads;
  - bash, and the 0.10.1 engine's own `_quiet_line()`, `_parts()` and `shell_need()`;
  - this host's `/bin/sh`, and pytest-cov's `--cov` definition;
  - GitHub's Actions limits page, which it fetched;
  - the two transcripts, read only for their answer records;
  - the local cascor conversion, read-only.
- Each census could report a finding, and each did: `check()`'s fourth early exit; fenced `pytest tests/` lines in
  seven files, five of them outside `notes/`; and two dead captures in juniper-ml's own CI (§ 13.12).

**Sample sizes.**
- Lane B read 154 workflow files and Lane A-2 138, each at round 1's shas plus the two PR heads.
- Lane A-2 counted 61 lane jobs and read deploy's 44 test files.
- The engine is the 3,263-line 0.10.1 file.
- Each experiment ran once, on one Linux host.

**Iterations:** 2 (§ 13.4).

### 13.10 Round 2: dispositions

Three findings were reported by two or three lanes independently, and count as confirmed: `check()`'s missing exit,
S13a's ordering, and the unspecified FAIL detail of a signal death. The reconciler re-derived every single-lane finding
before acting on it. "Re-derived by" names how. A section name means FIXED there.

| Finding | Lanes | Kind | Re-derived by | Disposition |
|---|---|---|---|---|
| R2B-1 | B; A-1 X9 on the order | MAJOR | deploy@`74a80119`: `scripts/test_canopy_recurrence_smoke.sh:585-590` (step 5 replaces the CMD and judges by exit status); `docker-compose.yml:1124`, `:1142-1144`; `Dockerfile.test:93` (a CMD, no `ENV`) | FIXED (§ 8.2 S13a; § 6.5; § 4.7; § 10): S13a carries the documented commands and sets its opt-in where a command that replaces the CMD inherits it |
| R2B-2 | B | MAJOR | § 3.3's round-1 text: a lane "takes the settings of its own name's key" | FIXED (§ 3.3 Keys and tests; § 6.2; § 6.3): keys merge field by field |
| R2B-3 | B; A-2 O2 | MINOR | bash: `bash -l`, `set +o errexit` and `set +eu` each reach the capture | FIXED (§ 3.1; § 2 R1): B2 models errexit from the step's shell and its `set` lines |
| R2B-4 | B | MINOR | 0.10.1 `_quiet_line()` and `_parts()` on a subshell `( set +e )` and on an or-list that ends in `set +e`; bash | FIXED (§ 3.1, a logical-line rule; tests; mutant) |
| R2B-5 | B; A-1 X8; A-2 O5 | MINOR | 0.10.1 `:2604` (`exit {rc}`) | FIXED (§ 3.1 Running and tests; § 2 R1; § 7.5): an unaccepted death keeps `exit -N` |
| R2B-6 | B; A-1 #56, X4; A-2 C21 | MINOR | 0.10.1 `check()` exits at `:2133`, `:2141`, `:2149`, `:2155`, `:2175` | FIXED (§ 3.3 c and tests; § 6.3; § 13.5 #77) |
| R2B-7 | B | MINOR | pytest-cov's `--cov` takes an optional value (`nargs='?'`) | FIXED by R2B-8's fix (§ 3.3 b): a variant drops `--cov` |
| R2B-8 | B | MINOR | data-client@`65da1d52` ci.yml `:269`, `:283`, `:302`; 0.10.1 `:2304` | FIXED (§ 3.3 b and tests): a variant runs coverage-off |
| R2B-9 | B | MINOR | 0.10.1 `resolve_program()` `:2215-2216` | FIXED (§ 7.5; § 9.4): `--no-coverage` in the leg; `--log-dir` masked |
| R2B-10 | B | MINOR | § 3.3's round-1 text | FIXED (§ 3.3 Keys and tests): every matching key merges; a key naming a variant is refused; a strategy's own settings come first |
| R2B-11 | B; the census also A-2's | MINOR | deploy@`74a80119` workflows: no step starts a stack | FIXED (§ 6.2; § 6.4): a stack-starting lane must be named |
| R2B-12 | B; A-1 #81, X3; A-2 C4 | MINOR | deploy@`74a80119` `notes/HARDCODED_VALUES_REFACTOR_PLAN.md:87`, `notes/THREAD_HANDOFF_PROCEDURE.md:143`, `:187` | FIXED (§ 4.7): the pin's predicate and scope |
| C38 debate | B | judgment | the R1 census, rebuilt by A-2 | FIXED (amendment a: § 3.1, § 2); OPEN for the Overtoad (amendment b: § 13.13) |
| C38 wording | A-2 | DIFFERS | juniper-ml `docs-full-check.yml:139`, `:247`, `:264`, `:383` (unittest) and `:201`, `:319` | FIXED (§ 2 R1): the census's scope is a step a lane reads |
| § 4.5 vs § 6.5 | A-2 | DIFFERS | deploy `tests/test_availability.py:20`, `:38` | FIXED (§ 4.5) |
| R2 completeness | A-2; A-1 X10 | DIFFERS | juniper-ml `tests/test_run_tests.py:144`; data#555 `:373`, `:378`; harcot#29 `:315`, `:320` | FIXED (§ 2 R2) |
| C40 | A-2 NO ARTIFACT; A-1 #118 found it | NO ARTIFACT | transcript `9d035f2c-….jsonl`, record 467 | FIXED (§ 10): cited |
| C18 | A-2 UNTRACEABLE; A-1 #7 found it | UNTRACEABLE | the local cascor worktree's `util/run_tests.py:74` | FIXED (§ 1.1; § 8.2 S0; § 9.4): cited |
| C25 | A-2 | UNTRACEABLE | not re-derived: it needs a cascor test run | No change: § 3.5 already marks it as resting on memory |
| pin adjacency | A-2 | caveat | deploy `tests/test_compose_bind_posture_attestation.py:128` | FIXED (§ 6.4) |
| O1 | A-2 | observation | juniper-ml `docs-full-check.yml:153-155`, `:200-201`, `:283-285`, `:318-319`; bash | OUT OF SCOPE (§ 13.12) |
| O3 | A-2 | observation | recurrence@`f8536a1f` `sequence-safety.yml:150` | FIXED (§ 3.1): a trailing comment is allowed |
| O4 | A-2 | observation | 0.10.1 `:1429`, `lane_from_job()`'s only caller | FIXED (§ 3.7) |
| O6 | A-2 | observation | 0.10.1 `:2016-2018` and § 3.3's text | FIXED (§ 3.3 a and tests) |
| #4, X11 | A-1 | DIFFERS | the corrections' bare 0.10.1 lines | FIXED (header; § 1.5; § 3.1; § 3.3 c; § 3.11; § 7.5; § 13.2) |
| #31 | A-1 | DIFFERS | 0.10.1 `shell_need()` on the nested block's line | FIXED (§ 3.1) |
| #91 | A-1 | DIFFERS | canopy@`16cba617` `security-scan.yml:27` | FIXED (§ 4.4) |
| #101 | A-1 | MOVED | `main`'s test file, `:1167` | FIXED (§ 1.5) |
| #106, #107, #131, X1 | A-1 | DIFFERS | GitHub's Actions limits page | FIXED (§ 8.3; § 13.2; § 13.3; § 13.5) |
| #114, #115, X5 | A-1 | DIFFERS | cascor@`2519ffb4` `ci-cascor-model.yml:157`, `ci-protocol.yml:90`; 0.10.1 `:1216-1226` | FIXED (§ 9.2) |
| #116, #132, #133, X2 | A-1 | DIFFERS | transcript `5a2fc6aa-….jsonl`, record 3433 | FIXED (§ 9.4; § 13.3; § 13.5; § 13.8) |
| #134 | A-1 | MOVED | 0.10.1 `:2267-2268`, `:2272` | FIXED (§ 13.5) |
| #135 | A-1 | DIFFERS | `round2_brief.txt:15` | FIXED (§ 13.4) |
| #136 | A-1 | UNTRACEABLE | a process claim | FIXED (§ 13.2; § 13.3): attributed to the orchestrator's brief |
| X6 | A-1 | contradiction | § 4.1's spec against § 8.2's steps | FIXED (§ 8.2) |
| X7 | A-1 | contradiction | § 9.4 against § 13.8 | FIXED (§ 9.4) |

Nothing is UNCONFIRMED or REJECTED. One item is OPEN for the Overtoad: the ratification (§ 13.13).

### 13.11 Round 2: dissent, choices, and what the evidence cannot support

**The C38 debate (Lane B, both sides argued on one census).**
- *Against the exceptions:*
  - they buy nothing measurable today;
  - they cost R1 its mechanical criterion, under which any 0.10.1-to-0.11.0 difference is a bug;
  - exception 1 over-refused (R2B-3);
  - they postdate rulings made on an absolute R1.
- *For them:*
  - each closes a measured mismatch with CI, in the direction the runner exists to prevent;
  - restricting them to 0.11.0's own shapes would make one hazard two rules;
  - B1 cannot be restricted at all;
  - their cost today is nil.
- *Verdict*, Lane B's and adopted: keep them, with two amendments. (a) B2 models errexit (§ 3.1). (b) The Overtoad
  ratifies the exceptions (§ 13.13).
- The case against stays recorded here, as unresolved, until that ratification.

**Choices the reconciler made among a finding's options:**
- **R2B-1**: S13a carries the documented commands. Its other option, landing S13a together with S14, would leave
  the bare route open until 0.11.0 is on PyPI, and Q12's accepted answer makes S13a a separate PR. § 13.13 lists it.
- **R2B-2 and R2B-10**: every matching key merges, rather than "the first glob, then the name". So no glob is ever
  shadowed, and R4 needs no dead-key rule.
- **R2B-3**: errexit is modeled, rather than keeping the over-refusal and saying so.
- **R2B-7 and R2B-8**: a variant runs coverage-off (R2B-8's fix), which also removes R2B-7's case. Putting the paths
  first is then unnecessary.
- **R2B-9**: the leg runs with `--no-coverage`, rather than with a STUB that writes coverage data.
- **R2B-11**: a § 6.4 pin forces a decision, rather than a change to `"*"`.
- **R2B-12**: `notes/` is out of the pin's scope, rather than retargeting dated records.

**Between the lanes.** There was no contradiction about a measurement. Lane A-2 graded C40 NO ARTIFACT and C18
UNTRACEABLE; Lane A-1 found both artifacts, and the reconciler opened them.

**What round 2's evidence cannot support:**
- Nothing of 0.11.0 is built. R2B-2 and R2B-10 rest on a model of § 3.3's text, and every round-2 correction is argued
  against 0.10.1's code.
- § 7.5's `--changed` leg was not exercised; no lane made scratch commits.
- S13a's opt-in is not chosen yet. Its interplay with the smoke script and the test image is argued from the files,
  not run.
- No deploy or canopy test ran, and there was no macOS runner, Playwright probe or real Python 3.12 abort.
- The dialogs' record lives only in this host's transcripts.
- Each measurement ran once, on one host.
- Round 2's corrections are unreviewed; round 3 exists for them.

### 13.12 Out of scope: a juniper-ml CI defect round 2 found

This is not this design's to fix. It is noted here for a separate juniper-ml fix.
- **The defect.** juniper-ml's `.github/workflows/docs-full-check.yml` job `full-validation` captures exit codes with
  `rc=$?` at `:201` and `:319`, with no `set +e`. The steps run under the default `bash -e {0}`, and their
  `set -uo pipefail` (`:155`, `:285`) leaves errexit on.
- **The consequence.** The first failing consumer subshell (`:200`, and the one closing at `:318`) ends the step
  before its `rc=$?` runs. So the thresholds `DOWNSTREAM_FAIL_THRESHOLD` (`:153`, checked at `:219`) and
  `DOWNSTREAM_CI_TOOLS_FAIL_THRESHOLD` (`:283`, checked at `:337`) never apply, and one failing consumer fails the
  job.
- **The evidence.** Lane A-2 reproduced this with a planted script. The reconciler reproduced the mechanism in bash:
  under `bash -e` with `set -uo pipefail`, a failing subshell ends the step with 1 before the capture.
- **Its relation to this design.** It is B2's mechanism in a real workflow. No lane reads the workflow, so the
  engine never meets it, and R1's census scope excludes it (§ 2).

### 13.13 For the Overtoad

These are the decisions this design now awaits, in one place:
1. **Ratify R1's three exceptions, as amended** (§ 2; the debate in § 13.11).
   - B1's 128+N reading, with an unaccepted death's detail kept as `exit -N`.
   - B2's errexit rule, which now reads the step's shell and accepts `set +o errexit` and `+` flag groups.
   - B7's next-line rule.
   - They postdate ruling B. Rounds 1 and 2 find none of them in any step a 0.10.x spec's lanes read today.
   - The alternative applies B1 and B2 to 0.11.0's new shapes alone, and keeps 0.10.x's mismatches with CI.
2. **Two public-API additions.**
   - `RepoSpec.workflow_timeouts` (§ 3.7).
   - Glob keys in `lane_settings` (§ 3.3). Round 2 made keys merge field by field: every matching glob, then the
     lane's own name, a later key winning per variable.
3. **New from round 2: S13a's scope.** Q12's deploy PR now also changes deploy's documented integration commands, and
   its test image or compose file (§ 8.2). That lets it land before S14 without those commands passing with every live
   test skipped. The alternative is to land S13a together with S14, which leaves the bare `pytest tests/` route open
   until 0.11.0 is on PyPI.
4. **New from round 2: a separate juniper-ml fix**, for `docs-full-check.yml`'s dead captures (§ 13.12): whether, and
   when, to schedule it.

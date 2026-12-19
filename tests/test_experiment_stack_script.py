"""
Tests for util/experiment_stack.bash

Contract + behavioural tests for the per-run experiment stack launcher (Wave 2.1 of
``notes/JUNIPER_2026-07-29_JUNIPER-ECOSYSTEM_CASCOR-RECURRENCE-CLI-TEST-VALIDATION-EXPERIMENTATION-PLAN.md``).
The launcher's live ``--up`` path starts real juniper-data / juniper-cascor /
juniper-recurrence servers out of conda envs on real ports, so — as with
``test_isolated_stack_script.py`` and ``test_juniper_plant_all.py`` — this suite
NEVER brings a stack up, never touches docker, and never contacts the network. It
pins:

- ``bash -n`` cleanliness and the CLI misuse matrix (exit 2);
- the §9.3 port ranges and the §6.4 RUN_DIR contract by text inspection;
- the §6.1 launch recipes (exact env sets per service) by text inspection;
- **F-6**: pidfiles hold the LISTENER pid resolved from ``ss`` after the health
  gate — never the ``$!`` of the backgrounded ``cd … && nohup … &`` subshell;
- the §7.3 bridge: suffix-based ``_monitoring$`` network discovery, the exact
  socat relay command, relay pidfiles under ``RUN_DIR/relays/``;
- the §7.2 target file (rendered for real, parsed as JSON, four labels);
- the operator-safety invariants: no ``JuniperProject.pid``, no canopy, no repo
  ``.env`` write, no operator port;
- ``--dry-run --up`` behaviourally: every launch class printed with allocated
  ports expanded while the run root, the lock root and the targets dir stay
  untouched;
- ``allocate_port`` lockdir semantics with a stubbed ``ss``;
- teardown behaviourally: pidfile-first (a stubbed ``ss`` reports NO listener, so
  only the pidfile path can kill the process), target-file removal, lockdir
  release, artifacts preserved, and the kill-by-port fallback when the pidfile
  path refuses a reused PID whose cmdline no longer matches.
- live ``data_up`` / ``cascor_up`` / ``recurrence_up`` compose (F-6 listener pid
  via ``ss`` after health, §6.1 env recipes) with PATH-stubbed env bins — no real
  conda / network / docker;
- ``do_up`` partial-failure → ``teardown_run`` (locks released, recorded data
  listener killed) when a later service fails require_env_bin.
- the W0.2 recurrence env preflight: ``recurrence_up`` runs
  ``util/recurrence_env_preflight.bash`` (via ``bash`` -- it is committed 0644) against the
  console script's interpreter AFTER the bin check and BEFORE ``serve``; a stale env fails the
  leg with the findings in stdout and ``$RUN_DIR/logs/launch.log``, and ``--skip-env-preflight``
  / ``JUNIPER_EXP_SKIP_ENV_PREFLIGHT=1`` turn them into WARNINGs and serve anyway. The script's
  own branch matrix lives in ``tests/test_recurrence_env_preflight.py``.
- W1.10 (F-D9 / F-L11): ``recurrence_up`` hands serve ``JUNIPER_RECURRENCE_SNAPSHOTS_DIR=$RUN_DIR/snapshots``
  and ``JUNIPER_RECURRENCE_LOG_LEVEL`` / ``_LOG_FORMAT`` when -- and only when -- the launcher's
  environment sets them (absent, never empty, when unset), recording all three in
  ``env/launch.env``, ``ports.json`` and the announce line.
- W1.9 (F-D4): after the preflight passes, ``recurrence_up`` rewrites ``ports.json`` with a
  ``recurrence_launch`` record (env, CLI, interpreter, model version probed without ``-s`` from
  ``/``, snapshots dir, log settings, config file) through the one ``write_ports_json`` writer, so no
  other key changes; a refused env, or a record that cannot be written, never reaches serve.
  ``ports.json`` keeps the exact text its sed/grep consumers read.
- OR-list fail-closed: ``*_up || failed=1`` disables ``set -e`` inside each
  ``*_up``, so critical steps must ``|| return 1`` (health-timeout + live listener
  must not false-green; activate_conda must not mask conda failure; bridge failure
  after healthy services must still teardown).

Hermetic mechanics: ``JUNIPER_EXP_RUN_ROOT`` / ``JUNIPER_EXP_LOCK_ROOT`` /
``JUNIPER_EXP_DEPLOY_DIR`` / ``JUNIPER_EXP_PROJECT_DIR`` redirect every path into a
temp dir, ``JUNIPER_EXP_CONDA_DIR`` points at a fixture env tree, and
``ss``/``curl``/``docker``/``socat`` are PATH stubs (keep ``/usr/bin:/bin`` for
``mkdir``/``sed``/``stat``/``tr``). The only real processes any test creates are
detached ``sleep`` children it spawned itself and always reaps.
"""

from __future__ import annotations

import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import textwrap
import time
import unittest
import unittest.mock
from pathlib import Path

from tests.process_cleanup import force_kill, group_kill_refusal, is_running, kill_group, proc_stat
from tests.recurrence_env_fakes import (
    CUDA_BINDINGS_LINE,
    IMPORT_ERROR_LINE,
    MODEL_PIN_LINE,
    PINS_OK,
    PINS_STALE,
    PREFLIGHT_SCRIPT,
    SERVICE_CORE_PIN_LINE,
    SKIP_MARKER,
    read_calls,
    write_fake_python,
)
from tests.redacted_env import RedactedEnv

SCRIPT_PATH = Path(__file__).resolve().parent.parent / "util" / "experiment_stack.bash"
SCRIPT_TEXT = SCRIPT_PATH.read_text()
SCRIPT_TIMEOUT_SECONDS = 20
TEARDOWN_TIMEOUT_SECONDS = 45
# Full --up with a short health timeout + tear-down of a stubbed listener.
DO_UP_PARTIAL_TIMEOUT_SECONDS = 30
LIVE_UP_TIMEOUT_SECONDS = 30


def _strip_comment_lines(text: str) -> str:
    """Drop whole-line ``#`` comments so structural invariants test CODE, not prose.

    The script documents the very hazards these tests forbid (``JuniperProject.pid``,
    the operator ports, the ``$!`` wrapper-pid trap), so a naive substring assertion
    over the raw text would be tripped by its own documentation.
    """
    return "\n".join(line for line in text.splitlines() if not line.lstrip().startswith("#"))


def _env_lines_for_key(env_text: str, key: str) -> list:
    """Return only the ``KEY=...`` lines of a captured env blob (F-E2E-005).

    The live-up stubs capture ``env | grep -E '^(...|JUNIPER_)'`` and that grep
    also captures ambient secrets (``JUNIPER_ML_PYPI`` / ``JUNIPER_ML_TEST_PYPI``
    tokens). A failing ``assertIn(needle, env_text)`` renders the WHOLE blob --
    the exact leak class ``tests/redacted_env.py`` exists to prevent -- so every
    assertion over a captured env compares against the lines for its own key,
    and a failure renders nothing but those.
    """
    return [line for line in env_text.splitlines() if line.split("=", 1)[0] == key]


SCRIPT_CODE = _strip_comment_lines(SCRIPT_TEXT)


def _extract_experiment_fn(name: str) -> str:
    """Pull a live ``<name>() { ... }`` body from experiment_stack.bash (no harness drift).

    Named distinctly from the sibling launcher suites' extractors so a merge can
    never silently alias the wrong helper.
    """
    match = re.search(
        rf"^{re.escape(name)}\(\) \{{.*?\n\}}\n",
        SCRIPT_TEXT,
        flags=re.MULTILINE | re.DOTALL,
    )
    if match is None:
        raise AssertionError(f"{name} function not found in experiment_stack.bash")
    return match.group(0)


def _run(*args: str, env_extra: "dict[str, str] | None" = None) -> subprocess.CompletedProcess:
    env = RedactedEnv(os.environ)
    if env_extra:
        env.update(env_extra)
    return subprocess.run(
        ["/bin/bash", str(SCRIPT_PATH), *args],
        capture_output=True,
        text=True,
        env=env,
        timeout=SCRIPT_TIMEOUT_SECONDS,
    )


def _write_stub(path: Path, body: str) -> None:
    path.write_text(body)
    path.chmod(0o755)


def _stage_stub_bin(root: Path, *, busy_ports: "list[int] | None" = None) -> Path:
    """PATH stub dir: ``ss`` (reports only ``busy_ports``), plus inert curl/docker/socat."""
    stub_bin = root / "path-stubs"
    stub_bin.mkdir(parents=True, exist_ok=True)
    busy = " ".join(str(port) for port in (busy_ports or []))
    # ss is called as `ss -tlnH "sport = :<port>"` / `ss -tlnpH "sport = :<port>"`;
    # echo a LISTEN line only for a port in the fixture's busy list.
    _write_stub(
        stub_bin / "ss",
        f'#!/usr/bin/env bash\nbusy="{busy}"\nwant=""\nfor arg in "$@"; do\n  case "$arg" in\n    *sport*) want="${{arg##*:}}" ;;\n  esac\ndone\nfor port in $busy; do\n  if [[ "$port" == "$want" ]]; then\n    echo "LISTEN 0 128 127.0.0.1:${{port}} 0.0.0.0:* users:((\\"python\\",pid=424242,fd=3))"\n    exit 0\n  fi\ndone\nexit 0\n',
    )
    _write_stub(stub_bin / "curl", "#!/usr/bin/env bash\nexit 0\n")
    _write_stub(stub_bin / "docker", "#!/usr/bin/env bash\nexit 0\n")
    _write_stub(stub_bin / "socat", "#!/usr/bin/env bash\nexec sleep 60\n")
    return stub_bin


def _stage_conda_fixture(root: Path) -> Path:
    """Fixture conda tree with the three env bins the launcher resolves directly."""
    conda_dir = root / "conda"
    for env_name, bins in (
        ("JuniperData", ("python",)),
        ("JuniperCascor1", ("uvicorn", "juniper-recurrence")),
    ):
        bin_dir = conda_dir / "envs" / env_name / "bin"
        bin_dir.mkdir(parents=True, exist_ok=True)
        for bin_name in bins:
            # ``-c`` answers ``data_up``'s free-threading probe (1 = free-threaded); without
            # it the probe's command substitution would block on the sleep below.
            _write_stub(bin_dir / bin_name, '#!/usr/bin/env bash\nif [[ "${1-}" == "-c" ]]; then echo 1; exit 0; fi\nexec sleep 60\n')
    return conda_dir


def _stage_live_path_stubs(root: Path, listeners_dir: Path) -> Path:
    """PATH stubs for live ``*_up``: curl waits for listener pidfile; ``ss`` reads it.

    The env-bin stub registers ``$$`` under ``listeners_dir/<port>.pid`` *after* it is
    backgrounded. ``wait_for_health`` can beat that write on the first poll if curl is
    always-OK — then ``record_listener_pid`` fails with "no listener pid resolved via ss".
    Curl therefore polls the pidfile (up to ~1s) before exiting 0; missing → exit 22 so
    the health loop retries.
    """
    stub_bin = root / "live-path-stubs"
    stub_bin.mkdir(parents=True, exist_ok=True)
    listeners_dir.mkdir(parents=True, exist_ok=True)
    _write_stub(
        stub_bin / "ss",
        textwrap.dedent(f"""\
            #!/usr/bin/env bash
            want=""
            for arg in "$@"; do
              case "$arg" in
                *sport*) want="${{arg##*:}}" ;;
              esac
            done
            [[ -n "$want" ]] || exit 0
            pidfile="{listeners_dir}/$want.pid"
            if [[ -f "$pidfile" ]]; then
              pid="$(cat "$pidfile")"
              echo "LISTEN 0 128 127.0.0.1:${{want}} 0.0.0.0:* users:((\\"python\\",pid=${{pid}},fd=3))"
            fi
            exit 0
            """),
    )
    _write_stub(
        stub_bin / "curl",
        textwrap.dedent(f"""\
            #!/usr/bin/env bash
            url=""
            for arg in "$@"; do
              case "$arg" in
                http://*|https://*) url="$arg" ;;
              esac
            done
            # http://127.0.0.1:68110/v1/health -> 68110
            port="$(printf '%s' "$url" | sed -n 's#.*://[^/:]*:\\([0-9][0-9]*\\)/.*#\\1#p')"
            [[ -n "$port" ]] || exit 0
            pidfile="{listeners_dir}/$port.pid"
            for _ in 1 2 3 4 5 6 7 8 9 10; do
              if [[ -f "$pidfile" ]]; then
                exit 0
              fi
              sleep 0.1
            done
            exit 22
            """),
    )
    _write_stub(stub_bin / "docker", "#!/usr/bin/env bash\nexit 0\n")
    _write_stub(stub_bin / "socat", "#!/usr/bin/env bash\nexec sleep 60\n")
    return stub_bin


def _write_listening_env_bin(path: Path, *, listeners_dir: Path, marker_dir: Path, label: str) -> None:
    """Conda env bin that registers ``$$`` for ``ss`` then sleeps (F-6 live compose).

    Also answers ``data_up``'s free-threading probe (``-c ...``) before the ``--port``
    parsing: the default answer is 1 (free-threaded) so the ``PYTHON_GIL=0`` pins hold,
    and a ``gil_probe_answer`` marker file overrides it to rehearse a stock CPython.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    _write_stub(
        path,
        textwrap.dedent(f"""\
            #!/usr/bin/env bash
            set -euo pipefail
            if [[ "${{1-}}" == "-c" ]]; then
              if [[ -f "{marker_dir}/gil_probe_answer" ]]; then cat "{marker_dir}/gil_probe_answer"; else echo 1; fi
              exit 0
            fi
            port=""
            prev=""
            for arg in "$@"; do
              if [[ "$prev" == "--port" ]]; then
                port="$arg"
              fi
              prev="$arg"
            done
            [[ -n "$port" ]] || {{ echo "missing --port in $*" >&2; exit 2; }}
            mkdir -p "{listeners_dir}" "{marker_dir}"
            printf '%s\\n' "$@" >"{marker_dir}/{label}.args"
            {{
              printf 'PWD=%s\\n' "$PWD"
              # Prefix match for JUNIPER_* (not JUNIPER_=); keep PYTHON_GIL / LD_LIBRARY_PATH / PATH.
              env | grep -E '^(PYTHON_GIL|LD_LIBRARY_PATH|PATH|JUNIPER_)' || true
            }} >"{marker_dir}/{label}.env"
            printf '%s\\n' "$$" >"{listeners_dir}/${{port}}.pid"
            exec sleep 60
            """),
    )


class TestSyntax(unittest.TestCase):
    """The script must pass ``bash -n`` cleanly."""

    def test_bash_syntax(self) -> None:
        result = subprocess.run(
            ["bash", "-n", str(SCRIPT_PATH)],
            capture_output=True,
            text=True,
            timeout=SCRIPT_TIMEOUT_SECONDS,
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)

    def test_strict_mode_and_nounset_guard(self) -> None:
        self.assertIn("set -euo pipefail", SCRIPT_TEXT)
        # Fail-closed activate: every path restores nounset (not +u/+u). A bare
        # ``conda activate`` failure followed by ``set -u`` would return 0 under
        # OR-list callers and let services launch on the ambient PATH.
        body = _extract_experiment_fn("activate_conda")
        self.assertIn("set +u", body)
        self.assertRegex(
            body,
            r"if ! conda activate[^\n]+; then\n\s*set -u\n",
            msg="activate_conda failure arm must restore set -u before return 1",
        )
        self.assertRegex(
            body,
            r"fi\n\s*set -u\n\}\n",
            msg="activate_conda success arm must restore set -u after conda activate",
        )


class TestPortRanges(unittest.TestCase):
    """The §9.3 experiment ranges, verbatim and disjoint from every operator port."""

    def test_ranges_match_plan_section_9_3(self) -> None:
        for line in (
            "DATA_PORT_MIN=8110",
            "DATA_PORT_MAX=8139",
            "CASCOR_PORT_MIN=8230",
            "CASCOR_PORT_MAX=8259",
            "RECURRENCE_PORT_MIN=8260",
            "RECURRENCE_PORT_MAX=8289",
        ):
            self.assertIn(line, SCRIPT_TEXT, msg=f"missing §9.3 range constant: {line}")

    def test_no_operator_port_anywhere(self) -> None:
        # 8100 data / 8200 cascor default / 8201 operator cascor / 8210 recurrence
        # default + worker health / 8050 + 8051 canopy must never appear.
        for port in ("8050", "8051", "8100", "8200", "8201", "8210"):
            self.assertNotRegex(
                SCRIPT_CODE,
                rf"(?<![0-9]){port}(?![0-9])",
                msg=f"operator port {port} must never appear in the experiment launcher",
            )


class TestOperatorSafetyInvariants(unittest.TestCase):
    """The plan §9.1 hazards this launcher must be structurally incapable of hitting."""

    def test_never_references_juniper_project_pid(self) -> None:
        # H-10: JuniperProject.pid belongs to juniper_plant_all.bash / juniper_chop_all.bash.
        self.assertNotIn("JuniperProject.pid", SCRIPT_CODE)

    def test_never_starts_canopy(self) -> None:
        self.assertNotIn("canopy_up", SCRIPT_CODE)
        self.assertNotIn("JUNIPER_CANOPY_", SCRIPT_CODE)

    def test_never_writes_a_dot_env(self) -> None:
        # H-3: cascor loads .env from CWD, so the launcher passes process env only.
        # (RUN_DIR/env/launch.env is a run record, not a dotfile a pydantic-settings
        # source would ever load — the guard targets `/.env` and bare `.env` writes.)
        self.assertNotRegex(SCRIPT_TEXT, r">>?\s*\"?[^\"\n]*/\.env\b")
        self.assertNotRegex(SCRIPT_TEXT, r">>?\s*\"?\.env\b")

    def test_teardown_never_deletes_artifacts(self) -> None:
        teardown = _extract_experiment_fn("teardown_run")
        self.assertNotIn("rm -rf", teardown)
        self.assertIn("artifacts kept", teardown)


class TestRunDirContract(unittest.TestCase):
    """§6.2 run identity + §6.4 RUN_DIR layout."""

    def test_run_root_is_durable_state_not_tmp(self) -> None:
        # H-15: results must survive a reaped sandbox, so RUN_ROOT is under $HOME.
        self.assertIn('RUN_ROOT="${JUNIPER_EXP_RUN_ROOT:-${HOME}/.local/state/juniper-experiments}"', SCRIPT_TEXT)

    def test_lock_root_is_ephemeral_runtime_state(self) -> None:
        # The 2026-10-26 repo tmp/ rule: without a runtime dir the fallback is this checkout's tmp/,
        # never the system temp dir (TestLockRootFallback pins it behaviourally).
        self.assertIn('LOCK_ROOT="${JUNIPER_EXP_LOCK_ROOT:-${XDG_RUNTIME_DIR:-$(juniper_repo_tmp "${SCRIPT_DIR}")}/juniper-experiments}"', SCRIPT_TEXT)
        self.assertIn('source "${SCRIPT_DIR}/juniper_repo_tmp.bash"', SCRIPT_TEXT)

    def test_run_id_is_utc_timestamp_plus_four_hex(self) -> None:
        new_run_id = _extract_experiment_fn("new_run_id")
        self.assertIn("date -u +%Y%m%dT%H%M%SZ", new_run_id)
        self.assertIn("openssl rand -hex 2", new_run_id)

    def test_run_dir_layout_matches_section_6_4(self) -> None:
        create = _extract_experiment_fn("create_run_dir")
        for subdir in ("logs", "relays", "config", "env", "data", "equities-cache", "snapshots", "artifacts/plots", "artifacts/results"):
            self.assertIn(subdir, create, msg=f"§6.4 run-dir subdir missing: {subdir}")

    def test_pidfiles_live_in_the_run_dir(self) -> None:
        self.assertIn('"${RUN_DIR}/${svc}.pid"', SCRIPT_TEXT)

    def test_ports_json_written_before_launch(self) -> None:
        do_up = _extract_experiment_fn("do_up")
        self.assertLess(
            do_up.index("write_ports_json"),
            do_up.index("data_up"),
            msg="ports.json must be written before any launch so a partial run is still teardown-able",
        )

    def test_staging_failure_releases_held_port_locks(self) -> None:
        """Missing --config (or mkdir/cp failure) must not starve the experiment ranges.

        allocate_port creates *.lock dirs before ports.json exists; a set -e exit from
        stage_config without release_held_locks leaves locks that --down cannot recover.
        """
        do_up = _extract_experiment_fn("do_up")
        for step in ("create_run_dir", "stage_config", "write_ports_json"):
            self.assertRegex(
                do_up,
                rf"{step} \|\| \{{\s*release_held_locks",
                msg=f"{step} failure must call release_held_locks (ports.json may be absent)",
            )


class TestLaunchLines(unittest.TestCase):
    """The §6.1 canonical recipes, env set by env set."""

    def test_direct_env_bin_launch_form(self) -> None:
        self.assertIn("printf '%s' \"${CONDA_DIR}/envs/${env_name}/bin/${bin_name}\"", SCRIPT_TEXT)
        self.assertIn('CONDA_DIR="${JUNIPER_EXP_CONDA_DIR:-/opt/miniforge3}"', SCRIPT_TEXT)

    def test_data_launch_recipe(self) -> None:
        data_up = _extract_experiment_fn("data_up")
        self.assertIn("JUNIPER_DATA_STORAGE_PATH", data_up)
        self.assertIn("JUNIPER_DATA_METRICS_ENABLED=true", data_up)
        self.assertIn("JUNIPER_DATA_EQUITIES_CACHE_DIR", data_up)
        self.assertIn("PYTHON_GIL=0", data_up)
        self.assertIn("-m juniper_data --host 127.0.0.1 --port", data_up)
        self.assertIn("/v1/health", data_up)
        # APD-DATA-018 csv_import half: operators export these before --up; the child
        # inherits. data_up must not hardcode /data/imports or clobber a caller-set
        # ceiling / truncation opt-in (and must not unset them either).
        for var in (
            "JUNIPER_DATA_IMPORT_DIR",
            "JUNIPER_DATA_CSV_IMPORT_MAX_BYTES",
            "JUNIPER_DATA_CSV_IMPORT_ALLOW_TRUNCATION",
        ):
            self.assertNotIn(var, data_up, f"data_up must not set {var}; operators export it before --up")

    def test_cascor_launch_recipe(self) -> None:
        cascor_up = _extract_experiment_fn("cascor_up")
        # The uvicorn CLI owns the bind, so experiment YAML can never override it (§6.1).
        self.assertIn("api.app:create_app --factory --host 127.0.0.1 --port", cascor_up)
        self.assertIn("LD_LIBRARY_PATH=''", cascor_up)
        self.assertIn("JUNIPER_CASCOR_METRICS_ENABLED=true", cascor_up)
        self.assertIn("JUNIPER_CASCOR_AUTO_START=false", cascor_up)
        self.assertIn("JUNIPER_CASCOR_AUTO_START_DATA_SERVICE=false", cascor_up)
        # Wave 5.3 (W-6 wiring): per-run snapshots home — retires the shared src/snapshots debris (H-4).
        self.assertIn('JUNIPER_CASCOR_SNAPSHOTS_DIR="${RUN_DIR}/snapshots"', cascor_up)
        # Q-6 wiring (H-7): per-run file log — retires the shared logs/juniper_cascor.log that a
        # concurrent cascor process interleaves and rotates away (how the F-P1-3 arm A/B evidence
        # was lost). cascor#523 supplies the override this points at.
        self.assertIn('JUNIPER_CASCOR_LOG_DIR="${LOG_DIR}"', cascor_up)
        self.assertIn('JUNIPER_DATA_URL="${DATA_URL}"', cascor_up)
        self.assertIn('cd "${CASCOR_SRC_DIR}"', cascor_up)

    def test_q6_log_dir_exported_at_every_cascor_site(self) -> None:
        """The Q-6 export must appear at all three synchronized cascor_up sites.

        ``cascor_up`` states its launch env three times — the ``announce`` dry-run line, the
        ``record_launch_env`` array persisted to ``env/launch.env``, and the live ``nohup``
        invocation. Updating only the live one is the standing failure mode here (it is how the
        dry-run and the recorded env silently drift from what actually ran), and it is invisible
        to any test that greps the function as a whole. Pin the count, not the presence.
        """
        cascor_up = _extract_experiment_fn("cascor_up")
        self.assertEqual(
            cascor_up.count("JUNIPER_CASCOR_LOG_DIR"),
            3,
            "expected the Q-6 log-dir export at all 3 cascor_up sites (announce / record_launch_env / nohup)",
        )
        # Same invariant for its W-6 sibling — if that count ever changes, this test should be
        # updated deliberately rather than the two drifting apart unnoticed.
        self.assertEqual(cascor_up.count("JUNIPER_CASCOR_SNAPSHOTS_DIR"), 3)

    def test_dc_provenance_exported_at_every_cascor_site(self) -> None:
        """D-C: all five provenance vars, at all three synchronized cascor_up sites.

        Same standing failure mode as the Q-6 export above — updating only the live nohup
        leaves the dry-run line and the recorded ``env/launch.env`` describing a launch that
        did not happen. That matters more here than usual: ``env/launch.env`` is what an
        operator reads to find out which run identity a snapshot was written under, so a
        drifted copy is actively misleading rather than merely stale.
        """
        cascor_up = _extract_experiment_fn("cascor_up")
        # Vars the launcher OWNS are named once per site: ``NAME=${SOURCE:-}``.
        for var in ("JUNIPER_CASCOR_RUN_ID", "JUNIPER_CASCOR_GIT_SHA"):
            self.assertEqual(cascor_up.count(var), 3, f"expected {var} at all 3 cascor_up sites (announce / record_launch_env / nohup)")
        # Vars that PASS THROUGH name themselves twice per site — ``NAME=${NAME:-}`` — so
        # the expected count is 6, not 3. Asserting 3 here would fail against correct code.
        for var in ("JUNIPER_CASCOR_EXPERIMENT", "JUNIPER_CASCOR_CELL_ID", "JUNIPER_CASCOR_DATASET_ID"):
            self.assertEqual(cascor_up.count(var), 6, f"expected {var} at all 3 cascor_up sites, named twice each as a pass-through")

    def test_dc_provenance_survives_unset_run_identity(self) -> None:
        """Every provenance expansion must tolerate an unset variable under ``set -u``.

        ``cascor_up`` is also executed standalone by this suite's harness, where the file-scope
        ``RUN_ID=""`` / ``EXPERIMENT=""`` defaults do not exist. An unguarded ``${RUN_ID}``
        aborts the whole bring-up with ``unbound variable`` — which is how this was caught.
        """
        cascor_up = _extract_experiment_fn("cascor_up")
        self.assertNotIn("${RUN_ID}", cascor_up, "RUN_ID must be expanded as ${RUN_ID:-} so an unset value cannot abort cascor_up")
        self.assertNotIn("${EXPERIMENT}", cascor_up, "EXPERIMENT must be expanded with a :- default")

    def test_dc_git_sha_is_resolved_inline(self) -> None:
        """The SHA lookup must not live in a file-scope helper.

        The harness extracts ``cascor_up`` on its own, so anything it calls at file scope is
        undefined there and the bring-up dies. Keeping the lookup inline is the constraint,
        not a style preference.
        """
        cascor_up = _extract_experiment_fn("cascor_up")
        self.assertIn("rev-parse", cascor_up, "the git SHA must be resolved inside cascor_up, not via a file-scope helper")
        self.assertIn("|| true", cascor_up, "a missing git or non-repo checkout must yield empty, not fail the launch")

    def test_q6_log_dir_exists_before_cascor_launch(self) -> None:
        """The target dir must be created before the service starts.

        cascor derives its log path from the checkout root and a fresh worktree has no ``logs/``,
        so pointing the override at a directory that does not exist yet trades one failure for
        another. ``ensure_dir "${LOG_DIR}"`` already runs in ``cascor_up`` for the nohup redirect;
        this pins that it stays there, since the override now depends on it too.
        """
        cascor_up = _extract_experiment_fn("cascor_up")
        self.assertIn('ensure_dir "${LOG_DIR}"', cascor_up)
        ensure_at = cascor_up.index('ensure_dir "${LOG_DIR}"')
        # Anchor on the real invocation, not the bare word: the ``announce`` dry-run line carries a
        # trailing ``# nohup -> ...`` comment that precedes ensure_dir and would match first.
        # The D2 runtime-env array sits between ``nohup`` and the binary, so the anchor is the
        # ``nohup env "${runtime_env[@]}"`` prefix — still absent from the announce line.
        launch_at = cascor_up.index('nohup env "${runtime_env[@]}"')
        self.assertLess(ensure_at, launch_at, "LOG_DIR must be created before the cascor launch")

    def test_recurrence_launch_recipe(self) -> None:
        recurrence_up = _extract_experiment_fn("recurrence_up")
        self.assertIn("serve --host 127.0.0.1 --port", recurrence_up)
        self.assertIn("JUNIPER_RECURRENCE_METRICS_ENABLED=true", recurrence_up)
        self.assertIn("JUNIPER_RECURRENCE_RATE_LIMIT_ENABLED=false", recurrence_up)
        self.assertIn('JUNIPER_DATA_URL="${DATA_URL}"', recurrence_up)
        # Recurrence is the /v1/health/ready service (heavy import stack).
        self.assertIn("/v1/health/ready", recurrence_up)

    def test_health_timeout_sized_for_cold_start(self) -> None:
        # F-8: 90 s default; the 1.1 s warm number is NOT the design point.
        self.assertIn('HEALTH_TIMEOUT="${JUNIPER_EXP_HEALTH_TIMEOUT:-90}"', SCRIPT_TEXT)

    def test_bring_up_order_is_data_cascor_recurrence(self) -> None:
        do_up = _extract_experiment_fn("do_up")
        # Use the ``|| failed=1`` call sites (not bare names in comments).
        self.assertIn("data_up || failed=1", do_up)
        self.assertIn("cascor_up || failed=1", do_up)
        self.assertIn("recurrence_up || failed=1", do_up)
        self.assertLess(do_up.index("data_up || failed=1"), do_up.index("cascor_up || failed=1"))
        self.assertLess(do_up.index("cascor_up || failed=1"), do_up.index("recurrence_up || failed=1"))
        self.assertIn("tearing the partial run back down", do_up)
        # OR-list disables set -e inside each *_up — critical steps must || return 1.
        expected = (
            (
                "data_up",
                'wait_for_health "juniper-data" "http://127.0.0.1:${DATA_PORT}/v1/health" "${HEALTH_TIMEOUT}" "-m juniper_data .*--port ${DATA_PORT}" || return 1',
                'record_listener_pid "juniper-data" "${DATA_PORT}" || return 1',
                'activate_conda "${DATA_CONDA}" || return 1',
            ),
            (
                "cascor_up",
                'wait_for_health "juniper-cascor" "http://127.0.0.1:${CASCOR_PORT}/v1/health" "${HEALTH_TIMEOUT}" "api.app:create_app .*--port ${CASCOR_PORT}" || return 1',
                'record_listener_pid "juniper-cascor" "${CASCOR_PORT}" || return 1',
                'activate_conda "${CASCOR_CONDA}" || return 1',
            ),
            (
                "recurrence_up",
                'wait_for_health "juniper-recurrence" "http://127.0.0.1:${RECURRENCE_PORT}/v1/health/ready" "${HEALTH_TIMEOUT}" "juniper-recurrence serve .*--port ${RECURRENCE_PORT}" || return 1',
                'record_listener_pid "juniper-recurrence" "${RECURRENCE_PORT}" || return 1',
                'activate_conda "${RECURRENCE_CONDA}" || return 1',
            ),
        )
        for fn_name, health_line, record_line, activate_line in expected:
            body = _extract_experiment_fn(fn_name)
            self.assertIn("require_env_bin", body)
            self.assertIn(health_line, body, msg=f"{fn_name} must fail-closed on wait_for_health")
            self.assertIn(record_line, body, msg=f"{fn_name} must fail-closed on record_listener_pid")
            self.assertIn(activate_line, body, msg=f"{fn_name} must fail-closed on activate_conda")
        # Bridge failure after healthy services must tear down (not abort via set -e).
        self.assertIn("if ! bridge_up; then", do_up)
        self.assertIn("grafana bridge failed", do_up)
        bridge_up = _extract_experiment_fn("bridge_up")
        self.assertIn("require_cmd socat || return 1", bridge_up)
        self.assertIn("require_cmd docker || return 1", bridge_up)
        # Every allocate_port site must clear HELD_LOCK_PORTS on failure (helper was dead).
        for svc in ("juniper-data", "juniper-cascor", "juniper-recurrence"):
            self.assertRegex(
                do_up,
                rf'allocate_port "{svc}".*?\|\| \{{\s*release_held_locks',
                msg=f"{svc} allocate failure must call release_held_locks",
            )


class TestHealthGateLiveness(unittest.TestCase):
    """The health gate fails fast when the process it is waiting on is already dead.

    A leg that dies during startup (bad env, import error, port stolen) used to burn
    the whole ``HEALTH_TIMEOUT`` -- 90 s per leg -- before the operator learned
    anything, even though the cause was already in the leg's log. ``wait_for_health``
    takes an optional ``pgrep -f`` liveness pattern and ends the wait after two
    CONSECUTIVE misses.

    Two misses, not one, because the launch subshell returns before its child has
    exec'd; and the probe runs after the first sleep, so fork+exec gets a >=4 s grace.

    F-6 is untouched: the pattern is only ever read. Teardown still resolves the pid
    from the listener socket and verifies uid + cmdline before signalling anything.
    """

    #: Instant ``sleep`` keeps the arms fast; ``elapsed`` still advances by 2 per loop.
    _SLEEP_STUB = "#!/usr/bin/env bash\nexit 0\n"

    def _tmpdir(self) -> Path:
        """A temporary directory removed when the test ends, whatever its outcome (juniper-ml#2947).

        Bare ``tempfile.mkdtemp()`` leaked nine directories per run of this class, and a local
        ``TMPDIR`` is the primary checkout's ``tmp/``, which nothing ages.
        """
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp, True)
        return Path(tmp)

    def _harness(self, *, timeout: int, pattern: str, log_dir: Path) -> str:
        pattern_arg = f' "{pattern}"' if pattern else ""
        return f"""
            set -euo pipefail
            SCRIPT_NAME="experiment_stack.bash"
            LOG_DIR="{log_dir}"
            HEALTH_TIMEOUT={timeout}
            log() {{ echo "[${{SCRIPT_NAME}}] $*"; }}
            {_extract_experiment_fn("wait_for_health")}
            set +e
            wait_for_health "juniper-data" "http://127.0.0.1:65999/v1/health" {timeout}{pattern_arg}
            status=$?
            set -e
            echo "STATUS=${{status}}"
            exit 0
        """

    def _run_gate(
        self,
        *,
        curl_body: str,
        pgrep_body: "str | None",
        pattern: str,
        timeout: int = 20,
    ) -> "tuple[subprocess.CompletedProcess[str], Path]":
        root = self._tmpdir()
        stub_bin = root / "path-stubs"
        stub_bin.mkdir(parents=True, exist_ok=True)
        log_dir = root / "logs"
        log_dir.mkdir(parents=True, exist_ok=True)
        _write_stub(stub_bin / "curl", curl_body)
        _write_stub(stub_bin / "sleep", self._SLEEP_STUB)
        if pgrep_body is not None:
            _write_stub(stub_bin / "pgrep", pgrep_body)
        env = RedactedEnv(os.environ)
        # No /usr/bin:/bin fallback when pgrep must be ABSENT, else the real one resolves.
        tail = "" if pgrep_body is None else os.pathsep + "/usr/bin:/bin"
        env["PATH"] = str(stub_bin) + tail
        result = subprocess.run(
            ["/bin/bash", "-c", self._harness(timeout=timeout, pattern=pattern, log_dir=log_dir)],
            capture_output=True,
            text=True,
            env=env,
            timeout=SCRIPT_TIMEOUT_SECONDS,
        )
        return result, root

    def _counting_curl(self, root: Path) -> str:
        """curl that always fails but records each poll, so we can bound the wait."""
        return "#!/usr/bin/env bash\n" f'echo poll >>"{root}/curl.count"\n' "exit 1\n"

    def test_dead_process_fails_fast_instead_of_burning_the_timeout(self) -> None:
        root = self._tmpdir()
        result, gate_root = self._run_gate(
            curl_body=self._counting_curl(root),
            pgrep_body="#!/usr/bin/env bash\nexit 1\n",  # nothing matches: the leg is gone
            pattern="-m juniper_data .*--port 65999",
            timeout=60,
        )
        self.assertIn("STATUS=1", result.stdout, msg=result.stdout + result.stderr)
        self.assertIn("process is gone", result.stdout)
        self.assertIn("died during startup", result.stdout)
        # Names the log to read -- the whole point of failing fast.
        self.assertIn("juniper-data.log", result.stdout)
        # Two consecutive misses => 2 polls, NOT the 30 a 60s timeout would allow.
        polls = (root / "curl.count").read_text().splitlines()
        self.assertLessEqual(len(polls), 3, msg=f"expected a fast fail, got {len(polls)} polls")
        self.assertTrue((gate_root / "logs").is_dir())

    def test_single_transient_miss_does_not_declare_death(self) -> None:
        root = self._tmpdir()
        # pgrep misses on odd calls, hits on even: never two in a row.
        pgrep_body = "#!/usr/bin/env bash\n" f'n=$(cat "{root}/pgrep.n" 2>/dev/null || echo 0)\n' "n=$((n+1))\n" f'echo "$n" >"{root}/pgrep.n"\n' "if (( n % 2 == 1 )); then exit 1; fi\n" "exit 0\n"
        # curl fails 4 times then succeeds: the gate must survive to see it.
        curl_body = "#!/usr/bin/env bash\n" f'n=$(cat "{root}/curl.n" 2>/dev/null || echo 0)\n' "n=$((n+1))\n" f'echo "$n" >"{root}/curl.n"\n' "if (( n <= 4 )); then exit 1; fi\n" "exit 0\n"
        result, _ = self._run_gate(curl_body=curl_body, pgrep_body=pgrep_body, pattern="-m juniper_data .*--port 65999", timeout=60)
        self.assertIn("STATUS=0", result.stdout, msg=result.stdout + result.stderr)
        self.assertIn("is healthy", result.stdout)
        self.assertNotIn("process is gone", result.stdout)

    def test_slow_boot_with_live_process_still_becomes_healthy(self) -> None:
        root = self._tmpdir()
        curl_body = "#!/usr/bin/env bash\n" f'n=$(cat "{root}/curl.n" 2>/dev/null || echo 0)\n' "n=$((n+1))\n" f'echo "$n" >"{root}/curl.n"\n' "if (( n <= 6 )); then exit 1; fi\n" "exit 0\n"
        result, _ = self._run_gate(
            curl_body=curl_body,
            pgrep_body="#!/usr/bin/env bash\nexit 0\n",  # process alive throughout
            pattern="-m juniper_data .*--port 65999",
            timeout=60,
        )
        self.assertIn("STATUS=0", result.stdout, msg=result.stdout + result.stderr)
        self.assertNotIn("process is gone", result.stdout)

    def test_no_pattern_keeps_timeout_only_behaviour_and_never_probes(self) -> None:
        root = self._tmpdir()
        pgrep_body = "#!/usr/bin/env bash\n" f'echo called >>"{root}/pgrep.calls"\n' "exit 1\n"
        result, _ = self._run_gate(curl_body="#!/usr/bin/env bash\nexit 1\n", pgrep_body=pgrep_body, pattern="", timeout=6)
        self.assertIn("STATUS=1", result.stdout, msg=result.stdout + result.stderr)
        self.assertIn("failed to become healthy within", result.stdout)
        self.assertNotIn("process is gone", result.stdout)
        self.assertFalse((root / "pgrep.calls").exists(), "no pattern must mean no liveness probe at all")

    def test_absent_pgrep_degrades_to_timeout_rather_than_a_false_death(self) -> None:
        """An unavailable probe must never manufacture a failure."""
        result, _ = self._run_gate(
            curl_body="#!/usr/bin/env bash\nexit 1\n",
            pgrep_body=None,  # pgrep not on PATH at all
            pattern="-m juniper_data .*--port 65999",
            timeout=6,
        )
        self.assertIn("STATUS=1", result.stdout, msg=result.stdout + result.stderr)
        self.assertIn("pgrep unavailable", result.stdout)
        self.assertIn("failed to become healthy within", result.stdout)
        self.assertNotIn("process is gone", result.stdout, "absent pgrep must not read as a dead process")

    def test_each_leg_passes_a_port_scoped_liveness_pattern(self) -> None:
        """Port-scoped so a sibling run's process can never satisfy this run's gate."""
        expected = (
            ("data_up", '"-m juniper_data .*--port ${DATA_PORT}"'),
            ("cascor_up", '"api.app:create_app .*--port ${CASCOR_PORT}"'),
            ("recurrence_up", '"juniper-recurrence serve .*--port ${RECURRENCE_PORT}"'),
        )
        for fn_name, pattern in expected:
            body = _strip_comment_lines(_extract_experiment_fn(fn_name))
            self.assertIn(pattern, body, msg=f"{fn_name} must pass a port-scoped liveness pattern")
            self.assertIn("wait_for_health", body)

    def test_liveness_probe_is_read_only_and_never_kills(self) -> None:
        """F-6: the pattern resolves nothing and signals nothing."""
        gate = _extract_experiment_fn("wait_for_health")
        self.assertIn("pgrep -f --", gate)
        self.assertNotIn("kill", gate, "the health gate must never signal a process")
        # pgrep exists ONLY in the gate: teardown resolves pids from the listener socket.
        pgrep_fns = [name for name in ("stop_service", "teardown_run", "record_listener_pid", "port_listener_pid", "kill_verified_pid", "terminate_pid") if "pgrep" in _extract_experiment_fn(name)]
        self.assertEqual([], pgrep_fns, msg=f"pgrep must not leak into teardown: {pgrep_fns}")


class TestListenerPidRule(unittest.TestCase):
    """F-6: the pidfile holds the LISTENER pid, resolved from ss after the health gate.

    ``$!`` taken after ``( cd … && nohup <server> … & )`` is the backgrounded
    SUBSHELL, not the server — the Wave 0 preflight proved all three such "recorded"
    pids died on signal while the servers lived on. A regression that reintroduces
    the ``$!`` form silently breaks every teardown.
    """

    def test_record_listener_pid_uses_ss(self) -> None:
        record = _extract_experiment_fn("record_listener_pid")
        self.assertIn("port_listener_pid", record)
        self.assertIn('"${RUN_DIR}/${svc}.pid"', record)
        # The cmdline is recorded so teardown can prove identity before killing.
        self.assertIn("proc_cmdline", record)

    def test_ss_listener_query_idiom(self) -> None:
        port_listener_pid = _extract_experiment_fn("port_listener_pid")
        self.assertIn('ss -tlnpH "sport = :${port}"', port_listener_pid)
        self.assertIn("pid=[0-9]+", port_listener_pid)

    def test_no_service_pidfile_is_written_from_bang_bang(self) -> None:
        """Since S-Q1 (juniper-ml#2763) `$!` names each leg's process-group leader, and nothing else.

        The subshell execs setsid, which execs the server, so `$!` is the server's own group leader. It
        goes only to ``record_group_leader``; the pidfile still comes from the listener (F-6).
        """
        for svc, fn_name in (("juniper-data", "data_up"), ("juniper-cascor", "cascor_up"), ("juniper-recurrence", "recurrence_up")):
            body = _strip_comment_lines(_extract_experiment_fn(fn_name))
            self.assertNotIn('echo "$!"', body, msg=f"{fn_name} must not record the subshell pid (F-6)")
            self.assertEqual(body.count("$!"), 1, msg=f"{fn_name} may read $! once, for its group leader")
            self.assertIn(f'record_group_leader "{svc}" "$!"', body)
            self.assertRegex(body, r"\n\s*exec setsid ", msg=f"{fn_name}'s subshell must exec setsid, so $! is the server and its group leader")
            self.assertLess(body.index('"$!"'), body.index("wait_for_health"), msg=f"{fn_name} must record its leader before the health gate, which a socketless server fails")
            self.assertLess(body.index("wait_for_health"), body.index("verify_group_leader"))
            self.assertLess(body.index("verify_group_leader"), body.index("record_listener_pid"))

    def test_every_service_records_its_listener_after_the_health_gate(self) -> None:
        for fn_name in ("data_up", "cascor_up", "recurrence_up"):
            # Strip comments: the OR-list fail-closed prose names record_listener_pid
            # before the live call site and would invert a naive index() order check.
            body = _strip_comment_lines(_extract_experiment_fn(fn_name))
            self.assertIn("record_listener_pid", body, msg=f"{fn_name} must record a listener pid")
            self.assertLess(
                body.index("wait_for_health"),
                body.index("record_listener_pid"),
                msg=f"{fn_name} must resolve the listener pid AFTER the health gate (F-6)",
            )

    def test_teardown_verifies_owner_and_cmdline_before_killing(self) -> None:
        kill_verified = _extract_experiment_fn("kill_verified_pid")
        self.assertIn("kill -0", kill_verified)
        self.assertIn("stat -c '%u'", kill_verified)
        self.assertIn("$(id -u)", kill_verified)
        self.assertIn("refusing to kill", kill_verified)
        terminate = _extract_experiment_fn("terminate_pid")
        self.assertIn("kill -TERM", terminate)
        self.assertIn("kill -KILL", terminate)
        self.assertLess(terminate.index("kill -TERM"), terminate.index("kill -KILL"))


class TestGrafanaBridge(unittest.TestCase):
    """§7.3 relay + gateway discovery, opt-in only."""

    def test_monitoring_network_discovered_by_suffix(self) -> None:
        discover = _extract_experiment_fn("discover_gateway_ip")
        # Compose projects launched from a worktree rename the network, so the
        # discovery is by SUFFIX, never by a hard-coded project name.
        self.assertIn("grep -E '_monitoring$'", discover)
        self.assertNotIn("juniper-deploy_monitoring", discover)

    def test_default_bridge_fallback_is_loud(self) -> None:
        discover = _extract_experiment_fn("discover_gateway_ip")
        self.assertIn("docker network inspect bridge", discover)
        self.assertIn("WARNING", discover)

    def test_relay_command_matches_plan_section_7_3(self) -> None:
        relay_up = _extract_experiment_fn("relay_up")
        self.assertIn(
            'socat "TCP-LISTEN:${port},bind=${GATEWAY_IP},fork,reuseaddr" "TCP:127.0.0.1:${port}"',
            relay_up,
        )
        self.assertIn('"${RUN_DIR}/relays/${svc}.pid"', relay_up)

    def test_socat_preflight_only_when_bridge_requested(self) -> None:
        bridge_up = _extract_experiment_fn("bridge_up")
        self.assertIn("require_cmd socat", bridge_up)
        do_up = _extract_experiment_fn("do_up")
        self.assertNotIn("require_cmd socat", do_up)
        self.assertIn("WANT_BRIDGE == 1", do_up)
        self.assertIn("UNSCRAPED", do_up)

    def test_discover_gateway_ip_fail_closed_under_or_list_callers(self) -> None:
        # Callers that wrap bridge_up in ``if !`` disable set -e inside the body;
        # without ``|| return 1`` a discover failure falls through with GATEWAY_IP="".
        bridge_up = _extract_experiment_fn("bridge_up")
        self.assertIn("discover_gateway_ip || return 1", bridge_up)

    def test_target_file_lives_in_the_deploy_targets_dir(self) -> None:
        # F-3: prometheus/targets/ is already inside the existing :ro mount.
        self.assertIn('TARGETS_DIR="${DEPLOY_DIR}/prometheus/targets"', SCRIPT_TEXT)
        self.assertIn('DEPLOY_DIR="${JUNIPER_EXP_DEPLOY_DIR:-${PROJECT_DIR}/juniper-deploy}"', SCRIPT_TEXT)

    def test_cascor_src_dir_is_overridable_on_its_own(self) -> None:
        """A campaign must be able to pin cascor to a WORKTREE without freezing the primary.

        While this was derived from PROJECT_DIR, every campaign held the primary checkout for
        its whole life, and any session running a stack out of the primary blocked every
        campaign (observed 2026-08-26: a live E2E stack on :8202 with cwd in the primary src).
        The override is independent of PROJECT_DIR so the rest of the layout stays canonical.
        """
        self.assertIn('CASCOR_SRC_DIR="${JUNIPER_EXP_CASCOR_SRC_DIR:-${PROJECT_DIR}/juniper-cascor/src}"', SCRIPT_TEXT)
        # And it must stay the thing uvicorn is launched from, or the override is decorative.
        self.assertIn('cd "${CASCOR_SRC_DIR}"', _extract_experiment_fn("cascor_up"))

    def test_the_cascor_src_override_is_documented(self) -> None:
        """The env block is the only place an operator learns the knob exists."""
        self.assertIn("JUNIPER_EXP_CASCOR_SRC_DIR", SCRIPT_TEXT.split("CASCOR_SRC_DIR=")[0])

    def test_target_file_removed_at_teardown(self) -> None:
        bridge_down = _extract_experiment_fn("bridge_down")
        self.assertIn('rm -f "${TARGETS_DIR}/${TARGET_RUN_ID}.json"', bridge_down)


class TestTargetFileShape(unittest.TestCase):
    """§7.2: the rendered file_sd target must be valid JSON with the four labels."""

    def _render(self, targets: "list[str]", run_id: str, experiment: str) -> str:
        array = " ".join(f'"{entry}"' for entry in targets)
        harness = "set -euo pipefail\n" f'RUN_ID="{run_id}"\n' f'EXPERIMENT="{experiment}"\n' f"SCRAPE_TARGETS=({array})\n" + _extract_experiment_fn("render_target_file") + "render_target_file\n"
        result = subprocess.run(
            ["/bin/bash", "-c", harness],
            capture_output=True,
            text=True,
            env=RedactedEnv(os.environ),
            timeout=SCRIPT_TIMEOUT_SECONDS,
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        return result.stdout

    def test_rendered_targets_parse_as_json_with_plan_labels(self) -> None:
        rendered = self._render(["juniper-data:8110", "juniper-cascor:8230"], "20260730T000000Z-abcd", "spiral-baseline")
        parsed = json.loads(rendered)
        self.assertEqual(len(parsed), 2)
        self.assertEqual(parsed[0]["targets"], ["host.docker.internal:8110"])
        self.assertEqual(parsed[1]["targets"], ["host.docker.internal:8230"])
        for entry, service in zip(parsed, ("juniper-data", "juniper-cascor")):
            self.assertEqual(
                sorted(entry["labels"]),
                ["environment", "experiment", "run_id", "service"],
                msg="the §7.2 label set is exactly service/environment/run_id/experiment",
            )
            self.assertEqual(entry["labels"]["service"], service)
            # Parallels the existing docker / docker-demo values so dashboards can filter.
            self.assertEqual(entry["labels"]["environment"], "host-experiment")
            self.assertEqual(entry["labels"]["run_id"], "20260730T000000Z-abcd")
            self.assertEqual(entry["labels"]["experiment"], "spiral-baseline")

    def test_single_target_still_valid_json(self) -> None:
        parsed = json.loads(self._render(["juniper-recurrence:8260"], "20260730T000000Z-beef", "adhoc"))
        self.assertEqual(len(parsed), 1)
        self.assertEqual(parsed[0]["labels"]["service"], "juniper-recurrence")


class TestDocumentedOverrides(unittest.TestCase):
    """The header docstring must advertise every env override the script honours."""

    def test_env_overrides_documented(self) -> None:
        for var in (
            "JUNIPER_EXP_RUN_ROOT",
            "JUNIPER_EXP_LOCK_ROOT",
            "JUNIPER_EXP_PROJECT_DIR",
            "JUNIPER_EXP_DEPLOY_DIR",
            "JUNIPER_EXP_CONDA_DIR",
            "JUNIPER_EXP_HEALTH_TIMEOUT",
            "JUNIPER_EXP_KILL_TIMEOUT",
            "JUNIPER_EXP_SKIP_ENV_PREFLIGHT",
        ):
            self.assertIn(var, SCRIPT_TEXT)


class TestHelpAndErrors(unittest.TestCase):
    """CLI surface: help exits 0; every misuse exits 2."""

    def test_help_exits_zero(self) -> None:
        result = _run("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("Usage:", result.stdout)

    def test_no_action_exits_two(self) -> None:
        self.assertEqual(_run().returncode, 2)

    def test_unknown_flag_exits_two(self) -> None:
        self.assertEqual(_run("--bogus").returncode, 2)

    def test_two_actions_exit_two(self) -> None:
        self.assertEqual(_run("--up", "--down").returncode, 2)

    def test_up_without_app_selector_exits_two(self) -> None:
        result = _run("--up")
        self.assertEqual(result.returncode, 2)
        self.assertIn("at least one app selector", result.stdout)

    def test_up_with_a_run_id_exits_two(self) -> None:
        self.assertEqual(_run("--up", "--cascor", "20260730T000000Z-abcd").returncode, 2)

    def test_down_without_run_id_exits_two(self) -> None:
        result = _run("--down")
        self.assertEqual(result.returncode, 2)
        self.assertIn("needs a RUN_ID", result.stdout)

    def test_down_with_run_id_and_all_mine_exits_two(self) -> None:
        self.assertEqual(_run("--down", "20260730T000000Z-abcd", "--all-mine").returncode, 2)

    def test_value_flag_without_value_exits_two(self) -> None:
        for flag in ("--config", "--experiment", "--shared-data"):
            self.assertEqual(_run(flag).returncode, 2, msg=f"{flag} with no value must exit 2")


class _DryRunHarness(unittest.TestCase):
    """Temp run/lock/deploy roots + PATH stubs so a dry run is fully hermetic."""

    def _env(self, root: Path, stub_bin: Path, conda_dir: Path) -> "dict[str, str]":
        env = {
            "JUNIPER_EXP_RUN_ROOT": str(root / "runs"),
            "JUNIPER_EXP_LOCK_ROOT": str(root / "locks"),
            "JUNIPER_EXP_DEPLOY_DIR": str(root / "deploy"),
            "JUNIPER_EXP_PROJECT_DIR": "/opt/juniper-exp-fixture",
            "JUNIPER_EXP_CONDA_DIR": str(conda_dir),
            # Pinned off so an operator's exported skip cannot change what a dry run prints.
            "JUNIPER_EXP_SKIP_ENV_PREFLIGHT": "0",
            # W1.5: likewise an exported data timeout -- recurrence_up treats empty as not passed.
            "JUNIPER_RECURRENCE_JUNIPER_DATA_TIMEOUT_SECONDS": "",
            "PATH": str(stub_bin) + os.pathsep + "/usr/bin:/bin",
        }
        return env

    def _dry_up(self, root: Path, *args: str, busy_ports: "list[int] | None" = None) -> subprocess.CompletedProcess:
        stub_bin = _stage_stub_bin(root, busy_ports=busy_ports)
        conda_dir = _stage_conda_fixture(root)
        return _run("--dry-run", "--up", *args, env_extra=self._env(root, stub_bin, conda_dir))


class TestLockRootFallback(_DryRunHarness):
    """The 2026-10-26 repo tmp/ rule: without XDG_RUNTIME_DIR the lock root is the checkout's tmp/.

    The fallback was the system temp dir, which systemd-tmpfiles ages. It is now the juniper-ml
    primary checkout's tmp/ -- shared by every worktree, so the lockdirs still serialise launchers
    across sessions -- and an explicit runtime dir or JUNIPER_EXP_LOCK_ROOT still wins.
    """

    def _dry_up_lock_root(self, root: Path, **changes: "str | None") -> str:
        env = RedactedEnv(os.environ)
        env.update(self._env(root, _stage_stub_bin(root), _stage_conda_fixture(root)))
        for key, value in changes.items():
            if value is None:
                env.pop(key, None)
            else:
                env[key] = value
        result = subprocess.run(["/bin/bash", str(SCRIPT_PATH), "--dry-run", "--up", "--cascor"], capture_output=True, text=True, env=env, timeout=SCRIPT_TIMEOUT_SECONDS)
        self.assertEqual(result.returncode, 0, msg=result.stderr + result.stdout)
        lines = [line for line in result.stdout.splitlines() if "lock root:" in line]
        self.assertEqual(len(lines), 1, msg=result.stdout)
        return lines[0].split("lock root:", 1)[1].strip()

    def test_without_a_runtime_dir_the_lock_root_is_the_primary_checkouts_tmp(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            primary_tmp = subprocess.run(["bash", str(SCRIPT_PATH.parent / "juniper_repo_tmp.bash"), str(SCRIPT_PATH.parent)], capture_output=True, text=True, check=True, timeout=SCRIPT_TIMEOUT_SECONDS).stdout.strip()
            self.assertEqual(self._dry_up_lock_root(Path(tmp), JUNIPER_EXP_LOCK_ROOT=None, XDG_RUNTIME_DIR=None), f"{primary_tmp}/juniper-experiments")

    def test_a_runtime_dir_still_wins(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(self._dry_up_lock_root(root, JUNIPER_EXP_LOCK_ROOT=None, XDG_RUNTIME_DIR=str(root / "xdg")), f"{root / 'xdg'}/juniper-experiments")
            self.assertFalse((root / "xdg").exists(), "a dry run must not create the lock root")


class TestDryRunUp(_DryRunHarness):
    """``--dry-run --up`` prints every launch class with ports expanded, and creates NOTHING."""

    def test_dry_up_exit_zero_and_prints_all_three_launch_classes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = self._dry_up(root, "--cascor", "--recurrence")
            self.assertEqual(result.returncode, 0, msg=result.stderr + result.stdout)
            out = result.stdout
            # data (§6.1): dedicated per-run instance, free-threaded, per-run storage.
            self.assertIn("-m juniper_data --host 127.0.0.1 --port 8110", out)
            self.assertIn("PYTHON_GIL=0", out)
            self.assertIn("JUNIPER_DATA_METRICS_ENABLED=true", out)
            # cascor (§6.1): uvicorn factory owns the bind.
            self.assertIn("api.app:create_app --factory --host 127.0.0.1 --port 8230", out)
            self.assertIn("LD_LIBRARY_PATH=", out)
            self.assertIn("JUNIPER_CASCOR_METRICS_ENABLED=true", out)
            self.assertIn("JUNIPER_DATA_URL=http://127.0.0.1:8110", out)
            # recurrence (§6.1): the env's console script.
            self.assertIn("serve --host 127.0.0.1 --port 8260", out)
            self.assertIn("JUNIPER_RECURRENCE_RATE_LIMIT_ENABLED=false", out)

    def test_dry_up_uses_the_fixture_env_bins(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out = self._dry_up(root, "--cascor", "--recurrence").stdout
            self.assertIn(str(root / "conda" / "envs" / "JuniperData" / "bin" / "python"), out)
            self.assertIn(str(root / "conda" / "envs" / "JuniperCascor1" / "bin" / "uvicorn"), out)
            self.assertIn(str(root / "conda" / "envs" / "JuniperCascor1" / "bin" / "juniper-recurrence"), out)

    def test_dry_up_touches_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._dry_up(root, "--cascor", "--recurrence", "--grafana-bridge")
            self.assertFalse((root / "runs").exists(), "dry-run --up must not create the run root")
            self.assertFalse((root / "locks").exists(), "dry-run --up must not create the lock root")
            self.assertFalse((root / "deploy").exists(), "dry-run --up must not create the targets dir")

    def test_dry_up_bridge_prints_relay_and_target_but_writes_neither(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out = self._dry_up(root, "--recurrence", "--grafana-bridge", "--experiment", "smoke").stdout
            self.assertIn("grep -E '_monitoring$'", out)
            self.assertIn('socat "TCP-LISTEN:8110,bind=<monitoring-gateway>,fork,reuseaddr" "TCP:127.0.0.1:8110"', out)
            self.assertIn('socat "TCP-LISTEN:8260,bind=<monitoring-gateway>,fork,reuseaddr" "TCP:127.0.0.1:8260"', out)
            self.assertIn("prometheus/targets/", out)
            self.assertFalse((root / "deploy").exists())

    def test_dry_up_without_bridge_says_the_run_is_unscraped(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = self._dry_up(Path(tmp), "--recurrence").stdout
            self.assertIn("UNSCRAPED", out)
            self.assertNotIn("socat", out)

    def test_dry_up_skips_ports_reported_busy_by_ss(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = self._dry_up(Path(tmp), "--cascor", busy_ports=[8110, 8111, 8230]).stdout
            self.assertIn("allocated juniper-data port 8112", out)
            self.assertIn("allocated juniper-cascor port 8231", out)

    def test_dry_up_shared_data_skips_the_data_instance(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = self._dry_up(Path(tmp), "--cascor", "--shared-data", "http://127.0.0.1:8100").stdout
            self.assertIn("Reusing shared juniper-data at http://127.0.0.1:8100", out)
            self.assertNotIn("-m juniper_data", out)
            self.assertIn("JUNIPER_DATA_URL=http://127.0.0.1:8100", out)

    def test_dry_up_recurrence_announces_the_env_preflight_and_runs_nothing(self) -> None:
        # W0.2: the dry run prints the preflight it would run -- against the env's interpreter,
        # since the fixture console script's shebang is not a python one -- and runs nothing.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = self._dry_up(root, "--recurrence")
            self.assertEqual(result.returncode, 0, msg=result.stderr + result.stdout)
            python = root / "conda" / "envs" / "JuniperCascor1" / "bin" / "python"
            self.assertIn(f"$ bash {PREFLIGHT_SCRIPT} --python {python}   # W0.2 recurrence env preflight", result.stdout)
            self.assertLess(result.stdout.index("recurrence env preflight"), result.stdout.index("serve --host 127.0.0.1 --port 8260"))
            self.assertNotIn("ENV PREFLIGHT", result.stdout, "a dry run must not execute the preflight")
            self.assertFalse((root / "runs").exists(), "dry-run --up must not create the run root")

    def test_dry_up_skip_env_preflight_passes_skip_by_flag_and_by_env(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            python = root / "conda" / "envs" / "JuniperCascor1" / "bin" / "python"
            want = f"$ bash {PREFLIGHT_SCRIPT} --python {python} --skip   # W0.2"
            by_flag = self._dry_up(root, "--recurrence", "--skip-env-preflight")
            self.assertEqual(by_flag.returncode, 0, msg=by_flag.stderr + by_flag.stdout)
            self.assertIn(want, by_flag.stdout)
            env = {**self._env(root, root / "path-stubs", root / "conda"), "JUNIPER_EXP_SKIP_ENV_PREFLIGHT": "1"}
            by_env = _run("--dry-run", "--up", "--recurrence", env_extra=env)
            self.assertEqual(by_env.returncode, 0, msg=by_env.stderr + by_env.stdout)
            self.assertIn(want, by_env.stdout)

    def test_dry_up_recurrence_prints_the_w1_10_env_and_the_w1_9_probe_and_runs_neither(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            stub_bin = _stage_stub_bin(root)
            conda_dir = _stage_conda_fixture(root)
            env = {**self._env(root, stub_bin, conda_dir), "JUNIPER_RECURRENCE_LOG_LEVEL": "DEBUG"}
            result = _run("--dry-run", "--up", "--recurrence", env_extra=env)
            self.assertEqual(result.returncode, 0, msg=result.stderr + result.stdout)
            out = result.stdout
            self.assertRegex(out, r"JUNIPER_RECURRENCE_SNAPSHOTS_DIR=\S+/runs/\d{8}T\d{6}Z-[0-9a-f]{4}/snapshots JUNIPER_DATA_URL=http://127\.0\.0\.1:8110 JUNIPER_RECURRENCE_LOG_LEVEL=DEBUG ")
            python = conda_dir / "envs" / "JuniperCascor1" / "bin" / "python"
            self.assertIn(f"""$ cd / && {python} -c 'from importlib.metadata import version; print(version("juniper-recurrence-model"))'   # W1.9""", out)
            self.assertNotIn("ENV PREFLIGHT", out, "a dry run must not execute the preflight")
            self.assertFalse((root / "runs").exists(), "dry-run --up must not create the run root")

    def test_dry_up_recurrence_announces_a_set_data_timeout_and_refuses_a_malformed_one(self) -> None:
        """W1.5 (F-D5 / F-S9): a set JUNIPER_RECURRENCE_JUNIPER_DATA_TIMEOUT_SECONDS joins the serve
        announce after the log knobs. A malformed one refuses the leg even in a dry run, before the
        serve line is printed, so a preview cannot show a launch that would not start."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            base = self._env(root, _stage_stub_bin(root), _stage_conda_fixture(root))
            good = _run("--dry-run", "--up", "--recurrence", env_extra={**base, "JUNIPER_RECURRENCE_LOG_LEVEL": "DEBUG", "JUNIPER_RECURRENCE_JUNIPER_DATA_TIMEOUT_SECONDS": "600"})
            self.assertEqual(good.returncode, 0, msg=good.stderr + good.stdout)
            self.assertIn(" JUNIPER_RECURRENCE_LOG_LEVEL=DEBUG JUNIPER_RECURRENCE_JUNIPER_DATA_TIMEOUT_SECONDS=600 ", good.stdout)
            self.assertLess(good.stdout.index("JUNIPER_RECURRENCE_JUNIPER_DATA_TIMEOUT_SECONDS=600"), good.stdout.index("serve --host 127.0.0.1 --port 8260"))
            bad = _run("--dry-run", "--up", "--recurrence", env_extra={**base, "JUNIPER_RECURRENCE_JUNIPER_DATA_TIMEOUT_SECONDS": "1e3"})
            self.assertNotEqual(bad.returncode, 0, msg=bad.stdout)
            self.assertIn("JUNIPER_RECURRENCE_JUNIPER_DATA_TIMEOUT_SECONDS='1e3' is not a positive decimal number of seconds", bad.stdout)
            self.assertNotIn("serve --host 127.0.0.1", bad.stdout)
            self.assertFalse((root / "runs").exists(), "dry-run --up must not create the run root")


class TestAllocatePort(unittest.TestCase):
    """Lockdir + ``ss`` probe allocation (§6.2), driven against the live function body."""

    def _run_allocate(self, *, lock_root: Path, busy_ports: "list[int]", low: int = 8110, high: int = 8112) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as tmp:
            stub_bin = _stage_stub_bin(Path(tmp), busy_ports=busy_ports)
            harness = (
                "set -euo pipefail\n"
                'SCRIPT_NAME="experiment_stack.bash"\n'
                "DRY_RUN=0\n"
                f'LOCK_ROOT="{lock_root}"\n'
                "HELD_LOCK_PORTS=()\n"
                'log() { echo "[${SCRIPT_NAME}] $*"; }\n'
                'is_dry() { [[ "${DRY_RUN}" == "1" ]]; }\n' + _extract_experiment_fn("port_in_use") + _extract_experiment_fn("create_lockdir") + _extract_experiment_fn("release_lockdir") + _extract_experiment_fn("allocate_port") + f'allocate_port "juniper-data" {low} {high}\n'
                'printf "PORT=%s\\n" "${ALLOCATED_PORT}"\n'
                'printf "HELD=%s\\n" "${HELD_LOCK_PORTS[*]:-}"\n'
            )
            env = RedactedEnv(os.environ)
            env["PATH"] = str(stub_bin) + os.pathsep + "/usr/bin:/bin"
            return subprocess.run(
                ["/bin/bash", "-c", harness],
                capture_output=True,
                text=True,
                env=env,
                timeout=SCRIPT_TIMEOUT_SECONDS,
            )

    def test_takes_the_first_free_port_and_holds_its_lockdir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            lock_root = Path(tmp) / "locks"
            lock_root.mkdir()
            result = self._run_allocate(lock_root=lock_root, busy_ports=[])
            self.assertEqual(result.returncode, 0, msg=result.stderr + result.stdout)
            self.assertIn("PORT=8110", result.stdout)
            self.assertIn("HELD=8110", result.stdout)
            self.assertTrue((lock_root / "8110.lock").is_dir(), "the allocated port's lockdir must be held")

    def test_skips_a_port_another_launcher_already_locked(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            lock_root = Path(tmp) / "locks"
            (lock_root / "8110.lock").mkdir(parents=True)
            result = self._run_allocate(lock_root=lock_root, busy_ports=[])
            self.assertIn("PORT=8111", result.stdout)
            self.assertTrue((lock_root / "8111.lock").is_dir())

    def test_releases_the_lockdir_when_the_port_is_already_bound(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            lock_root = Path(tmp) / "locks"
            lock_root.mkdir()
            result = self._run_allocate(lock_root=lock_root, busy_ports=[8110])
            self.assertIn("PORT=8111", result.stdout)
            self.assertFalse((lock_root / "8110.lock").exists(), "a lock taken over a bound port must be released")

    def test_exhausted_range_fails_loudly(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            lock_root = Path(tmp) / "locks"
            lock_root.mkdir()
            result = self._run_allocate(lock_root=lock_root, busy_ports=[8110, 8111, 8112])
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("no free juniper-data port in 8110-8112", result.stdout)

    def test_the_lock_names_the_run_that_took_it(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            lock_root = Path(tmp) / "locks"
            lock_root.mkdir()
            with tempfile.TemporaryDirectory() as stubs:
                stub_bin = _stage_stub_bin(Path(stubs), busy_ports=[])
                harness = "set -euo pipefail\n" 'SCRIPT_NAME="experiment_stack.bash"\n' "DRY_RUN=0\n" 'RUN_ID="20991231T000000Z-c003"\n' f'LOCK_ROOT="{lock_root}"\n' "HELD_LOCK_PORTS=()\n" 'log() { echo "[${SCRIPT_NAME}] $*"; }\n' 'is_dry() { [[ "${DRY_RUN}" == "1" ]]; }\n' + _extract_experiment_fn("port_in_use") + _extract_experiment_fn("create_lockdir") + _extract_experiment_fn("release_lockdir") + _extract_experiment_fn("allocate_port") + 'allocate_port "juniper-data" 8110 8112\n'
                env = RedactedEnv(os.environ)
                env["PATH"] = str(stub_bin) + os.pathsep + "/usr/bin:/bin"
                result = subprocess.run(["/bin/bash", "-c", harness], capture_output=True, text=True, env=env, timeout=SCRIPT_TIMEOUT_SECONDS)
            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
            self.assertEqual((lock_root / "8110.lock" / "owner").read_text(), "20991231T000000Z-c003\n", "release_lockdir needs the owner to tell this run's lock from another's")

    def test_a_failing_lock_primitive_is_loud_and_not_reported_as_exhaustion(self) -> None:
        """A primitive that cannot run must name itself, not read as "every port locked or in use"."""
        with tempfile.TemporaryDirectory() as tmp:
            missing_root = Path(tmp) / "no-such-lock-root"
            result = self._run_allocate(lock_root=missing_root, busy_ports=[])
            self.assertNotEqual(result.returncode, 0, msg=result.stdout + result.stderr)
            self.assertIn(f"cannot take the juniper-data port lock {missing_root}/8110.lock (create_lockdir exit 2", result.stdout)
            self.assertIn("cannot create", result.stderr, msg="create_lockdir must say why on stderr")
            self.assertNotIn("no free juniper-data port", result.stdout)
            self.assertFalse(missing_root.exists(), "a failed allocation must create nothing")

    def _allocate_as(self, *, lock_root: Path, busy_ports: "list[int]", run_id: str, path_first: "Path | None" = None) -> subprocess.CompletedProcess:
        """``_run_allocate`` with a RUN_ID set, as every live ``--up`` has (so each lock it takes carries an owner)."""
        with tempfile.TemporaryDirectory() as stubs:
            stub_bin = _stage_stub_bin(Path(stubs), busy_ports=busy_ports)
            harness = (
                "set -euo pipefail\n" 'SCRIPT_NAME="experiment_stack.bash"\n' "DRY_RUN=0\n" f'RUN_ID="{run_id}"\n' f'LOCK_ROOT="{lock_root}"\n' "HELD_LOCK_PORTS=()\n" 'log() { echo "[${SCRIPT_NAME}] $*"; }\n' 'is_dry() { [[ "${DRY_RUN}" == "1" ]]; }\n' + _extract_experiment_fn("port_in_use") + _extract_experiment_fn("create_lockdir") + _extract_experiment_fn("release_lockdir") + _extract_experiment_fn("allocate_port") + 'allocate_port "juniper-data" 8110 8112\n' 'printf "PORT=%s\\n" "${ALLOCATED_PORT}"\n'
            )
            env = RedactedEnv(os.environ)
            env["PATH"] = os.pathsep.join(([str(path_first)] if path_first else []) + [str(stub_bin), "/usr/bin", "/bin"])
            return subprocess.run(["/bin/bash", "-c", harness], capture_output=True, text=True, env=env, timeout=SCRIPT_TIMEOUT_SECONDS)

    def test_a_lock_taken_over_a_bound_port_is_released_when_it_has_an_owner(self) -> None:
        """The live --up path always has a RUN_ID, so the lock carries an owner file; the release must name it."""
        with tempfile.TemporaryDirectory() as tmp:
            lock_root = Path(tmp) / "locks"
            lock_root.mkdir()
            result = self._allocate_as(lock_root=lock_root, busy_ports=[8110], run_id="20991231T000000Z-c004")
            self.assertIn("PORT=8111", result.stdout, msg=result.stdout + result.stderr)
            self.assertNotIn("left in place", result.stdout)
            self.assertFalse((lock_root / "8110.lock").exists(), "a lock taken over a bound port must be released, owner file and all")

    def test_a_primitive_that_crashes_is_loud_not_held(self) -> None:
        """Exit 1 (an uncaught exception) must stop the allocation, exactly like 2: only 3 means held."""
        with tempfile.TemporaryDirectory() as tmp:
            lock_root = Path(tmp) / "locks"
            lock_root.mkdir()
            crash = Path(tmp) / "crash-bin"
            crash.mkdir()
            _write_stub(crash / "python3", "#!/bin/sh\nexit 1\n")
            result = self._allocate_as(lock_root=lock_root, busy_ports=[], run_id="20991231T000000Z-c005", path_first=crash)
            self.assertIn("(create_lockdir exit 1;", result.stdout, msg=result.stdout + result.stderr)
            self.assertNotIn("no free juniper-data port", result.stdout)


def _write_nonexclusive_mkdir_shim(shim_dir: Path) -> Path:
    """A ``mkdir`` on PATH that succeeds whether or not the directory exists (juniper-ml#2752).

    uutils coreutils 0.10.0 -- ``/usr/bin/mkdir`` on the dev host -- exits 0 when a concurrent
    creator wins between its ``statx`` pre-check and its ``mkdir(2)``, but only inside that window;
    GNU mkdir never does. Which one a CI runner has is not something to rely on, and either way a
    collision needs two processes at the right instant. Running every call as ``mkdir -p`` makes the
    worst case the ONLY case, on any host, every time. (Only -p itself is dropped, since uutils refuses a
    repeated flag; every other option keeps its value, so ``-m 700 X`` makes X, not ./700.)
    """
    shim_dir.mkdir(parents=True, exist_ok=True)
    _write_stub(
        shim_dir / "mkdir",
        '#!/bin/bash\nargs=()\nfor arg in "$@"; do case "$arg" in -p | --parents) ;; *) args+=("$arg") ;; esac; done\nexec /bin/mkdir -p "${args[@]}"\n',
    )
    return shim_dir


class TestAllocatePortUnderANonExclusiveMkdir(unittest.TestCase):
    """juniper-ml#2752: allocation must hold even when the ``mkdir`` binary is not exclusive.

    Four same-second suite cells were all handed data port 8110 on the dev host, because its
    uutils ``mkdir`` reports success to a launcher that loses the race for a lockdir. Every arm
    here runs the LIVE ``allocate_port`` / ``create_lockdir`` bodies with the non-exclusive shim
    first on PATH. The control arm runs the same harness with the pre-fix primitive (the ``mkdir``
    binary as the lock) and must hand one port to every allocator: that is what proves the shim is
    live, so the fixed arms cannot pass vacuously on a host whose ``mkdir`` happens to be GNU.
    """

    PRE_FIX_LOCK_CALL = 'mkdir "${lockdir}" 2>/dev/null || lock_rc=$?'
    FIXED_LOCK_CALL = 'create_lockdir "${lockdir}" "${RUN_ID:-}" || lock_rc=$?'

    def _harness(self, lock_root: Path, *, pre_fix: bool = False, barrier: "Path | None" = None) -> str:
        allocate = _extract_experiment_fn("allocate_port")
        self.assertIn(self.FIXED_LOCK_CALL, allocate, "the allocator's lock call moved; update the control arm with it")
        if pre_fix:
            allocate = allocate.replace(self.FIXED_LOCK_CALL, self.PRE_FIX_LOCK_CALL)
        wait = f'while [[ ! -e "{barrier}" ]]; do sleep 0.01; done\n' if barrier else ""
        return "set -euo pipefail\n" 'SCRIPT_NAME="experiment_stack.bash"\n' "DRY_RUN=0\n" f'LOCK_ROOT="{lock_root}"\n' "HELD_LOCK_PORTS=()\n" 'log() { echo "[${SCRIPT_NAME}] $*"; }\n' 'is_dry() { [[ "${DRY_RUN}" == "1" ]]; }\n' + _extract_experiment_fn("port_in_use") + _extract_experiment_fn("create_lockdir") + _extract_experiment_fn("release_lockdir") + allocate + wait + 'allocate_port "juniper-data" 8110 8139\n' 'printf "PORT=%s\\n" "${ALLOCATED_PORT}"\n'

    def _env(self, root: Path) -> "dict[str, str]":
        stub_bin = _stage_stub_bin(root, busy_ports=[])
        shim = _write_nonexclusive_mkdir_shim(root / "mkdir-shim")
        env = RedactedEnv(os.environ)
        env["PATH"] = os.pathsep.join((str(shim), str(stub_bin), "/usr/bin", "/bin"))
        return env

    def _port_of(self, result: "subprocess.CompletedProcess | tuple[int, str, str]") -> str:
        returncode, stdout, stderr = result if isinstance(result, tuple) else (result.returncode, result.stdout, result.stderr)
        self.assertEqual(returncode, 0, msg=stdout + stderr)
        match = re.search(r"^PORT=(\d+)$", stdout, flags=re.MULTILINE)
        self.assertIsNotNone(match, msg=stdout + stderr)
        return match.group(1)

    def _sequential(self, root: Path, count: int, *, pre_fix: bool = False) -> "list[str]":
        lock_root = root / "locks"
        lock_root.mkdir(exist_ok=True)
        env = self._env(root)
        harness = self._harness(lock_root, pre_fix=pre_fix)
        return [self._port_of(subprocess.run(["/bin/bash", "-c", harness], capture_output=True, text=True, env=env, timeout=SCRIPT_TIMEOUT_SECONDS)) for _ in range(count)]

    def _concurrent(self, root: Path, count: int, *, pre_fix: bool = False) -> "list[str]":
        """Start ``count`` allocators, hold them at a barrier, release them together."""
        lock_root = root / "locks"
        lock_root.mkdir(exist_ok=True)
        env = self._env(root)
        barrier = root / "go"
        harness = self._harness(lock_root, pre_fix=pre_fix, barrier=barrier)
        procs = [subprocess.Popen(["/bin/bash", "-c", harness], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env) for _ in range(count)]
        outputs = []
        try:
            time.sleep(0.5)
            barrier.touch()
            for proc in procs:
                stdout, stderr = proc.communicate(timeout=SCRIPT_TIMEOUT_SECONDS)
                outputs.append((proc.returncode, stdout, stderr))
        finally:
            for proc in procs:
                if proc.poll() is None:
                    proc.kill()
                    proc.wait()
        return [self._port_of(output) for output in outputs]

    def test_the_shim_is_not_exclusive(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            env = self._env(root)
            target = root / "x.lock"
            for attempt in (1, 2):
                result = subprocess.run(["mkdir", str(target)], capture_output=True, text=True, env=env, timeout=SCRIPT_TIMEOUT_SECONDS)
                self.assertEqual(result.returncode, 0, msg=f"attempt {attempt}: the shim must succeed on an existing directory: {result.stderr}")

    def test_control_the_pre_fix_primitive_hands_one_port_to_every_launcher(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(self._sequential(Path(tmp), 3, pre_fix=True), ["8110", "8110", "8110"], "the shim no longer reproduces juniper-ml#2752, so the arms below prove nothing")

    def test_sequential_launchers_get_distinct_ports_and_hold_distinct_lockdirs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(self._sequential(root, 3), ["8110", "8111", "8112"])
            self.assertEqual(sorted(p.name for p in (root / "locks").iterdir()), ["8110.lock", "8111.lock", "8112.lock"])

    def test_concurrent_launchers_get_distinct_ports_and_hold_distinct_lockdirs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ports = self._concurrent(root, 8)
            self.assertEqual(len(set(ports)), 8, f"two launchers were handed one port: {sorted(ports)}")
            self.assertEqual({p.name for p in (root / "locks").iterdir()}, {f"{port}.lock" for port in ports}, "every allocator must hold its own lockdir")

    def test_the_lock_never_runs_the_mkdir_binary(self) -> None:
        allocate = _strip_comment_lines(_extract_experiment_fn("allocate_port"))
        create = _extract_experiment_fn("create_lockdir")
        program = re.search(r"python3 -I -S -c '(.*?)' \"\$1\"", create, flags=re.DOTALL)
        self.assertIsNotNone(program, "create_lockdir must run one python3 -I -S -c program")
        shell_part = _strip_comment_lines(create.replace(program.group(1), ""))
        # Any spelling -- mkdir, /usr/bin/mkdir, \\mkdir, "mkdir", gnumkdir -- would hand the lock back to a binary.
        for name, body in (("allocate_port", allocate), ("create_lockdir's shell part", shell_part)):
            self.assertNotIn("mkdir", body, f"{name} must not run a mkdir binary (juniper-ml#2752)")
        self.assertIn("RENAME_NOREPLACE", program.group(1), "the lock is published by a no-replace rename (TestLockPrimitive pins how)")
        self.assertIn("python3 -I -S", create)

    def test_a_live_up_requires_python3_before_it_allocates(self) -> None:
        do_up = _strip_comment_lines(_extract_experiment_fn("do_up"))
        self.assertIn("require_cmd python3", do_up)
        self.assertLess(do_up.index("require_cmd python3"), do_up.index("allocate_port"))


class TestLockPrimitive(unittest.TestCase):
    """``create_lockdir`` / ``release_lockdir``: exit codes, the owner file, and the exclusivity the Python body must keep.

    The concurrent arm above catches a non-exclusive primitive only some of the time (review: a uutils-style
    "check, then treat EEXIST as success" body survived it 3 to 7 times in 10), and the stress arm below catches a
    lock published before its owner only some of the time, so the body is also pinned here structurally: one
    no-replace rename publishes a staging dir that already holds the owner, nothing else reaches the lock path,
    and EEXIST from that rename means "held" and nothing else.
    """

    def _program(self) -> str:
        body = _extract_experiment_fn("create_lockdir")
        match = re.search(r"python3 -I -S -c '(.*?)' \"\$1\"", body, flags=re.DOTALL)
        self.assertIsNotNone(match, "create_lockdir must run one python3 -I -S -c program")
        return match.group(1)

    def test_the_lock_is_published_whole_by_one_no_replace_rename(self) -> None:
        import ast

        tree = ast.parse(self._program())
        calls = [node for node in ast.walk(tree) if isinstance(node, ast.Call)]
        called = {ast.unparse(node.func) for node in calls}
        # os.rename / os.replace replace an EMPTY directory, which is what a lock from before the fix is; mkdir publishes a
        # lock before its owner exists (juniper-ml#2752 review, round 2); a probe of the path reopens the uutils race.
        forbidden = {"os.mkdir", "os.makedirs", "os.rename", "os.replace", "os.renames", "shutil.move", "os.link", "os.symlink", "os.path.exists", "os.path.isdir", "os.path.lexists", "os.stat", "os.lstat", "os.access", "os.listdir", "os.scandir"}
        self.assertFalse(called & forbidden, f"only the no-replace rename may reach the lock path: {sorted(called & forbidden)}")
        renames = [node for node in calls if ast.unparse(node.func) == "renameat2"]
        self.assertEqual(len(renames), 1, "exactly one rename publishes the lock")
        self.assertEqual([ast.unparse(arg) for arg in renames[0].args], ["AT_FDCWD", "os.fsencode(staging)", "AT_FDCWD", "os.fsencode(path)", "RENAME_NOREPLACE"])
        constants = {ast.unparse(node.targets[0]): ast.unparse(node.value) for node in tree.body if isinstance(node, ast.Assign)}
        self.assertEqual(constants.get("(AT_FDCWD, RENAME_NOREPLACE)"), "(-100, 1)", "RENAME_NOREPLACE is 1; AT_FDCWD is -100")
        owner_writes = [node for node in calls if ast.unparse(node.func) == "open"]
        self.assertEqual([ast.unparse(node.args[0]) for node in owner_writes], ["os.path.join(staging, 'owner')"], "the owner file is written into the staging dir, never into the lock")
        self.assertLess(owner_writes[0].lineno, renames[0].lineno, "the owner exists before the lock is published")
        exits = {ast.unparse(node): node for node in calls if ast.unparse(node.func) == "sys.exit"}
        branches = {ast.unparse(node.test): [ast.unparse(stmt) for stmt in node.body] for node in ast.walk(tree) if isinstance(node, ast.If)}
        self.assertEqual(branches.get("renameat2(AT_FDCWD, os.fsencode(staging), AT_FDCWD, os.fsencode(path), RENAME_NOREPLACE) == 0"), ["sys.exit(0)"], "0 = this call published the lock")
        self.assertEqual(branches.get("err == errno.EEXIST"), ["sys.exit(3)"], "EEXIST must mean 'held' (exit 3) and do nothing else")
        self.assertEqual(sum(1 for node in calls if ast.unparse(node) == "sys.exit(0)"), 1, "no other path may report the lock as taken")
        self.assertEqual(sum(1 for node in calls if ast.unparse(node) == "sys.exit(3)"), 1, "no other path may report the lock as held")
        self.assertIn("sys.exit(2)", exits)

    def _call(self, root: Path, line: str) -> subprocess.CompletedProcess:
        harness = "set -euo pipefail\n" 'SCRIPT_NAME="experiment_stack.bash"\n' f'LOCK_ROOT="{root}"\n' 'log() { echo "[${SCRIPT_NAME}] $*"; }\n' + _extract_experiment_fn("create_lockdir") + _extract_experiment_fn("release_lockdir") + line
        return subprocess.run(["/bin/bash", "-c", harness], capture_output=True, text=True, env=RedactedEnv(os.environ), timeout=SCRIPT_TIMEOUT_SECONDS)

    def test_exit_codes_and_the_owner_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            check = 'rc=0; create_lockdir "$1" "$2" || rc=$?; echo "RC=${rc}"\n'
            created = self._call(root, f'set -- "{root}/8110.lock" run-a\n' + check)
            self.assertIn("RC=0", created.stdout, msg=created.stderr)
            self.assertEqual((root / "8110.lock" / "owner").read_text(), "run-a\n")
            held = self._call(root, f'set -- "{root}/8110.lock" run-b\n' + check)
            self.assertIn("RC=3", held.stdout, msg=held.stderr)
            self.assertEqual((root / "8110.lock" / "owner").read_text(), "run-a\n", "a held lock must not change owner")
            failed = self._call(root, f'set -- "{root}/missing/8111.lock" run-a\n' + check)
            self.assertIn("RC=2", failed.stdout)
            self.assertIn("cannot create", failed.stderr)
            unowned = self._call(root, f'set -- "{root}/8112.lock" ""\n' + check)
            self.assertIn("RC=0", unowned.stdout)
            self.assertFalse((root / "8112.lock" / "owner").exists(), "no owner given, no owner file")

    def test_release_statuses_and_what_each_leaves(self) -> None:
        """0 = no lock left (removed, or none), 4 = another run's (kept), 5 = not a lock it may remove (kept, logged)."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "locks"
            root.mkdir()
            victim = Path(tmp) / "victim"
            victim.mkdir()
            (victim / "owner").write_text("run-a\n")  # names this run, so only the symlink check keeps it from being deleted
            owners = {8110: "run-a\n", 8111: "run-b\n", 8114: "", 8115: "run-a\r\n", 8116: "run-a\n", 8120: "  run-a  \n"}
            for port in (8110, 8111, 8112, 8114, 8115, 8116, 8117, 8119, 8120):
                (root / f"{port}.lock").mkdir()
            for port, text in owners.items():
                (root / f"{port}.lock" / "owner").write_text(text)
            (root / "8116.lock" / "stray").write_text("x\n")
            (root / "8117.lock" / "owner").mkdir()
            (root / "8118.lock").symlink_to(victim, target_is_directory=True)
            (root / "8119.lock" / "owner").symlink_to(victim / "owner")
            calls = "".join(f'rc=0; release_lockdir {port} run-a || rc=$?; echo "RC {port} ${{rc}}"\n' for port in range(8110, 8121))
            result = self._call(root, calls)
            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
            rcs = dict(re.findall(r"^RC (\d+) (\d+)$", result.stdout, flags=re.MULTILINE))
            expected = {"8110": "0", "8111": "4", "8112": "0", "8113": "0", "8114": "5", "8115": "0", "8116": "5", "8117": "5", "8118": "5", "8119": "5", "8120": "0"}
            self.assertEqual(rcs, expected, msg=result.stdout)
            self.assertFalse((root / "8110.lock").exists(), "this run's own lock goes")
            self.assertEqual((root / "8111.lock" / "owner").read_text(), "run-b\n", "another run's lock stays")
            self.assertIn("port 8111: its lock is held by run run-b, not run-a — left in place", result.stdout)
            self.assertFalse((root / "8112.lock").exists(), "a lock with no owner file (a launcher from before the fix) goes, by a bare rmdir")
            self.assertEqual((root / "8114.lock" / "owner").read_text(), "", "an owner file that names no run is never deleted: it is no proof the lock is ours")
            self.assertIn("8114.lock/owner names no run — left in place", result.stdout)
            self.assertFalse((root / "8115.lock").exists(), "a CRLF owner naming this run is this run's (a hand-edited file)")
            self.assertFalse((root / "8120.lock").exists(), "so is one padded with spaces")
            self.assertEqual(sorted(p.name for p in (root / "8116.lock").iterdir()), ["owner", "stray"], "a lock with a stray entry keeps its owner: emptied of it, it would read as ownerless")
            self.assertIn("8116.lock holds 'stray', which no lock holds — left in place", result.stdout)
            self.assertTrue((root / "8117.lock" / "owner").is_dir())
            self.assertIn("8117.lock/owner is not a regular file — left in place", result.stdout)
            self.assertTrue((root / "8118.lock").is_symlink(), "a symlinked lockdir is left alone")
            self.assertEqual((victim / "owner").read_text(), "run-a\n", "nothing is deleted through a symlinked lockdir (review round 2, F4)")
            self.assertIn("8118.lock is a symlink or not a directory, so not a lock — left in place", result.stdout)
            self.assertTrue((root / "8119.lock" / "owner").is_symlink() and (victim / "owner").is_file(), "a symlinked owner is neither followed nor removed")
            self.assertEqual(result.stderr, "", "reading a missing owner file must print nothing (the redirect order)")

    @unittest.skipIf(os.geteuid() == 0, "root reads a 0000 file and writes into a 0500 directory")
    def test_an_unreadable_owner_or_a_failed_removal_is_reported_and_kept(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "locks"
            (root / "8110.lock").mkdir(parents=True)
            (root / "8110.lock" / "owner").write_text("run-a\n")
            (root / "8110.lock" / "owner").chmod(0)
            unreadable = self._call(root, 'rc=0; release_lockdir 8110 run-a || rc=$?; echo "RC=${rc}"\n')
            self.assertIn("RC=5", unreadable.stdout, msg=unreadable.stdout + unreadable.stderr)
            self.assertIn("8110.lock/owner names no run — left in place", unreadable.stdout)
            self.assertEqual(unreadable.stderr, "", "an owner that cannot be read must print nothing (the redirect order)")
            (root / "8110.lock" / "owner").chmod(0o600)
            root.chmod(0o500)
            try:
                stuck = self._call(root, 'rc=0; release_lockdir 8110 run-a || rc=$?; echo "RC=${rc}"\n')
            finally:
                root.chmod(0o700)
            self.assertIn("RC=5", stuck.stdout, msg=stuck.stdout + stuck.stderr)
            self.assertIn(f"port 8110: could not remove {root}/8110.lock — left in place", stuck.stdout)

    def test_a_lock_taken_by_a_launcher_from_before_the_fix_is_held_never_replaced(self) -> None:
        """Such a lock is an EMPTY directory, which os.rename would replace; the no-replace rename reports it held."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "8110.lock").mkdir()
            result = self._call(root, f'rc=0; create_lockdir "{root}/8110.lock" run-a || rc=$?; echo "RC=${{rc}}"\n')
            self.assertIn("RC=3", result.stdout, msg=result.stdout + result.stderr)
            self.assertEqual(list((root / "8110.lock").iterdir()), [], "the older launcher's lock must stay exactly as it was")
            self.assertEqual([p.name for p in root.iterdir()], ["8110.lock"], "a held lock leaves no staging dir behind")

    def test_no_staging_dir_outlives_a_call(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            check = 'rc=0; create_lockdir "$1" "$2" || rc=$?; echo "RC=${rc}"\n'
            for owner in ("run-a", "run-b", ""):
                result = self._call(root, f'set -- "{root}/8110.lock" "{owner}"\n' + check)
                self.assertRegex(result.stdout, r"RC=[03]\n", msg=result.stderr)
            self.assertEqual([p.name for p in root.iterdir()], ["8110.lock"], "only the lock itself may remain")
            self.assertEqual((root / "8110.lock" / "owner").read_text(), "run-a\n")

    def test_a_stale_release_never_frees_a_lock_taken_at_that_instant(self) -> None:
        """Review round 2 (F1): a lock made by os.mkdir had no owner for under 1 ms, and a stale --down that read it then
        deleted it under its new holder (184 times in 200 with a looping releaser). Run that releaser against real takes."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            stop = Path(tmp) / "stop"
            loop = f'while [[ ! -e "{stop}" ]]; do release_lockdir 8110 run-stale >/dev/null || true; done &\nstale=$!\n'
            rounds = 'taken=0; lost=0; failed=0\nfor i in $(seq 1 25); do\n    rc=0; create_lockdir "' + str(root) + '/8110.lock" run-live || rc=$?\n    if (( rc != 0 )); then failed=$((failed + 1)); continue; fi\n    taken=$((taken + 1)); sleep 0.05\n    holder="$(cat "' + str(root) + '/8110.lock/owner" 2>/dev/null || echo gone)"\n    [[ "${holder}" == run-live ]] || lost=$((lost + 1))\n    release_lockdir 8110 run-live || true\ndone\n'
            tail = f'touch "{stop}"; wait "${{stale}}" || true\necho "TAKEN=${{taken}} LOST=${{lost}} FAILED=${{failed}}"\n'
            result = self._call(root, loop + rounds + tail)
            self.assertIn("TAKEN=25 LOST=0 FAILED=0", result.stdout, msg=result.stdout + result.stderr)

    @unittest.skipIf(os.geteuid() == 0, "root writes into a 0500 directory")
    def test_an_owner_that_cannot_be_recorded_fails_the_lock_and_removes_it(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = self._call(root, f'umask 0277\nrc=0; create_lockdir "{root}/8110.lock" run-a || rc=$?; echo "RC=${{rc}}"\n')
            self.assertIn("RC=2", result.stdout, msg=result.stdout + result.stderr)
            self.assertIn("cannot record the owner", result.stderr)
            self.assertFalse((root / "8110.lock").exists(), "a lock whose owner could not be recorded must not be left behind")
            self.assertEqual(list(root.iterdir()), [], "nor its staging dir (review round 2, F5: a cleanup that could not remove what it made)")


class TestTeardownBehaviour(unittest.TestCase):
    """``--down`` behaviourally: pidfile FIRST, target file removed, locks released.

    The stubbed ``ss`` reports NO listener, so the kill-by-port fallback is inert —
    the recorded process can only die through the pidfile path. That is the whole
    point of F-6 plus the plan's "kill by recorded pid first" rule.

    Each stand-in service is started FROM its run dir, as data_up and recurrence_up start theirs:
    teardown kills only a process whose cwd or run-scoped launch variables name the run's RUN_DIR
    (juniper-ml#2752), so a ``sleep`` with no run identity would be (rightly) refused.
    """

    def _spawn_detached(self, run_dir: Path) -> int:
        launcher = "setsid bash -c 'exec sleep 120' </dev/null >/dev/null 2>&1 & echo $!"
        result = subprocess.run(["/bin/bash", "-c", launcher], capture_output=True, text=True, cwd=str(run_dir), timeout=SCRIPT_TIMEOUT_SECONDS)
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        pid = int(result.stdout.strip().splitlines()[-1])
        time.sleep(0.2)
        self.assertTrue(Path(f"/proc/{pid}").exists(), f"detached pid {pid} missing")
        return pid

    def _force_kill(self, pid: int) -> None:
        for kill_target in (lambda: os.killpg(pid, signal.SIGKILL), lambda: os.kill(pid, signal.SIGKILL)):
            try:
                kill_target()
                break
            except ProcessLookupError:
                return
            except PermissionError:
                continue

    @staticmethod
    def _proc_cmdline(pid: int) -> str:
        return Path(f"/proc/{pid}/cmdline").read_bytes().decode().replace("\0", " ")

    def test_pidfile_first_teardown_removes_target_and_releases_locks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run_id = "20260730T000000Z-abcd"
            run_root = root / "runs"
            lock_root = root / "locks"
            targets_dir = root / "deploy" / "prometheus" / "targets"
            run_dir = run_root / run_id
            (run_dir / "artifacts" / "results").mkdir(parents=True)
            (run_dir / "logs").mkdir()
            targets_dir.mkdir(parents=True)
            (lock_root / "8110.lock").mkdir(parents=True)
            (lock_root / "8260.lock").mkdir(parents=True)
            (targets_dir / f"{run_id}.json").write_text("[]\n")
            keeper = run_dir / "artifacts" / "results" / "metrics_final.json"
            keeper.write_text("{}\n")
            (run_dir / "ports.json").write_text(
                json.dumps(
                    {
                        "run_id": run_id,
                        "data": 8110,
                        "cascor": None,
                        "recurrence": 8260,
                        "data_url": "http://127.0.0.1:8110",
                        "experiment": "smoke",
                        "grafana_bridge": True,
                    },
                    indent=2,
                )
                + "\n"
            )

            pid = self._spawn_detached(run_dir)
            try:
                (run_dir / "juniper-recurrence.pid").write_text(f"{pid}\n")
                (run_dir / "juniper-recurrence.cmdline").write_text(self._proc_cmdline(pid))

                stub_bin = _stage_stub_bin(root, busy_ports=[])
                env = {
                    "JUNIPER_EXP_RUN_ROOT": str(run_root),
                    "JUNIPER_EXP_LOCK_ROOT": str(lock_root),
                    "JUNIPER_EXP_DEPLOY_DIR": str(root / "deploy"),
                    "JUNIPER_EXP_KILL_TIMEOUT": "5",
                    "PATH": str(stub_bin) + os.pathsep + "/usr/bin:/bin",
                }
                result = subprocess.run(
                    ["/bin/bash", str(SCRIPT_PATH), "--down", run_id],
                    capture_output=True,
                    text=True,
                    env=RedactedEnv(os.environ, **env),
                    timeout=TEARDOWN_TIMEOUT_SECONDS,
                )
                self.assertEqual(result.returncode, 0, msg=result.stderr + result.stdout)

                # Pidfile path ran BEFORE the port fallback for the same service.
                out = result.stdout
                self.assertLess(
                    out.index("recorded listener pid first"),
                    out.index("fallback, ONLY this run's recorded port"),
                    msg="teardown must try the recorded pid before any kill-by-port",
                )
                # The recorded process is gone (only the pidfile path could kill it —
                # the stubbed ss reports no listener at all).
                for _ in range(60):
                    if not Path(f"/proc/{pid}").exists():
                        break
                    time.sleep(0.1)
                self.assertFalse(Path(f"/proc/{pid}").exists(), "teardown must kill the recorded listener pid")

                self.assertFalse((run_dir / "juniper-recurrence.pid").exists(), "pidfile must be cleared")
                self.assertFalse((targets_dir / f"{run_id}.json").exists(), "the Prometheus target file must be removed")
                self.assertFalse((lock_root / "8110.lock").exists(), "the data port lockdir must be released")
                self.assertFalse((lock_root / "8260.lock").exists(), "the recurrence port lockdir must be released")
                self.assertTrue(keeper.exists(), "teardown must NEVER delete artifacts/")
                teardown = json.loads((run_dir / "teardown.json").read_text())
                self.assertEqual(teardown["run_id"], run_id)
                self.assertIn("juniper-recurrence", teardown["services_stopped"])
                self.assertIn(8110, teardown["ports_released"])
            finally:
                self._force_kill(pid)

    def test_refuses_a_pid_whose_cmdline_changed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run_id = "20260730T000000Z-beef"
            run_root = root / "runs"
            run_dir = run_root / run_id
            run_dir.mkdir(parents=True)
            (run_dir / "ports.json").write_text(json.dumps({"run_id": run_id, "data": None, "cascor": None, "recurrence": 8260}, indent=2) + "\n")  # indented, as the launcher writes it

            pid = self._spawn_detached(run_dir)
            try:
                (run_dir / "juniper-recurrence.pid").write_text(f"{pid}\n")
                # The recorded cmdline does not match the live one, but the live process runs from the run dir, so
                # it is this run's own: the pid-reuse guard refuses it, and a process of the run's is left alive.
                (run_dir / "juniper-recurrence.cmdline").write_text("some other process ")

                stub_bin = _stage_stub_bin(root, busy_ports=[])
                env = {
                    "JUNIPER_EXP_RUN_ROOT": str(run_root),
                    "JUNIPER_EXP_LOCK_ROOT": str(root / "locks"),
                    "JUNIPER_EXP_DEPLOY_DIR": str(root / "deploy"),
                    "PATH": str(stub_bin) + os.pathsep + "/usr/bin:/bin",
                }
                result = subprocess.run(
                    ["/bin/bash", str(SCRIPT_PATH), "--down", run_id],
                    capture_output=True,
                    text=True,
                    env=RedactedEnv(os.environ, **env),
                    timeout=TEARDOWN_TIMEOUT_SECONDS,
                )
                # Refusing is right, and so is saying so: the service is reported NOT stopped (exit 1).
                self.assertEqual(result.returncode, 1, msg=result.stderr + result.stdout)
                self.assertIn("cmdline changed since launch", result.stdout)
                self.assertIn(f"juniper-recurrence: NOT stopped — pid {pid} (its pidfile) is still alive", result.stdout)
                self.assertIn("falling back to the recorded port 8260", result.stdout)
                self.assertTrue(Path(f"/proc/{pid}").exists(), "a mismatched cmdline must NOT be killed")
                self.assertEqual(json.loads((run_dir / "teardown.json").read_text())["not_stopped"], ["juniper-recurrence"])
            finally:
                self._force_kill(pid)

    def test_a_reused_pid_that_is_not_this_runs_counts_as_gone(self) -> None:
        """F-6's pid-reuse case: the pid now runs another cmdline and carries no identity of this run.

        The recorded process is gone, so the refusal leaves nothing of the run's behind. Teardown says so and
        succeeds, and the unrelated process lives on; reporting it NOT stopped would be a false alarm that a
        repeated ``--down`` (or ``--all-mine``) would raise until that process exits.
        """
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run_id = "20260730T000000Z-cafe"
            run_root = root / "runs"
            run_dir = run_root / run_id
            run_dir.mkdir(parents=True)
            (run_dir / "ports.json").write_text(json.dumps({"run_id": run_id, "data": None, "cascor": None, "recurrence": 8260}, indent=2) + "\n")  # indented, as the launcher writes it

            pid = self._spawn_detached(root)  # NOT from the run dir: no identity of this run
            try:
                (run_dir / "juniper-recurrence.pid").write_text(f"{pid}\n")
                (run_dir / "juniper-recurrence.cmdline").write_text("some other process ")

                stub_bin = _stage_stub_bin(root, busy_ports=[])
                env = {
                    "JUNIPER_EXP_RUN_ROOT": str(run_root),
                    "JUNIPER_EXP_LOCK_ROOT": str(root / "locks"),
                    "JUNIPER_EXP_DEPLOY_DIR": str(root / "deploy"),
                    "PATH": str(stub_bin) + os.pathsep + "/usr/bin:/bin",
                }
                result = subprocess.run(
                    ["/bin/bash", str(SCRIPT_PATH), "--down", run_id],
                    capture_output=True,
                    text=True,
                    env=RedactedEnv(os.environ, **env),
                    timeout=TEARDOWN_TIMEOUT_SECONDS,
                )
                self.assertEqual(result.returncode, 0, msg=result.stderr + result.stdout)
                self.assertIn("cmdline changed since launch", result.stdout)
                self.assertIn(f"juniper-recurrence: pid {pid} now runs another process (not the recorded cmdline, not this run's) — the recorded process is gone", result.stdout)
                self.assertNotIn("NOT stopped", result.stdout)
                self.assertIn("falling back to the recorded port 8260", result.stdout)
                self.assertTrue(Path(f"/proc/{pid}").exists(), "an unrelated process must never be killed")
                self.assertFalse((run_dir / "juniper-recurrence.pid").exists(), "a pidfile naming a reused pid is cleared")
                teardown = json.loads((run_dir / "teardown.json").read_text())
                self.assertEqual(teardown["not_stopped"], [])
                self.assertIn("juniper-recurrence", teardown["services_stopped"])
            finally:
                self._force_kill(pid)

    def test_kill_by_port_fallback_after_pidfile_cmdline_refuse(self) -> None:
        """Pid-reuse refuse must still tear down via the recorded port's live listener.

        The sibling arm above stubs ``ss`` with no listener, so the fallback is inert.
        Here ``ss`` reports the live PID on the recorded port; ``stop_service`` must log
        the refuse, then kill through the empty-cmdline port path (F-6 fallback). The
        listener runs from this run's dir, so the fallback can prove it is this run's own
        (juniper-ml#2752); ``TestListenerOwnership`` holds the arms where it is not.
        """
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run_id = "20260730T000000Z-fbck"
            run_root = root / "runs"
            lock_root = root / "locks"
            run_dir = run_root / run_id
            (run_dir / "artifacts" / "results").mkdir(parents=True)
            (run_dir / "logs").mkdir()
            (lock_root / "8260.lock").mkdir(parents=True)
            keeper = run_dir / "artifacts" / "results" / "metrics_final.json"
            keeper.write_text("{}\n")
            (run_dir / "ports.json").write_text(
                json.dumps(
                    {
                        "run_id": run_id,
                        "data": None,
                        "cascor": None,
                        "recurrence": 8260,
                        "data_url": None,
                        "experiment": "smoke",
                        "grafana_bridge": False,
                    },
                    indent=2,
                )
                + "\n"
            )

            pid = self._spawn_detached(run_dir)
            try:
                (run_dir / "juniper-recurrence.pid").write_text(f"{pid}\n")
                (run_dir / "juniper-recurrence.cmdline").write_text("some other process ")

                stub_bin = root / "path-stubs"
                stub_bin.mkdir(parents=True, exist_ok=True)
                # Report the live PID only while it is still alive, so post-kill
                # port_in_use does not false-alarm a still-bound listener.
                _write_stub(
                    stub_bin / "ss",
                    f'#!/usr/bin/env bash\npid="{pid}"\nwant=""\nfor arg in "$@"; do\n  case "$arg" in\n    *sport*) want="${{arg##*:}}" ;;\n  esac\ndone\nif [[ "$want" == "8260" ]] && kill -0 "$pid" 2>/dev/null; then\n  echo "LISTEN 0 128 127.0.0.1:8260 0.0.0.0:* users:((\\"python\\",pid=${{pid}},fd=3))"\nfi\nexit 0\n',
                )
                _write_stub(stub_bin / "curl", "#!/usr/bin/env bash\nexit 0\n")
                _write_stub(stub_bin / "docker", "#!/usr/bin/env bash\nexit 0\n")
                _write_stub(stub_bin / "socat", "#!/usr/bin/env bash\nexec sleep 60\n")

                env = {
                    "JUNIPER_EXP_RUN_ROOT": str(run_root),
                    "JUNIPER_EXP_LOCK_ROOT": str(lock_root),
                    "JUNIPER_EXP_DEPLOY_DIR": str(root / "deploy"),
                    "JUNIPER_EXP_KILL_TIMEOUT": "5",
                    "PATH": str(stub_bin) + os.pathsep + "/usr/bin:/bin",
                }
                result = subprocess.run(
                    ["/bin/bash", str(SCRIPT_PATH), "--down", run_id],
                    capture_output=True,
                    text=True,
                    env=RedactedEnv(os.environ, **env),
                    timeout=TEARDOWN_TIMEOUT_SECONDS,
                )
                self.assertEqual(result.returncode, 0, msg=result.stderr + result.stdout)
                out = result.stdout
                self.assertIn("cmdline changed since launch", out)
                self.assertIn("pidfile path refused", out)
                self.assertIn("falling back to the recorded port 8260", out)
                self.assertIn("(by port 8260)", out)

                for _ in range(60):
                    if not Path(f"/proc/{pid}").exists():
                        break
                    time.sleep(0.1)
                self.assertFalse(
                    Path(f"/proc/{pid}").exists(),
                    "kill-by-port fallback must terminate the live listener after a pidfile refuse",
                )
                self.assertTrue(keeper.exists(), "teardown must NEVER delete artifacts/")
                self.assertFalse((lock_root / "8260.lock").exists(), "port lockdir must still be released")
            finally:
                self._force_kill(pid)

    def test_down_on_a_missing_run_exits_one(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = _run("--down", "20260730T000000Z-none", env_extra={"JUNIPER_EXP_RUN_ROOT": str(Path(tmp) / "runs")})
            self.assertEqual(result.returncode, 1)
            self.assertIn("no such run dir", result.stdout)

    def test_a_fallback_killed_service_leaves_no_pidfile(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run_id = "20260730T000000Z-fb07"
            run_dir = root / "runs" / run_id
            (run_dir / "logs").mkdir(parents=True)
            (run_dir / "ports.json").write_text(json.dumps({"run_id": run_id, "data": None, "cascor": None, "recurrence": 8260}, indent=2) + "\n")  # indent=2: read_run_port is line-anchored
            pid = self._spawn_detached(run_dir)
            try:
                (run_dir / "juniper-recurrence.pid").write_text(f"{pid}\n")
                (run_dir / "juniper-recurrence.cmdline").write_text("some other process ")
                stub_bin = root / "path-stubs"
                stub_bin.mkdir()
                _write_stub(stub_bin / "ss", f'#!/usr/bin/env bash\nfor a in "$@"; do case "$a" in *sport*) want="${{a##*:}}";; esac; done\nif [[ "${{want:-}}" == 8260 ]] && kill -0 {pid} 2>/dev/null; then echo "LISTEN 0 128 127.0.0.1:8260 0.0.0.0:* users:((\\"python\\",pid={pid},fd=3))"; fi\n')
                env = {"JUNIPER_EXP_RUN_ROOT": str(root / "runs"), "JUNIPER_EXP_LOCK_ROOT": str(root / "locks"), "JUNIPER_EXP_DEPLOY_DIR": str(root / "deploy"), "JUNIPER_EXP_KILL_TIMEOUT": "5", "PATH": str(stub_bin) + os.pathsep + "/usr/bin:/bin"}
                result = subprocess.run(["/bin/bash", str(SCRIPT_PATH), "--down", run_id], capture_output=True, text=True, env=RedactedEnv(os.environ, **env), timeout=TEARDOWN_TIMEOUT_SECONDS)
                self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
                self.assertFalse((run_dir / "juniper-recurrence.pid").exists(), "a service the fallback stopped must not keep a pidfile naming its dead pid")
                self.assertFalse((run_dir / "juniper-recurrence.cmdline").exists())
            finally:
                self._force_kill(pid)


class TestTwoRunConcurrency(unittest.TestCase):
    """Wave 5.3: two concurrent runs are isolated — ``--down`` of one touches nothing of the other.

    Q-6 stays deferred, so the one-cascor-instance-per-CHECKOUT rule stands (H-7 log
    race); what Wave 5 retires is the snapshots/bench collision (W-6/W-7). This arm
    pins the launcher's per-run scoping under two live runs: run A's teardown kills
    only A's recorded pid and releases only A's lockdirs/target file, leaving run B's
    pid alive and its lockdirs, pidfile, and target file intact.

    Each run's stand-in service is started from its own run dir (see ``TestTeardownBehaviour``):
    teardown kills only a process whose cwd or run-scoped launch variables name the run's RUN_DIR.
    """

    def _spawn_detached(self, run_dir: Path) -> int:
        launcher = "setsid bash -c 'exec sleep 120' </dev/null >/dev/null 2>&1 & echo $!"
        run_dir.mkdir(parents=True, exist_ok=True)
        result = subprocess.run(["/bin/bash", "-c", launcher], capture_output=True, text=True, cwd=str(run_dir), timeout=SCRIPT_TIMEOUT_SECONDS)
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        pid = int(result.stdout.strip().splitlines()[-1])
        time.sleep(0.2)
        self.assertTrue(Path(f"/proc/{pid}").exists(), f"detached pid {pid} missing")
        return pid

    def _force_kill(self, pid: int) -> None:
        for kill_target in (lambda: os.killpg(pid, signal.SIGKILL), lambda: os.kill(pid, signal.SIGKILL)):
            try:
                kill_target()
                break
            except ProcessLookupError:
                return
            except PermissionError:
                continue

    @staticmethod
    def _proc_cmdline(pid: int) -> str:
        return Path(f"/proc/{pid}/cmdline").read_bytes().decode().replace("\0", " ")

    def _synthesize_run(self, run_root: Path, lock_root: Path, targets_dir: Path, run_id: str, data_port: int, rec_port: int, pid: int) -> Path:
        run_dir = run_root / run_id
        (run_dir / "artifacts" / "results").mkdir(parents=True)
        (run_dir / "logs").mkdir()
        (lock_root / f"{data_port}.lock").mkdir(parents=True)
        (lock_root / f"{rec_port}.lock").mkdir(parents=True)
        (targets_dir / f"{run_id}.json").write_text("[]\n")
        (run_dir / "artifacts" / "results" / "metrics_final.json").write_text("{}\n")
        (run_dir / "ports.json").write_text(
            json.dumps(
                {
                    "run_id": run_id,
                    "data": data_port,
                    "cascor": None,
                    "recurrence": rec_port,
                    "data_url": f"http://127.0.0.1:{data_port}",
                    "experiment": "two-run",
                    "grafana_bridge": True,
                },
                indent=2,
            )
            + "\n"
        )
        (run_dir / "juniper-recurrence.pid").write_text(f"{pid}\n")
        (run_dir / "juniper-recurrence.cmdline").write_text(self._proc_cmdline(pid))
        return run_dir

    def test_down_of_run_a_leaves_run_b_untouched(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run_root = root / "runs"
            lock_root = root / "locks"
            targets_dir = root / "deploy" / "prometheus" / "targets"
            targets_dir.mkdir(parents=True)
            run_a = "20260808T000000Z-aaaa"
            run_b = "20260808T000001Z-bbbb"

            pid_a = self._spawn_detached(run_root / run_a)
            pid_b = self._spawn_detached(run_root / run_b)
            try:
                self._synthesize_run(run_root, lock_root, targets_dir, run_a, 8110, 8260, pid_a)
                run_b_dir = self._synthesize_run(run_root, lock_root, targets_dir, run_b, 8111, 8261, pid_b)

                stub_bin = _stage_stub_bin(root, busy_ports=[])
                env = {
                    "JUNIPER_EXP_RUN_ROOT": str(run_root),
                    "JUNIPER_EXP_LOCK_ROOT": str(lock_root),
                    "JUNIPER_EXP_DEPLOY_DIR": str(root / "deploy"),
                    "JUNIPER_EXP_KILL_TIMEOUT": "5",
                    "PATH": str(stub_bin) + os.pathsep + "/usr/bin:/bin",
                }
                result = subprocess.run(
                    ["/bin/bash", str(SCRIPT_PATH), "--down", run_a],
                    capture_output=True,
                    text=True,
                    env=RedactedEnv(os.environ, **env),
                    timeout=TEARDOWN_TIMEOUT_SECONDS,
                )
                self.assertEqual(result.returncode, 0, msg=result.stderr + result.stdout)

                # Run A fully torn down.
                for _ in range(60):
                    if not Path(f"/proc/{pid_a}").exists():
                        break
                    time.sleep(0.1)
                self.assertFalse(Path(f"/proc/{pid_a}").exists(), "run A's recorded pid must be killed")
                self.assertFalse((lock_root / "8110.lock").exists(), "run A's data lockdir must be released")
                self.assertFalse((lock_root / "8260.lock").exists(), "run A's recurrence lockdir must be released")
                self.assertFalse((targets_dir / f"{run_a}.json").exists(), "run A's target file must be removed")

                # Run B completely untouched.
                self.assertTrue(Path(f"/proc/{pid_b}").exists(), "run B's pid must stay alive")
                self.assertTrue((lock_root / "8111.lock").exists(), "run B's data lockdir must survive")
                self.assertTrue((lock_root / "8261.lock").exists(), "run B's recurrence lockdir must survive")
                self.assertTrue((targets_dir / f"{run_b}.json").exists(), "run B's target file must survive")
                self.assertTrue((run_b_dir / "juniper-recurrence.pid").exists(), "run B's pidfile must survive")
                self.assertFalse((run_b_dir / "teardown.json").exists(), "run B must not gain a teardown record")
            finally:
                self._force_kill(pid_a)
                self._force_kill(pid_b)


# A Python double fork rather than bash: each stand-in gets exactly the environment and cwd its test
# gives it. bash adds variables of its own (PWD, and OLDPWD after a cd), so a test of which variables
# prove ownership could not control them.
_DETACHED_SLEEP = "import os\npid = os.fork()\nif pid:\n    print(pid, flush=True)\n    os._exit(0)\nos.setsid()\nnull = os.open(os.devnull, os.O_RDWR)\nfor fd in (0, 1, 2):\n    os.dup2(null, fd)\nos.execvp('sleep', ['sleep', '120'])\n"


def _spawn_run_stand_in(*, cwd: Path, env_extra: "dict[str, str] | None" = None) -> int:
    """A detached ``sleep 120`` run from ``cwd`` with ``PATH`` plus ``env_extra`` as its environment (and the ``LC_CTYPE`` Python adds).

    It stands in for one run's service as ``/proc`` shows it to ``pid_is_this_runs``. Returns once
    the pid runs ``sleep`` (the fork's child execs it), so its cmdline, cwd and environment are final.
    """
    env = {"PATH": "/usr/bin:/bin", **(env_extra or {})}
    result = subprocess.run([sys.executable, "-I", "-S", "-c", _DETACHED_SLEEP], capture_output=True, text=True, env=env, cwd=str(cwd), timeout=SCRIPT_TIMEOUT_SECONDS)
    if result.returncode != 0:
        raise AssertionError(f"could not spawn a stand-in: {result.stderr}")
    pid = int(result.stdout.strip())
    deadline = time.monotonic() + 5
    while time.monotonic() < deadline:
        try:
            if Path(f"/proc/{pid}/cmdline").read_bytes().startswith(b"sleep\0"):
                return pid
        except OSError:
            break
        time.sleep(0.02)
    force_kill(pid)
    raise AssertionError(f"stand-in {pid} never exec'd sleep")


# A session and group leader (it calls setsid) that starts one member of its group, then runs ``sleep LEADER_SECONDS``.
# The member, ``sleep 120``, stays in the group after the leader exits, as a server's children do (juniper-ml#2763).
_GROUP_STAND_IN = (
    "import os, sys\n"
    "r, w = os.pipe()\n"
    "if os.fork():\n"
    "    os.close(w)\n"
    "    print(os.read(r, 64).decode().strip(), flush=True)\n"
    "    os._exit(0)\n"
    "os.close(r)\n"
    "os.setsid()\n"
    "null = os.open(os.devnull, os.O_RDWR)\n"
    "member = os.fork()\n"
    "if member == 0:\n"
    "    os.close(w)\n"
    "    for fd in (0, 1, 2):\n"
    "        os.dup2(null, fd)\n"
    "    os.execvp('sleep', ['sleep', '120'])\n"
    "os.write(w, f'{os.getpid()} {member}'.encode())\n"
    "os.close(w)\n"
    "for fd in (0, 1, 2):\n"
    "    os.dup2(null, fd)\n"
    "os.execvp('sleep', ['sleep', sys.argv[1]])\n"
)


def _spawn_group_stand_in(*, cwd: Path, env_extra: "dict[str, str] | None" = None, leader_seconds: str = "120") -> "tuple[int, int]":
    """``(leader, member)``: a group leader run from ``cwd`` with ``env_extra``, and the member it started in its group."""
    env = {"PATH": "/usr/bin:/bin", **(env_extra or {})}
    result = subprocess.run([sys.executable, "-I", "-S", "-c", _GROUP_STAND_IN, leader_seconds], capture_output=True, text=True, env=env, cwd=str(cwd), timeout=SCRIPT_TIMEOUT_SECONDS)
    if result.returncode != 0:
        raise AssertionError(f"could not spawn a group stand-in: {result.stderr}")
    leader, member = (int(field) for field in result.stdout.split())
    return leader, member


def _stage_listener_ss(stub_bin: Path, listeners_dir: Path) -> None:
    """``ss`` stub: one LISTEN line per still-running pid in ``listeners_dir/<port>.pids``, in file order."""
    _write_stub(
        stub_bin / "ss",
        textwrap.dedent(f"""\
            #!/usr/bin/env bash
            want=""
            for arg in "$@"; do
              case "$arg" in
                *sport*) want="${{arg##*:}}" ;;
              esac
            done
            [[ -n "$want" && -f "{listeners_dir}/$want.pids" ]] || exit 0
            while read -r pid; do
              [[ -n "$pid" ]] || continue
              state="$(awk '/^State:/ {{print $2}}' "/proc/$pid/status" 2>/dev/null)"
              [[ -n "$state" && "$state" != Z ]] || continue
              echo "LISTEN 0 128 127.0.0.1:${{want}} 0.0.0.0:* users:((\\"python\\",pid=${{pid}},fd=3))"
            done <"{listeners_dir}/$want.pids"
            exit 0
            """),
    )


class TestListenerOwnership(unittest.TestCase):
    """juniper-ml#2752: only a process provably THIS run's is recorded as its listener, or killed.

    Runs were handed one port for real on 2026-12-02: run ``...-6ce6``'s pidfile names run
    ``...-bbce``'s server, and the old kill-by-port fallback killed the first listener ``ss`` named,
    checked only by uid. Neither the port nor the cmdline -- byte-identical across the two runs --
    can tell them apart; the run identity can: a cwd that IS the RUN_DIR, or a run-scoped
    launch variable naming it. Each stand-in is a detached ``sleep`` with a chosen environment and cwd
    (``_spawn_run_stand_in``), listed on a port, in a chosen order, by a stub ``ss``. The run ids are
    synthetic, so a broken run-root override can never reach a real run.
    """

    RUN_ID = "20991231T000000Z-a001"
    NEIGHBOR_ID = "20991231T000000Z-b002"

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.run_root = self.root / "runs"
        self.run_dir = self.run_root / self.RUN_ID
        self.neighbor_dir = self.run_root / self.NEIGHBOR_ID
        for run_dir in (self.run_dir, self.neighbor_dir):
            (run_dir / "data").mkdir(parents=True)
            (run_dir / "logs").mkdir()
        self.elsewhere = self.root / "elsewhere"
        self.elsewhere.mkdir()
        self.listeners = self.root / "listeners"
        self.listeners.mkdir()
        self.stub_bin = _stage_stub_bin(self.root, busy_ports=[])
        _stage_listener_ss(self.stub_bin, self.listeners)

    def _stand_in(self, *, cwd: Path, data_dir: "Path | None" = None, env: "dict[str, str] | None" = None) -> int:
        env_extra = dict(env or {})
        if data_dir is not None:
            env_extra["JUNIPER_DATA_STORAGE_PATH"] = str(data_dir)
        pid = _spawn_run_stand_in(cwd=cwd, env_extra=env_extra or None)
        self.addCleanup(force_kill, pid)
        return pid

    def _ours_by_environment(self) -> int:
        return self._stand_in(cwd=self.elsewhere, data_dir=self.run_dir / "data")

    def _neighbors(self) -> int:
        """The neighbor run's service: its own dir as cwd and in its environment, as data_up starts it."""
        return self._stand_in(cwd=self.neighbor_dir, data_dir=self.neighbor_dir / "data")

    def _listen(self, port: int, *pids: int) -> None:
        (self.listeners / f"{port}.pids").write_text("".join(f"{pid}\n" for pid in pids))

    def _record(self, *, run_dir: "Path | None" = None, port: int = 8110) -> subprocess.CompletedProcess:
        harness = "set -euo pipefail\n" 'SCRIPT_NAME="experiment_stack.bash"\n' f'RUN_DIR="{run_dir or self.run_dir}"\n' 'log() { echo "[${SCRIPT_NAME}] $*"; }\n' + _extract_experiment_fn("port_listener_pids") + _extract_experiment_fn("proc_cmdline") + _extract_experiment_fn("pid_is_this_runs") + _extract_experiment_fn("record_listener_pid") + f'if record_listener_pid "juniper-data" {port}; then echo RECORDED; else echo REFUSED; fi\n'
        env = RedactedEnv(os.environ)
        env["PATH"] = str(self.stub_bin) + os.pathsep + "/usr/bin:/bin"
        return subprocess.run(["/bin/bash", "-c", harness], capture_output=True, text=True, env=env, timeout=SCRIPT_TIMEOUT_SECONDS)

    def _recorded_pid(self) -> "int | None":
        pidfile = self.run_dir / "juniper-data.pid"
        return int(pidfile.read_text().strip()) if pidfile.exists() else None

    def _ports_json(self, data_port: int) -> None:
        (self.run_dir / "ports.json").write_text(json.dumps({"run_id": self.RUN_ID, "data": data_port, "cascor": None, "recurrence": None, "data_url": f"http://127.0.0.1:{data_port}", "experiment": "two-runs-one-port", "grafana_bridge": False}, indent=2) + "\n")

    def _down(self, run_id: "str | None" = None, *, expect_rc: int = 0, run_root: "Path | None" = None, cwd: "Path | None" = None) -> subprocess.CompletedProcess:
        env = {
            "JUNIPER_EXP_RUN_ROOT": str(run_root or self.run_root),
            "JUNIPER_EXP_LOCK_ROOT": str(self.root / "locks"),
            "JUNIPER_EXP_DEPLOY_DIR": str(self.root / "deploy"),
            "JUNIPER_EXP_KILL_TIMEOUT": "5",
            "PATH": str(self.stub_bin) + os.pathsep + "/usr/bin:/bin",
        }
        result = subprocess.run(["/bin/bash", str(SCRIPT_PATH), "--down", run_id or self.RUN_ID], capture_output=True, text=True, env=RedactedEnv(os.environ, **env), timeout=TEARDOWN_TIMEOUT_SECONDS, cwd=str(cwd) if cwd else None)
        self.assertEqual(result.returncode, expect_rc, msg=result.stdout + result.stderr)
        if expect_rc in (0, 1):
            self.assertTrue((self.run_dir / "teardown.json").is_file(), msg=result.stdout)
        return result

    def _teardown_record(self) -> dict:
        return json.loads((self.run_dir / "teardown.json").read_text())

    @staticmethod
    def _gone(pid: int) -> bool:
        deadline = time.monotonic() + 6
        while time.monotonic() < deadline:
            if not is_running(pid):
                return True
            time.sleep(0.1)
        return False

    # --- record_listener_pid ---------------------------------------------------------------

    def test_a_neighbors_listener_alone_is_refused_and_not_recorded(self) -> None:
        neighbor = self._neighbors()
        self._listen(8110, neighbor)
        result = self._record()
        self.assertIn("REFUSED", result.stdout, msg=result.stdout + result.stderr)
        self.assertIn(f"listener pid {neighbor} on 8110 is NOT this run's", result.stdout)
        self.assertIn("no listener on it is this run's — another process holds the port", result.stdout)
        self.assertIsNone(self._recorded_pid(), "a neighbor run's listener must never be recorded as this run's")

    def test_this_runs_listener_is_recorded_even_when_a_neighbors_is_listed_first(self) -> None:
        neighbor, ours = self._neighbors(), self._ours_by_environment()
        self._listen(8110, neighbor, ours)
        result = self._record()
        self.assertIn("RECORDED", result.stdout, msg=result.stdout + result.stderr)
        self.assertEqual(self._recorded_pid(), ours, "the first listener ss names is not necessarily this run's")
        self.assertEqual((self.run_dir / "juniper-data.cmdline").read_text(), "sleep 120 ")

    def test_the_environment_alone_proves_ownership(self) -> None:
        ours = self._ours_by_environment()
        self._listen(8110, ours)
        self.assertIn("RECORDED", self._record().stdout)
        self.assertEqual(self._recorded_pid(), ours)

    def test_the_cwd_alone_proves_ownership(self) -> None:
        ours = self._stand_in(cwd=self.run_dir)
        self._listen(8110, ours)
        self.assertIn("RECORDED", self._record().stdout)
        self.assertEqual(self._recorded_pid(), ours)

    def test_a_run_dir_spelled_through_a_symlink_still_matches_the_physical_cwd(self) -> None:
        link_root = self.root / "runs-link"
        link_root.symlink_to(self.run_root, target_is_directory=True)
        ours = self._stand_in(cwd=self.run_dir)
        self._listen(8110, ours)
        result = self._record(run_dir=link_root / self.RUN_ID)
        self.assertIn("RECORDED", result.stdout, msg=result.stdout + result.stderr)
        self.assertEqual(self._recorded_pid(), ours)

    def test_a_dir_that_only_extends_the_run_dirs_name_is_not_this_run(self) -> None:
        sibling = self.run_root / f"{self.RUN_ID}0"
        (sibling / "data").mkdir(parents=True)
        impostor = self._stand_in(cwd=sibling, data_dir=sibling / "data")
        self._listen(8110, impostor)
        self.assertIn("REFUSED", self._record().stdout)
        self.assertIsNone(self._recorded_pid())

    def test_no_listener_keeps_the_ss_error(self) -> None:
        result = self._record()
        self.assertIn("REFUSED", result.stdout)
        self.assertIn("answered health on 8110 but no listener pid resolved via ss", result.stdout)

    def test_a_run_path_under_any_other_variable_proves_nothing(self) -> None:
        """Only the run-scoped launch variables count (review finding).

        bash exports OLDPWD after a ``cd``, so a service launched from a shell sitting in this run's dir
        carries the run dir there; a ``--shared-equities-cache`` can lie inside a run dir too. Neither says
        which run launched the process.
        """
        foreign = self._stand_in(cwd=self.neighbor_dir, env={"OLDPWD": str(self.run_dir / "logs"), "JUNIPER_DATA_EQUITIES_CACHE_DIR": str(self.run_dir / "cache"), "JUNIPER_DATA_STORAGE_PATH": str(self.neighbor_dir / "data")})
        self._listen(8110, foreign)
        self.assertIn("REFUSED", self._record().stdout)
        self.assertIsNone(self._recorded_pid())

    def test_each_run_scoped_variable_alone_proves_ownership(self) -> None:
        for key in ("JUNIPER_DATA_STORAGE_PATH", "JUNIPER_CASCOR_SNAPSHOTS_DIR", "JUNIPER_CASCOR_LOG_DIR", "JUNIPER_RECURRENCE_SNAPSHOTS_DIR"):
            with self.subTest(key=key):
                (self.run_dir / "juniper-data.pid").unlink(missing_ok=True)
                ours = self._stand_in(cwd=self.elsewhere, env={key: str(self.run_dir / "snapshots") + "/"})
                self._listen(8110, ours)
                self.assertIn("RECORDED", self._record().stdout)
                self.assertEqual(self._recorded_pid(), ours)

    def test_every_leg_exports_a_run_scoped_variable(self) -> None:
        """The run identity only works if each launch really carries it (cascor has no RUN_DIR cwd)."""
        for fn_name, key in (("data_up", "JUNIPER_DATA_STORAGE_PATH"), ("cascor_up", "JUNIPER_CASCOR_SNAPSHOTS_DIR"), ("recurrence_up", "JUNIPER_RECURRENCE_SNAPSHOTS_DIR")):
            body = _strip_comment_lines(_extract_experiment_fn(fn_name))
            self.assertRegex(body, rf'{key}="\$\{{(RUN_DIR|snapshots_dir)\}}', msg=f"{fn_name} must launch with {key} under the RUN_DIR")
            self.assertIn(key, _extract_experiment_fn("pid_is_this_runs"))

    # --- --down (stop_service + kill_verified_pid) -----------------------------------------

    def test_down_leaves_a_neighbors_listener_on_the_shared_port_alive(self) -> None:
        """The 2026-12-02 shape: two runs on 8110, and the first teardown must not kill the second."""
        neighbor = self._neighbors()
        self._listen(8110, neighbor)
        self._ports_json(8110)
        out = self._down().stdout
        self.assertIn("juniper-data: no pidfile recorded", out)
        self.assertIn(f"juniper-data (by port 8110): pid {neighbor} is NOT this run's", out)
        self.assertTrue(is_running(neighbor), "a neighbor's listener on a shared port must survive this run's teardown")

    def test_down_kills_its_own_listener_and_spares_the_neighbors_on_one_port(self) -> None:
        neighbor = self._neighbors()
        ours = self._stand_in(cwd=self.run_dir, data_dir=self.run_dir / "data")
        self._listen(8110, neighbor, ours)
        self._ports_json(8110)
        out = self._down().stdout
        self.assertTrue(self._gone(ours), f"this run's own listener must be killed by port\n{out}")
        self.assertTrue(is_running(neighbor), "the neighbor's listener must survive")

    def test_a_pidfile_naming_a_neighbor_is_refused_and_reported_not_stopped(self) -> None:
        """The shape of run ``...-6ce6``'s state: its pidfile names ``...-bbce``'s server, cmdline and all.

        Refusing is right; reporting success would not be: ``--down`` exits 1 and the record says so.
        """
        neighbor = self._neighbors()
        self._listen(8110, neighbor)
        self._ports_json(8110)
        (self.run_dir / "juniper-data.pid").write_text(f"{neighbor}\n")
        (self.run_dir / "juniper-data.cmdline").write_text(Path(f"/proc/{neighbor}/cmdline").read_bytes().decode().replace("\0", " "))
        out = self._down(expect_rc=1).stdout
        self.assertIn(f"juniper-data: pid {neighbor} is NOT this run's", out)
        self.assertIn("pidfile path refused — falling back to the recorded port 8110", out)
        self.assertIn(f"juniper-data: NOT stopped — pid {neighbor} (its pidfile) is still alive", out)
        self.assertTrue(is_running(neighbor), "a pidfile naming a neighbor must not kill it")
        record = self._teardown_record()
        self.assertEqual((record["services_stopped"], record["not_stopped"]), ([], ["juniper-data"]))
        self.assertTrue((self.run_dir / "juniper-data.pid").exists(), "a refused pidfile is kept for the operator")

    def test_a_relay_running_from_the_run_dir_is_stopped(self) -> None:
        """relay_up launches socat from the RUN_DIR; that cwd, not its racy cmdline record, identifies it."""
        relay = self._stand_in(cwd=self.run_dir)
        self._ports_json(8110)
        (self.run_dir / "relays").mkdir()
        (self.run_dir / "relays" / "juniper-data.pid").write_text(f"{relay}\n")
        (self.run_dir / "relays" / "juniper-data.cmdline").write_text("nohup socat TCP-LISTEN:8110 ")  # the review's race
        out = self._down().stdout
        self.assertTrue(self._gone(relay), f"bridge_down must kill the run's relay\n{out}")
        self.assertFalse((self.run_dir / "relays" / "juniper-data.pid").exists())

    def test_a_relay_that_is_not_this_runs_is_refused_kept_and_reported(self) -> None:
        relay = self._stand_in(cwd=self.elsewhere)
        self._ports_json(8110)
        (self.run_dir / "relays").mkdir()
        (self.run_dir / "relays" / "juniper-data.pid").write_text(f"{relay}\n")
        out = self._down(expect_rc=1).stdout
        self.assertTrue(is_running(relay))
        self.assertIn("relay/juniper-data: NOT stopped", out)
        self.assertTrue((self.run_dir / "relays" / "juniper-data.pid").exists(), "a refused relay's pidfile is kept, never silently dropped")
        self.assertEqual(self._teardown_record()["not_stopped"], ["relay/juniper-data"])

    def test_relay_up_launches_socat_from_the_run_dir(self) -> None:
        stub = self.root / "relay-bin"
        stub.mkdir()
        _write_stub(stub / "socat", "#!/usr/bin/env bash\nexec sleep 120\n")
        harness = (
            "set -euo pipefail\n"
            'SCRIPT_NAME="experiment_stack.bash"\n'
            "DRY_RUN=0\n"
            f'RUN_DIR="{self.run_dir}"\n'
            f'LOG_DIR="{self.run_dir}/logs"\n'
            'GATEWAY_IP="127.0.0.1"\n'
            'log() { echo "[${SCRIPT_NAME}] $*"; }\n'
            "announce() { :; }\n"
            'is_dry() { [[ "${DRY_RUN}" == "1" ]]; }\n' + _extract_experiment_fn("ensure_dir") + _extract_experiment_fn("proc_cmdline") + _extract_experiment_fn("proc_starttime") + _extract_experiment_fn("leads_own_group") + _extract_experiment_fn("relay_up") + "relay_up juniper-data 8110\n"
        )
        env = RedactedEnv(os.environ)
        env["PATH"] = str(stub) + os.pathsep + "/usr/bin:/bin"
        result = subprocess.run(["/bin/bash", "-c", harness], capture_output=True, text=True, env=env, timeout=SCRIPT_TIMEOUT_SECONDS)
        self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
        relay = int((self.run_dir / "relays" / "juniper-data.pid").read_text().strip())
        self.addCleanup(force_kill, relay)
        for _ in range(50):
            if Path(f"/proc/{relay}/cmdline").read_bytes().startswith(b"sleep"):
                break
            time.sleep(0.02)
        self.assertEqual(os.readlink(f"/proc/{relay}/cwd"), str(self.run_dir.resolve()), "the relay's cwd is its run identity")

    def test_a_trailing_slash_or_a_symlinked_root_at_down_still_finds_an_env_only_service(self) -> None:
        """cascor runs from CASCOR_SRC_DIR, so only its launch env names the run: both spellings must match it."""
        link_root = self.root / "runs-link"
        link_root.symlink_to(self.run_root, target_is_directory=True)
        (self.run_dir / "snapshots").mkdir()
        for run_id, run_root in ((f"{self.RUN_ID}/", None), (self.RUN_ID, link_root)):
            with self.subTest(run_id=run_id, run_root=run_root):
                cascor = self._stand_in(cwd=self.elsewhere, env={"JUNIPER_CASCOR_SNAPSHOTS_DIR": str(self.run_dir / "snapshots"), "JUNIPER_CASCOR_LOG_DIR": str(self.run_dir / "logs")})
                self._listen(8110, cascor)
                self._ports_json(8110)
                out = self._down(run_id, run_root=run_root).stdout
                self.assertTrue(self._gone(cascor), f"the run's env-only service must be stopped\n{out}")

    def test_run_ids_that_are_not_plain_names_are_refused(self) -> None:
        for bad in ("../elsewhere", "a/b", "/", ".hidden"):
            with self.subTest(run_id=bad):
                result = self._down(bad, expect_rc=2)
                self.assertIn("is not a run id", result.stdout)

    def test_teardown_releases_only_its_own_and_unowned_locks(self) -> None:
        """A lock owned by another run survives a --down that names its port (review finding: --all-mine, repeated --down)."""
        locks = self.root / "locks"
        (self.run_dir / "ports.json").write_text(json.dumps({"run_id": self.RUN_ID, "data": 8110, "cascor": 8230, "recurrence": 8260, "data_url": "http://127.0.0.1:8110", "experiment": "locks", "grafana_bridge": False}, indent=2) + "\n")
        for port, owner in ((8110, self.NEIGHBOR_ID), (8230, self.RUN_ID), (8260, None)):
            (locks / f"{port}.lock").mkdir(parents=True)
            if owner:
                (locks / f"{port}.lock" / "owner").write_text(owner + "\n")
        out = self._down().stdout
        self.assertTrue((locks / "8110.lock" / "owner").is_file(), "another run's lock must stay")
        self.assertIn(f"port 8110: its lock is held by run {self.NEIGHBOR_ID}", out)
        self.assertFalse((locks / "8230.lock").exists(), "this run's own lock is released")
        self.assertFalse((locks / "8260.lock").exists(), "an unowned (older launcher's) lock is released as before")
        record = self._teardown_record()
        self.assertEqual((record["ports_released"], record["ports_kept"]), ([8230, 8260], [8110]), "a lock left in place is not one this run released (review round 2, F3)")

    def test_a_symlinked_run_id_is_refused(self) -> None:
        """``--down latest`` with runs/latest -> a run tore the run down under the link's name and kept its lock (F4)."""
        own = self._stand_in(cwd=self.run_dir, data_dir=self.run_dir / "data")
        self._ports_json(8110)
        (self.run_dir / "juniper-data.pid").write_text(f"{own}\n")
        (self.run_root / "latest").symlink_to(self.run_dir, target_is_directory=True)
        result = self._down("latest", expect_rc=2)
        self.assertIn("'latest' is a symlink in the run root, not a run dir", result.stdout)
        self.assertTrue(is_running(own))
        self.assertFalse((self.run_dir / "teardown.json").exists())

    def test_all_mine_tears_a_run_down_once_not_again_through_a_symlink(self) -> None:
        self._ports_json(8110)
        (self.neighbor_dir / "ports.json").write_text(json.dumps({"run_id": self.NEIGHBOR_ID, "data": None, "cascor": None, "recurrence": None}) + "\n")
        (self.run_root / "latest").symlink_to(self.run_dir, target_is_directory=True)
        env = {"JUNIPER_EXP_RUN_ROOT": str(self.run_root), "JUNIPER_EXP_LOCK_ROOT": str(self.root / "locks"), "JUNIPER_EXP_DEPLOY_DIR": str(self.root / "deploy"), "JUNIPER_EXP_KILL_TIMEOUT": "5", "PATH": str(self.stub_bin) + os.pathsep + "/usr/bin:/bin"}
        result = subprocess.run(["/bin/bash", str(SCRIPT_PATH), "--down", "--all-mine"], capture_output=True, text=True, env=RedactedEnv(os.environ, **env), timeout=TEARDOWN_TIMEOUT_SECONDS)
        self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
        self.assertIn("Skipping latest: a symlink, not a run dir", result.stdout)
        self.assertEqual(result.stdout.count(f"Tearing DOWN experiment run {self.RUN_ID}"), 1)
        self.assertNotIn("Tearing DOWN experiment run latest", result.stdout)
        self.assertEqual(self._teardown_record()["run_id"], self.RUN_ID, "the record must name the run, not the link")

    def test_a_relay_pidfile_that_is_not_a_regular_file_is_skipped(self) -> None:
        self._ports_json(8110)
        (self.run_dir / "relays" / "juniper-data.pid").mkdir(parents=True)
        out = self._down().stdout
        self.assertIn("is a symlink or not a regular file, so no pidfile relay_up wrote — skipped", out)
        self.assertEqual(self._teardown_record()["not_stopped"], [])

    def test_a_relative_run_scoped_value_proves_nothing_even_from_inside_the_run_dir(self) -> None:
        """F6: ``cd "data"`` from a --down run inside the RUN_DIR resolved a foreign listener's relative value into the run."""
        foreign = self._stand_in(cwd=self.elsewhere, env={"JUNIPER_DATA_STORAGE_PATH": "data"})
        self._listen(8110, foreign)
        self._ports_json(8110)
        out = self._down(cwd=self.run_dir).stdout
        self.assertIn(f"pid {foreign} is NOT this run's", out)
        self.assertTrue(is_running(foreign), "a relative value names no run")

    def test_a_dotdot_value_naming_another_run_proves_nothing(self) -> None:
        """F6: '<RUN_DIR>/../<other>/data' starts with RUN_DIR as spelled, but names the other run's data dir."""
        neighbor = self._stand_in(cwd=self.neighbor_dir, env={"JUNIPER_DATA_STORAGE_PATH": f"{self.run_dir}/../{self.NEIGHBOR_ID}/data"})
        self._listen(8110, neighbor)
        self._ports_json(8110)
        out = self._down().stdout
        self.assertIn(f"pid {neighbor} is NOT this run's", out)
        self.assertTrue(is_running(neighbor))

    def test_a_relay_pid_reused_by_another_process_is_not_stopped(self) -> None:
        """F7: a relay that died leaves its pid for reuse, by an operator's shell in the RUN_DIR, say; its start time differs."""
        shell_like = self._stand_in(cwd=self.run_dir)
        self._ports_json(8110)
        (self.run_dir / "relays").mkdir()
        (self.run_dir / "relays" / "juniper-data.pid").write_text(f"{shell_like}\n")
        (self.run_dir / "relays" / "juniper-data.start").write_text("1\n")
        out = self._down().stdout
        self.assertTrue(is_running(shell_like), f"a reused relay pid must not be killed\n{out}")
        self.assertIn(f"relay/juniper-data: pid {shell_like} started after the relay did", out)
        self.assertFalse((self.run_dir / "relays" / "juniper-data.pid").exists(), "the relay itself is gone, so its pidfile goes")
        self.assertEqual(self._teardown_record()["not_stopped"], [])

    def _spawn_with_comm(self, comm: bytes) -> int:
        """A detached sleeper whose ``/proc`` comm is ``comm``, run from this run's directory.

        ``exec`` would replace the comm with the new program's name, so the process stays the
        interpreter and sleeps. A comm with a space and a ``)`` is what makes ``/proc/PID/stat``
        ambiguous: the command name is field 2, and it is wrapped in parentheses.
        """
        script = "import ctypes, os, time\npid = os.fork()\nif pid:\n    print(pid, flush=True)\n    os._exit(0)\nos.setsid()\nlibc = ctypes.CDLL('libc.so.6', use_errno=True)\n" f"if libc.prctl(15, {comm!r}, 0, 0, 0) != 0:\n    os._exit(1)\n" "null = os.open(os.devnull, os.O_RDWR)\nfor fd in (0, 1, 2):\n    os.dup2(null, fd)\ntime.sleep(120)\n"
        result = subprocess.run([sys.executable, "-I", "-S", "-c", script], capture_output=True, text=True, cwd=str(self.run_dir), env={"PATH": "/usr/bin:/bin"}, timeout=SCRIPT_TIMEOUT_SECONDS)
        if result.returncode != 0:
            raise AssertionError(f"could not spawn a named stand-in: {result.stderr}")
        pid = int(result.stdout.strip())
        self.addCleanup(force_kill, pid)
        deadline = time.monotonic() + 5
        needle = b"(" + comm + b")"
        while time.monotonic() < deadline:
            try:
                if needle in Path(f"/proc/{pid}/stat").read_bytes():
                    return pid
            except OSError:
                break
            time.sleep(0.02)
        raise AssertionError(f"stand-in {pid} never took comm {comm!r}")

    @staticmethod
    def _starttime_after_last_paren(pid: int) -> str:
        """Clock-tick start time: field 22, counted after the command name's closing parenthesis."""
        stat = Path(f"/proc/{pid}/stat").read_text()
        return stat.rsplit(")", 1)[1].split()[19]

    def test_a_parenthesis_in_the_command_name_does_not_hide_a_reused_relay_pid(self) -> None:
        """``proc_starttime`` counts after the last ``)``. ``a b) c`` has an earlier one, and a space.

        The first ``)`` and a split of the whole line each read a different number. An empty reading
        skips the reuse guard, and this process's cwd is the run dir, so ``kill_verified_pid`` would
        then stop it. The recorded start is 1, which is neither of those wrong readings nor the real
        start time, so only the real one refuses the kill and is the time the log names.
        """
        pid = self._spawn_with_comm(b"a b) c")
        stat = Path(f"/proc/{pid}/stat").read_text()
        real = self._starttime_after_last_paren(pid)
        self.assertNotEqual(real, "1", "the recorded stand-in start must not be the process's real start time")
        self.assertNotEqual(stat.split(") ", 1)[1].split()[19], real, "the first ')' must not be the command name's closer, or this test pins nothing")
        self.assertNotEqual(stat.split()[21], real, "a whole-line split must not land on field 22, or this test pins nothing")
        self._ports_json(8110)
        (self.run_dir / "relays").mkdir()
        (self.run_dir / "relays" / "juniper-data.pid").write_text(f"{pid}\n")
        (self.run_dir / "relays" / "juniper-data.start").write_text("1\n")
        out = self._down().stdout
        self.assertTrue(is_running(pid), f"a reused pid whose command name holds a parenthesis must not be killed\n{out}")
        self.assertIn(f"relay/juniper-data: pid {pid} started after the relay did (start time {real}, not 1)", out)
        self.assertFalse((self.run_dir / "relays" / "juniper-data.pid").exists(), "the relay itself is gone, so its pidfile goes")
        self.assertEqual(self._teardown_record()["not_stopped"], [])

    def test_a_relay_whose_command_name_holds_a_parenthesis_is_stopped_at_its_real_start_time(self) -> None:
        """The same command name, recorded at the real start time, is the relay and is stopped.

        A reading from the first ``)`` or from a whole-line split differs from that recorded time, so
        the reuse guard would spare the relay.
        """
        pid = self._spawn_with_comm(b"a b) c")
        real = self._starttime_after_last_paren(pid)
        self._ports_json(8110)
        (self.run_dir / "relays").mkdir()
        (self.run_dir / "relays" / "juniper-data.pid").write_text(f"{pid}\n")
        (self.run_dir / "relays" / "juniper-data.start").write_text(f"{real}\n")
        out = self._down().stdout
        self.assertTrue(self._gone(pid), f"the relay must be stopped when the recorded start time is the real one\n{out}")
        self.assertFalse((self.run_dir / "relays" / "juniper-data.start").exists())

    def test_a_relay_with_its_recorded_start_time_is_stopped(self) -> None:
        relay = self._stand_in(cwd=self.run_dir)
        started = Path(f"/proc/{relay}/stat").read_text().rsplit(")", 1)[1].split()[19]
        self._ports_json(8110)
        (self.run_dir / "relays").mkdir()
        (self.run_dir / "relays" / "juniper-data.pid").write_text(f"{relay}\n")
        (self.run_dir / "relays" / "juniper-data.start").write_text(f"{started}\n")
        out = self._down().stdout
        self.assertTrue(self._gone(relay), out)
        self.assertFalse((self.run_dir / "relays" / "juniper-data.start").exists())

    def test_all_mine_keeps_each_runs_refusals_in_its_own_record(self) -> None:
        relay = self._stand_in(cwd=self.elsewhere)  # not this run's: a001's relay is refused
        self._ports_json(8110)
        (self.run_dir / "relays").mkdir()
        (self.run_dir / "relays" / "juniper-data.pid").write_text(f"{relay}\n")
        (self.neighbor_dir / "ports.json").write_text(json.dumps({"run_id": self.NEIGHBOR_ID, "data": None, "cascor": None, "recurrence": None}) + "\n")
        env = {"JUNIPER_EXP_RUN_ROOT": str(self.run_root), "JUNIPER_EXP_LOCK_ROOT": str(self.root / "locks"), "JUNIPER_EXP_DEPLOY_DIR": str(self.root / "deploy"), "JUNIPER_EXP_KILL_TIMEOUT": "5", "PATH": str(self.stub_bin) + os.pathsep + "/usr/bin:/bin"}
        result = subprocess.run(["/bin/bash", str(SCRIPT_PATH), "--down", "--all-mine"], capture_output=True, text=True, env=RedactedEnv(os.environ, **env), timeout=TEARDOWN_TIMEOUT_SECONDS)
        self.assertEqual(result.returncode, 1, msg=result.stdout + result.stderr)
        self.assertEqual(self._teardown_record()["not_stopped"], ["relay/juniper-data"])
        neighbor_record = json.loads((self.neighbor_dir / "teardown.json").read_text())
        self.assertEqual(neighbor_record["not_stopped"], [], f"run {self.NEIGHBOR_ID} stopped everything it had; another run's refusal is not its own\n{result.stdout}")
        self.assertIn(f"Teardown complete for {self.NEIGHBOR_ID}", result.stdout)

    def test_a_listener_of_another_user_is_refused(self) -> None:
        """pid 1 (init): another uid on any CI runner, so neither its cwd nor its environment can be read -- or prove anything."""
        self._listen(8110, 1)
        result = self._record()
        self.assertIn("REFUSED", result.stdout, msg=result.stdout + result.stderr)
        self.assertIsNone(self._recorded_pid())

    def test_after_the_pidfile_kill_the_port_sweep_still_stops_the_runs_other_listeners(self) -> None:
        primary = self._stand_in(cwd=self.run_dir, data_dir=self.run_dir / "data")
        worker = self._stand_in(cwd=self.run_dir, data_dir=self.run_dir / "data")
        self._listen(8110, primary, worker)
        self._ports_json(8110)
        (self.run_dir / "juniper-data.pid").write_text(f"{primary}\n")
        (self.run_dir / "juniper-data.cmdline").write_text("sleep 120 ")
        out = self._down().stdout
        self.assertTrue(self._gone(primary), out)
        self.assertTrue(self._gone(worker), f"the run's other listener on its own port must be swept too\n{out}")

    def test_a_pidfile_without_a_cmdline_record_naming_a_neighbor_is_reported_not_stopped(self) -> None:
        neighbor = self._neighbors()
        self._ports_json(8110)
        (self.run_dir / "juniper-data.pid").write_text(f"{neighbor}\n")
        out = self._down(expect_rc=1).stdout
        self.assertTrue(is_running(neighbor))
        self.assertIn(f"juniper-data: NOT stopped — pid {neighbor} (its pidfile) is still alive", out)
        self.assertTrue((self.run_dir / "juniper-data.pid").exists(), "without a cmdline record nothing proves reuse: keep the pidfile")

    # --- process groups (S-Q1 and the Overtoad's gone-leader ruling of 2026-12-19, juniper-ml#2763) ---

    def _group(self, *, cwd: "Path | None" = None, data_dir: "Path | None" = None, leader_seconds: str = "120") -> "tuple[int, int]":
        run_dir = cwd or self.run_dir
        leader, member = _spawn_group_stand_in(cwd=run_dir, env_extra={"JUNIPER_DATA_STORAGE_PATH": str(data_dir or run_dir / "data")}, leader_seconds=leader_seconds)
        self.addCleanup(force_kill, member)
        self.addCleanup(force_kill, leader)
        return leader, member

    def _record_leader(self, leader: int, *, start: "str | None" = None, directory: "Path | None" = None, stem: str = "juniper-data.leader") -> None:
        if start is None:
            start = Path(f"/proc/{leader}/stat").read_text().rsplit(")", 1)[1].split()[19]
        (directory or self.run_dir).mkdir(parents=True, exist_ok=True)
        (((directory or self.run_dir)) / f"{stem}.pid").write_text(f"{leader}\n")
        (((directory or self.run_dir)) / f"{stem}.start").write_text(f"{start}\n")

    def test_down_stops_the_recorded_group_of_a_server_that_never_listened(self) -> None:
        """ml#2763: this run's own server lost the port race, holds no socket and has no pidfile; a neighbor's answers on 8110."""
        neighbor = self._neighbors()
        self._listen(8110, neighbor)
        self._ports_json(8110)
        leader, member = self._group()
        self._record_leader(leader)
        out = self._down().stdout
        self.assertTrue(self._gone(leader), f"the run's own socketless server must be stopped\n{out}")
        self.assertTrue(self._gone(member), f"and what it started in its group\n{out}")
        self.assertTrue(is_running(neighbor), "the neighbor's server on the shared port must survive")
        self.assertIn(f"process group {leader} (its verified leader)", out)
        record = self._teardown_record()
        self.assertEqual((record["services_stopped"], record["not_stopped"]), (["juniper-data"], []))
        self.assertFalse((self.run_dir / "juniper-data.leader.pid").exists())

    def test_a_group_whose_leader_is_gone_is_reported_and_never_signalled(self) -> None:
        leader, member = self._group(leader_seconds="0.2")
        self._record_leader(leader)
        self.assertTrue(self._gone(leader), "the stand-in's leader must exit on its own")
        self._ports_json(8110)
        result = self._down(expect_rc=1)
        self.assertIn(f"process group {leader} still has members, but its recorded leader is gone or does not verify", result.stdout)
        self.assertTrue(is_running(member), "a group with no verified leader must never be signalled")
        self.assertEqual(self._teardown_record()["not_stopped"], ["juniper-data"])
        self.assertTrue((self.run_dir / "juniper-data.leader.pid").exists(), "the record is kept for the operator")

    def test_a_group_whose_leader_does_not_verify_is_not_signalled(self) -> None:
        cases: "list[tuple[str, Path | None, Path | None, str | None]]" = [
            ("the leader is a neighbor run's", self.neighbor_dir, self.neighbor_dir / "data", None),
            ("the leader's start time is not the recorded one (pid reuse)", None, None, "1"),
        ]
        for label, cwd, data_dir, start in cases:
            with self.subTest(case=label):
                leader, member = self._group(cwd=cwd, data_dir=data_dir)
                self._record_leader(leader, start=start)
                self._ports_json(8110)
                self._down(expect_rc=1)
                self.assertTrue(is_running(leader) and is_running(member), f"{label}: nothing in the group may be signalled")
                self.assertEqual(self._teardown_record()["not_stopped"], ["juniper-data"])
                force_kill(member)
                force_kill(leader)

    def test_a_service_with_nothing_of_the_runs_to_stop_is_not_listed_as_stopped(self) -> None:
        self._ports_json(8110)
        out = self._down().stdout
        self.assertIn("juniper-data: nothing of this run's found to stop", out)
        record = self._teardown_record()
        self.assertEqual((record["services_stopped"], record["not_stopped"]), ([], []))

    def test_a_relay_that_recorded_its_group_is_stopped_with_its_children(self) -> None:
        leader, member = self._group()
        self._ports_json(8110)
        self._record_leader(leader, directory=self.run_dir / "relays", stem="juniper-data")
        (self.run_dir / "relays" / "juniper-data.group").write_text(f"{leader}\n")
        out = self._down().stdout
        self.assertTrue(self._gone(leader) and self._gone(member), f"bridge_down must stop the relay's group\n{out}")
        self.assertFalse((self.run_dir / "relays" / "juniper-data.group").exists())

    def test_a_relay_group_whose_leader_is_gone_is_reported_and_never_signalled(self) -> None:
        leader, member = self._group(leader_seconds="0.2")
        self._ports_json(8110)
        self._record_leader(leader, directory=self.run_dir / "relays", stem="juniper-data")
        (self.run_dir / "relays" / "juniper-data.group").write_text(f"{leader}\n")
        self.assertTrue(self._gone(leader))
        self._down(expect_rc=1)
        self.assertTrue(is_running(member), "a relay group with no verified leader must never be signalled")
        self.assertEqual(self._teardown_record()["not_stopped"], ["relay/juniper-data"])

    def test_relay_up_records_the_relay_itself_not_a_wrapper(self) -> None:
        stub = self.root / "relay-bin"
        stub.mkdir()
        _write_stub(stub / "socat", "#!/usr/bin/env bash\nexec sleep 120\n")
        harness = (
            "set -euo pipefail\n"
            'SCRIPT_NAME="experiment_stack.bash"\n'
            "DRY_RUN=0\n"
            f'RUN_DIR="{self.run_dir}"\n'
            f'LOG_DIR="{self.run_dir}/logs"\n'
            'GATEWAY_IP="127.0.0.1"\n'
            'log() { echo "[${SCRIPT_NAME}] $*"; }\n'
            "announce() { :; }\n"
            'is_dry() { [[ "${DRY_RUN}" == "1" ]]; }\n' + _extract_experiment_fn("ensure_dir") + _extract_experiment_fn("proc_cmdline") + _extract_experiment_fn("proc_starttime") + _extract_experiment_fn("leads_own_group") + _extract_experiment_fn("relay_up") + "relay_up juniper-data 8110\n"
        )
        env = RedactedEnv(os.environ)
        env["PATH"] = str(stub) + os.pathsep + "/usr/bin:/bin"
        result = subprocess.run(["/bin/bash", "-c", harness], capture_output=True, text=True, env=env, timeout=SCRIPT_TIMEOUT_SECONDS)
        self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
        relay = int((self.run_dir / "relays" / "juniper-data.pid").read_text().strip())
        self.addCleanup(force_kill, relay)
        deadline = time.monotonic() + 5
        while not Path(f"/proc/{relay}/cmdline").read_bytes().startswith(b"sleep\0") and time.monotonic() < deadline:
            time.sleep(0.02)
        self.assertTrue(Path(f"/proc/{relay}/cmdline").read_bytes().startswith(b"sleep\0"), "the recorded relay pid must BE the relay, not a wrapper around it (F-6)")
        started = Path(f"/proc/{relay}/stat").read_text().rsplit(")", 1)[1].split()[19]
        self.assertEqual((self.run_dir / "relays" / "juniper-data.start").read_text(), f"{started}\n", "bridge_down's pid-reuse guard needs the relay's own start time (review round 2, F7)")
        info = proc_stat(relay)
        self.assertIsNotNone(info)
        self.assertEqual(info[2], relay, "the relay leads its own process group (S-Q1)")
        self.assertEqual((self.run_dir / "relays" / "juniper-data.group").read_text(), f"{relay}\n")


class TestStatus(unittest.TestCase):
    """``--status`` reports ports, pids, and whether the run is scraped."""

    def _status(self, root: Path, *args: str) -> subprocess.CompletedProcess:
        stub_bin = _stage_stub_bin(root, busy_ports=[])
        env = {
            "JUNIPER_EXP_RUN_ROOT": str(root / "runs"),
            "JUNIPER_EXP_DEPLOY_DIR": str(root / "deploy"),
            "PATH": str(stub_bin) + os.pathsep + "/usr/bin:/bin",
        }
        return _run("--status", *args, env_extra=env)

    def _make_run(self, root: Path, run_id: str, *, bridge: bool) -> Path:
        run_dir = root / "runs" / run_id
        run_dir.mkdir(parents=True)
        (run_dir / "ports.json").write_text(
            json.dumps(
                {
                    "run_id": run_id,
                    "data": 8110,
                    "cascor": 8230,
                    "recurrence": None,
                    "data_url": "http://127.0.0.1:8110",
                    "experiment": "smoke",
                    "grafana_bridge": bridge,
                },
                indent=2,
            )
            + "\n"
        )
        return run_dir

    def test_status_reports_unscraped_when_the_bridge_is_off(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._make_run(root, "20260730T000000Z-abcd", bridge=False)
            result = self._status(root, "20260730T000000Z-abcd")
            self.assertEqual(result.returncode, 0, msg=result.stderr + result.stdout)
            self.assertIn("UNSCRAPED", result.stdout)
            self.assertIn("port=8110", result.stdout)
            self.assertIn("port=8230", result.stdout)

    def test_status_reports_published_when_the_target_file_exists(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run_id = "20260730T000000Z-abcd"
            self._make_run(root, run_id, bridge=True)
            targets = root / "deploy" / "prometheus" / "targets"
            targets.mkdir(parents=True)
            (targets / f"{run_id}.json").write_text("[]\n")
            self.assertIn("scrape: PUBLISHED", self._status(root, run_id).stdout)

    def test_status_flags_a_missing_target_file_as_unscraped(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run_id = "20260730T000000Z-abcd"
            self._make_run(root, run_id, bridge=True)
            self.assertIn("UNSCRAPED", self._status(root, run_id).stdout)

    def test_status_with_no_run_id_lists_every_run(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._make_run(root, "20260730T000000Z-aaaa", bridge=False)
            self._make_run(root, "20260730T000000Z-bbbb", bridge=False)
            out = self._status(root).stdout
            self.assertIn("20260730T000000Z-aaaa", out)
            self.assertIn("20260730T000000Z-bbbb", out)


class TestConfigStaging(unittest.TestCase):
    """``--config`` stages the YAML into the run dir (§6.4) without inventing app flags."""

    def test_config_copied_and_exported_to_cascor(self) -> None:
        stage_config = _extract_experiment_fn("stage_config")
        self.assertIn('cp "${CONFIG_PATH}" "${RUN_DIR}/config/experiment.yaml"', stage_config)
        cascor_up = _extract_experiment_fn("cascor_up")
        self.assertIn("JUNIPER_CASCOR_CONFIG_FILE", cascor_up)

    def test_recurrence_config_threads_env_var_not_flag(self) -> None:
        # Wave 3.3 landed: the launcher threads JUNIPER_RECURRENCE_CONFIG_FILE (the app-side
        # settings source reads it) and still NEVER passes a serve --config flag -- the env
        # var is the threading mechanism, so the launcher CLI keeps owning the bind (SS5.2).
        recurrence_up = _extract_experiment_fn("recurrence_up")
        self.assertNotIn("serve --config", recurrence_up)
        self.assertIn("JUNIPER_RECURRENCE_CONFIG_FILE", recurrence_up)


class TestMissingConfigReleasesPortLocks(unittest.TestCase):
    """``--up --config <missing>`` must release allocated lockdirs (not starve ranges)."""

    def test_missing_config_releases_data_and_cascor_locks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            lock_root = root / "locks"
            run_root = root / "runs"
            stub_bin = _stage_stub_bin(root, busy_ports=[])
            conda_dir = _stage_conda_fixture(root)
            missing = root / "does-not-exist.yaml"
            env = RedactedEnv(os.environ)
            env.update(
                {
                    "PATH": str(stub_bin) + os.pathsep + "/usr/bin:/bin",
                    "JUNIPER_EXP_RUN_ROOT": str(run_root),
                    "JUNIPER_EXP_LOCK_ROOT": str(lock_root),
                    "JUNIPER_EXP_CONDA_DIR": str(conda_dir),
                    "JUNIPER_EXP_PROJECT_DIR": str(root / "project"),
                    "JUNIPER_EXP_DEPLOY_DIR": str(root / "deploy"),
                    "HOME": str(root / "home"),
                }
            )
            (root / "project").mkdir()
            (root / "home").mkdir()
            result = subprocess.run(
                [
                    "/bin/bash",
                    str(SCRIPT_PATH),
                    "--up",
                    "--cascor",
                    "--config",
                    str(missing),
                ],
                capture_output=True,
                text=True,
                env=env,
                timeout=SCRIPT_TIMEOUT_SECONDS,
            )
            self.assertNotEqual(result.returncode, 0, msg=result.stderr + result.stdout)
            self.assertIn("config file not found", result.stdout + result.stderr)
            # Both ranges were claimed before stage_config; both locks must be gone.
            leftover = sorted(p.name for p in lock_root.glob("*.lock")) if lock_root.exists() else []
            self.assertEqual(
                leftover,
                [],
                msg=f"staging failure must release held port locks; leftover={leftover} stdout={result.stdout}",
            )


class TestReleaseHeldLocksOnAllocateFail(unittest.TestCase):
    """Mid-allocate failure must clear earlier lockdirs (release_held_locks was dead)."""

    def test_second_range_exhaustion_releases_the_first_lock(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            lock_root = root / "locks"
            lock_root.mkdir()
            # Occupy the entire cascor range so the second allocate_port fails.
            for port in range(8230, 8260):
                (lock_root / f"{port}.lock").mkdir()
            stub_bin = _stage_stub_bin(root, busy_ports=[])
            harness = (
                "set -euo pipefail\n"
                'log() { echo "$*"; }\n'
                'announce() { echo "$*"; }\n'
                "is_dry() { return 1; }\n"
                f'LOCK_ROOT="{lock_root}"\n'
                "HELD_LOCK_PORTS=()\n"
                'ALLOCATED_PORT=""\n' + _extract_experiment_fn("port_in_use") + _extract_experiment_fn("create_lockdir") + _extract_experiment_fn("release_lockdir") + _extract_experiment_fn("allocate_port") + _extract_experiment_fn("release_held_locks") + "allocate_port juniper-data 8110 8110 || { release_held_locks; exit 1; }\n"
                'printf "HELD_AFTER_DATA=%s\\n" "${HELD_LOCK_PORTS[*]:-}"\n'
                "allocate_port juniper-cascor 8230 8259 || { release_held_locks; printf 'RELEASED\\n'; exit 1; }\n"
            )
            env = RedactedEnv(os.environ)
            env["PATH"] = str(stub_bin) + os.pathsep + "/usr/bin:/bin"
            result = subprocess.run(
                ["/bin/bash", "-c", harness],
                capture_output=True,
                text=True,
                env=env,
                timeout=SCRIPT_TIMEOUT_SECONDS,
            )
            self.assertNotEqual(result.returncode, 0, msg=result.stderr + result.stdout)
            self.assertIn("RELEASED", result.stdout)
            self.assertIn("HELD_AFTER_DATA=8110", result.stdout)
            self.assertFalse(
                (lock_root / "8110.lock").exists(),
                "release_held_locks must rmdir the data lock after cascor range exhaustion",
            )


class TestActivateCondaOrList(unittest.TestCase):
    """OR-list callers must still see activate failure (not a masked exit 0)."""

    def test_conda_activate_failure_propagates_under_or_list(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            conda_sh = Path(tmp) / "conda.sh"
            conda_sh.write_text('#!/usr/bin/env bash\nconda() {\n  if [[ "$1" == "activate" ]]; then\n    return 1\n  fi\n}\n')
            harness = "set -euo pipefail\n" 'log() { echo "$*"; }\n' f'CONDA_SH="{conda_sh}"\n' + _extract_experiment_fn("activate_conda") + "failed=0\n" + 'activate_conda "JuniperCascor1" || failed=1\n' + 'echo "failed=${failed}"\n' + "if (( failed != 1 )); then exit 2; fi\n"
            result = subprocess.run(
                ["/bin/bash", "-c", harness],
                capture_output=True,
                text=True,
                env=RedactedEnv(os.environ),
                timeout=SCRIPT_TIMEOUT_SECONDS,
            )
            self.assertEqual(result.returncode, 0, msg=result.stderr + result.stdout)
            self.assertIn("failed=1", result.stdout)
            self.assertIn("conda activate", result.stdout + result.stderr)


def _run_own_group(case: unittest.TestCase, argv: "list[str]", *, env: "dict[str, str]", timeout: float) -> "subprocess.CompletedProcess[str]":
    """``subprocess.run(argv, capture_output=True, text=True)``, with the launcher leading a new process group.

    Since S-Q1 (juniper-ml#2763) the launcher starts each service with ``setsid``, so a service and what
    it starts (the stubs' own ``sleep 60``, which outlived each run of ``TestDoUpFailClosedTeardown``
    before juniper-ml#2947) live in a group the SERVICE leads, recorded as ``<svc>.leader.pid`` (a
    relay's as ``relays/<svc>.group``) under the run root in ``env["JUNIPER_EXP_RUN_ROOT"]``. Those
    records are read as soon as the launcher exits, while the run directory still exists (the cleanups
    run after the test's ``TemporaryDirectory`` is gone), and each group gets a ``kill_group`` cleanup,
    whatever the test's outcome. The launcher's own group gets one too, for anything it starts without
    ``setsid``. ``kill_group`` refuses the runner's own and ancestor groups, and a group already gone is a
    no-op: the teardown under test has normally stopped every one of them.
    """
    proc = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env, start_new_session=True)
    case.addCleanup(kill_group, proc.pid)
    try:
        stdout, stderr = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.communicate()
        raise
    finally:
        run_root = Path(env["JUNIPER_EXP_RUN_ROOT"])
        for record in sorted(run_root.glob("*/*.leader.pid")) + sorted(run_root.glob("*/relays/*.group")):
            text = record.read_text().strip()
            if text.isdigit():
                case.addCleanup(kill_group, int(text))
    return subprocess.CompletedProcess(argv, proc.returncode, stdout, stderr)


class TestDoUpFailClosedTeardown(unittest.TestCase):
    """``do_up`` must tear a partial run back down when health fails under OR-list.

    Pre-fix: ``data_up || failed=1`` disables ``set -e`` inside ``data_up``. A
    health-timeout with a live listener then fell through to ``record_listener_pid``
    (exit 0), so ``failed`` stayed 0 and the listener was orphaned with no teardown.
    (Named distinctly from ``TestDoUpPartialFailureTeardown`` below, which covers the
    require_env_bin missing-binary arm — same subject, different failure class.)
    """

    def test_health_timeout_with_live_listener_tears_down(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            project_dir = root / "Juniper"
            listeners_dir = root / "listeners"
            stub_bin = root / "bin"
            conda_dir = root / "conda"
            listeners_dir.mkdir()
            stub_bin.mkdir()
            (project_dir / "juniper-cascor" / "src").mkdir(parents=True)

            # Env bin: parse --port, record pid for the ss stub, sleep (no real bind).
            data_bin = conda_dir / "envs" / "JuniperData" / "bin"
            data_bin.mkdir(parents=True)
            _write_stub(
                data_bin / "python",
                "#!/usr/bin/env bash\nset -euo pipefail\n"
                # Answer data_up's free-threading probe (free-threaded) without sleeping.
                f'if [[ "${{1-}}" == "-c" ]]; then echo 1; exit 0; fi\nport=""\nwhile [[ $# -gt 0 ]]; do\n  case "$1" in\n    --port) port="$2"; shift 2 ;;\n    *) shift ;;\n  esac\ndone\nprintf "%s\\n" "$$" >"{listeners_dir}/$port.pid"\n'
                # No ``exec``: keep this bash pid's cmdline stable for kill_verified_pid.
                "sleep 60\n",
            )
            # cascor bin present but unused once data fails closed.
            cascor_bin = conda_dir / "envs" / "JuniperCascor1" / "bin"
            cascor_bin.mkdir(parents=True)
            _write_stub(cascor_bin / "uvicorn", "#!/usr/bin/env bash\nsleep 60\n")

            # curl always fails → wait_for_health times out (the false-green class).
            _write_stub(stub_bin / "curl", "#!/usr/bin/env bash\nexit 1\n")
            _write_stub(
                stub_bin / "ss",
                f'#!/usr/bin/env bash\nset -euo pipefail\nport=""\nfor a in "$@"; do\n  case "$a" in\n    sport\\ =\\ :*) port="${{a##*:}}" ;;\n  esac\ndone\nlistener="{listeners_dir}/$port.pid"\nif [[ -n "$port" && -f "$listener" ]]; then\n  pid="$(cat "$listener")"\n  echo "LISTEN 0 128 127.0.0.1:${{port}} 0.0.0.0:* users:((\\"python\\",pid=${{pid}},fd=3))"\nfi\nexit 0\n',
            )
            _write_stub(stub_bin / "docker", "#!/usr/bin/env bash\nexit 0\n")
            _write_stub(stub_bin / "socat", "#!/usr/bin/env bash\nexec sleep 60\n")

            env = RedactedEnv(os.environ)
            env.update(
                {
                    "JUNIPER_EXP_RUN_ROOT": str(root / "runs"),
                    "JUNIPER_EXP_LOCK_ROOT": str(root / "locks"),
                    "JUNIPER_EXP_DEPLOY_DIR": str(root / "deploy"),
                    "JUNIPER_EXP_PROJECT_DIR": str(project_dir),
                    "JUNIPER_EXP_CONDA_DIR": str(conda_dir),
                    "JUNIPER_EXP_HEALTH_TIMEOUT": "2",
                    "JUNIPER_EXP_KILL_TIMEOUT": "5",
                    "PATH": str(stub_bin) + os.pathsep + "/usr/bin:/bin",
                }
            )

            result = _run_own_group(
                self,
                ["/bin/bash", str(SCRIPT_PATH), "--up", "--cascor"],
                env=env,
                timeout=DO_UP_PARTIAL_TIMEOUT_SECONDS,
            )
            child_pid: int | None = None
            # Port is allocated starting at 8110 when free.
            for pid_path in listeners_dir.glob("*.pid"):
                try:
                    child_pid = int(pid_path.read_text().strip())
                except ValueError:
                    child_pid = None
                break
            try:
                self.assertNotEqual(result.returncode, 0, msg=result.stderr + result.stdout)
                self.assertIn("bring-up failed — tearing the partial run back down", result.stdout)
                self.assertIn("failed to become healthy", result.stdout)
                # Must NOT report a successful bring-up (the pre-fix false-green).
                self.assertNotIn(" is up ===", result.stdout)
                if child_pid is not None:
                    for _ in range(60):
                        if not Path(f"/proc/{child_pid}").exists():
                            break
                        time.sleep(0.1)
                    self.assertFalse(
                        Path(f"/proc/{child_pid}").exists(),
                        "partial teardown must kill the data listener after health timeout",
                    )
                # teardown.json proves teardown_run ran (ports released / artifacts kept).
                run_dirs = list((root / "runs").glob("*"))
                self.assertEqual(len(run_dirs), 1, msg=result.stdout)
                self.assertTrue((run_dirs[0] / "teardown.json").exists(), msg=result.stdout)
                self.assertTrue((run_dirs[0] / "artifacts").exists())
            finally:
                if child_pid is not None:
                    force_kill(child_pid)

    def test_bridge_failure_after_healthy_services_tears_down(self) -> None:
        """A failed bridge after healthy services must teardown (not orphan via set -e).

        The docker stub reports no monitoring network AND no default-bridge gateway,
        so ``discover_gateway_ip`` fails deterministically regardless of whether the
        host has a real ``socat`` on PATH (asserting on the socat require_cmd arm
        would be environment-dependent).
        """
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            project_dir = root / "Juniper"
            listeners_dir = root / "listeners"
            stub_bin = root / "bin"
            conda_dir = root / "conda"
            listeners_dir.mkdir()
            stub_bin.mkdir()
            (project_dir / "juniper-cascor" / "src").mkdir(parents=True)

            listener_stub = (
                "#!/usr/bin/env bash\n"
                "set -euo pipefail\n"
                # Answer data_up's free-threading probe (free-threaded) without sleeping.
                'if [[ "${1-}" == "-c" ]]; then echo 1; exit 0; fi\n'
                'port=""\n'
                "while [[ $# -gt 0 ]]; do\n"
                '  case "$1" in\n'
                '    --port) port="$2"; shift 2 ;;\n'
                "    *) shift ;;\n"
                "  esac\n"
                "done\n"
                f'printf "%s\\n" "$$" >"{listeners_dir}/$port.pid"\n'
                # No ``exec``: keep this bash pid's cmdline stable for kill_verified_pid.
                "sleep 60\n"
            )
            for env_name, bin_name in (
                ("JuniperData", "python"),
                ("JuniperCascor1", "uvicorn"),
            ):
                bin_dir = conda_dir / "envs" / env_name / "bin"
                bin_dir.mkdir(parents=True, exist_ok=True)
                _write_stub(bin_dir / bin_name, listener_stub)

            # Health OK only once the service's listener pidfile exists (faithful to a
            # real server, whose health answer arrives over the LISTENING socket) so
            # record_listener_pid cannot race the stub's pidfile write; socat absent.
            _write_stub(
                stub_bin / "curl",
                f'#!/usr/bin/env bash\nurl="${{!#}}"\nport="${{url##*:}}"\nport="${{port%%/*}}"\n[[ -n "$port" && -f "{listeners_dir}/$port.pid" ]] || exit 1\nexit 0\n',
            )
            _write_stub(
                stub_bin / "ss",
                f'#!/usr/bin/env bash\nset -euo pipefail\nport=""\nfor a in "$@"; do\n  case "$a" in\n    sport\\ =\\ :*) port="${{a##*:}}" ;;\n  esac\ndone\nlistener="{listeners_dir}/$port.pid"\nif [[ -n "$port" && -f "$listener" ]]; then\n  pid="$(cat "$listener")"\n  echo "LISTEN 0 128 127.0.0.1:${{port}} 0.0.0.0:* users:((\\"python\\",pid=${{pid}},fd=3))"\nfi\nexit 0\n',
            )
            # docker reports no networks at all → discover_gateway_ip must return 1.
            _write_stub(stub_bin / "docker", "#!/usr/bin/env bash\nexit 0\n")
            # socat present-but-never-invoked: require_cmd must pass on hosts WITHOUT a
            # real socat (CI runners) so the deterministic failure is the gateway probe.
            _write_stub(stub_bin / "socat", "#!/usr/bin/env bash\nexit 0\n")

            env = RedactedEnv(os.environ)
            env.update(
                {
                    "JUNIPER_EXP_RUN_ROOT": str(root / "runs"),
                    "JUNIPER_EXP_LOCK_ROOT": str(root / "locks"),
                    "JUNIPER_EXP_DEPLOY_DIR": str(root / "deploy"),
                    "JUNIPER_EXP_PROJECT_DIR": str(project_dir),
                    "JUNIPER_EXP_CONDA_DIR": str(conda_dir),
                    "JUNIPER_EXP_HEALTH_TIMEOUT": "4",
                    "JUNIPER_EXP_KILL_TIMEOUT": "5",
                    "PATH": str(stub_bin) + os.pathsep + "/usr/bin:/bin",
                }
            )

            result = _run_own_group(
                self,
                ["/bin/bash", str(SCRIPT_PATH), "--up", "--cascor", "--grafana-bridge"],
                env=env,
                timeout=DO_UP_PARTIAL_TIMEOUT_SECONDS,
            )
            child_pids: list[int] = []
            for pid_path in listeners_dir.glob("*.pid"):
                try:
                    child_pids.append(int(pid_path.read_text().strip()))
                except ValueError:
                    pass
            try:
                self.assertNotEqual(result.returncode, 0, msg=result.stderr + result.stdout)
                self.assertIn("grafana bridge failed — tearing the run back down", result.stdout)
                self.assertIn("no monitoring network and no default-bridge gateway", result.stdout)
                self.assertNotIn(" is up ===", result.stdout)
                for child_pid in child_pids:
                    for _ in range(60):
                        if not Path(f"/proc/{child_pid}").exists():
                            break
                        time.sleep(0.1)
                    self.assertFalse(
                        Path(f"/proc/{child_pid}").exists(),
                        f"bridge-failure teardown must kill listener pid {child_pid}",
                    )
                run_dirs = list((root / "runs").glob("*"))
                self.assertEqual(len(run_dirs), 1, msg=result.stdout)
                self.assertTrue((run_dirs[0] / "teardown.json").exists(), msg=result.stdout)
            finally:
                for child_pid in child_pids:
                    force_kill(child_pid)


@unittest.skipUnless(sys.platform.startswith("linux"), "Linux only: reads /proc, and only glibc's killpg refuses the negative id handed to kill_group")
class TestKillGroup(unittest.TestCase):
    """``kill_group`` reaches a reparented process through the group its launcher led (juniper-ml#2947).

    The shape is the one ``TestDoUpFailClosedTeardown`` left behind: a bash that has exited with its
    ``sleep 60`` still running, so no parent link names the sleep any more -- but the process group
    the bash led still does.

    Only groups these tests make are ever handed to ``kill_group``. The values it must refuse go to
    ``group_kill_refusal``, which signals nothing: a refusal test that handed ``kill_group`` itself
    ``0`` or the runner's group would, the day the check regressed, SIGKILL its own runner. The one
    refused value ``kill_group`` is handed is a negative id, which glibc's ``killpg`` rejects
    (``EINVAL``) without signaling anything, whatever the check does.

    Linux only. FreeBSD's and Apple's ``killpg`` compute ``kill(-pgid, sig)``, so on macOS that
    negative id names process 4242, and macOS has no ``/proc`` for the ancestor walk
    (``tests/process_cleanup.py`` has the account).
    """

    def _orphan_group(self) -> "tuple[int, int]":
        """Start a bash leading a new group that backgrounds ``sleep 60`` and exits; return (group, sleep pid)."""
        result = subprocess.run(
            # The sleep's own output goes to /dev/null, or it would hold the pipe open for a minute.
            ["/bin/bash", "-c", 'sleep 60 >/dev/null 2>&1 & echo "$$ $!"'],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=SCRIPT_TIMEOUT_SECONDS,
            check=True,
            start_new_session=True,
        )
        group, sleep_pid = (int(field) for field in result.stdout.split())
        # The safety net is force_kill, by pid: if kill_group regresses, the sleep still goes.
        self.addCleanup(force_kill, sleep_pid)
        self.assertTrue(is_running(sleep_pid), "the sleep must outlive its bash, as the stubs' did")
        info = proc_stat(sleep_pid)
        self.assertIsNotNone(info)
        self.assertEqual(info[2], group, "the sleep must keep the group its bash led")
        return group, sleep_pid

    def test_kills_a_reparented_process_through_its_group(self) -> None:
        group, sleep_pid = self._orphan_group()
        kill_group(group)
        self.assertFalse(is_running(sleep_pid), "kill_group must wait until the group is gone")

    def test_leaves_every_other_group_alone(self) -> None:
        group, target = self._orphan_group()
        _other, survivor = self._orphan_group()
        kill_group(group)
        self.assertFalse(is_running(target))
        self.assertTrue(is_running(survivor), f"pid {survivor} is in another group and must be left alone")

    def test_a_group_already_gone_is_a_no_op(self) -> None:
        group, sleep_pid = self._orphan_group()
        kill_group(group)
        kill_group(group)
        self.assertFalse(is_running(sleep_pid))

    def test_a_group_a_test_made_passes_the_check(self) -> None:
        group, _sleep_pid = self._orphan_group()
        self.assertIsNone(group_kill_refusal(group))

    def test_the_check_refuses_every_group_not_a_test_made(self) -> None:
        # The check alone: nothing here reaches os.killpg.
        for pgid in (0, 1, -1, -4242, True, "123", None):
            with self.subTest(pgid=pgid):
                self.assertIsNotNone(group_kill_refusal(pgid))  # type: ignore[arg-type]
        self.assertIsNotNone(group_kill_refusal(os.getpgrp()), "the runner's own group")
        self.assertIsNotNone(group_kill_refusal(os.getpgid(os.getppid())), "the runner's parent's group")

    def test_the_check_refuses_every_group_when_proc_does_not_show_this_process(self) -> None:
        # The check alone: nothing here reaches os.killpg. With no /proc (macOS) the ancestor walk finds no
        # group, and another PID namespace's /proc describes other processes: trusting either admits every
        # group, the runner's own included. Group 0 is never this process's, so it stands in for the latter.
        group, _sleep_pid = self._orphan_group()
        for label, stat in (("no /proc", None), ("another PID namespace's /proc", ("S", 0, 0))):
            with self.subTest(proc=label), unittest.mock.patch("tests.process_cleanup.proc_stat", return_value=stat):
                self.assertIsNotNone(group_kill_refusal(group), "a group a test made, with the walk blind")
                self.assertIsNotNone(group_kill_refusal(os.getpgrp()), "the runner's own group, with the walk blind")

    def test_kill_group_refuses_before_signaling(self) -> None:
        with self.assertRaises(ValueError):
            kill_group(-4242)


class TestGroupKillRefusedBash(unittest.TestCase):
    """``group_kill_refused``, the launcher's port of ``group_kill_refusal``, alone: nothing here signals anything.

    Teardown hands ``kill -- -PGID`` only ids this check admits (S-Q1, juniper-ml#2763). Each call runs in a bash
    that leads its own group, so "this launcher's group" is that bash's pid.
    """

    def _verdicts(self, *pgids: str, fn: "str | None" = None) -> "list[str]":
        body = fn or _extract_experiment_fn("group_kill_refused")
        calls = "".join(f'if group_kill_refused "{pgid}"; then echo "REFUSED {pgid}: $GROUP_REFUSAL"; else echo "ALLOWED {pgid}"; fi\n' for pgid in pgids)
        result = subprocess.run(["/bin/bash", "-c", "set -euo pipefail\n" + body + calls.replace("{SELF}", "$$")], capture_output=True, text=True, timeout=SCRIPT_TIMEOUT_SECONDS, start_new_session=True)
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        return result.stdout.splitlines()

    def _test_group(self) -> int:
        proc = subprocess.Popen(["sleep", "60"], start_new_session=True)
        self.addCleanup(proc.wait)
        self.addCleanup(force_kill, proc.pid)
        return proc.pid

    def test_refuses_every_group_this_run_did_not_make(self) -> None:
        values = ("", "abc", "-5", "0", "1", "{SELF}", str(os.getpgrp()))
        for verdict in self._verdicts(*values):
            with self.subTest(verdict=verdict):
                self.assertTrue(verdict.startswith("REFUSED"), verdict)

    def test_admits_a_group_the_caller_made(self) -> None:
        group = self._test_group()
        self.assertEqual(self._verdicts(str(group)), [f"ALLOWED {group}"])

    def test_refuses_every_group_when_proc_does_not_show_this_shell(self) -> None:
        group = self._test_group()
        with tempfile.TemporaryDirectory() as tmp:
            other = Path(tmp) / "stat"
            other.write_text("2 (bash) S 1 2 2 0 -1\n")  # what a sandbox without its own /proc shows: another pid
            for label, path in (("another PID namespace's /proc", str(other)), ("no /proc", str(Path(tmp) / "missing"))):
                with self.subTest(proc=label):
                    fn = _extract_experiment_fn("group_kill_refused").replace('"/proc/self/stat"', f'"{path}"')
                    self.assertNotEqual(fn, _extract_experiment_fn("group_kill_refused"))
                    [verdict] = self._verdicts(str(group), fn=fn)
                    self.assertIn("/proc does not show this process", verdict)


class _LiveUpHarness(unittest.TestCase):
    """Shared helpers for live ``*_up`` compose (F-6 ss listener after health)."""

    def _common_prelude(
        self,
        *,
        run_dir: Path,
        conda_dir: Path,
        project_dir: Path,
        data_port: str = "68110",
        cascor_port: str = "68230",
        recurrence_port: str = "68260",
        skip_env_preflight: str = "0",
    ) -> str:
        # Concatenate (do not f-string) so bash `${...}` in extracts stay literal.
        return (
            "set -euo pipefail\n"
            'SCRIPT_NAME="experiment_stack.bash"\n'
            "DRY_RUN=0\n"
            "CONDA_ACTIVATE=0\n"
            # W0.2: recurrence_up runs the REAL preflight script against the fixture env's python.
            f'ENV_PREFLIGHT="{PREFLIGHT_SCRIPT}"\n'
            f'SKIP_ENV_PREFLIGHT="{skip_env_preflight}"\n'
            f'CONDA_DIR="{conda_dir}"\n'
            f'PROJECT_DIR="{project_dir}"\n'
            f'CASCOR_SRC_DIR="{project_dir}/juniper-cascor/src"\n'
            f'RUN_DIR="{run_dir}"\n'
            f'LOG_DIR="{run_dir}/logs"\n'
            f'DATA_PORT="{data_port}"\n'
            f'CASCOR_PORT="{cascor_port}"\n'
            f'RECURRENCE_PORT="{recurrence_port}"\n'
            f'DATA_URL="http://127.0.0.1:{data_port}"\n'
            'DATA_CONDA="JuniperData"\n'
            'CASCOR_CONDA="JuniperCascor1"\n'
            'RECURRENCE_CONDA="JuniperCascor1"\n'
            "HEALTH_TIMEOUT=4\n"
            'CONFIG_PATH=""\n'
            'log() { echo "[${SCRIPT_NAME}] $*"; }\n'
            'banner() { echo ""; echo "[${SCRIPT_NAME}] === $* ==="; }\n'
            'announce() { echo "[${SCRIPT_NAME}] \\$ $*"; }\n'
            'is_dry() { [[ "${DRY_RUN}" == "1" ]]; }\n' + _extract_experiment_fn("require_cmd") + _extract_experiment_fn("ensure_dir") + _extract_experiment_fn("env_bin") + _extract_experiment_fn("require_env_bin") + _extract_experiment_fn("console_script_python") + _extract_experiment_fn("log_launch") + _extract_experiment_fn("run_env_preflight") + _extract_experiment_fn("port_listener_pid") + _extract_experiment_fn("port_listener_pids") + _extract_experiment_fn("proc_cmdline")
            # S-Q1 (juniper-ml#2763): each leg records and verifies the leader of its own process group.
            + _extract_experiment_fn("proc_starttime") + _extract_experiment_fn("leads_own_group") + _extract_experiment_fn("record_group_leader") + _extract_experiment_fn("verify_group_leader")
            # juniper-ml#2752: record_listener_pid records only a listener provably this run's.
            + _extract_experiment_fn("pid_is_this_runs") + _extract_experiment_fn("wait_for_health") + _extract_experiment_fn("record_listener_pid") + _extract_experiment_fn("record_launch_env")
            # W1.9: recurrence_up rewrites ports.json with its recurrence_launch record.
            + _extract_experiment_fn("json_number_or_null") + _extract_experiment_fn("json_string_or_null") + _extract_experiment_fn("recurrence_launch_json") + _extract_experiment_fn("render_ports_json") + _extract_experiment_fn("write_ports_json")
        )

    def _run_harness(self, harness: str, *, stub_bin: Path) -> subprocess.CompletedProcess[str]:
        env = RedactedEnv(os.environ)
        env["PATH"] = str(stub_bin) + os.pathsep + "/usr/bin:/bin"
        # The launcher is the only thing allowed to set PYTHON_GIL here; an ambient value
        # would leak into the stub's recorded env and decide the GIL assertions for us.
        env.pop("PYTHON_GIL", None)
        return subprocess.run(
            ["/bin/bash", "-c", harness],
            capture_output=True,
            text=True,
            env=env,
            timeout=LIVE_UP_TIMEOUT_SECONDS,
        )


class TestDataUpLive(_LiveUpHarness):
    """Behavioral pins for live ``data_up`` (direct env-bin + F-6 listener pid)."""

    def test_happy_path_gil_env_listener_pid_and_health(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run_dir = root / "run"
            marker_dir = root / "markers"
            listeners_dir = root / "listeners"
            project_dir = root / "project"
            conda_dir = root / "conda"
            (project_dir / "juniper-cascor" / "src").mkdir(parents=True)
            stub_bin = _stage_live_path_stubs(root, listeners_dir)
            _write_listening_env_bin(
                conda_dir / "envs" / "JuniperData" / "bin" / "python",
                listeners_dir=listeners_dir,
                marker_dir=marker_dir,
                label="data",
            )
            harness = self._common_prelude(run_dir=run_dir, conda_dir=conda_dir, project_dir=project_dir) + _extract_experiment_fn("data_up") + "data_up\n"
            result = self._run_harness(harness, stub_bin=stub_bin)
            pid_path = run_dir / "juniper-data.pid"
            child_pid: int | None = None
            try:
                self.assertEqual(result.returncode, 0, msg=result.stderr + result.stdout)
                self.assertIn("juniper-data is healthy", result.stdout)
                self.assertTrue(pid_path.is_file(), "data_up must record listener pid via ss (F-6)")
                child_pid = int(pid_path.read_text().strip())
                self.assertTrue(Path(f"/proc/{child_pid}").exists())
                self.assertEqual(
                    child_pid,
                    int((listeners_dir / "68110.pid").read_text().strip()),
                    "pidfile must match the ss-reported listener, not a subshell $!",
                )
                # F-E2E-005: compare against per-key line lists, never the whole blob.
                env_text = (marker_dir / "data.env").read_text()
                self.assertIn("PYTHON_GIL=0", _env_lines_for_key(env_text, "PYTHON_GIL"))
                self.assertIn(f"JUNIPER_DATA_STORAGE_PATH={run_dir}/data", _env_lines_for_key(env_text, "JUNIPER_DATA_STORAGE_PATH"))
                self.assertIn(f"JUNIPER_DATA_EQUITIES_CACHE_DIR={run_dir}/equities-cache", _env_lines_for_key(env_text, "JUNIPER_DATA_EQUITIES_CACHE_DIR"))
                self.assertIn("JUNIPER_DATA_METRICS_ENABLED=true", _env_lines_for_key(env_text, "JUNIPER_DATA_METRICS_ENABLED"))
                args = (marker_dir / "data.args").read_text()
                self.assertIn("-m", args)
                self.assertIn("juniper_data", args)
                self.assertIn("--port", args)
                self.assertIn("68110", args)
                cmdline = (run_dir / "juniper-data.cmdline").read_text()
                self.assertTrue(cmdline.strip(), "cmdline sidecar must be recorded for teardown")
                launch_env = (run_dir / "env" / "launch.env").read_text()
                self.assertIn("PYTHON_GIL=0", launch_env)
                # S-Q1 (juniper-ml#2763): the leg's recorded leader leads its own group, and the listener is in it.
                leader = int((run_dir / "juniper-data.leader.pid").read_text().strip())
                info = proc_stat(child_pid)
                self.assertIsNotNone(info)
                self.assertEqual(info[2], leader, "the listener must be in the group its recorded leader leads")
                self.assertEqual(proc_stat(leader)[2], leader)  # type: ignore[index]
            finally:
                if child_pid is not None:
                    force_kill(child_pid)

    def test_a_setsid_that_forks_fails_the_leg(self) -> None:
        """With job control on, the launch subshell leads its own group, so setsid forks and `$!` exits.

        The server then runs under a pid nothing recorded, and teardown could not reach its group: the
        leg must fail after the health gate rather than report a group it does not have (S-Q1).
        """
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run_dir = root / "run"
            listeners_dir = root / "listeners"
            project_dir = root / "project"
            conda_dir = root / "conda"
            (project_dir / "juniper-cascor" / "src").mkdir(parents=True)
            stub_bin = _stage_live_path_stubs(root, listeners_dir)
            _write_listening_env_bin(conda_dir / "envs" / "JuniperData" / "bin" / "python", listeners_dir=listeners_dir, marker_dir=root / "markers", label="data")
            harness = self._common_prelude(run_dir=run_dir, conda_dir=conda_dir, project_dir=project_dir) + _extract_experiment_fn("data_up") + "set -m\nset +e\ndata_up\necho STATUS=$?\n"
            result = self._run_harness(harness, stub_bin=stub_bin)
            listener = listeners_dir / "68110.pid"
            try:
                self.assertIn("STATUS=1", result.stdout, msg=result.stderr + result.stdout)
                self.assertIn("does not lead its own session and process group (setsid forked, or the process is gone)", result.stdout)
                self.assertFalse((run_dir / "juniper-data.pid").exists(), "a failed leg records no listener")
            finally:
                if listener.exists():
                    force_kill(int(listener.read_text().strip()))

    def test_stock_build_omits_python_gil(self) -> None:
        """A stock (non-free-threaded) CPython must never be handed ``PYTHON_GIL=0``.

        Passing it is FATAL at interpreter startup — "Fatal Python error:
        config_read_gil: Disabling the GIL is not supported by this build" — so the data
        leg dies pre-bind and burns the whole health gate (the 2026-08-09 host regression
        that also hit ``isolated_stack.bash``). The probe answering 0 must OMIT the toggle
        from the launched env AND record it honestly (empty) in ``env/launch.env``.
        """
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run_dir = root / "run"
            marker_dir = root / "markers"
            listeners_dir = root / "listeners"
            project_dir = root / "project"
            conda_dir = root / "conda"
            (project_dir / "juniper-cascor" / "src").mkdir(parents=True)
            marker_dir.mkdir(parents=True)
            (marker_dir / "gil_probe_answer").write_text("0\n")
            stub_bin = _stage_live_path_stubs(root, listeners_dir)
            _write_listening_env_bin(
                conda_dir / "envs" / "JuniperData" / "bin" / "python",
                listeners_dir=listeners_dir,
                marker_dir=marker_dir,
                label="data",
            )
            harness = self._common_prelude(run_dir=run_dir, conda_dir=conda_dir, project_dir=project_dir) + _extract_experiment_fn("data_up") + "data_up\n"
            result = self._run_harness(harness, stub_bin=stub_bin)
            pid_path = run_dir / "juniper-data.pid"
            child_pid: int | None = None
            try:
                self.assertEqual(result.returncode, 0, msg=result.stderr + result.stdout)
                self.assertTrue(pid_path.is_file(), "an omitted toggle must not disturb the F-6 listener pid")
                child_pid = int(pid_path.read_text().strip())
                # Assert over FILTERED lines, never the whole recorded env: the stub's
                # ``JUNIPER_`` grep also captures ambient secrets, and a failing assertion
                # renders its arguments (the tests/redacted_env.py leak class).
                env_lines = (marker_dir / "data.env").read_text().splitlines()
                self.assertEqual(
                    [line for line in env_lines if line.startswith("PYTHON_GIL")],
                    [],
                    "a stock CPython must be handed no PYTHON_GIL at all",
                )
                # The rest of the §6.1 recipe is untouched by the conditional.
                data_lines = [line for line in env_lines if line.startswith("JUNIPER_DATA_")]
                self.assertIn(f"JUNIPER_DATA_STORAGE_PATH={run_dir}/data", data_lines)
                self.assertIn(f"JUNIPER_DATA_EQUITIES_CACHE_DIR={run_dir}/equities-cache", data_lines)
                self.assertIn("JUNIPER_DATA_METRICS_ENABLED=true", data_lines)
                # env/launch.env is evidence: empty value, never a false PYTHON_GIL=0.
                launch_env = (run_dir / "env" / "launch.env").read_text()
                self.assertNotIn("PYTHON_GIL=0", launch_env)
                self.assertIn("PYTHON_GIL=\n", launch_env)
            finally:
                if child_pid is not None:
                    force_kill(child_pid)


class TestCascorUpLive(_LiveUpHarness):
    """Behavioral pins for live ``cascor_up`` (LD_LIBRARY_PATH='', data URL, src CWD)."""

    def test_happy_path_libtorch_neutral_data_url_and_listener(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run_dir = root / "run"
            marker_dir = root / "markers"
            listeners_dir = root / "listeners"
            project_dir = root / "project"
            conda_dir = root / "conda"
            cascor_src = project_dir / "juniper-cascor" / "src"
            cascor_src.mkdir(parents=True)
            stub_bin = _stage_live_path_stubs(root, listeners_dir)
            _write_listening_env_bin(
                conda_dir / "envs" / "JuniperCascor1" / "bin" / "uvicorn",
                listeners_dir=listeners_dir,
                marker_dir=marker_dir,
                label="cascor",
            )
            harness = self._common_prelude(run_dir=run_dir, conda_dir=conda_dir, project_dir=project_dir) + _extract_experiment_fn("cascor_up") + "cascor_up\n"
            result = self._run_harness(harness, stub_bin=stub_bin)
            pid_path = run_dir / "juniper-cascor.pid"
            child_pid: int | None = None
            try:
                self.assertEqual(result.returncode, 0, msg=result.stderr + result.stdout)
                self.assertIn("juniper-cascor is healthy", result.stdout)
                self.assertTrue(pid_path.is_file())
                child_pid = int(pid_path.read_text().strip())
                # F-E2E-005: compare against per-key line lists, never the whole blob.
                env_text = (marker_dir / "cascor.env").read_text()
                self.assertIn("LD_LIBRARY_PATH=", _env_lines_for_key(env_text, "LD_LIBRARY_PATH"))
                self.assertIn("JUNIPER_DATA_URL=http://127.0.0.1:68110", _env_lines_for_key(env_text, "JUNIPER_DATA_URL"))
                self.assertIn("JUNIPER_CASCOR_AUTO_START=false", _env_lines_for_key(env_text, "JUNIPER_CASCOR_AUTO_START"))
                self.assertIn("JUNIPER_CASCOR_METRICS_ENABLED=true", _env_lines_for_key(env_text, "JUNIPER_CASCOR_METRICS_ENABLED"))
                args = (marker_dir / "cascor.args").read_text()
                self.assertIn("api.app:create_app", args)
                self.assertIn("--factory", args)
                self.assertIn("68230", args)
                self.assertIn(f"PWD={cascor_src}", (marker_dir / "cascor.env").read_text())
            finally:
                if child_pid is not None:
                    force_kill(child_pid)

    def test_missing_uvicorn_aborts_before_launch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run_dir = root / "run"
            listeners_dir = root / "listeners"
            project_dir = root / "project"
            conda_dir = root / "conda"
            (project_dir / "juniper-cascor" / "src").mkdir(parents=True)
            (conda_dir / "envs" / "JuniperCascor1" / "bin").mkdir(parents=True)
            stub_bin = _stage_live_path_stubs(root, listeners_dir)
            harness = self._common_prelude(run_dir=run_dir, conda_dir=conda_dir, project_dir=project_dir) + _extract_experiment_fn("cascor_up") + "set +e\n" + "cascor_up\n" + "echo STATUS=$?\n"
            result = self._run_harness(harness, stub_bin=stub_bin)
            # Harness ends with `echo STATUS=$?` under `set +e`; a non-zero STATUS is the pin.
            self.assertIn("STATUS=1", result.stdout, msg=result.stderr + result.stdout)
            self.assertIn("uvicorn not found in conda env", result.stdout)
            self.assertFalse((run_dir / "juniper-cascor.pid").exists())


class TestRecurrenceUpLive(_LiveUpHarness):
    """Behavioral pins for live ``recurrence_up`` (ready health + metrics/rate-limit env + W0.2 env preflight).

    The preflight is the REAL ``util/recurrence_env_preflight.bash``; only the env's interpreter
    is a fake (``tests/recurrence_env_fakes.py``), answering its three calls with canned text.
    """

    def _stage_recurrence_env(self, root: Path, **python_kwargs) -> "tuple[Path, Path, Path, Path, Path, Path]":
        """Listening console-script stub + a fake env python; return (stub_bin, run_dir, marker_dir, listeners_dir, project_dir, conda_dir)."""
        run_dir = root / "run"
        marker_dir = root / "markers"
        listeners_dir = root / "listeners"
        project_dir = root / "project"
        conda_dir = root / "conda"
        (project_dir / "juniper-cascor" / "src").mkdir(parents=True)
        stub_bin = _stage_live_path_stubs(root, listeners_dir)
        _write_listening_env_bin(
            conda_dir / "envs" / "JuniperCascor1" / "bin" / "juniper-recurrence",
            listeners_dir=listeners_dir,
            marker_dir=marker_dir,
            label="recurrence",
        )
        python_kwargs.setdefault("pins", PINS_OK)
        python_kwargs.setdefault("calls_log", root / "python-calls.log")
        write_fake_python(conda_dir / "envs" / "JuniperCascor1" / "bin" / "python", **python_kwargs)
        return stub_bin, run_dir, marker_dir, listeners_dir, project_dir, conda_dir

    def test_happy_path_ready_health_and_listener(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run_dir = root / "run"
            marker_dir = root / "markers"
            listeners_dir = root / "listeners"
            project_dir = root / "project"
            conda_dir = root / "conda"
            calls_log = root / "python-calls.log"
            (project_dir / "juniper-cascor" / "src").mkdir(parents=True)
            stub_bin = _stage_live_path_stubs(root, listeners_dir)
            _write_listening_env_bin(
                conda_dir / "envs" / "JuniperCascor1" / "bin" / "juniper-recurrence",
                listeners_dir=listeners_dir,
                marker_dir=marker_dir,
                label="recurrence",
            )
            # W0.2: a recurrence env now has to pass the preflight before serve; this one is clean.
            write_fake_python(conda_dir / "envs" / "JuniperCascor1" / "bin" / "python", pins=PINS_OK, calls_log=calls_log)
            harness = self._common_prelude(run_dir=run_dir, conda_dir=conda_dir, project_dir=project_dir) + _extract_experiment_fn("recurrence_up") + "recurrence_up\n"
            result = self._run_harness(harness, stub_bin=stub_bin)
            pid_path = run_dir / "juniper-recurrence.pid"
            child_pid: int | None = None
            try:
                self.assertEqual(result.returncode, 0, msg=result.stderr + result.stdout)
                self.assertIn("juniper-recurrence is healthy", result.stdout)
                self.assertTrue(pid_path.is_file())
                child_pid = int(pid_path.read_text().strip())
                # F-E2E-005: compare against per-key line lists, never the whole blob.
                env_text = (marker_dir / "recurrence.env").read_text()
                self.assertIn("JUNIPER_RECURRENCE_METRICS_ENABLED=true", _env_lines_for_key(env_text, "JUNIPER_RECURRENCE_METRICS_ENABLED"))
                self.assertIn("JUNIPER_RECURRENCE_RATE_LIMIT_ENABLED=false", _env_lines_for_key(env_text, "JUNIPER_RECURRENCE_RATE_LIMIT_ENABLED"))
                self.assertIn("JUNIPER_DATA_URL=http://127.0.0.1:68110", _env_lines_for_key(env_text, "JUNIPER_DATA_URL"))
                args = (marker_dir / "recurrence.args").read_text()
                self.assertIn("serve", args)
                self.assertIn("68260", args)
                # W0.2: the preflight ran (all three calls, each passing -s first), passed, and left its
                # report in launch.log. W1.9: exactly one call follows -- the launch record's model-version
                # probe, WITHOUT -s and from / (as serve imports). This fake refuses any call lacking -s,
                # so the record carries model_version null.
                calls = read_calls(calls_log)
                self.assertEqual(len(calls), 4, calls)
                for call in calls[:3]:
                    self.assertTrue(call.startswith("call: [-s] "), call)
                self.assertTrue(calls[3].startswith("call: [-c] [from importlib.metadata import version;"), calls[3])
                self.assertIn(" cwd=/ ", calls[3])
                self.assertIsNone(json.loads((run_dir / "ports.json").read_text())["recurrence_launch"]["model_version"])
                self.assertIn("[experiment_stack.bash] ENV PREFLIGHT OK: no findings\n", result.stdout)
                self.assertIn("ENV PREFLIGHT OK: no findings", (run_dir / "logs" / "launch.log").read_text())
            finally:
                if child_pid is not None:
                    force_kill(child_pid)

    def test_a_stale_env_is_refused_before_serve(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            stub_bin, run_dir, marker_dir, listeners_dir, project_dir, conda_dir = self._stage_recurrence_env(root, pip_check=(CUDA_BINDINGS_LINE, MODEL_PIN_LINE, SERVICE_CORE_PIN_LINE), pins=PINS_STALE, import_error=IMPORT_ERROR_LINE)
            harness = self._common_prelude(run_dir=run_dir, conda_dir=conda_dir, project_dir=project_dir) + _extract_experiment_fn("recurrence_up") + "set +e\nrecurrence_up\necho STATUS=$?\n"
            result = self._run_harness(harness, stub_bin=stub_bin)
            listener = listeners_dir / "68260.pid"
            try:
                out = result.stdout
                self.assertIn("STATUS=1", out, msg=out + result.stderr)
                self.assertIn(f"[experiment_stack.bash] FINDING: {MODEL_PIN_LINE}\n", out)
                self.assertIn(f"[experiment_stack.bash] FINDING: {SERVICE_CORE_PIN_LINE}\n", out)
                self.assertIn("[experiment_stack.bash] ENV PREFLIGHT REFUSED: 5 finding(s); fix the env or pass --skip-env-preflight\n", out)
                self.assertIn("serve NOT started", out)
                # serve never ran: no argv marker, no listener, no pidfile, no health wait, no launch.env record.
                self.assertFalse((marker_dir / "recurrence.args").exists(), "a refused env must never reach serve")
                self.assertFalse(listener.exists())
                self.assertFalse((run_dir / "juniper-recurrence.pid").exists())
                self.assertNotIn("Waiting for juniper-recurrence health", out)
                self.assertFalse((run_dir / "env" / "launch.env").exists(), "the preflight must run before record_launch_env")
                # The durable copy: every finding and the verdict, in the run's launch.log.
                run_launch_log = (run_dir / "logs" / "launch.log").read_text()
                self.assertIn(f"FINDING: {MODEL_PIN_LINE}\n", run_launch_log)
                self.assertIn(f"FINDING: {SERVICE_CORE_PIN_LINE}\n", run_launch_log)
                self.assertIn("ENV PREFLIGHT REFUSED: 5 finding(s)", run_launch_log)
                self.assertIn("serve NOT started", run_launch_log)
            finally:
                if listener.exists():
                    force_kill(int(listener.read_text().strip()))

    def test_skip_env_preflight_warns_into_launch_log_and_serves(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            stub_bin, run_dir, _marker_dir, listeners_dir, project_dir, conda_dir = self._stage_recurrence_env(root, pip_check=(MODEL_PIN_LINE, SERVICE_CORE_PIN_LINE), pins=PINS_STALE, import_error=IMPORT_ERROR_LINE)
            harness = self._common_prelude(run_dir=run_dir, conda_dir=conda_dir, project_dir=project_dir, skip_env_preflight="1") + _extract_experiment_fn("recurrence_up") + "recurrence_up\n"
            result = self._run_harness(harness, stub_bin=stub_bin)
            pid_path = run_dir / "juniper-recurrence.pid"
            listener = listeners_dir / "68260.pid"
            try:
                out = result.stdout
                self.assertEqual(result.returncode, 0, msg=result.stderr + out)
                self.assertIn("juniper-recurrence is healthy", out)
                self.assertTrue(pid_path.is_file(), "--skip-env-preflight must still serve")
                self.assertIn(f"[experiment_stack.bash] {SKIP_MARKER} {MODEL_PIN_LINE}\n", out)
                self.assertIn(f"[experiment_stack.bash] {SKIP_MARKER} 5 finding(s) ignored", out)
                self.assertNotIn("REFUSED", out)
                run_launch_log = (run_dir / "logs" / "launch.log").read_text()
                self.assertIn(" --skip\n", run_launch_log, "launch.log must record that the preflight ran with --skip")
                self.assertIn(f"{SKIP_MARKER} {SERVICE_CORE_PIN_LINE}\n", run_launch_log)
                self.assertIn(f"{SKIP_MARKER} 5 finding(s) ignored; juniper-recurrence will serve from an env that FAILED its preflight\n", run_launch_log)
            finally:
                if pid_path.is_file():
                    force_kill(int(pid_path.read_text().strip()))
                if listener.exists():
                    force_kill(int(listener.read_text().strip()))


class TestRecurrenceUpLaunchRecord(_LiveUpHarness):
    """W1.9 + W1.10 of the recurrence x equities plan, live through ``recurrence_up``.

    W1.10 (F-D9, F-L11): serve gets ``JUNIPER_RECURRENCE_SNAPSHOTS_DIR=$RUN_DIR/snapshots`` -- it used
    to fall back to its CWD-relative ``recurrence-snapshots`` -- and the two log knobs when, and only
    when, the launcher's environment sets them. A SET log var reached serve by inheritance before
    W1.10 too, so beyond delivery these pin the record (env/launch.env, ports.json, the announce line)
    and the absent-not-empty rule for an unset one.

    W1.9 (F-D4): once the preflight passes, ports.json carries ``recurrence_launch`` -- the record
    ``run_experiment.py``'s save_model re-run reads -- written through ``write_ports_json``, so no other
    key moves. A refused env records nothing; a record that cannot be written never reaches serve.
    """

    RUN_ID = "20261005T000000Z-w119"

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def _stage(self, *, probe_answer: "str | None" = "0.3.2", **python_kwargs) -> "dict[str, Path]":
        """A listening console-script stub, the W0.2 preflight fake, and an env ``python`` in front of it.

        The env ``python`` is what both the preflight and the model-version probe resolve (the stub's
        shebang is not a python one). It answers the probe itself -- ``probe_answer``, or exit 1 when
        None -- logging that call's first argument and working directory to ``probe.log``, and hands
        every other call to the W0.2 fake (``tests/recurrence_env_fakes.py``) unchanged.
        """
        paths = {name: self.root / name for name in ("run", "markers", "listeners", "project", "conda")}
        paths["probe_log"] = self.root / "probe.log"
        (paths["project"] / "juniper-cascor" / "src").mkdir(parents=True)
        paths["stub_bin"] = _stage_live_path_stubs(self.root, paths["listeners"])
        paths["env_bin"] = paths["conda"] / "envs" / "JuniperCascor1" / "bin"
        _write_listening_env_bin(paths["env_bin"] / "juniper-recurrence", listeners_dir=paths["listeners"], marker_dir=paths["markers"], label="recurrence")
        python_kwargs.setdefault("pins", PINS_OK)
        python_kwargs.setdefault("calls_log", self.root / "python-calls.log")
        preflight_fake = write_fake_python(self.root / "preflight-fake" / "python", **python_kwargs)
        probe_arm = "exit 1" if probe_answer is None else f"printf '%s\\n' {shlex.quote(probe_answer)}; exit 0"
        _write_stub(
            paths["env_bin"] / "python",
            f"#!/usr/bin/env bash\nif [[ \"${{1-}}\" == \"-c\" && \"${{2-}}\" == *'version(\"juniper-recurrence-model\")'* ]]; then\n    printf 'argv1=%s cwd=%s\\n' \"$1\" \"$PWD\" >>'{paths['probe_log']}'\n    {probe_arm}\nfi\nexec '{preflight_fake}' \"$@\"\n",
        )
        self.addCleanup(self._reap, paths)
        return paths

    def _reap(self, paths: "dict[str, Path]") -> None:
        for pidfile in (paths["run"] / "juniper-recurrence.pid", paths["listeners"] / "68260.pid"):
            if pidfile.is_file():
                force_kill(int(pidfile.read_text().strip()))

    def _up(self, paths: "dict[str, Path]", *, before: str = "", after_first_write: str = "") -> subprocess.CompletedProcess:
        """Run ``recurrence_up`` the way ``do_up`` does: after its own first ``write_ports_json``.

        ``before`` runs ahead of that first write (exports, unsets, a CONFIG_PATH), ``after_first_write``
        just after it. The first write is kept as ``ports.first.json``, so a test can prove the rewrite
        changed nothing but ``recurrence_launch``.
        """
        harness = self._common_prelude(run_dir=paths["run"], conda_dir=paths["conda"], project_dir=paths["project"]) + f'RUN_ID="{self.RUN_ID}"\nEXPERIMENT="w1-9-cell"\nWANT_BRIDGE=0\n' + before + 'mkdir -p "${RUN_DIR}"\nwrite_ports_json\ncp "${RUN_DIR}/ports.json" "${RUN_DIR}/ports.first.json"\n' + after_first_write + _extract_experiment_fn("recurrence_up") + "set +e\nrecurrence_up\necho STATUS=$?\n"
        return self._run_harness(harness, stub_bin=paths["stub_bin"])

    def test_set_log_vars_reach_serve_and_every_record(self) -> None:
        paths = self._stage()
        # W1.5: the data timeout is unset here (an ambient export would otherwise reach the record).
        result = self._up(paths, before="export JUNIPER_RECURRENCE_LOG_LEVEL=DEBUG\nexport JUNIPER_RECURRENCE_LOG_FORMAT=json\nunset JUNIPER_RECURRENCE_JUNIPER_DATA_TIMEOUT_SECONDS\n")
        out = result.stdout
        self.assertIn("STATUS=0", out, msg=result.stderr + out)
        run_dir = paths["run"]
        snapshots = f"{run_dir}/snapshots"
        served_env = (paths["markers"] / "recurrence.env").read_text()
        launch_env = (run_dir / "env" / "launch.env").read_text()
        # F-E2E-005: compare per-key line lists, never the whole captured blob.
        for key, value in (("JUNIPER_RECURRENCE_SNAPSHOTS_DIR", snapshots), ("JUNIPER_RECURRENCE_LOG_LEVEL", "DEBUG"), ("JUNIPER_RECURRENCE_LOG_FORMAT", "json")):
            self.assertEqual(_env_lines_for_key(served_env, key), [f"{key}={value}"])
            self.assertEqual(_env_lines_for_key(launch_env, key), [f"{key}={value}"])
        self.assertIn(f"JUNIPER_RECURRENCE_SNAPSHOTS_DIR={snapshots} JUNIPER_DATA_URL=http://127.0.0.1:68110 JUNIPER_RECURRENCE_LOG_LEVEL=DEBUG JUNIPER_RECURRENCE_LOG_FORMAT=json ", out)
        ports = json.loads((run_dir / "ports.json").read_text())
        self.assertEqual(
            ports["recurrence_launch"],
            {"conda_env": "JuniperCascor1", "cli": str(paths["env_bin"] / "juniper-recurrence"), "python": str(paths["env_bin"] / "python"), "model_version": "0.3.2", "snapshots_dir": snapshots, "log_level": "DEBUG", "log_format": "json", "juniper_data_timeout_seconds": None, "config_file": None},
        )
        first = json.loads((run_dir / "ports.first.json").read_text())
        self.assertNotIn("recurrence_launch", first)
        self.assertEqual(first["run_id"], self.RUN_ID)
        self.assertEqual({key: value for key, value in ports.items() if key != "recurrence_launch"}, first, "the rewrite may add the record and nothing else")
        self.assertFalse((run_dir / "ports.json.tmp").exists())
        # The model-version probe ran once, WITHOUT -s and from /, as serve imports.
        self.assertEqual(paths["probe_log"].read_text(), "argv1=-c cwd=/\n")

    def test_unset_log_vars_stay_absent_and_the_config_file_is_recorded(self) -> None:
        paths = self._stage()
        result = self._up(paths, before='unset JUNIPER_RECURRENCE_LOG_LEVEL JUNIPER_RECURRENCE_LOG_FORMAT JUNIPER_RECURRENCE_JUNIPER_DATA_TIMEOUT_SECONDS\nCONFIG_PATH="/fixture/cell.yaml"\n')
        self.assertIn("STATUS=0", result.stdout, msg=result.stderr + result.stdout)
        run_dir = paths["run"]
        served_env = (paths["markers"] / "recurrence.env").read_text()
        launch_env = (run_dir / "env" / "launch.env").read_text()
        # W1.5 adds the data timeout to the knobs that stay absent when unset.
        for key in ("JUNIPER_RECURRENCE_LOG_LEVEL", "JUNIPER_RECURRENCE_LOG_FORMAT", "JUNIPER_RECURRENCE_JUNIPER_DATA_TIMEOUT_SECONDS"):
            # Absent, not exported empty: an empty value is still a value to the service's settings.
            self.assertEqual(_env_lines_for_key(served_env, key), [])
            self.assertEqual(_env_lines_for_key(launch_env, key), [])
            self.assertNotIn(key, result.stdout)
        self.assertEqual(_env_lines_for_key(served_env, "JUNIPER_RECURRENCE_SNAPSHOTS_DIR"), [f"JUNIPER_RECURRENCE_SNAPSHOTS_DIR={run_dir}/snapshots"])
        self.assertEqual(_env_lines_for_key(served_env, "JUNIPER_RECURRENCE_CONFIG_FILE"), [f"JUNIPER_RECURRENCE_CONFIG_FILE={run_dir}/config/experiment.yaml"])
        record = json.loads((run_dir / "ports.json").read_text())["recurrence_launch"]
        self.assertEqual((record["log_level"], record["log_format"], record["juniper_data_timeout_seconds"]), (None, None, None))
        self.assertEqual(record["config_file"], f"{run_dir}/config/experiment.yaml")

    def test_a_set_data_timeout_reaches_serve_and_every_record_as_a_number(self) -> None:
        """W1.5 (F-D5 / F-S9): run_suite.py exports a recurrence cell's dataset budget, and this is the
        launcher half -- serve gets it, launch.env and the announce name it, and ports.json records it
        as a JSON number (a decimal, so the fractional branch of the pattern is the one exercised).

        Assigned, not exported: an exported value would reach serve by inheritance whatever the launch
        line did, so only a shell variable proves serve gets the value the launcher validated."""
        paths = self._stage()
        result = self._up(paths, before="unset JUNIPER_RECURRENCE_LOG_LEVEL JUNIPER_RECURRENCE_LOG_FORMAT JUNIPER_RECURRENCE_JUNIPER_DATA_TIMEOUT_SECONDS\nJUNIPER_RECURRENCE_JUNIPER_DATA_TIMEOUT_SECONDS=300.5\n")
        out = result.stdout
        self.assertIn("STATUS=0", out, msg=result.stderr + out)
        run_dir = paths["run"]
        key = "JUNIPER_RECURRENCE_JUNIPER_DATA_TIMEOUT_SECONDS"
        self.assertEqual(_env_lines_for_key((paths["markers"] / "recurrence.env").read_text(), key), [f"{key}=300.5"])
        self.assertEqual(_env_lines_for_key((run_dir / "env" / "launch.env").read_text(), key), [f"{key}=300.5"])
        self.assertIn(f"JUNIPER_DATA_URL=http://127.0.0.1:68110 {key}=300.5 ", out)
        text = (run_dir / "ports.json").read_text()
        self.assertIn('"juniper_data_timeout_seconds": 300.5,', text, "a number, not a string")
        self.assertEqual(json.loads(text)["recurrence_launch"]["juniper_data_timeout_seconds"], 300.5)

    def test_a_malformed_data_timeout_refuses_the_leg_before_the_preflight(self) -> None:
        """W1.5: anything but a plain positive decimal is refused before the preflight runs, so serve
        never starts and ports.json is never rewritten -- the value would be unrecordable as a JSON
        number (an exponent, a leading zero, a bare or trailing point) or meaningless as a timeout."""
        paths = self._stage()
        for value in ("abc", "0", "0.0", "00", "007", "-5", "+5", "1e3", "300.", ".5", " 300", "300 ", "inf", "nan"):
            with self.subTest(value=value):
                result = self._up(paths, before=f"export JUNIPER_RECURRENCE_JUNIPER_DATA_TIMEOUT_SECONDS={shlex.quote(value)}\n")
                out = result.stdout
                self.assertIn("STATUS=1", out, msg=result.stderr + out)
                self.assertIn(f"JUNIPER_RECURRENCE_JUNIPER_DATA_TIMEOUT_SECONDS='{value}' is not a positive decimal number of seconds", out)
                self.assertFalse((paths["markers"] / "recurrence.args").exists(), "a refused value must never reach serve")
                self.assertEqual((paths["run"] / "ports.json").read_text(), (paths["run"] / "ports.first.json").read_text())
                self.assertEqual(read_calls(self.root / "python-calls.log"), [], "refused before the env preflight ran")
                self.assertFalse(paths["probe_log"].exists())

    def test_a_refused_env_records_no_launch(self) -> None:
        paths = self._stage(pip_check=(MODEL_PIN_LINE, SERVICE_CORE_PIN_LINE), pins=PINS_STALE, import_error=IMPORT_ERROR_LINE)
        result = self._up(paths)
        self.assertIn("STATUS=1", result.stdout, msg=result.stderr + result.stdout)
        run_dir = paths["run"]
        self.assertEqual((run_dir / "ports.json").read_text(), (run_dir / "ports.first.json").read_text())
        self.assertFalse(paths["probe_log"].exists(), "the model-version probe runs only after the preflight passes")
        self.assertFalse((paths["markers"] / "recurrence.args").exists(), "a refused env must never reach serve")

    def test_a_probe_answer_that_is_not_one_version_records_null(self) -> None:
        paths = self._stage(probe_answer="WARNING: shadowed by ~/.local\n0.3.2")
        result = self._up(paths)
        self.assertIn("STATUS=0", result.stdout, msg=result.stderr + result.stdout)
        record = json.loads((paths["run"] / "ports.json").read_text())["recurrence_launch"]
        self.assertIsNone(record["model_version"])
        self.assertEqual(record["cli"], str(paths["env_bin"] / "juniper-recurrence"), "the rest of the record still lands")

    @unittest.skipIf(os.geteuid() == 0, "root writes through the read-only run dir this test relies on")
    def test_a_record_that_cannot_be_written_never_reaches_serve(self) -> None:
        paths = self._stage()
        run_dir = paths["run"]

        def _writable_again() -> None:
            if run_dir.is_dir():
                run_dir.chmod(0o755)

        self.addCleanup(_writable_again)
        result = self._up(paths, after_first_write='mkdir -p "${RUN_DIR}/logs" "${RUN_DIR}/env"\nchmod 555 "${RUN_DIR}"\n')
        out = result.stdout
        self.assertIn("STATUS=1", out, msg=result.stderr + out)
        self.assertIn("could not record the recurrence launch", out)
        self.assertIn("could not record the recurrence launch", (run_dir / "logs" / "launch.log").read_text())
        self.assertFalse((paths["markers"] / "recurrence.args").exists(), "an unrecorded launch must never reach serve")
        self.assertEqual((run_dir / "ports.json").read_text(), (run_dir / "ports.first.json").read_text())


class TestRecurrenceLaunchRecordWiring(unittest.TestCase):
    """W1.9 / W1.10 wiring by text: where the record is written, and that every site carries the env."""

    def test_the_record_follows_the_preflight_and_precedes_serve(self) -> None:
        body = _strip_comment_lines(_extract_experiment_fn("recurrence_up"))
        preflight = body.index('run_env_preflight "${python_bin}" || return 1')
        probe = body.index('model_version="$(cd / && "${python_bin}" -c "${model_version_probe}" 2>/dev/null)"')
        launch_env = body.index('record_launch_env "juniper-recurrence"')
        record = body.index("write_ports_json || {")
        serve = body.index('nohup "${serve_bin}" serve')
        self.assertLess(preflight, probe)
        self.assertLess(probe, launch_env)
        self.assertLess(launch_env, record)
        self.assertLess(record, serve)

    def test_snapshots_dir_and_log_vars_reach_all_three_sites(self) -> None:
        body = _strip_comment_lines(_extract_experiment_fn("recurrence_up"))
        self.assertIn('snapshots_dir="${RUN_DIR}/snapshots"', body)
        self.assertEqual(body.count("JUNIPER_RECURRENCE_SNAPSHOTS_DIR"), 3, "announce / record_launch_env / launch")
        # W1.5 put the data timeout beside the log knobs at the announce and the launch.
        self.assertIn("${log_announce}${data_timeout_announce}${config_env}${serve_bin} serve", body)
        self.assertEqual(body.count('"${log_env[@]}"'), 2, "record_launch_env / launch")
        self.assertIn('env "${log_env[@]}" "${data_timeout_env[@]}" nohup "${serve_bin}" serve', body)

    def test_the_data_timeout_reaches_all_three_sites_and_the_record(self) -> None:
        """W1.5: like the log knobs, the data timeout is named at the announce, in launch.env and in
        the serve env -- and it is the record's ninth argument, which a log knob is not."""
        body = _strip_comment_lines(_extract_experiment_fn("recurrence_up"))
        self.assertEqual(body.count('"${data_timeout_env[@]}"'), 2, "record_launch_env / launch")
        self.assertIn('"${log_env[@]}" "${data_timeout_env[@]}"\n', body, "record_launch_env names it")
        self.assertIn('"${CONFIG_PATH:+${RUN_DIR}/config/experiment.yaml}" "${JUNIPER_RECURRENCE_JUNIPER_DATA_TIMEOUT_SECONDS:-}")"', body)
        # Validated before the first announce, so a malformed value refuses even a --dry-run.
        self.assertLess(body.index("not a positive decimal number of seconds"), body.index('announce "bash ${ENV_PREFLIGHT}'))

    def test_the_writer_renders_the_record_only_when_one_is_set(self) -> None:
        self.assertIn('RECURRENCE_LAUNCH_JSON=""', SCRIPT_CODE)
        writer = _extract_experiment_fn("write_ports_json")
        self.assertIn('if [[ -n "${RECURRENCE_LAUNCH_JSON:-}" ]]; then', writer)
        self.assertIn('mv -f "${RUN_DIR}/ports.json.tmp" "${RUN_DIR}/ports.json" || return 1', writer)


class TestPortsJsonRender(unittest.TestCase):
    """ports.json as its consumers read it -- with and without the W1.9 ``recurrence_launch`` record.

    Several readers match TEXT, not JSON: ``read_run_port`` / ``read_run_flag`` and ``status_run``'s
    ``data_url`` are sed line matches, and an ad-hoc campaign greps ``"data_url": "<url>"``. The record
    is nested, so none of its keys may shadow a top-level one for those line matches.
    """

    def _write(self, run_dir: Path, *, launch_args: "tuple[str, ...] | None" = None, bridge: int = 0) -> str:
        launch = ""
        if launch_args is not None:
            launch = 'RECURRENCE_LAUNCH_JSON="$(recurrence_launch_json ' + " ".join(shlex.quote(arg) for arg in launch_args) + ')"\n'
        harness = (
            "set -euo pipefail\n"
            f'RUN_DIR="{run_dir}"\nRUN_ID="20261005T000000Z-ab12"\nDATA_PORT="8110"\nCASCOR_PORT=""\nRECURRENCE_PORT="8260"\n'
            'DATA_URL="http://127.0.0.1:8110"\nEXPERIMENT="cell-01"\n'
            f"WANT_BRIDGE={bridge}\n"
            "announce() { :; }\nis_dry() { false; }\n" + _extract_experiment_fn("json_number_or_null") + _extract_experiment_fn("json_string_or_null") + _extract_experiment_fn("recurrence_launch_json") + _extract_experiment_fn("render_ports_json") + _extract_experiment_fn("write_ports_json") + launch + "write_ports_json\n"
        )
        result = subprocess.run(["/bin/bash", "-c", harness], capture_output=True, text=True, env=RedactedEnv(os.environ), timeout=SCRIPT_TIMEOUT_SECONDS)
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        return (run_dir / "ports.json").read_text()

    def _read(self, fn: str, ports_file: Path, key: str) -> str:
        harness = "set -euo pipefail\n" + _extract_experiment_fn(fn) + f'{fn} "{ports_file}" "{key}"\n'
        return subprocess.run(["/bin/bash", "-c", harness], capture_output=True, text=True, check=True, env=RedactedEnv(os.environ), timeout=SCRIPT_TIMEOUT_SECONDS).stdout

    def test_without_a_record_the_text_is_exactly_the_pre_w1_9_document(self) -> None:
        # W5.6 added the two equities_cache_* lines between "experiment" and "grafana_bridge"; with the
        # globals unset the dir is the per-run default. Every pre-W1.9 line is byte-identical.
        with tempfile.TemporaryDirectory() as tmp:
            text = self._write(Path(tmp))
            expected = '{\n  "run_id": "20261005T000000Z-ab12",\n  "data": 8110,\n  "cascor": null,\n  "recurrence": 8260,\n  "data_url": "http://127.0.0.1:8110",\n  "experiment": "cell-01",\n' f'  "equities_cache_dir": "{tmp}/equities-cache",\n  "equities_cache_shared": false,\n' '  "grafana_bridge": false\n}\n'
        self.assertEqual(text, expected)

    def test_with_a_record_every_text_reader_still_reads_the_top_level(self) -> None:
        odd = '/opt/my envs/a"b\\c/bin/python3'  # a space, a double quote and a backslash, all escaped
        args = ("JuniperCascor1", "/opt/env/bin/juniper-recurrence", odd, "", "/runs/x/snapshots", "DEBUG", "", "/runs/x/config/experiment.yaml")
        with tempfile.TemporaryDirectory() as tmp:
            run_dir = Path(tmp)
            text = self._write(run_dir, launch_args=args, bridge=1)
            ports_file = run_dir / "ports.json"
            self.assertEqual(self._read("read_run_port", ports_file, "data"), "8110")
            self.assertEqual(self._read("read_run_port", ports_file, "cascor"), "")
            self.assertEqual(self._read("read_run_port", ports_file, "recurrence"), "8260")
            self.assertEqual(self._read("read_run_flag", ports_file, "grafana_bridge"), "true")
        # W1.5: eight arguments, so the optional ninth (the data timeout) renders null.
        self.assertEqual(
            json.loads(text)["recurrence_launch"],
            {"conda_env": "JuniperCascor1", "cli": "/opt/env/bin/juniper-recurrence", "python": odd, "model_version": None, "snapshots_dir": "/runs/x/snapshots", "log_level": "DEBUG", "log_format": None, "juniper_data_timeout_seconds": None, "config_file": "/runs/x/config/experiment.yaml"},
        )
        self.assertIn('\n  "data_url": "http://127.0.0.1:8110",\n', text)
        self.assertTrue(text.startswith('{\n  "run_id": "20261005T000000Z-ab12",\n'))


class TestConsoleScriptPython(unittest.TestCase):
    """The preflight must judge the interpreter ``serve`` runs under: the console script's shebang."""

    FALLBACK = "/fallback/envs/JuniperCascor1/bin/python"

    def _resolve(self, script_text: "str | None") -> str:
        with tempfile.TemporaryDirectory() as tmp:
            script = Path(tmp) / "juniper-recurrence"
            if script_text is not None:
                script.write_text(script_text)
            harness = "set -euo pipefail\n" + _extract_experiment_fn("console_script_python") + f'console_script_python "{script}" "{self.FALLBACK}"\n'
            result = subprocess.run(["/bin/bash", "-c", harness], capture_output=True, text=True, env=RedactedEnv(os.environ), timeout=SCRIPT_TIMEOUT_SECONDS)
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        return result.stdout

    def test_a_plain_python_shebang_is_the_interpreter(self) -> None:
        # The shape pip wrote on this host: `#!/opt/miniforge3/envs/JuniperCascor1/bin/python3.14`.
        self.assertEqual(self._resolve("#!/opt/env/bin/python3.14\nimport sys\n"), "/opt/env/bin/python3.14")

    def test_shebang_arguments_and_a_carriage_return_are_dropped(self) -> None:
        self.assertEqual(self._resolve("#!/opt/env/bin/python3.14 -E\n"), "/opt/env/bin/python3.14")
        self.assertEqual(self._resolve("#!/opt/env/bin/python3\r\nimport sys\r\n"), "/opt/env/bin/python3")

    def test_an_interpreter_that_no_longer_exists_is_returned_for_the_preflight_to_name(self) -> None:
        self.assertEqual(self._resolve("#!/opt/deleted/bin/python3.13\n"), "/opt/deleted/bin/python3.13")

    def test_anything_else_falls_back_to_the_env_python(self) -> None:
        trampoline = "#!/bin/sh\n'''exec' \"/opt/a path/bin/python\" \"$0\" \"$@\"\n' '''\n"
        for text in ("#!/usr/bin/env bash\n", "#!/usr/bin/env python3\n", trampoline, "import sys\n", "", None):
            with self.subTest(text=text):
                self.assertEqual(self._resolve(text), self.FALLBACK)


class TestRecurrenceEnvPreflightWiring(unittest.TestCase):
    """W0.2 (F-E2) wiring by text: which script, which interpreter, which order, which flag."""

    def test_the_preflight_is_the_util_script_beside_the_launcher(self) -> None:
        self.assertIn('ENV_PREFLIGHT="${SCRIPT_DIR}/recurrence_env_preflight.bash"', SCRIPT_CODE)
        self.assertTrue(PREFLIGHT_SCRIPT.is_file())
        self.assertEqual(PREFLIGHT_SCRIPT.parent, SCRIPT_PATH.parent)

    def test_the_skip_flag_and_its_env_equivalent_are_wired_and_documented(self) -> None:
        self.assertIn('SKIP_ENV_PREFLIGHT="${JUNIPER_EXP_SKIP_ENV_PREFLIGHT:-0}"', SCRIPT_CODE)
        self.assertIn("--skip-env-preflight) SKIP_ENV_PREFLIGHT=1 ;;", SCRIPT_CODE)
        help_text = _run("--help").stdout
        self.assertIn("[--skip-env-preflight]", help_text)
        self.assertIn("JUNIPER_EXP_SKIP_ENV_PREFLIGHT=1", help_text)

    def test_recurrence_up_runs_it_after_the_bin_check_and_before_anything_is_launched(self) -> None:
        body = _strip_comment_lines(_extract_experiment_fn("recurrence_up"))
        dry_return = body.index("if is_dry; then return 0; fi")
        bin_check = body.index('require_env_bin "${RECURRENCE_CONDA}" juniper-recurrence || return 1')
        preflight = body.index('run_env_preflight "${python_bin}" || return 1')
        self.assertLess(body.index('announce "bash ${ENV_PREFLIGHT} --python ${python_bin}${skip_flag}'), dry_return, "a dry run prints the preflight")
        self.assertLess(dry_return, preflight, "a dry run must not execute the preflight")
        self.assertLess(bin_check, preflight)
        self.assertLess(preflight, body.index('record_launch_env "juniper-recurrence"'))
        self.assertLess(preflight, body.index('nohup "${serve_bin}" serve'))

    def test_it_judges_the_console_scripts_interpreter(self) -> None:
        body = _extract_experiment_fn("recurrence_up")
        self.assertIn('python_bin="$(console_script_python "${serve_bin}" "$(env_bin "${RECURRENCE_CONDA}" python)")"', body)

    def test_it_runs_the_script_with_bash_and_fails_closed(self) -> None:
        # The script is committed 0644 (an API-signed commit carries no mode): exec'ing it would fail.
        body = _strip_comment_lines(_extract_experiment_fn("run_env_preflight"))
        self.assertIn('out="$(bash "${ENV_PREFLIGHT}" "${args[@]}" 2>&1)" || rc=$?', body)
        self.assertIn("args+=(--skip)", body)
        self.assertRegex(body, r"if \(\( rc != 0 \)\); then\n[^\n]*\n\s*return 1\n")
        self.assertIn('>>"${LOG_DIR}/launch.log"', _extract_experiment_fn("log_launch"))


class TestDoUpRefusesAStaleRecurrenceEnv(unittest.TestCase):
    """End to end through ``do_up``: a stale env fails the recurrence leg and the run is torn down."""

    def test_stale_env_fails_the_leg_keeps_the_report_and_tears_the_run_down(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run_root = root / "runs"
            lock_root = root / "locks"
            project_dir = root / "project"
            conda_dir = root / "conda"
            listeners_dir = root / "listeners"
            marker_dir = root / "markers"
            (project_dir / "juniper-cascor" / "src").mkdir(parents=True)
            stub_bin = _stage_live_path_stubs(root, listeners_dir)
            _write_listening_env_bin(conda_dir / "envs" / "JuniperData" / "bin" / "python", listeners_dir=listeners_dir, marker_dir=marker_dir, label="data")
            _write_listening_env_bin(conda_dir / "envs" / "JuniperCascor1" / "bin" / "juniper-recurrence", listeners_dir=listeners_dir, marker_dir=marker_dir, label="recurrence")
            # The as-served host env on 2026-10-04: the model repaired, service-core still stale.
            write_fake_python(
                conda_dir / "envs" / "JuniperCascor1" / "bin" / "python",
                pip_check=(CUDA_BINDINGS_LINE, SERVICE_CORE_PIN_LINE),
                pins=("APP 0.5.0 packaging", "OK juniper-recurrence-model 0.3.0 <0.4.0,>=0.3.0", "BAD juniper-service-core 0.5.0 <0.8.0,>=0.6.0"),
            )
            env = RedactedEnv(
                os.environ,
                JUNIPER_EXP_RUN_ROOT=str(run_root),
                JUNIPER_EXP_LOCK_ROOT=str(lock_root),
                JUNIPER_EXP_DEPLOY_DIR=str(root / "deploy"),
                JUNIPER_EXP_PROJECT_DIR=str(project_dir),
                JUNIPER_EXP_CONDA_DIR=str(conda_dir),
                JUNIPER_EXP_HEALTH_TIMEOUT="4",
                JUNIPER_EXP_KILL_TIMEOUT="5",
                JUNIPER_EXP_SKIP_ENV_PREFLIGHT="0",
                PATH=str(stub_bin) + os.pathsep + "/usr/bin:/bin",
            )
            result = subprocess.run(
                ["/bin/bash", str(SCRIPT_PATH), "--up", "--recurrence", "--experiment", "stale-env"],
                capture_output=True,
                text=True,
                env=env,
                timeout=TEARDOWN_TIMEOUT_SECONDS,
            )
            data_listener = listeners_dir / "8110.pid"
            try:
                out = result.stdout
                self.assertNotEqual(result.returncode, 0, msg=out + result.stderr)
                self.assertIn(f"[experiment_stack.bash] FINDING: {SERVICE_CORE_PIN_LINE}\n", out)
                self.assertIn("[experiment_stack.bash] ENV PREFLIGHT REFUSED: 2 finding(s); fix the env or pass --skip-env-preflight\n", out)
                self.assertIn("bring-up failed — tearing the partial run back down", out)
                self.assertNotIn(" is up ===", out)
                self.assertFalse((marker_dir / "recurrence.args").exists(), "serve must never start on a refused env")
                runs = list(run_root.iterdir()) if run_root.is_dir() else []
                self.assertEqual(len(runs), 1, f"expected one partial RUN_DIR, got {runs}")
                run_dir = runs[0]
                run_launch_log = (run_dir / "logs" / "launch.log").read_text()
                self.assertIn(f"FINDING: {SERVICE_CORE_PIN_LINE}\n", run_launch_log)
                self.assertIn("serve NOT started", run_launch_log)
                self.assertTrue((run_dir / "teardown.json").is_file(), "teardown_run must write teardown.json")
                self.assertFalse((lock_root / "8110.lock").exists(), "data port lock must be released")
                self.assertFalse((lock_root / "8260.lock").exists(), "recurrence port lock must be released")
                if data_listener.is_file():
                    pid = int(data_listener.read_text().strip())
                    for _ in range(60):
                        if not Path(f"/proc/{pid}").exists():
                            break
                        time.sleep(0.1)
                    self.assertFalse(Path(f"/proc/{pid}").exists(), "partial teardown must kill the data listener")
            finally:
                if data_listener.is_file():
                    force_kill(int(data_listener.read_text().strip()))


class TestDoUpPartialFailureTeardown(unittest.TestCase):
    """``do_up`` must tear a partial run back down when a later service fails."""

    def test_cascor_missing_bin_tears_down_data_and_releases_locks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run_root = root / "runs"
            lock_root = root / "locks"
            deploy_dir = root / "deploy"
            project_dir = root / "project"
            conda_dir = root / "conda"
            listeners_dir = root / "listeners"
            marker_dir = root / "markers"
            (project_dir / "juniper-cascor" / "src").mkdir(parents=True)
            stub_bin = _stage_live_path_stubs(root, listeners_dir)
            _write_listening_env_bin(
                conda_dir / "envs" / "JuniperData" / "bin" / "python",
                listeners_dir=listeners_dir,
                marker_dir=marker_dir,
                label="data",
            )
            # Cascor env exists but uvicorn is missing → require_env_bin fails after data_up.
            (conda_dir / "envs" / "JuniperCascor1" / "bin").mkdir(parents=True)

            env = RedactedEnv(
                os.environ,
                JUNIPER_EXP_RUN_ROOT=str(run_root),
                JUNIPER_EXP_LOCK_ROOT=str(lock_root),
                JUNIPER_EXP_DEPLOY_DIR=str(deploy_dir),
                JUNIPER_EXP_PROJECT_DIR=str(project_dir),
                JUNIPER_EXP_CONDA_DIR=str(conda_dir),
                JUNIPER_EXP_HEALTH_TIMEOUT="4",
                JUNIPER_EXP_KILL_TIMEOUT="5",
                PATH=str(stub_bin) + os.pathsep + "/usr/bin:/bin",
            )
            result = subprocess.run(
                ["/bin/bash", str(SCRIPT_PATH), "--up", "--cascor", "--experiment", "partial-fail"],
                capture_output=True,
                text=True,
                env=env,
                timeout=TEARDOWN_TIMEOUT_SECONDS,
            )
            self.assertNotEqual(result.returncode, 0, msg=result.stderr + result.stdout)
            self.assertIn("bring-up failed — tearing the partial run back down", result.stdout)
            self.assertIn("uvicorn not found in conda env", result.stdout)

            runs = list(run_root.iterdir()) if run_root.is_dir() else []
            self.assertEqual(len(runs), 1, f"expected one partial RUN_DIR, got {runs}")
            run_dir = runs[0]
            self.assertTrue((run_dir / "ports.json").is_file(), "ports.json must exist before launches")
            self.assertTrue((run_dir / "teardown.json").is_file(), "teardown_run must write teardown.json")
            self.assertFalse((run_dir / "juniper-data.pid").exists(), "teardown must clear the data pidfile")
            self.assertFalse((lock_root / "8110.lock").exists(), "data port lock must be released")
            self.assertFalse((lock_root / "8230.lock").exists(), "cascor port lock must be released")
            data_listener = listeners_dir / "8110.pid"
            if data_listener.is_file():
                pid = int(data_listener.read_text().strip())
                for _ in range(60):
                    if not Path(f"/proc/{pid}").exists():
                        break
                    time.sleep(0.1)
                self.assertFalse(Path(f"/proc/{pid}").exists(), "partial teardown must kill the data listener")


if __name__ == "__main__":
    unittest.main()

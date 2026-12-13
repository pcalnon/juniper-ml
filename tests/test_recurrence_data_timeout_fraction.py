"""Bounds of the recurrence data-timeout gate that ``300.5`` and ``0`` do not pin.

``recurrence_up`` accepts a plain positive decimal and later records it as a JSON
number. The integer part may be ``0`` when some other digit is not (``0.5``),
and the fraction occurs once (``300.5.1`` is not a JSON number). ``00.5`` is not
the ``0`` alternative plus a fraction.

``tests/test_experiment_stack_script.py`` accepts ``300.5`` and ``600`` and
refuses ``0``, ``0.0``, ``00``, ``007``, ``1e3``, ``300.`` and ``.5``. These stay
green there and in ``tests/test_run_suite.py``, which reads only the pattern: the
fraction quantifier changed from ``?`` to ``*`` (``300.5.1`` accepted), a run of
zeros standing for the ``0`` (``00.5`` accepted), the not-all-zeros check wanting
a nonzero first digit (``0.5`` refused), and ``json_number_or_null`` quoting a
value whose text starts with ``0`` (the ``300.5`` record stays a number).
Dropping the ``0|`` alternative refuses ``0.5`` too; ``tests/test_run_suite.py``
fails that one.

No live services. The gate is the extracted ``recurrence_up`` on a dry run, which
returns before the preflight and before ``serve``.
"""

from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.redacted_env import RedactedEnv

LAUNCHER = Path(__file__).resolve().parent.parent / "util" / "experiment_stack.bash"


def _extract(name: str) -> str:
    """A live ``<name>() { ... }`` body. The closing brace is its own line."""
    match = re.search(rf"^{re.escape(name)}\(\) \{{.*?\n\}}\n", LAUNCHER.read_text(encoding="utf-8"), flags=re.MULTILINE | re.DOTALL)
    if match is None:
        raise AssertionError(f"{name} not found in {LAUNCHER}")
    return match.group(0)


def _bash(script: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["/bin/bash", "-c", script], capture_output=True, text=True, env=RedactedEnv(os.environ), timeout=30)


class TestRecurrenceDataTimeoutFraction(unittest.TestCase):
    """``0.5`` is a timeout. A second fraction, or a doubled leading zero, is not."""

    def test_a_half_second_is_announced_and_a_second_fraction_is_refused(self) -> None:
        for value in ("0.5", "0.50"):
            with self.subTest(value=value):
                result = self._dry(value)
                self.assertEqual(result.returncode, 0, msg=result.stderr + result.stdout)
                needle = f"JUNIPER_RECURRENCE_JUNIPER_DATA_TIMEOUT_SECONDS={value} "
                self.assertIn(needle, result.stdout)
                self.assertLess(result.stdout.index(needle), result.stdout.index("serve --host 127.0.0.1 --port 8260"))
                self.assertNotIn("NOT started", result.stdout)

    def test_a_second_fraction_or_a_doubled_leading_zero_is_refused_before_serve(self) -> None:
        for value in ("300.5.1", "0.5.0", "00.5"):
            with self.subTest(value=value):
                result = self._dry(value)
                self.assertEqual(result.returncode, 1, msg=result.stdout)
                self.assertIn(f"JUNIPER_RECURRENCE_JUNIPER_DATA_TIMEOUT_SECONDS='{value}' is not a positive decimal number of seconds", result.stdout)
                self.assertIn("juniper-recurrence NOT started", result.stdout)
                self.assertNotIn("serve --host", result.stdout)

    def test_a_half_second_is_recorded_as_a_json_number(self) -> None:
        """``json_number_or_null`` prints the token. A leading zero must not become a string."""
        for value, number in (("0.5", 0.5), ("0.50", 0.50)):
            with self.subTest(value=value):
                text = self._write(value)
                self.assertIn(f'"juniper_data_timeout_seconds": {value},', text)
                self.assertNotIn(f'"{value}"', text)
                self.assertEqual(json.loads(text)["recurrence_launch"]["juniper_data_timeout_seconds"], number)

    def _dry(self, value: str) -> subprocess.CompletedProcess[str]:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            script = "".join(
                [
                    "set -euo pipefail\nDRY_RUN=1\nSCRIPT_NAME=experiment_stack.bash\n",
                    f"CONDA_DIR={shlex.quote(str(root / 'conda'))}\n",
                    "RECURRENCE_CONDA=JuniperCascor1\n",
                    f"RUN_DIR={shlex.quote(str(root / 'run'))}\n",
                    f"LOG_DIR={shlex.quote(str(root / 'logs'))}\n",
                    'DATA_URL="http://127.0.0.1:8110"\nRECURRENCE_PORT=8260\n',
                    "CONFIG_PATH=\nSKIP_ENV_PREFLIGHT=0\nENV_PREFLIGHT=/dev/null\n",
                    "unset JUNIPER_RECURRENCE_LOG_LEVEL JUNIPER_RECURRENCE_LOG_FORMAT JUNIPER_RECURRENCE_JUNIPER_DATA_TIMEOUT_SECONDS\n",
                    f"export JUNIPER_RECURRENCE_JUNIPER_DATA_TIMEOUT_SECONDS={shlex.quote(value)}\n",
                    _extract("log"),
                    _extract("banner"),
                    _extract("announce"),
                    _extract("is_dry"),
                    _extract("env_bin"),
                    _extract("console_script_python"),
                    _extract("recurrence_up"),
                    "recurrence_up\n",
                ]
            )
            return _bash(script)

    def _write(self, timeout: str) -> str:
        args = ("JuniperCascor1", "/opt/env/bin/juniper-recurrence", "/opt/env/bin/python3", "", "/runs/x/snapshots", "", "", "", timeout)
        launch = 'RECURRENCE_LAUNCH_JSON="$(recurrence_launch_json ' + " ".join(shlex.quote(arg) for arg in args) + ')"\n'
        with tempfile.TemporaryDirectory() as tmp:
            run_dir = Path(tmp)
            script = "".join(
                [
                    "set -euo pipefail\n",
                    f"RUN_DIR={shlex.quote(str(run_dir))}\n",
                    'RUN_ID="20261005T000000Z-ab12"\nDATA_PORT=8110\nCASCOR_PORT=\nRECURRENCE_PORT=8260\n',
                    'DATA_URL="http://127.0.0.1:8110"\nEXPERIMENT="cell-01"\nWANT_BRIDGE=0\n',
                    "announce() { :; }\nis_dry() { false; }\n",
                    _extract("json_number_or_null"),
                    _extract("json_string_or_null"),
                    _extract("recurrence_launch_json"),
                    _extract("render_ports_json"),
                    _extract("write_ports_json"),
                    launch,
                    "write_ports_json\n",
                ]
            )
            result = _bash(script)
            self.assertEqual(result.returncode, 0, msg=result.stderr)
            return (run_dir / "ports.json").read_text(encoding="utf-8")


if __name__ == "__main__":
    unittest.main()

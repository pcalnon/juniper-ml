#!/usr/bin/env python3
"""The local floor checker does not fold a dot or a doubled separator.

``util/env_floor_drift_check.py`` ``normalize`` lowercases and turns each ``_``
into ``-``. A ``.`` stays, and a run of separators is not collapsed. The shared
``juniper-env-drift-check`` folds all three (PEP 503). ``tests/test_env_floor_drift_check.py``
writes names that both folds treat the same, plus one underscore install, so
replacing ``normalize`` with ``packaging.utils.canonicalize_name`` leaves that
suite green. A below-floor wheel written ``JUNIPER.DATA`` or ``Juniper__Data``
then reads as a soft ``MISSING`` (exit 0) instead of ``BELOW_FLOOR``.

``Juniper_Data`` must still fold. Dropping the underscore replace turns that
wheel into the same soft miss, and that test fails while the dot and doubled
separator cases stay green.

Run: python3 -m unittest -v tests/test_env_floor_name_fold.py

Project: juniper-ml
Author: Paul Calnon
Created: 2026-12-05
"""

from __future__ import annotations

import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

UTIL_DIR = Path(__file__).resolve().parents[1] / "util"
sys.path.insert(0, str(UTIL_DIR))

import env_floor_drift_check as mod  # noqa: E402


def write_dist(site_pkgs: Path, dist_name: str, version: str) -> None:
    """A plain ``*.dist-info/METADATA``. The ``Name`` is what the checker folds."""
    dist_info = site_pkgs / f"{dist_name.replace('-', '_')}-{version}.dist-info"
    dist_info.mkdir(parents=True, exist_ok=True)
    (dist_info / "METADATA").write_text(f"Metadata-Version: 2.1\nName: {dist_name}\nVersion: {version}\n\nbody\n")


class LocalFloorNameFoldTest(unittest.TestCase):
    """Operator-visible exit codes. A soft miss is exit 0; a real floor breach is exit 1."""

    def check(self, requirement: str, wheels: "list[tuple[str, str]]") -> "tuple[int, dict | None, str]":
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo = root / "repo"
            sp = root / "sp"
            repo.mkdir()
            sp.mkdir()
            (repo / "pyproject.toml").write_text(
                '[project]\nname = "juniper-thing"\ndependencies = [\n  ' + json.dumps(requirement) + "\n]\n"
            )
            for name, version in wheels:
                write_dist(sp, name, version)
            out = io.StringIO()
            err = io.StringIO()
            with redirect_stdout(out), redirect_stderr(err):
                code = mod.main(["--repo-root", str(repo), "--site-packages", str(sp), "--json"])
            text = out.getvalue()
            payload = json.loads(text) if text.strip().startswith("{") else None
            return code, payload, err.getvalue()

    def finding(self, payload: dict, package: str) -> dict:
        matches = [row for row in payload["findings"] if row["package"] == package]
        self.assertEqual(len(matches), 1, payload)
        return matches[0]

    def test_a_dot_is_not_a_hyphen(self) -> None:
        """``JUNIPER.DATA`` is ``juniper.data``. It is not the ``juniper-data`` distribution."""
        self.assertIsNone(mod.parse_floor("JUNIPER.DATA>=0.5.0"))
        code, payload, err = self.check("JUNIPER.DATA>=0.5.0", [("juniper-data", "0.1.0")])
        self.assertEqual(code, 2, err)
        self.assertIsNone(payload)
        self.assertIn("no juniper-* version floors", err)

        code, payload, err = self.check("juniper-data>=0.5.0", [("JUNIPER.DATA", "0.1.0")])
        self.assertEqual(code, 0, err)
        row = self.finding(payload, "juniper-data")
        self.assertEqual(row["status"], mod.STATUS_MISSING)
        self.assertIsNone(row["installed"])

    def test_a_doubled_separator_stays_doubled(self) -> None:
        """``Juniper__Data`` is ``juniper--data``, a different name from ``juniper-data``."""
        self.assertEqual(mod.parse_floor("Juniper__Data>=0.5.0"), ("juniper--data", "0.5.0"))
        code, payload, err = self.check("juniper-data>=0.5.0", [("Juniper__Data", "0.1.0")])
        self.assertEqual(code, 0, err)
        row = self.finding(payload, "juniper-data")
        self.assertEqual(row["status"], mod.STATUS_MISSING)
        self.assertIsNone(row["installed"])

        code, payload, err = self.check("Juniper__Data>=0.5.0", [("juniper-data", "0.1.0")])
        self.assertEqual(code, 0, err)
        self.assertEqual([row["package"] for row in payload["findings"]], ["juniper--data"])
        row = self.finding(payload, "juniper--data")
        self.assertEqual(row["status"], mod.STATUS_MISSING)
        self.assertIsNone(row["installed"])

    def test_one_underscore_still_folds(self) -> None:
        """``Juniper_Data`` is ``juniper-data``. The version compare still decides the status."""
        self.assertEqual(mod.parse_floor("Juniper_Data>=0.5.0"), ("juniper-data", "0.5.0"))
        code, payload, err = self.check("juniper-data>=0.5.0", [("Juniper_Data", "0.1.0")])
        self.assertEqual(code, 1, err)
        row = self.finding(payload, "juniper-data")
        self.assertEqual(row["status"], mod.STATUS_BELOW)
        self.assertEqual(row["installed"], "0.1.0")

        code, payload, err = self.check("Juniper_Data>=0.5.0", [("juniper-data", "0.1.0")])
        self.assertEqual(code, 1, err)
        row = self.finding(payload, "juniper-data")
        self.assertEqual(row["status"], mod.STATUS_BELOW)
        self.assertEqual(row["installed"], "0.1.0")

        code, payload, err = self.check("juniper-data>=0.5.0", [("Juniper_Data", "0.9.0")])
        self.assertEqual(code, 0, err)
        row = self.finding(payload, "juniper-data")
        self.assertEqual(row["status"], mod.STATUS_OK)
        self.assertEqual(row["installed"], "0.9.0")


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""The local floor checker folds case and an underscore, on the floor and on the installed ``Name``.

``util/env_floor_drift_check.py`` ``normalize`` lowercases a distribution name and turns each
``_`` into ``-``, and both ``parse_floor`` and ``installed_juniper_versions`` call it.
``tests/test_env_floor_drift_check.py`` writes every distribution name in lowercase and folds an
underscore only in an installed ``Name`` (``juniper_data_client``) and an ecosystem ``used_by``
entry, never in a floor. Dropping the lowercase from ``normalize``, or the call in
``parse_floor``, leaves that suite green. Either change makes
``Juniper_Data>=0.5.0`` no juniper floor at all (exit 2), and the first also makes an installed
``Juniper_Data`` 0.1.0 a soft ``MISSING`` (exit 0) instead of ``BELOW_FLOOR`` (exit 1).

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
            (repo / "pyproject.toml").write_text('[project]\nname = "juniper-thing"\ndependencies = [\n  ' + json.dumps(requirement) + "\n]\n")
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

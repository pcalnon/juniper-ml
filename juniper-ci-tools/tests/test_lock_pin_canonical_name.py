"""A PEP 503 name is the same juniper distribution, in the floor, the lock, and the install.

pip treats ``Juniper_Data``, ``JUNIPER.DATA`` and ``Juniper.Cascor`` as one project
(``juniper-data``, ``juniper-cascor``). ``parse_floors``, ``parse_lock_pins`` and
``installed_juniper_versions`` each fold the name before comparing. The suite in
``test_env_drift_check.py`` writes every name already canonical, so dropping any
one of those folds turns a below-floor copy into ``MISSING`` or ``ABSENT``. The
default check treats both as soft and reports OK, which hides the drift.

Nothing outside the temporary directory is installed or read.
"""

from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from juniper_ci_tools.env_drift_check import (
    LOCK_BELOW,
    LOCK_OK,
    STATUS_BELOW,
    STATUS_OK,
    check_env_drift,
)


def _pyproject(tmp: Path, dependencies: list[str]) -> None:
    body = ["[project]", 'name = "test-repo"', 'version = "1.0.0"', "dependencies = ["]
    body.extend(f'    "{dep}",' for dep in dependencies)
    body.append("]")
    (tmp / "pyproject.toml").write_text("\n".join(body) + "\n", encoding="utf-8")


def _lock(tmp: Path, lines: list[str]) -> None:
    (tmp / "requirements.lock").write_text("\n".join(lines) + "\n", encoding="utf-8")


def _dist(site: Path, name: str, version: str) -> None:
    dist = site / f"{name.replace('-', '_')}-{version}.dist-info"
    dist.mkdir(parents=True)
    (dist / "METADATA").write_text(f"Metadata-Version: 2.1\nName: {name}\nVersion: {version}\n", encoding="utf-8")


class CanonicalNameTests(unittest.TestCase):
    def setUp(self) -> None:
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)

    def test_a_floor_written_with_an_underscore_is_below_the_floor(self) -> None:
        """``Juniper_Data>=0.5.0`` is the floor ``juniper-data>=0.5.0``. A canonical lock of 0.1.0 is drift, not an absent pin."""
        _pyproject(self.repo, ["Juniper_Data>=0.5.0"])
        _lock(self.repo, ["juniper-data==0.1.0"])
        result = check_env_drift(self.repo, installed={}, check_lock=True)
        self.assertFalse(result.ok)
        self.assertEqual([(f.name, f.locked, f.status) for f in result.lock_findings or ()], [("juniper-data", "0.1.0", LOCK_BELOW)])
        self.assertEqual(result.lock_absent, ())

    def test_a_lock_pin_written_with_a_dot_is_below_the_floor(self) -> None:
        """``JUNIPER.DATA==0.1.0`` is the pin ``juniper-data==0.1.0``. Leaving the name unfolded reports the floor absent, and the default check then exits OK."""
        _pyproject(self.repo, ["juniper-data>=0.5.0"])
        _lock(self.repo, ["JUNIPER.DATA==0.1.0"])
        result = check_env_drift(self.repo, installed={}, check_lock=True)
        self.assertFalse(result.ok)
        self.assertEqual([(f.name, f.locked, f.status) for f in result.lock_findings or ()], [("juniper-data", "0.1.0", LOCK_BELOW)])
        self.assertEqual(result.lock_absent, ())

    def test_an_installed_name_written_with_an_underscore_is_below_the_floor(self) -> None:
        """A dist-info ``Name: Juniper_Data`` at 0.1.0 is the installed copy of ``juniper-data``, so the floor is below, not missing."""
        _pyproject(self.repo, ["juniper-data>=0.5.0"])
        site = self.repo / "site"
        _dist(site, "Juniper_Data", "0.1.0")
        result = check_env_drift(self.repo, site_packages=[site])
        self.assertFalse(result.ok)
        self.assertEqual([(f.name, f.installed, f.status) for f in result.findings], [("juniper-data", "0.1.0", STATUS_BELOW)])
        self.assertEqual(result.missing, ())

    def test_a_folded_name_that_meets_the_floor_stays_ok(self) -> None:
        """The same three folds accept a copy that satisfies the floor. A below-only assertion would stay green if every unrecognized name were called drift."""
        _pyproject(self.repo, ["Juniper_Service_Core>=0.7.0", "juniper-cascor>=0.5.0", "juniper-observability>=0.4.0"])
        _lock(self.repo, ["juniper-service-core==0.7.2", "JUNIPER.CASCOR==0.9.0"])
        site = self.repo / "site"
        _dist(site, "Juniper.Observability", "0.4.2")
        result = check_env_drift(self.repo, site_packages=[site], check_lock=True)
        self.assertTrue(result.ok)
        self.assertEqual(result.below_floor, ())
        self.assertEqual(result.lock_below, ())
        installed = {f.name: (f.installed, f.status) for f in result.findings}
        locked = {f.name: (f.locked, f.status) for f in result.lock_findings or ()}
        self.assertEqual(installed["juniper-service-core"], (None, "MISSING"))
        self.assertEqual(locked["juniper-service-core"], ("0.7.2", LOCK_OK))
        self.assertEqual(locked["juniper-cascor"], ("0.9.0", LOCK_OK))
        self.assertEqual(installed["juniper-observability"], ("0.4.2", STATUS_OK))
        self.assertEqual(installed["juniper-cascor"], (None, "MISSING"))

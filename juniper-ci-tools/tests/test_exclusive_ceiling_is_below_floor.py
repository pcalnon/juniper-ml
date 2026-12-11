"""A version at an exclusive ceiling is drift, not a satisfied floor.

``util/env_floor_drift_check.parse_floor`` keeps only the ``>=`` number, and
``tests/test_env_floor_drift_check.py`` says an upper bound does not change the
floor. That suite installs ``juniper-cascor-client==0.5.0`` against
``>=0.5.0,<0.6.0`` and never installs ``0.6.0``. The shared checker keeps the
whole specifier and classifies with ``SpecifierSet.contains``. ``ClassifyTest``
and the lock-below test only declare ``>=`` floors (``0.4.0`` against
``>=0.4.1``), so a compare that ignores ``<`` reports ``OK`` for ``0.6.0`` and
leaves those suites green. ``0.4.9`` stays below the floor under that compare,
which is why the too-low cases are here as the control.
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
    classify_floors,
    parse_floors,
)

_PACKAGE = "juniper-cascor-client"
_REQUIREMENT = f"{_PACKAGE}>=0.5.0,<0.6.0"
_SPECIFIER = "<0.6.0,>=0.5.0"
# Inside the range, on the inclusive floor, on the exclusive ceiling, under the floor.
_CASES = (
    ("0.5.0", STATUS_OK),
    ("0.5.9", STATUS_OK),
    ("0.6.0", STATUS_BELOW),
    ("0.4.9", STATUS_BELOW),
)


def _repo(tmp: Path) -> Path:
    (tmp / "pyproject.toml").write_text(
        '[project]\nname = "test-repo"\nversion = "1.0.0"\n'
        f'dependencies = ["{_REQUIREMENT}"]\n',
        encoding="utf-8",
    )
    return tmp


class ExclusiveCeilingTest(unittest.TestCase):
    def test_above_the_ceiling_is_below_floor_and_the_range_is_ok(self):
        with TemporaryDirectory() as raw:
            repo = _repo(Path(raw))
            floors = parse_floors(repo / "pyproject.toml")
            self.assertEqual(str(floors[_PACKAGE]), _SPECIFIER)
            for version, status in _CASES:
                with self.subTest(version=version):
                    finding = classify_floors(floors, {_PACKAGE: version})[0]
                    self.assertEqual(finding.status, status)
                    self.assertEqual(finding.installed, version)
                    self.assertEqual(finding.specifier, _SPECIFIER)
                    result = check_env_drift(repo, installed={_PACKAGE: version})
                    self.assertEqual(result.ok, status == STATUS_OK)
                    if status == STATUS_BELOW:
                        self.assertEqual(len(result.below_floor), 1)
                        self.assertEqual(result.below_floor[0].installed, version)
                    else:
                        self.assertEqual(result.below_floor, ())

    def test_lock_pin_at_the_ceiling_fails_while_the_env_is_inside_the_range(self):
        for version, status in _CASES:
            with self.subTest(version=version):
                with TemporaryDirectory() as raw:
                    repo = _repo(Path(raw))
                    (repo / "requirements.lock").write_text(f"{_PACKAGE}=={version}\n", encoding="utf-8")
                    result = check_env_drift(repo, installed={_PACKAGE: "0.5.0"}, check_lock=True)
                self.assertEqual(len(result.lock_findings), 1)
                locked = result.lock_findings[0]
                self.assertEqual(locked.locked, version)
                self.assertEqual(locked.specifier, _SPECIFIER)
                self.assertEqual(locked.status, LOCK_OK if status == STATUS_OK else LOCK_BELOW)
                # The installed copy is inside the range, so only the pin decides.
                self.assertEqual(result.below_floor, ())
                self.assertEqual(result.ok, status == STATUS_OK)
                if status == STATUS_BELOW:
                    self.assertEqual(result.lock_below[0].locked, version)

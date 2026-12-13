"""Numeric ordering for the shared floor checker's lowest-version pick.

``_version_lt`` is what ``installed_juniper_versions`` uses to keep the lowest
copy of a ``juniper-*`` distribution. ``tests/test_env_drift_check.py`` only
compares same-width components (``0.4.0`` against ``0.4.1`` and ``0.4.2``).
A plain string compare orders those the same way, and it orders ``0.10.0``
*below* ``0.9.0``. The checker would then keep ``0.10.0``, hide a coexisting
``0.9.0``, and report a ``>=0.10.0`` floor OK while the copy that loads is
below it. The same string order treats ``1.0`` as older than ``1.0.0`` and a
final release as older than its pre-release.

The older in-repo checker already pins the multi-digit pair
(``tests/test_env_floor_drift_check.py``). This file pins the shared one.
"""

from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from juniper_ci_tools.env_drift_check import (
    STATUS_BELOW,
    _version_lt,
    check_env_drift,
    installed_juniper_versions,
)


def _make_dist_info(site_dir: Path, name: str, version: str) -> None:
    dist_info = site_dir / f"{name.replace('-', '_')}-{version}.dist-info"
    dist_info.mkdir(parents=True)
    (dist_info / "METADATA").write_text(
        f"Metadata-Version: 2.1\nName: {name}\nVersion: {version}\n",
        encoding="utf-8",
    )


class VersionLtMultiDigitTest(unittest.TestCase):
    def test_different_width_and_prerelease_follow_pep440(self) -> None:
        """A string compare gets each of these pairs backwards or unequal."""
        self.assertTrue(_version_lt("0.9.0", "0.10.0"))
        self.assertFalse(_version_lt("0.10.0", "0.9.0"))
        self.assertFalse(_version_lt("0.10", "0.10.0"))
        self.assertFalse(_version_lt("0.10.0", "0.10"))
        self.assertFalse(_version_lt("1.0", "1.0.0"))
        self.assertFalse(_version_lt("1.0.0", "1.0"))
        self.assertTrue(_version_lt("1.0.0a1", "1.0.0"))
        self.assertFalse(_version_lt("1.0.0", "1.0.0a1"))

    def test_a_coexisting_shorter_minor_is_the_copy_that_is_kept(self) -> None:
        """Either path order: ``0.10.0`` must not mask ``0.9.0``."""
        with TemporaryDirectory() as low, TemporaryDirectory() as high:
            _make_dist_info(Path(low), "juniper-data-client", "0.9.0")
            _make_dist_info(Path(high), "juniper-data-client", "0.10.0")
            low_path, high_path = Path(low), Path(high)
            self.assertEqual(
                installed_juniper_versions(paths=[high_path, low_path]),
                {"juniper-data-client": "0.9.0"},
            )
            self.assertEqual(
                installed_juniper_versions(paths=[low_path, high_path]),
                {"juniper-data-client": "0.9.0"},
            )

    def test_a_floor_at_the_longer_minor_still_sees_the_shorter_one(self) -> None:
        """The above-floor copy is listed first, which is the copy a string compare keeps."""
        with TemporaryDirectory() as repo, TemporaryDirectory() as low, TemporaryDirectory() as high:
            pyproject = Path(repo) / "pyproject.toml"
            pyproject.write_text(
                '[project]\nname = "test-repo"\nversion = "1.0.0"\ndependencies = ["juniper-data-client>=0.10.0"]\n',
                encoding="utf-8",
            )
            _make_dist_info(Path(low), "juniper-data-client", "0.9.0")
            _make_dist_info(Path(high), "juniper-data-client", "0.10.0")
            result = check_env_drift(Path(repo), site_packages=[Path(high), Path(low)])
            self.assertFalse(result.ok)
            self.assertEqual(len(result.below_floor), 1)
            self.assertEqual(result.below_floor[0].installed, "0.9.0")
            self.assertEqual(result.below_floor[0].status, STATUS_BELOW)

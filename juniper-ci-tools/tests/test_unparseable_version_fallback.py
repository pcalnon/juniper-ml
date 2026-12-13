"""An unparseable operand falls back to a string compare on both sides.

``VersionLtTest`` only asserts that ``not-a-version`` is below ``zzz-also-not``.
That one direction stays green if the fallback always returns true, and it never
mixes a PEP 440 version with an unparseable one, so a ``Version`` compared with
a ``str`` (``TypeError``) also stays green. ``InstalledVersionsTest`` only dedups
two real releases (``0.4.0`` and ``0.4.2``). Keeping the parseable copy when the
other is garbage would report ``OK`` for a ``>=1.0`` floor while ``!bad`` is
still installed. ``!bad`` sorts before ``1.0.0`` as a string and is not a version.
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

_PACKAGE = "juniper-data-client"
_RELEASE = "1.0.0"
_GARBAGE = "!bad"


def _make_dist_info(site_dir: Path, version: str) -> None:
    dist_info = site_dir / f"{_PACKAGE.replace('-', '_')}-{version}.dist-info"
    dist_info.mkdir(parents=True)
    (dist_info / "METADATA").write_text(
        f"Metadata-Version: 2.1\nName: {_PACKAGE}\nVersion: {version}\n",
        encoding="utf-8",
    )


def _two_copies(first: str, second: str) -> dict[str, str]:
    with TemporaryDirectory() as raw_a, TemporaryDirectory() as raw_b:
        _make_dist_info(Path(raw_a), first)
        _make_dist_info(Path(raw_b), second)
        return installed_juniper_versions(paths=[Path(raw_a), Path(raw_b)])


class UnparseableOperandTest(unittest.TestCase):
    def test_one_unparseable_operand_compares_both_sides_as_strings(self):
        # '1' < 'n', so the release is the lower string. The reverse is not.
        self.assertTrue(_version_lt(_RELEASE, "not-a-version"))
        self.assertFalse(_version_lt("not-a-version", _RELEASE))
        # '!' < '1', so the garbage is the lower string. The reverse is not.
        self.assertTrue(_version_lt(_GARBAGE, _RELEASE))
        self.assertFalse(_version_lt(_RELEASE, _GARBAGE))
        # The other direction of the pair VersionLtTest already asserts.
        self.assertFalse(_version_lt("zzz-also-not", "not-a-version"))

    def test_keeps_the_string_lower_copy_in_either_path_order(self):
        self.assertEqual(_two_copies(_GARBAGE, _RELEASE), {_PACKAGE: _GARBAGE})
        self.assertEqual(_two_copies(_RELEASE, _GARBAGE), {_PACKAGE: _GARBAGE})

    def test_garbage_that_sorts_first_is_below_floor(self):
        for first, second in ((_GARBAGE, _RELEASE), (_RELEASE, _GARBAGE)):
            with TemporaryDirectory() as raw_repo, TemporaryDirectory() as raw_a, TemporaryDirectory() as raw_b:
                repo = Path(raw_repo)
                (repo / "pyproject.toml").write_text(
                    f'[project]\nname = "test-repo"\nversion = "1.0.0"\ndependencies = ["{_PACKAGE}>={_RELEASE}"]\n',
                    encoding="utf-8",
                )
                _make_dist_info(Path(raw_a), first)
                _make_dist_info(Path(raw_b), second)
                result = check_env_drift(repo, site_packages=[Path(raw_a), Path(raw_b)])
            self.assertFalse(result.ok)
            self.assertEqual(len(result.below_floor), 1)
            self.assertEqual(result.below_floor[0].installed, _GARBAGE)
            self.assertEqual(result.below_floor[0].status, STATUS_BELOW)

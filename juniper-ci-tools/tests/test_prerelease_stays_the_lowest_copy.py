"""A pre-release copy stays the lowest installed version.

``installed_juniper_versions`` keeps the lowest copy so a floor check cannot
read OK while an older copy is also installed. PEP 440 puts ``1.0.0a1`` below
``1.0.0``. A string compare says the opposite (``"1.0.0" < "1.0.0a1"``) in
either path order, so the final release hides the pre-release and a
``>=1.0.0`` floor reads OK.

Same-width pairs (``0.4.0`` below ``0.4.2``) stay green under a string
compare. A shorter minor (``0.9.0`` below ``0.10.0``) catches that compare,
and still misses a numeric-tuple compare that drops the pre-release marker:
``1.0.0a1`` and ``1.0.0`` compare equal, so the first copy seen is kept.
Either path order is what catches that.

A post-release is the other direction. ``1.0.0.post1`` is above ``1.0.0``, so
the final stays the lowest. Preferring whichever string is longer would keep
the post-release and let a ``>=1.0.0.post1`` floor read OK while ``1.0.0`` is
installed.
"""

from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from juniper_ci_tools.env_drift_check import (
    STATUS_BELOW,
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


def _write_pyproject(repo: Path, requirement: str) -> None:
    (repo / "pyproject.toml").write_text(
        "\n".join(
            [
                "[project]",
                'name = "test-repo"',
                'version = "1.0.0"',
                "dependencies = [",
                f'    "{requirement}",',
                "]",
                "",
            ]
        ),
        encoding="utf-8",
    )


class PrereleaseStaysTheLowestCopyTest(unittest.TestCase):
    def test_a_prerelease_stays_lowest_in_either_path_order(self) -> None:
        with TemporaryDirectory() as final_dir, TemporaryDirectory() as pre_dir:
            final, pre = Path(final_dir), Path(pre_dir)
            _make_dist_info(final, "juniper-data-client", "1.0.0")
            _make_dist_info(pre, "juniper-data-client", "1.0.0a1")
            for paths in ((final, pre), (pre, final)):
                found = installed_juniper_versions(paths=list(paths))
                self.assertEqual(found, {"juniper-data-client": "1.0.0a1"})

    def test_a_prerelease_beside_a_final_is_below_the_final_floor(self) -> None:
        with TemporaryDirectory() as repo_dir, TemporaryDirectory() as final_dir, TemporaryDirectory() as pre_dir:
            repo, final, pre = Path(repo_dir), Path(final_dir), Path(pre_dir)
            _write_pyproject(repo, "juniper-data-client>=1.0.0")
            _make_dist_info(final, "juniper-data-client", "1.0.0")
            _make_dist_info(pre, "juniper-data-client", "1.0.0a1")
            # The final is first on the path: a string compare keeps it and reports OK.
            result = check_env_drift(repo, site_packages=[final, pre])
            self.assertFalse(result.ok)
            self.assertEqual(len(result.below_floor), 1)
            self.assertEqual(result.below_floor[0].installed, "1.0.0a1")
            self.assertEqual(result.below_floor[0].status, STATUS_BELOW)

    def test_a_post_release_does_not_become_the_lowest_copy(self) -> None:
        with TemporaryDirectory() as repo_dir, TemporaryDirectory() as final_dir, TemporaryDirectory() as post_dir:
            repo, final, post = Path(repo_dir), Path(final_dir), Path(post_dir)
            _write_pyproject(repo, "juniper-data-client>=1.0.0.post1")
            _make_dist_info(final, "juniper-data-client", "1.0.0")
            _make_dist_info(post, "juniper-data-client", "1.0.0.post1")
            for paths in ((final, post), (post, final)):
                found = installed_juniper_versions(paths=list(paths))
                self.assertEqual(found, {"juniper-data-client": "1.0.0"})
            # The post-release is first: preferring the longer string keeps it and reports OK.
            result = check_env_drift(repo, site_packages=[post, final])
            self.assertFalse(result.ok)
            self.assertEqual(result.below_floor[0].installed, "1.0.0")
            self.assertEqual(result.below_floor[0].status, STATUS_BELOW)


if __name__ == "__main__":
    unittest.main()

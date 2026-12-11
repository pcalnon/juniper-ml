#!/usr/bin/env python3
"""A METADATA description must not decide the installed version.

``_read_name_version`` reads ``Name`` and ``Version`` only until the first blank
line. The lines after that are the description. A real description quotes
``Version:`` and ``Name:`` (a changelog excerpt, a copied header). The existing
suite writes that body as the word ``body``, so deleting the blank-line stop
leaves ``tests/test_env_floor_drift_check.py`` green and lets the description
pick the version the floor is judged against.

Run: python3 -m unittest -v tests/test_env_floor_metadata_header.py
"""

from __future__ import annotations

import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

UTIL_DIR = Path(__file__).resolve().parents[1] / "util"
sys.path.insert(0, str(UTIL_DIR))

import env_floor_drift_check as mod  # noqa: E402

_PYPROJECT = """\
[project]
name = "juniper-thing"
dependencies = ["juniper-data>=0.5.0"]
"""


def _layout(metadata: str) -> "tuple[tempfile.TemporaryDirectory[str], Path, Path]":
    tmp = tempfile.TemporaryDirectory()
    root = Path(tmp.name)
    repo = root / "repo"
    repo.mkdir()
    (repo / "pyproject.toml").write_text(_PYPROJECT, encoding="utf-8")
    site = root / "site-packages"
    dist = site / "juniper_data-0.1.0.dist-info"
    dist.mkdir(parents=True)
    (dist / "METADATA").write_text(metadata, encoding="utf-8")
    return tmp, repo, site


def _check(metadata: str) -> "tuple[int, dict]":
    tmp, repo, site = _layout(metadata)
    try:
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = mod.main(["--repo-root", str(repo), "--site-packages", str(site), "--json"])
        return code, json.loads(buf.getvalue())
    finally:
        tmp.cleanup()


def _finding(payload: dict) -> dict:
    findings = payload["findings"]
    assert len(findings) == 1
    return findings[0]


class MetadataHeaderBoundaryTest(unittest.TestCase):
    """The header's Name and Version are the install. The description is not."""

    def test_a_version_in_the_description_does_not_lift_a_below_floor_copy(self) -> None:
        """Header 0.1.0, description ``Version: 9.0.0``. Still below ``>=0.5.0``, exit 1.

        Reading past the blank line and keeping the last ``Version`` reports 9.0.0
        and exits 0. The existing suite's body has no ``Version:`` line.
        """
        code, payload = _check(
            "Metadata-Version: 2.1\n"
            "Name: juniper-data\n"
            "Version: 0.1.0\n"
            "\n"
            "Later releases\n"
            "Version: 9.0.0\n"
        )
        finding = _finding(payload)
        self.assertEqual(finding["package"], "juniper-data")
        self.assertEqual(finding["installed"], "0.1.0")
        self.assertEqual(finding["status"], mod.STATUS_BELOW)
        self.assertEqual(code, 1)

    def test_a_name_in_the_description_does_not_drop_the_install(self) -> None:
        """Header ``Name: juniper-data``. Description ``Name: requests``. Still BELOW_FLOOR.

        Reading past the blank line and keeping the last ``Name`` drops the dist
        (it no longer starts with ``juniper-``). The floor becomes MISSING, which
        exits 0 without ``--strict``.
        """
        code, payload = _check(
            "Metadata-Version: 2.1\n"
            "Name: juniper-data\n"
            "Version: 0.1.0\n"
            "\n"
            "See also the unrelated project.\n"
            "Name: requests\n"
        )
        finding = _finding(payload)
        self.assertEqual(finding["installed"], "0.1.0")
        self.assertEqual(finding["status"], mod.STATUS_BELOW)
        self.assertEqual(code, 1)
        self.assertEqual(payload["summary"][mod.STATUS_MISSING], 0)

    def test_a_lower_version_in_the_description_does_not_fail_a_copy_that_meets_the_floor(self) -> None:
        """Header 0.9.0 meets ``>=0.5.0``. Description ``Version: 0.1.0`` stays OK, exit 0.

        The same last-``Version`` read that hides a low copy would flag this one.
        """
        code, payload = _check(
            "Metadata-Version: 2.1\n"
            "Name: juniper-data\n"
            "Version: 0.9.0\n"
            "\n"
            "History\n"
            "Version: 0.1.0\n"
        )
        finding = _finding(payload)
        self.assertEqual(finding["installed"], "0.9.0")
        self.assertEqual(finding["status"], mod.STATUS_OK)
        self.assertEqual(code, 0)


if __name__ == "__main__":
    unittest.main()

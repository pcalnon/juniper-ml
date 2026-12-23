#!/usr/bin/env python3
"""
Project:     Juniper
Sub-Project: juniper-ml
Application: tests
Author:      Paul Calnon (authored via Amp)
Version:     0.1.0
License:     MIT License

The hand-kept tables of ``util/ad-hoc/2026-09-22_p04_log_marker_census.py``: EXCLUDED_FILES and CURATED.

The census classifies every anchor juniper-ml's scripts match against cascor's log records, and exits 1 while any
is UNCLASSIFIED (cascor#573's logging arc, roadmap step P0.4(c)). Its two escape hatches are tables a person edits:
EXCLUDED_FILES drops a whole file, CURATED classifies one (path, anchor text) pair. Both carry a reason so the
exclusion is reviewable, and both are keyed by path, so a renamed or deleted consumer leaves a stale entry that
silently matches nothing. These tests pin what the census cannot check about itself: every entry names a tracked
file, gives a reason, and CURATED never assigns UNCLASSIFIED (which would hide an anchor while still failing).

Running the census itself needs a juniper-cascor checkout, which CI does not have, so the classification of the
anchors is not tested here. The orchestrator's O5 shadow tasks use this suite as their coverage target too
(notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md §9.6).
"""

from __future__ import annotations

import importlib.util
import subprocess
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "util" / "ad-hoc" / "2026-09-22_p04_log_marker_census.py"
CLASSES = {"ENVELOPE_SENTINEL", "ENVELOPE_TIMESTAMP", "ENVELOPE_FUNC_LINE", "MESSAGE", "MESSAGE_EXTERNAL", "OTHER"}


def _load():
    spec = importlib.util.spec_from_file_location("p04_log_marker_census", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = mod  # its dataclasses look their module up while the class is built
    spec.loader.exec_module(mod)
    return mod


census = _load()


def _tracked() -> set[str]:
    out = subprocess.run(["git", "ls-files"], cwd=REPO_ROOT, capture_output=True, text=True, check=True).stdout
    return set(out.splitlines())


class TestExcludedFiles(unittest.TestCase):
    def test_every_excluded_file_is_tracked(self):
        missing = sorted(set(census.EXCLUDED_FILES) - _tracked())
        self.assertEqual(missing, [], "EXCLUDED_FILES names files git does not track")

    def test_every_exclusion_gives_a_reason(self):
        empty = sorted(path for path, reason in census.EXCLUDED_FILES.items() if not (isinstance(reason, str) and reason.strip()))
        self.assertEqual(empty, [])


class TestCurated(unittest.TestCase):
    def test_every_curated_path_is_tracked(self):
        missing = sorted({path for path, _ in census.CURATED} - _tracked())
        self.assertEqual(missing, [], "CURATED names files git does not track")

    def test_every_entry_has_a_known_class_and_a_reason(self):
        bad = [(key, value) for key, value in census.CURATED.items() if value[0] not in CLASSES or not value[1].strip()]
        self.assertEqual(bad, [])

    def test_no_curated_file_is_also_excluded(self):
        # An excluded file's anchors are never extracted, so a CURATED entry for it is dead.
        both = sorted({path for path, _ in census.CURATED} & set(census.EXCLUDED_FILES))
        self.assertEqual(both, [])


if __name__ == "__main__":
    unittest.main()

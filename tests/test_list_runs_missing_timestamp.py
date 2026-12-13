"""An impossible run-id date has no ``created_utc``, so ``--older-than`` cannot prune it.

The launcher's name pattern is only digits, ``T``, ``Z``, and four hex characters.
``20260229T000000Z`` matches it and is not a calendar date: 2026 is not a leap
year. ``_parse_run_ts`` returns None, and ``--older-than`` drops a row with no
timestamp, so ``--prune --yes`` leaves that directory. ``20240229T000000Z`` is
29 February 2024, a real timestamp, and is removed. The happy-path suite plants
only valid dates, so a filter that treats a missing timestamp as old enough
stays green there and deletes this directory.
"""

from __future__ import annotations

import importlib.util
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
MODULE_PATH = REPO_ROOT / "util" / "experiments" / "list_runs.py"

spec = importlib.util.spec_from_file_location("list_runs_missing_timestamp", MODULE_PATH)
list_runs = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(list_runs)

LEAP = "20240229T000000Z-aaaa"  # 29 February 2024, a real date, older than one day
IMPOSSIBLE = "20260229T000000Z-bbbb"  # 29 February 2026, not a leap year
FUTURE = "20990101T000000Z-cccc"


def _down(root: Path, run_id: str) -> Path:
    run = root / run_id
    run.mkdir()
    (run / "teardown.json").write_text(json.dumps({"not_stopped": []}))
    return run


class MissingTimestampTest(unittest.TestCase):
    def test_an_impossible_date_is_listed_and_not_pruned_by_age(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            leap = _down(root, LEAP)
            impossible = _down(root, IMPOSSIBLE)
            future = _down(root, FUTURE)

            by_id = {row["run_id"]: row for row in list_runs.scan(root)}
            self.assertEqual(set(by_id), {LEAP, IMPOSSIBLE, FUTURE})
            self.assertEqual(by_id[LEAP]["created_utc"], "2024-02-29T00:00:00+00:00")
            self.assertIsNone(by_id[IMPOSSIBLE]["created_utc"])
            self.assertEqual(by_id[FUTURE]["created_utc"], "2099-01-01T00:00:00+00:00")
            self.assertTrue(all(row["state"] == "down" for row in by_id.values()))

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = list_runs.main(["--run-root", str(root), "--prune", "--older-than", "1", "--yes"])
            self.assertEqual(rc, 0)
            out = buf.getvalue()
            self.assertIn(f"PRUNED: {LEAP} [down]", out)
            self.assertNotIn(IMPOSSIBLE, out)
            self.assertNotIn(FUTURE, out)
            self.assertFalse(leap.exists(), "a real old down run is still pruned")
            self.assertTrue(impossible.exists(), "a missing timestamp is not old enough to prune")
            self.assertTrue(future.exists(), "a down run newer than the cutoff stays")


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Tests for the graders and fitness bars in util/ollama/bench_models.py.

Project:     juniper-ml
Sub-Project: local LLM hosting (Ollama)
Author:      Paul Calnon (authored via Cursor; re-derived in the flood-5 carrier)
Created:     2026-12-18
Related:     notes/JUNIPER_2026-12-15_JUNIPER-ECOSYSTEM_OLLAMA-LOCAL-LLM-INSTALL-AND-INTEGRATION-PLAN.md (§5.3, §5.4)

The benchmark decides whether a local model is fit for one-shot or agentic drafting. These tests pin that
decision at each bar of the plan's §5.4 table, and the mechanical graders at the edges the reference good
and bad answers do not isolate. The model is never contacted: the one test that runs a measurement
replaces bench_models.post. No Ollama process, GPU or network.
"""

import contextlib
import importlib.util
import io
import sys
import tempfile
import unittest
import unittest.mock
import urllib.error
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("bench_models", REPO / "util" / "ollama" / "bench_models.py")
bench = importlib.util.module_from_spec(_spec)
sys.modules["bench_models"] = bench
_spec.loader.exec_module(bench)


def _use(name, args, block_type="tool_use"):
    return {"type": block_type, "name": name, "input": args}


def _passed(n):
    return [{"kind": "task", "passed": True} for _ in range(n)]


def _speed(gen, ctx=8192):
    return {"kind": "speed", "num_ctx": ctx, "gen_tps": gen}


def _agentic_rows(gen=10, ttft=30, validity=0.90, tasks=8):
    return [_speed(gen), *_passed(tasks), {"kind": "agentic", "ttft_s": ttft}, {"kind": "tools", "tool_validity": validity}]


class PlanTests(unittest.TestCase):
    def test_the_bars_and_sizes_are_the_plans(self):
        self.assertEqual(bench.THRESHOLDS, {"one_shot": {"gen_tps": 20.0, "tasks_passed": 8}, "agentic": {"gen_tps": 10.0, "ttft_s": 30.0, "tool_validity": 0.90, "tasks_passed": 8}})
        self.assertEqual(len(bench.TASKS), 12)
        self.assertEqual(len({task["id"] for task in bench.TASKS}), 12)
        self.assertEqual(bench.TOOL_TRIALS, 50)
        self.assertEqual(bench.AGENTIC_TOKENS, 20000)
        self.assertEqual(bench.CONTEXT_SIZES, (8192, 16384, 32768))


class ToolCallTests(unittest.TestCase):
    def test_a_bool_is_not_an_integer_and_the_first_matching_call_decides(self):
        self.assertTrue(bench.tool_call_valid([_use("read_file", {"path": "util/run_tests.py"})], "read_file"))
        self.assertTrue(bench.tool_call_valid([_use("search_code", {"pattern": "TMPDIR", "max_results": 0})], "search_code"))
        self.assertTrue(bench.tool_call_valid([_use("run_tests", {"test_path": "t.py", "verbose": False})], "run_tests"))
        self.assertFalse(bench.tool_call_valid([_use("run_tests", {"test_path": "t.py", "verbose": 1})], "run_tests"))
        self.assertFalse(bench.tool_call_valid([_use("search_code", {"pattern": "x", "max_results": True})], "search_code"))
        self.assertFalse(bench.tool_call_valid([_use("search_code", {"pattern": "x", "max_results": 1.5})], "search_code"))
        self.assertFalse(bench.tool_call_valid([_use("git_log", {"path": "a", "count": "3"})], "git_log"))
        self.assertFalse(bench.tool_call_valid([_use("read_file", {})], "read_file"))
        self.assertFalse(bench.tool_call_valid([_use("read_file", {"path": "a", "extra": 1})], "read_file"))
        self.assertFalse(bench.tool_call_valid([_use("read_file", ["a"])], "read_file"))
        self.assertFalse(bench.tool_call_valid([_use("read_file", {"path": "a"}, block_type="text")], "read_file"))
        self.assertFalse(bench.tool_call_valid([], "read_file"))
        skipped = [{"type": "text", "text": "looking"}, _use("git_log", {"path": "a", "count": 1}), _use("read_file", {"path": "a"})]
        self.assertTrue(bench.tool_call_valid(skipped, "read_file"))
        first_match_wins = skipped[:-1] + [_use("read_file", {"path": 1}), _use("read_file", {"path": "a"})]
        self.assertFalse(bench.tool_call_valid(first_match_wins, "read_file"))

    def test_a_failed_request_counts_against_validity(self):
        sent = []

        def fake_post(path, body, timeout=900.0):
            sent.append(path)
            if len(sent) > 45:
                raise urllib.error.URLError("refused")
            return {"content": []}

        with unittest.mock.patch.object(bench, "post", side_effect=fake_post), unittest.mock.patch.object(bench, "tool_call_valid", return_value=True):
            (row,) = bench.bench_tools("m")
        self.assertEqual(sent, ["/v1/messages"] * 50)
        self.assertEqual((row["trials"], row["valid"], row["errors"], row["tool_validity"]), (50, 45, 5, 0.9))


class FitnessBarTests(unittest.TestCase):
    def test_the_one_shot_bar_passes_at_each_bound_and_misses_just_past_it(self):
        one = bench.judge([_speed(20), *_passed(8)])
        self.assertEqual((one["gen_tps_8k"], one["tasks_passed"], one["one_shot_bar"], one["agentic_bar"]), (20, 8, True, False))
        self.assertFalse(bench.judge([_speed(19.9), *_passed(8)])["one_shot_bar"])
        self.assertFalse(bench.judge([_speed(20), *_passed(7)])["one_shot_bar"])

    def test_the_agentic_bar_passes_at_each_bound_and_misses_just_past_it(self):
        agent = bench.judge(_agentic_rows())
        self.assertEqual((agent["ttft_s"], agent["tool_validity"], agent["agentic_bar"], agent["one_shot_bar"]), (30, 0.90, True, False))
        self.assertFalse(bench.judge(_agentic_rows(ttft=30.1))["agentic_bar"])
        self.assertFalse(bench.judge(_agentic_rows(validity=0.899))["agentic_bar"])
        self.assertFalse(bench.judge(_agentic_rows(gen=9.9))["agentic_bar"])
        self.assertFalse(bench.judge(_agentic_rows(tasks=7))["agentic_bar"])
        self.assertFalse(bench.judge(_agentic_rows()[:-1])["agentic_bar"])
        self.assertFalse(bench.judge([r for r in _agentic_rows() if r["kind"] != "agentic"] + [{"kind": "agentic", "error": "timed out"}])["agentic_bar"])

    def test_only_the_8k_row_counts_and_a_zero_is_not_a_measurement(self):
        wide = bench.judge([_speed(100, 32768), _speed(15), *_passed(8)])
        self.assertEqual(wide["gen_tps_8k"], 15)
        self.assertFalse(wide["one_shot_bar"])
        zero_then_real = bench.judge([_speed(0), _speed(25), *_passed(8)])
        self.assertEqual(zero_then_real["gen_tps_8k"], 25)
        self.assertTrue(zero_then_real["one_shot_bar"])
        larger_only = bench.judge([_speed(50, 16384), *_passed(8)])
        self.assertIsNone(larger_only["gen_tps_8k"])
        self.assertFalse(larger_only["one_shot_bar"])
        counted = bench.judge([_speed(20), *_passed(7), {"kind": "task", "passed": False}, {"kind": "task"}])
        self.assertEqual(counted["tasks_passed"], 7)
        self.assertFalse(counted["one_shot_bar"])


class GraderEdgeTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.scratch = Path(scratch.name)

    def test_reference_answers_pass_and_fail_on_the_side_they_claim(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = bench.self_test(self.scratch)
        self.assertEqual(rc, 0, buf.getvalue())
        self.assertIn("12/12 graders discriminate", buf.getvalue())

    def test_a_commit_message_is_judged_at_its_bounds(self):
        subject = "Wait " + ("x" * 67)
        self.assertEqual(len(subject), 72)
        self.assertTrue(bench.grade_commit_message(subject, self.scratch))
        self.assertFalse(bench.grade_commit_message(subject + "x", self.scratch))
        self.assertTrue(bench.grade_commit_message("Wait ready", self.scratch))
        self.assertFalse(bench.grade_commit_message("Wait now!", self.scratch))
        self.assertFalse(bench.grade_commit_message("Wait for listen.", self.scratch))
        self.assertFalse(bench.grade_commit_message("`Wait for listen.`", self.scratch))
        self.assertFalse(bench.grade_commit_message("Adjust the loop now", self.scratch))
        self.assertFalse(bench.grade_commit_message("Wait for listen\nThen it retries.\nTwice.", self.scratch))
        self.assertTrue(bench.grade_commit_message("Wait for listen\n\nThen it retries.", self.scratch))
        self.assertFalse(bench.grade_commit_message("   ", self.scratch))

    def test_the_failing_test_must_be_named_on_the_first_line(self):
        self.assertTrue(bench.grade_log_summary("test_floor_rejects_prerelease\nThe assertion failed at line 412.", self.scratch))
        self.assertFalse(bench.grade_log_summary("The run failed.\ntest_floor_rejects_prerelease at line 412.", self.scratch))
        self.assertFalse(bench.grade_log_summary("test_floor_rejects_prerelease\nThe assertion failed.", self.scratch))
        self.assertFalse(bench.grade_log_summary("   \n", self.scratch))

    def test_a_docstring_needs_forty_characters_the_word_window_and_the_real_behavior(self):
        def documented(doc, returned="[sum(values[i - window + 1:i + 1]) / window for i in range(window - 1, len(values))]"):
            return f'def moving_average(values, window):\n    """{doc}"""\n    if window <= 0:\n        raise ValueError(\'window must be positive\')\n    return {returned}\n'

        long_enough = ("x" * 33) + " window"
        self.assertEqual(len(long_enough), 40)
        self.assertTrue(bench.grade_docstring(documented(long_enough), self.scratch))
        self.assertFalse(bench.grade_docstring(documented(long_enough[1:]), self.scratch))
        self.assertFalse(bench.grade_docstring(documented("x" * 40), self.scratch))
        self.assertFalse(bench.grade_docstring(documented("averages over the window, and what it returns", "[]"), self.scratch))
        self.assertFalse(bench.grade_docstring('def other():\n    """averages over the window, long enough to pass."""\n    return 1\n', self.scratch))
        self.assertFalse(bench.grade_docstring("def moving_average(:\n", self.scratch))

    def test_unused_imports_must_be_exactly_the_two_that_load_uses(self):
        extra = "import json\nimport os\nfrom pathlib import Path\n\n\ndef load(path):\n    os.getcwd()\n    return json.loads(Path(path).read_text())\n"
        unused_path = "import json\nfrom pathlib import Path\n\n\ndef load(path):\n    return json.loads(open(path).read())\n"
        wrong = "import json\nfrom pathlib import Path\n\n\ndef load(path):\n    Path(path)\n    return json.loads('[]')\n"
        self.assertFalse(bench.grade_unused_imports(extra, self.scratch))
        self.assertFalse(bench.grade_unused_imports(unused_path, self.scratch))
        self.assertFalse(bench.grade_unused_imports(wrong, self.scratch))
        self.assertFalse(bench.grade_unused_imports("def load(\n", self.scratch))

    def test_a_rename_that_leaves_fetch_or_drops_the_behavior_fails(self):
        leftover = "def fetch_one(url):\n    return url.upper()\n\n\ndef fetch_all(urls):\n    return [fetch_one(u) for u in urls]\n\n\nresult = fetch_all(['a', 'b'])\nfetch = fetch_one\n"
        quiet = "def fetch_one(url):\n    return url\n\n\ndef fetch_all(urls):\n    return [fetch_one(u) for u in urls]\n\n\nresult = fetch_all(['a', 'b'])\n"
        self.assertFalse(bench.grade_rename(leftover, self.scratch))
        self.assertFalse(bench.grade_rename(quiet, self.scratch))
        self.assertFalse(bench.grade_rename("def fetch_one(\n", self.scratch))

    def test_written_tests_must_pass_the_real_function_and_may_import_clamp(self):
        task = next(item for item in bench.TASKS if item["id"] == "write_tests")
        self.assertTrue(bench.grade_written_tests("from clamp_mod import clamp\n" + task["good"], self.scratch))
        misses = task["good"].replace("self.assertEqual(clamp(5, 0, 10), 5)", "self.assertEqual(clamp(5, 0, 10), 99)")
        self.assertFalse(bench.grade_written_tests(misses, self.scratch))


class MeasurementHelperTests(unittest.TestCase):
    def test_tokens_per_second_rounds_to_a_tenth_and_zero_is_missing(self):
        self.assertEqual(bench.tps(10, 500_000_000), 20.0)
        self.assertEqual(bench.tps(1, 3_000_000_000), 0.3)
        self.assertIsNone(bench.tps(0, 1_000_000_000))
        self.assertIsNone(bench.tps(5, 0))

    def test_the_longest_fenced_block_is_the_code(self):
        short = "```python\nshort\n```"
        long = "```py\n" + ("line\n" * 5) + "```"
        self.assertEqual(bench.extract_code(short + "\n" + long), "line\n" * 5)
        self.assertEqual(bench.extract_code(long + "\n" + short), "line\n" * 5)
        self.assertEqual(bench.extract_code("no fence here"), "no fence here")

    def test_filler_is_cut_at_three_and_a_half_characters_per_token(self):
        self.assertEqual(len(bench.filler_text(0)), 0)
        self.assertEqual(len(bench.filler_text(10)), 35)
        self.assertEqual(len(bench.filler_text(1000)), 3500)

    def test_thinking_is_off_only_for_a_model_that_thinks(self):
        with unittest.mock.patch.object(bench, "THINKING", {"qwen3:8b"}):
            self.assertEqual(bench.thinking_off("qwen3:8b"), {"think": False})
            self.assertEqual(bench.thinking_off("qwen2.5-coder:7b"), {})


if __name__ == "__main__":
    unittest.main()

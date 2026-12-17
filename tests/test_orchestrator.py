#!/usr/bin/env python3
"""Tests for util/orchestrator/: config validation, the five-dimension triage, the state database and the CLI.

Project:     juniper-ml
Sub-Project: orchestrator
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-17
Related:     notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md (§4, §7, §9 row O1)

Triage decides which model does a task, so each tier rule is tested on both sides of its threshold, and each
hard exclusion from a wording that names it and a near miss that does not. Every exclusion rule must have a
sample here, so a rule added without one fails. The CLI tests take in row 1's real handoff and its committed hand
decomposition and check the routing the plan's §8 predicts. Stdlib plus PyYAML; no model, GPU or network.
"""

import contextlib
import copy
import io
import json
import shutil
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "util"))
from orchestrator import cli, config, db  # noqa: E402
from orchestrator import triage as tri  # noqa: E402

ROW1_HANDOFF = REPO / "prompts" / "thread-handoff_automated-prompts" / "HANDOFF_2026-12-14_lmu-followups-residue-ml2967-ml2968-harcot36-landed-ml2763-next.md"
ROW1_TASKS = REPO / "conf" / "orchestrator" / "decompositions" / "2026-12-14_lmu-followups-ml2763.yaml"
CFG = config.load()


def scores(**kw):
    base = dict.fromkeys(config.DIMENSIONS, 0)
    base.update(kw)
    return base


class TierRuleTests(unittest.TestCase):
    def tier(self, check=True, category=None, **kw):
        return tri.choose_tier(scores(**kw), check, category, CFG)[0]

    def test_t0_needs_every_score_at_most_1_and_total_at_most_3(self):
        self.assertEqual(self.tier(size=1, complexity=1, creativity=1), "T0")
        self.assertEqual(self.tier(size=1, complexity=1, creativity=1, difficulty=1), "T1")  # total 4
        self.assertEqual(self.tier(size=2), "T1")  # total 2, but one score is 2

    def test_t1_needs_total_at_most_5_and_criticality_at_most_1(self):
        self.assertEqual(self.tier(size=2, complexity=2, criticality=1), "T1")
        self.assertEqual(self.tier(size=2, complexity=2, criticality=1, creativity=1), "T2")  # total 6
        self.assertEqual(self.tier(size=1, criticality=2), "T2")

    def test_no_mechanical_check_means_no_local_tier(self):
        self.assertEqual(self.tier(check=False), "T2")
        self.assertEqual(self.tier(check=False, size=2, complexity=2, criticality=1), "T2")

    def test_t3_for_criticality_3_or_difficulty_2_with_complexity_3(self):
        self.assertEqual(self.tier(criticality=3), "T3")  # a mechanical check does not make it local
        self.assertEqual(self.tier(difficulty=2, complexity=3), "T3")
        self.assertEqual(self.tier(difficulty=2, complexity=2, criticality=2), "T2")
        self.assertEqual(self.tier(check=False, difficulty=1, complexity=3), "T2")
        self.assertEqual(self.tier(difficulty=1, complexity=3), "T1")  # §4.2: T1 limits total and criticality only

    def test_t4_for_difficulty_or_creativity_3_or_a_t4_category_and_it_beats_t3(self):
        self.assertEqual(self.tier(difficulty=3), "T4")
        self.assertEqual(self.tier(creativity=3), "T4")
        self.assertEqual(self.tier(category="root-cause"), "T4")
        self.assertEqual(self.tier(category="docs"), "T0")
        self.assertEqual(self.tier(criticality=3, difficulty=3), "T4")

    def test_effort_follows_the_highest_score_clamped_to_the_tier(self):
        cases = [("T2", scores(size=1), "medium"), ("T2", scores(size=2), "high"), ("T2", scores(size=3), "high"), ("T3", scores(criticality=1), "max"), ("T4", scores(size=1), "high"), ("T4", scores(creativity=2), "high"), ("T4", scores(creativity=3), "max"), ("T0", scores(size=1), None)]
        for tier, s, effort in cases:
            with self.subTest(tier=tier, s=s):
                self.assertEqual(tri.choose_effort(tier, s, CFG)[0], effort)


# One wording per hard-exclusion rule, keyed by its reason; a rule without a sample fails the coverage test.
TOPIC_SAMPLES = {
    "commit signing": "Fix the gpg signing helper",
    "release or publish": "Draft the release notes",
    "push, merge or history rewrite": "Rebase the branch onto main",
    "branch protection or required checks": "Explain the required status checks",
    "secrets": "Rotate the api key",
    "CI workflows": "Edit the workflow file",
    "orphan reaper or worker kill": "Explain the orphan predicate",
    "training epoch pair": "Change max_epochs",
    "deployment or production data": "Fix the deployment script",
    "process signaling": "Make the stop path killpg the group",
    "data contract": "Add a key to the npz artifact",
    "security": "Patch the security hole in the parser",
}
PATH_SAMPLES = {
    ".github/workflows/*": ".github/workflows/ci.yml",
    ".env*": ".env.secrets",
    "*.env": "conf/local.env",
    ".sops.yaml": ".sops.yaml",
    "pyproject.toml": "pyproject.toml",
    "*/pyproject.toml": "juniper-doc-tools/pyproject.toml",
    "util/release_train/*": "util/release_train/detect.py",
    "util/open_signed_pr.py": "util/open_signed_pr.py",
    "util/configure_commit_signing.py": "util/configure_commit_signing.py",
    "util/reap_pytest_orphans.bash": "util/reap_pytest_orphans.bash",
    "util/juniper_chop_all.bash": "util/juniper_chop_all.bash",
    "util/experiment_stack.bash": "util/experiment_stack.bash",
    "util/isolated_stack.bash": "util/isolated_stack.bash",
    "tests/process_cleanup.py": "tests/process_cleanup.py",
}


class ScoreTests(unittest.TestCase):
    def score(self, title, **task):
        return tri.score({"title": title, **task}, CFG)

    def test_every_hard_exclusion_rule_has_a_sample_and_forces_criticality_3(self):
        self.assertEqual(set(TOPIC_SAMPLES), {r for r, _ in tri.local_triage.EXCLUDED_TOPICS + tri.CRITICAL_TOPICS})
        self.assertEqual(set(PATH_SAMPLES), {p for _, p in tri.local_triage.EXCLUDED_PATHS + tri.CRITICAL_PATHS})
        for reason, text in TOPIC_SAMPLES.items():
            with self.subTest(reason=reason):
                s, _, excluded, _ = self.score(text, files=["notes/x.md"])
                self.assertEqual(s["criticality"], 3)
                self.assertIn(f"hard exclusion: {reason} (description)", excluded)
        for pattern, path in PATH_SAMPLES.items():
            with self.subTest(pattern=pattern):
                s, _, excluded, _ = self.score("Tidy the file", files=[f"./{path}"])
                self.assertEqual(s["criticality"], 3)
                self.assertTrue(any(e.endswith(f"({path})") for e in excluded))

    def test_near_misses_stay_below_criticality_3(self):
        for text in ("Summarize the skill study results", "Rename the killer_feature flag", "Add a docstring to the design helper", "Explain the signal-to-noise numbers", "Write a commit message for this pushd fix"):
            with self.subTest(text=text):
                s, _, excluded, _ = self.score(text, files=["util/run_tests.py"])
                self.assertEqual((s["criticality"], excluded), (1, []))

    def test_criticality_from_path_class_takes_the_highest_file(self):
        cases = [(["notes/plan.md"], 0), (["util/ad-hoc/probe.py"], 0), (["util/run_tests.py"], 1), (["juniper-service-core/tests/test_app.py"], 1), (["juniper-service-core/juniper_service_core/app.py"], 2), (["notes/plan.md", "juniper-service-core/juniper_service_core/app.py"], 2), ([], 2)]
        for files, expected in cases:
            with self.subTest(files=files):
                self.assertEqual(self.score("Tidy it", files=files)[0]["criticality"], expected)

    def test_size_boundaries(self):
        cases = [({"files": ["a.py"]}, 1), ({"files": ["a.py", "b.py"]}, 2), ({"files": [f"{i}.py" for i in range(5)]}, 2), ({"files": [f"{i}.py" for i in range(6)]}, 3), ({"files": ["a.py"], "repos": ["juniper-ml", "juniper-data"]}, 3), ({"files": ["a.py"], "repos": ["juniper-ml", "juniper-ml"]}, 1), ({}, 2)]
        for task, expected in cases:
            with self.subTest(task=task):
                self.assertEqual(self.score("Fix the parser", **task)[0]["size"], expected)
        self.assertEqual(self.score("Add a docstring to parse_env", files=["a.py"])[0]["size"], 0)

    def test_documentation_caps_complexity_but_code_does_not(self):
        self.assertEqual(self.score("Document the teardown protocol", files=["docs/REFERENCE.md", "CHANGELOG.md"])[0]["complexity"], 1)
        self.assertEqual(self.score("Document the teardown protocol", files=["docs/REFERENCE.md", "util/stack.py"])[0]["complexity"], 3)

    def test_disagreeing_difficulty_signals_take_the_higher_and_flag_a_probe(self):
        s, _, _, ambiguous = self.score("Fix the typo the flaky test reveals", files=["a.py"])
        self.assertEqual((s["difficulty"], ambiguous), (2, True))
        s, _, _, ambiguous = self.score("Fix the typo", files=["a.py"])
        self.assertEqual((s["difficulty"], ambiguous), (0, False))

    def test_a_raise_only_raises(self):
        s, reasons, _, _ = self.score("Fix the parser", files=["a.py"], raises={"difficulty": {"score": 2, "reason": "cause unknown"}})
        self.assertEqual(s["difficulty"], 2)
        self.assertIn("raised from 1 to 2: cause unknown", reasons["difficulty"])
        s, reasons, _, _ = self.score("Fix the flaky parser", files=["a.py"], raises={"difficulty": {"score": 0, "reason": "looks easy"}})
        self.assertEqual(s["difficulty"], 2)
        self.assertTrue(reasons["difficulty"][-1].startswith("raise to 0 ignored"))


class RouteTests(unittest.TestCase):
    TASK = {"title": "Fix the spelling in the notes", "files": ["notes/a.md"], "category": "docs", "check": "markdownlint"}

    def test_an_uncertified_local_tier_runs_in_shadow_behind_the_shadow_route(self):
        r = tri.triage(self.TASK, CFG)
        self.assertEqual((r["tier"], r["route_tier"], r["shadow_tier"], r["mode"], r["model"]), ("T0", "T2", "T0", "shadow", "opus"))
        self.assertEqual(r["effort"], "medium")
        r = tri.triage({**self.TASK, "files": ["notes/a.md", "notes/b.md"]}, CFG)
        self.assertEqual((r["tier"], r["shadow_tier"], r["effort"]), ("T1", "T1", "high"))  # size 2: not T0, and T2 works at high

    def test_a_certified_pair_runs_live_and_only_for_its_category(self):
        cfg = copy.deepcopy(CFG)
        cfg["tiers"]["certified"] = [{"tier": "T0", "category": "docs"}]
        r = tri.triage(self.TASK, cfg)
        self.assertEqual((r["route_tier"], r["shadow_tier"], r["mode"], r["effort"]), ("T0", None, "live", None))
        self.assertEqual(tri.triage({**self.TASK, "category": "unit-tests"}, cfg)["mode"], "shadow")

    def test_an_arc_lead_is_never_below_t2_and_t4_decomposes_creative_arcs(self):
        r = tri.triage_arc({"title": "Add a docstring to parse_env", "files": ["util/a.py"], "check": "flake8"}, CFG)
        self.assertEqual((r["tier"], r["lead_tier"], r["decomposer_tier"]), ("T0", "T2", "T2"))
        r = tri.triage_arc({"title": "Choose the architecture of the scheduler", "files": ["util/a.py"]}, CFG)
        self.assertEqual((r["lead_tier"], r["decomposer_tier"]), ("T4", "T4"))


class ConfigTests(unittest.TestCase):
    def mutate(self, name, change):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        shutil.copytree(config.DEFAULT_DIR, tmp.name, dirs_exist_ok=True)
        path = Path(tmp.name) / name
        data = yaml.safe_load(path.read_text())
        change(data)
        path.write_text(yaml.safe_dump(data))
        return tmp.name

    def test_invalid_values_stop_the_load_and_the_cli_with_exit_2(self):
        cases = [
            ("tiers.yaml", lambda d: d["tiers"]["T1"].update(executor="cloud", efforts=["high"]), "tiers.T1.executor"),
            ("tiers.yaml", lambda d: d.update(shadow_route="T0"), "shadow_route"),
            ("tiers.yaml", lambda d: d["certified"].append({"tier": "T3", "category": "docs"}), "certified[0].tier"),
            ("triage.yaml", lambda d: d["effort_by_max_score"].update({2: "max", 3: "high"}), "effort_by_max_score"),
            ("triage.yaml", lambda d: d["tiers"]["T0"].update(max_total=6), "tiers.T0.max_total"),
            ("gates.yaml", lambda d: d["certification"].update(min_gate_passes=11), "certification.min_gate_passes"),
            ("gates.yaml", lambda d: d["coverage"].update(changed_lines_floor_percent=0), "changed_lines_floor_percent"),
        ]
        for name, change, key in cases:
            with self.subTest(key=key):
                directory = self.mutate(name, change)
                with self.assertRaisesRegex(config.ConfigError, key.replace("[", r"\[").replace("]", r"\]")):
                    config.load(directory)
                err = io.StringIO()
                with contextlib.redirect_stderr(err), tempfile.TemporaryDirectory() as d:
                    self.assertEqual(cli.main(["--db", f"{d}/s.db", "--config-dir", directory, "status"]), 2)
                self.assertIn(key.split("[")[0], err.getvalue())


class DatabaseTests(unittest.TestCase):
    def test_wal_migrations_are_idempotent_and_a_newer_schema_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "state" / "s.db"
            conn = db.connect(path)
            self.assertEqual(conn.execute("PRAGMA journal_mode").fetchone()[0], "wal")
            self.assertEqual(conn.execute("PRAGMA user_version").fetchone()[0], len(db.MIGRATIONS))
            arc = db.add_arc(conn, "a", "A", "text")
            db.add_task(conn, arc, "first")
            with self.assertRaisesRegex(ValueError, r"unknown task\(s\) \[2\]"):
                db.add_task(conn, arc, "second", depends_on=[2])
            conn.close()
            conn = db.connect(path)
            self.assertEqual(len(db.tasks(conn, arc)), 1)
            conn.execute("PRAGMA user_version = 99")
            conn.close()
            with self.assertRaises(db.SchemaError):
                db.connect(path)
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(cli.main(["--db", str(path), "status"]), 2)


class CliTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.db = str(self.dir / "s.db")

    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = cli.main(["--db", self.db, *argv])
        return code, out.getvalue(), err.getvalue()

    def take_in_row1(self):
        self.assertEqual(self.run_cli("arc", "add", str(ROW1_HANDOFF), "--slug", "row1", "--repo", "juniper-ml")[0], 0)
        self.assertEqual(self.run_cli("arc", "decompose", "row1", "--file", str(ROW1_TASKS))[0], 0)
        self.assertEqual(self.run_cli("task", "triage", "row1")[0], 0)
        code, out, _ = self.run_cli("status", "--arc", "row1", "--json")
        self.assertEqual(code, 0)
        return json.loads(out)["arcs"][0]

    def test_row1_is_taken_in_decomposed_and_every_task_triaged_with_reasons(self):
        arc = self.take_in_row1()
        self.assertIn(arc["triage"]["lead_tier"], ("T3", "T4"))
        self.assertEqual(len(arc["tasks"]), len(yaml.safe_load(ROW1_TASKS.read_text())["tasks"]))
        for task in arc["tasks"]:
            with self.subTest(task=task["title"]):
                self.assertEqual(task["state"], "triaged")
                self.assertTrue(all(task["triage"]["reasons"][k] for k in list(config.DIMENSIONS) + ["tier"]))
        by_title = {t["title"]: t for t in arc["tasks"]}
        teardown = by_title["Teardown signals the verified leader's process group"]["triage"]
        self.assertEqual(teardown["route_tier"], "T3")
        self.assertIn("hard exclusion: AGENTS.md hazard: services launched under nohup (util/experiment_stack.bash)", teardown["hard_exclusions"])
        self.assertEqual(by_title["Teardown signals the verified leader's process group"]["after"], [1, 2, 3])
        self.assertEqual(by_title["Settle the case of a recorded leader that is gone while its group lives"]["triage"]["route_tier"], "T4")
        shadowed = [t["title"] for t in arc["tasks"] if t["triage"]["shadow_tier"]]
        self.assertEqual(shadowed, ["Document the teardown change"])
        self.assertTrue(all(t["triage"]["hard_exclusions"] for t in arc["tasks"] if t["title"] != "Document the teardown change"))

    def test_triage_runs_once_per_task_unless_all_is_asked(self):
        self.take_in_row1()
        self.assertIn("0 task(s) triaged", self.run_cli("task", "triage", "row1")[1])
        self.assertIn("9 task(s) triaged", self.run_cli("task", "triage", "row1", "--all")[1])
        self.assertEqual(sqlite3.connect(self.db).execute("SELECT COUNT(*) FROM triages").fetchone()[0], 18)
        self.assertEqual(self.run_cli("arc", "decompose", "row1", "--file", str(ROW1_TASKS))[0], 2)

    def test_task_add_records_raises_and_dependencies(self):
        self.take_in_row1()
        code, _, _ = self.run_cli("task", "add", "row1", "--title", "Fix the parser", "--file", "util/a.py", "--raise", "difficulty=2:cause unknown", "--after", "9")
        self.assertEqual(code, 0)
        self.run_cli("task", "triage", "row1")
        task = json.loads(self.run_cli("status", "--arc", "row1", "--json")[1])["arcs"][0]["tasks"][-1]
        self.assertEqual((task["seq"], task["after"], task["triage"]["scores"]["difficulty"]), (10, [9], 2))

    def test_bad_input_exits_2(self):
        self.assertEqual(self.run_cli("status", "--arc", "missing")[0], 2)
        self.run_cli("arc", "add", str(ROW1_HANDOFF), "--slug", "row1")
        self.assertEqual(self.run_cli("arc", "add", str(ROW1_HANDOFF), "--slug", "row1")[0], 2)
        self.assertEqual(self.run_cli("task", "add", "row1", "--title", "x", "--raise", "difficulty=two")[0], 2)
        self.assertEqual(self.run_cli("task", "add", "row1", "--title", "x", "--raise", "difficulty=4:too hard")[0], 2)
        self.assertEqual(self.run_cli("task", "add", "row1", "--title", "x", "--after", "3")[0], 2)
        bad = {
            "forward": {"tasks": [{"title": "a", "after": [2]}, {"title": "b"}]},
            "unknown key": {"tasks": [{"title": "a", "owner": "me"}]},
            "bad raise": {"tasks": [{"title": "a", "raises": {"difficulty": {"score": 4, "reason": "x"}}}]},
            "empty": {"tasks": []},
        }
        for name, data in bad.items():
            with self.subTest(name=name):
                path = self.dir / f"{name}.yaml"
                path.write_text(yaml.safe_dump(data))
                self.assertEqual(self.run_cli("arc", "decompose", "row1", "--file", str(path))[0], 2)


if __name__ == "__main__":
    unittest.main()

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

import argparse
import contextlib
import copy
import datetime
import io
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest
import unittest.mock
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "util"))
sys.path.insert(0, str(REPO / "tests"))
from orchestrator import cli, cloud_dispatch, config, context_pack, db, gates, handoff, local_attempt, probe, sandbox  # noqa: E402
from orchestrator import triage as tri  # noqa: E402
from orchestrator import watchdog, worker  # noqa: E402
from redacted_env import RedactedEnv  # noqa: E402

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
        self.assertEqual(self.tier(difficulty=1, complexity=3), "T2")  # §11 question 8: T1 needs complexity at most 2

    def test_t1_needs_complexity_at_most_2(self):
        self.assertEqual(self.tier(complexity=2, difficulty=1), "T1")
        self.assertEqual(self.tier(complexity=3), "T2")  # total 3, criticality 0: only complexity keeps it off T1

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
        cfg["tiers"]["certified"] = [{"tier": "T0", "category": "docs", "model": "m7", "since": "2026-12-23"}]
        r = tri.triage(self.TASK, cfg)
        self.assertEqual((r["route_tier"], r["shadow_tier"], r["mode"], r["model"], r["effort"]), ("T0", None, "live", "m7", None))  # not T0's alias
        self.assertEqual(tri.triage({**self.TASK, "category": "unit-tests"}, cfg)["mode"], "shadow")
        two = {**self.TASK, "files": ["notes/a.md", "notes/b.md"]}  # T1: a T0 certification does not reach up
        self.assertEqual(tri.triage(two, cfg)["mode"], "shadow")
        cfg["tiers"]["certified"] = [{"tier": "T1", "category": "docs", "model": "m7", "since": "2026-12-23"}]
        r = tri.triage(self.TASK, cfg)  # a T1 certification covers the category's T0 tasks, run at T1 as its evidence was
        self.assertEqual((r["tier"], r["route_tier"], r["mode"], r["model"]), ("T0", "T1", "live", "m7"))
        self.assertEqual(tri.triage(two, cfg)["mode"], "live")

    def test_a_names_line_certification_runs_live_only_a_task_that_names_its_one_line(self):
        cfg = copy.deepcopy(CFG)
        cfg["tiers"]["certified"] = [{"tier": "T0", "category": "docs", "model": "m7", "since": "2026-12-25", "requires": ["names-line"]}]
        named = "Fix it.\n\nThe one line to change is line 12 of notes/a.md, which reads exactly:\n\n  - teh entry\n\nCopy that whole line."
        r = tri.triage({**self.TASK, "description": named}, cfg)
        self.assertEqual((r["mode"], r["model"]), ("live", "m7"))
        self.assertEqual(tri.named_line({**self.TASK, "description": named}), ("notes/a.md", 12, "  - teh entry"))
        for description in (
            "Fix the spelling on line 12 of notes/a.md.",  # a number without the quoted line
            named.replace("notes/a.md", "notes/b.md"),  # a line in a file the task does not name
            named + "\nAnd line 14 of notes/a.md, which reads exactly:\n\n  - adn more\n",  # two lines
        ):
            r = tri.triage({**self.TASK, "description": description}, cfg)
            self.assertEqual((r["route_tier"], r["shadow_tier"], r["mode"]), ("T2", "T0", "shadow"), description)
            self.assertIn("T0 is certified for category docs with m7, but its description does not name its one line", " ".join(r["reasons"]["tier"]))

    def test_three_failures_in_the_last_ten_live_attempts_lose_the_certification(self):
        cfg = copy.deepcopy(CFG)
        cfg["tiers"]["certified"] = [{"tier": "T0", "category": "docs", "model": "m7", "since": "2026-12-23"}]
        asked = []

        def record(verdicts):
            return lambda model, category, since: asked.append((model, category, since)) or verdicts

        kept = tri.triage(self.TASK, cfg, record([True] * 8 + [False] * 2 + [False] * 5))  # the older 5 are outside the window
        self.assertEqual(kept["mode"], "live")
        self.assertEqual(asked, [("m7", "docs", "2026-12-23")])
        lost = tri.triage(self.TASK, cfg, record([False, True, True, False, True, True, True, True, True, False]))
        self.assertEqual((lost["route_tier"], lost["shadow_tier"], lost["mode"], lost["model"]), ("T2", "T0", "shadow", "opus"))
        self.assertIn("de-certified for category docs: m7 failed 3 of its last 10 live attempts", " ".join(lost["reasons"]["tier"]))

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
            ("tiers.yaml", lambda d: d.update(certified=[{"tier": "T3", "category": "docs", "model": "m", "since": "2026-12-23"}]), "certified[0].tier"),
            ("tiers.yaml", lambda d: d.update(certified=[{"tier": "T1", "category": "docs"}]), "certified[0]"),  # a certification names its model
            ("tiers.yaml", lambda d: d.update(certified=[{"tier": "T1", "category": "docs", "model": "m", "since": datetime.date(2026, 12, 23)}]), "certified[0].since"),  # YAML's unquoted date
            ("tiers.yaml", lambda d: d.update(certified=[{"tier": "T1", "category": "docs", "model": m, "since": "2026-12-23"} for m in ("m", "n")]), "certified: must certify each"),
            ("tiers.yaml", lambda d: d.update(certified=[{"tier": "T1", "category": "docs", "model": "m", "since": "2026-12-23", "requires": ["names-file"]}]), "certified[0].requires"),
            ("triage.yaml", lambda d: d["effort_by_max_score"].update({2: "max", 3: "high"}), "effort_by_max_score"),
            ("triage.yaml", lambda d: d["tiers"]["T0"].update(max_total=6), "tiers.T0.max_total"),
            ("triage.yaml", lambda d: d["tiers"]["T1"].pop("max_complexity"), "tiers.T1"),
            ("gates.yaml", lambda d: d["certification"].update(min_gate_passes=11), "certification.min_gate_passes"),
            ("gates.yaml", lambda d: d["coverage"].update(changed_lines_floor_percent=0), "changed_lines_floor_percent"),
            ("gates.yaml", lambda d: d["cloud"].update(max_running_sessions=0), "cloud.max_running_sessions"),
            ("gates.yaml", lambda d: d["cloud"].update(keep_anthropic_api_key="no"), "cloud.keep_anthropic_api_key"),
            ("gates.yaml", lambda d: d["cloud"].update(launch_settle_seconds=-1), "cloud.launch_settle_seconds"),
            ("services.yaml", lambda d: d["worker"].pop("max_leases"), "services.yaml: worker"),
            ("services.yaml", lambda d: d["worker"].update(lease_seconds=59), "worker.lease_seconds"),
            ("services.yaml", lambda d: d["watchdog"].update(heartbeat_stale_seconds=30), "watchdog.heartbeat_stale_seconds"),
            ("services.yaml", lambda d: d["watchdog"].update(min_free_disk_gib=0), "watchdog.min_free_disk_gib"),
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

    def test_a_version_1_database_gains_attempts_and_keeps_its_rows(self):
        """An O1 database is version 1. Opening it must apply only the O2 migration and keep the arc and task."""
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "s.db"
            conn = sqlite3.connect(path)
            conn.executescript(db.MIGRATIONS[0])
            conn.execute("PRAGMA user_version = 1")
            conn.execute("INSERT INTO arcs (slug, title, description, created_at) VALUES ('a', 'A', 'text', '2026-12-18T00:00:00Z')")
            conn.execute("INSERT INTO tasks (arc_id, seq, title, created_at) VALUES (1, 1, 'first', '2026-12-18T00:00:00Z')")
            conn.commit()
            conn.close()
            conn = db.connect(path)
            self.assertEqual(conn.execute("PRAGMA user_version").fetchone()[0], len(db.MIGRATIONS))
            self.assertEqual(conn.execute("SELECT gates FROM tasks WHERE seq = 1").fetchone()[0], "{}")
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM attempts").fetchone()[0], 0)
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM probes").fetchone()[0], 0)
            arc_row = conn.execute("SELECT slug, title FROM arcs").fetchone()
            self.assertEqual((arc_row["slug"], arc_row["title"]), ("a", "A"))
            self.assertEqual(db.tasks(conn, 1)[0]["title"], "first")
            conn.close()
            conn = db.connect(path)
            self.assertEqual(db.tasks(conn, 1)[0]["title"], "first")
            conn.close()

    def test_processes_that_open_an_unmigrated_database_together_migrate_it_once(self):
        """The deploy starts the worker and the watchdog at once. Both saw version 3 and ran migration 4, and one died on "table queue already exists"."""
        with tempfile.TemporaryDirectory() as d:
            path, go = Path(d) / "s.db", Path(d) / "go"
            code = f"import sys, time\nsys.path.insert(0, {str(REPO / 'util')!r})\nfrom orchestrator import db\nwhile not __import__('os').path.exists({str(go)!r}):\n    time.sleep(0.001)\ndb.connect({str(path)!r}).close()\n"
            procs = [subprocess.Popen([sys.executable, "-c", code], stderr=subprocess.PIPE, text=True) for _ in range(8)]
            time.sleep(1)  # every process is importing or polling before the start signal
            go.touch()
            errors = [p.communicate(timeout=60)[1] for p in procs]
            self.assertEqual([p.returncode for p in procs], [0] * 8, "\n".join(e for e in errors if e))
            conn = sqlite3.connect(path)
            self.assertEqual(conn.execute("PRAGMA user_version").fetchone()[0], len(db.MIGRATIONS))
            conn.close()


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

    def test_an_arcs_target_decides_where_its_jobs_run(self):
        """Plan §9.9: the orchestrator's own checkout was the only repository it worked on."""
        home, _ = make_repo(self.dir / "Juniper", "juniper-ml")
        other, other_base = make_repo(self.dir / "Juniper", "juniper-other")
        handoff_file = self.dir / "HANDOFF_x.md"
        handoff_file.write_text("# X\n\nbody\n")
        with unittest.mock.patch.object(cli, "REPO", home):
            self.assertEqual(self.run_cli("arc", "add", str(handoff_file), "--slug", "missing", "--target", "juniper-gone")[0], 2)
            self.assertEqual(self.run_cli("arc", "add", str(handoff_file), "--slug", "dots", "--target", "../juniper-other")[0], 2)
            self.assertEqual(self.run_cli("arc", "add", str(handoff_file), "--slug", "x", "--target", "juniper-other")[0], 0)
            self.assertEqual(self.run_cli("task", "add", "x", "--title", "Document the new entry", "--file", "notes.md", "--category", "docs", "--check", "grep -q 'new entry' notes.md")[0], 0)
            self.assertEqual(self.run_cli("task", "triage", "x")[0], 0)
            self.assertEqual(self.run_cli("queue", "add", "x", "1", "--kind", "attempt", "--model", "m", "--base", "HEAD")[0], 0)
        conn = sqlite3.connect(self.db)
        self.addCleanup(conn.close)
        self.assertEqual(conn.execute("SELECT slug, target FROM arcs").fetchall(), [("x", "juniper-other")])
        self.assertEqual(conn.execute("SELECT repo, base_sha FROM queue").fetchall(), [(str(other), other_base)])  # not home's

    def test_a_source_handoff_outside_the_checkout_is_stored_absolute(self):
        """2026-12-20: a handoff under the primary checkout's tmp/, taken in by a relative path, was resolved
        against the dispatching worktree, and the session was told its source was missing."""
        rel = ROW1_HANDOFF.relative_to(REPO)
        outside = self.dir / "HANDOFF_x.md"
        outside.write_text("# X\n\nbody\n")
        cwd = os.getcwd()
        try:
            os.chdir(REPO)
            self.assertEqual(self.run_cli("arc", "add", str(rel), "--slug", "in-repo")[0], 0)
            os.chdir(self.dir)
            self.assertEqual(self.run_cli("arc", "add", outside.name, "--slug", "outside")[0], 0)
        finally:
            os.chdir(cwd)
        conn = sqlite3.connect(self.db)
        self.addCleanup(conn.close)
        paths = dict(conn.execute("SELECT slug, source_path FROM arcs").fetchall())
        self.assertEqual(paths, {"in-repo": str(rel), "outside": str(outside.resolve())})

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
            "judged by an earlier task": {"tasks": [{"title": "a", "check": "true"}, {"title": "b", "judged_by": 1}]},
            "judged by a task without a check": {"tasks": [{"title": "a", "judged_by": 2}, {"title": "b"}]},
        }
        for name, data in bad.items():
            with self.subTest(name=name):
                path = self.dir / f"{name}.yaml"
                path.write_text(yaml.safe_dump(data))
                self.assertEqual(self.run_cli("arc", "decompose", "row1", "--file", str(path))[0], 2)


# ---------------------------------------------------------------------------------------------------------------------
# Phase O2: sandboxes, context packs, edit blocks, the gate runner, local attempts and the probe.
# ---------------------------------------------------------------------------------------------------------------------

GIT_ENV = RedactedEnv(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
MODULE = "def half(n):\n    return n // 2\n"
FIXED = "def half(n):\n    return n / 2\n"
TEST = "import unittest\nfrom mod import half\n\n\nclass T(unittest.TestCase):\n    def test_half(self):\n        self.assertEqual(half(3), 1.5)\n"


def git(cwd, *args):
    return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, check=True, env=GIT_ENV).stdout


PARENT_AGENTS = "# P\n\n## Cross-Project Conventions\n\nNever write under the system temp dir.\n\n### Sub\n\nstill part\n\n## Data Contract\n\nnot a hazard\n"
ML_AGENTS = "# M\n\n## Hazards (resident — do not relocate)\n\n- The reaper kills live runs.\n\n## Conventions\n\n- Line length 512.\n\n### Script placement (mandatory)\n\nutil/ad-hoc.\n\n### Temporary files: `tmp/`, never `/tmp` (mandatory)\n\nUse tmp/.\n\n---\n"  # tmp-path-literal: allow -- the heading context_pack.HAZARDS searches for


def write_agents(juniper: Path) -> None:
    """Fixture AGENTS.md files holding every hazard section context_pack.HAZARDS names for juniper-ml."""
    (juniper / "juniper-ml").mkdir(parents=True, exist_ok=True)
    (juniper / "AGENTS.md").write_text(PARENT_AGENTS)
    (juniper / "juniper-ml" / "AGENTS.md").write_text(ML_AGENTS)


def make_repo(root: Path, name: str = "proj") -> tuple[Path, str]:
    """A scratch repository: a buggy module, a docs file, one commit."""
    repo = root / name
    repo.mkdir(parents=True, exist_ok=True)  # write_agents may have made it, holding AGENTS.md
    git(repo, "init", "-q", "-b", "main")
    for key, value in (("user.email", "test@example.invalid"), ("user.name", "t"), ("commit.gpgsign", "false")):
        git(repo, "config", key, value)
    (repo / "mod.py").write_text(MODULE)
    (repo / "notes.md").write_text("# Notes\n\n- old entry\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "base")
    git(repo, "remote", "add", "origin", "https://example.invalid/proj.git")
    return repo, git(repo, "rev-parse", "HEAD").strip()


def stand_in_tools(root: Path, hook_exit: int = 0, rewrite: str | None = None) -> dict:
    """pre-commit stand-in: exits hook_exit, and appends `rewrite` to every file it is given when set."""
    script = root / f"fake_pre_commit_{hook_exit}_{len(rewrite or '')}.py"  # one file per behavior: a shared one is overwritten
    script.write_text("import sys\n" f"rewrite = {rewrite!r}\n" "files = sys.argv[sys.argv.index('--files') + 1:]\n" "for f in files:\n" "    if rewrite:\n" "        open(f, 'a').write(rewrite)\n" f"sys.exit({hook_exit})\n")
    return {"pre_commit": [sys.executable, str(script)], "python": sys.executable, "diff_cover": ["false"]}


class EditBlockTests(unittest.TestCase):
    def test_blocks_parse_and_numbered_search_lines_are_stripped(self):
        reply = "```\nFILE: notes.md\n<<<<<<< SEARCH\n3: - old entry\n=======\n- old entry\n- new entry\n>>>>>>> REPLACE\n```\nNOTE: x\n"
        self.assertEqual(local_attempt.parse_edits(reply), [{"file": "notes.md", "search": "- old entry\n", "replace": "- old entry\n- new entry\n"}])

    def test_a_block_missing_its_end_is_malformed_not_merged(self):
        # probe 1's qwen3:8b reply, reduced: the first block never closes, so a non-greedy match would carry the
        # second block's markers into the first block's replacement.
        reply = "FILE: a.md\n<<<<<<< SEARCH\nx\n=======\ny\nFILE: b.md\n<<<<<<< SEARCH\nz\n=======\nw\n>>>>>>> REPLACE\n"
        with self.assertRaisesRegex(local_attempt.AttemptError, "missing its end"):
            local_attempt.parse_edits(reply)
        with self.assertRaisesRegex(local_attempt.AttemptError, "no edit blocks"):
            local_attempt.parse_edits("Here is the updated file:\n- new entry\n")

    def test_edits_apply_all_or_none_and_only_once_matching_in_scope(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "a.md").write_text("one\ntwo\ntwo\n")
            ok = {"file": "a.md", "search": "one\n", "replace": "ONE\n"}
            bad = [
                ({"file": "a.md", "search": "two\n", "replace": "x\n"}, "found 2 times"),
                ({"file": "a.md", "search": "nine\n", "replace": "x\n"}, "found 0 times"),
                ({"file": "b.md", "search": "one\n", "replace": "x\n"}, "not one of the task's files"),
                ({"file": "a.md", "search": "", "replace": "x\n"}, "exists"),
            ]
            for edit, message in bad:
                with self.subTest(message=message):
                    with self.assertRaisesRegex(local_attempt.AttemptError, message):
                        local_attempt.apply_edits(root, [ok, edit], ["a.md", "c.md"])
                    self.assertEqual((root / "a.md").read_text(), "one\ntwo\ntwo\n")
            self.assertEqual(local_attempt.apply_edits(root, [ok, {"file": "c.md", "search": "", "replace": "new\n"}], ["a.md", "c.md"]), ["a.md", "c.md"])
            self.assertEqual(((root / "a.md").read_text(), (root / "c.md").read_text()), ("ONE\ntwo\ntwo\n", "new\n"))

    def test_two_edits_to_one_file_compose_or_the_file_stays(self):
        """The second block must see the first block's result. Writes happen only after every block is valid."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "a.md").write_text("one\ntwo\n")
            composed = [{"file": "a.md", "search": "one\n", "replace": "ONE\n"}, {"file": "a.md", "search": "ONE\ntwo\n", "replace": "ONE\nTWO\n"}]
            self.assertEqual(local_attempt.apply_edits(root, composed, ["a.md"]), ["a.md"])
            self.assertEqual((root / "a.md").read_text(), "ONE\nTWO\n")
            (root / "a.md").write_text("one\ntwo\n")
            # The second search only existed before the first block. It must not be applied to the original text.
            missed = [{"file": "a.md", "search": "one\n", "replace": "ONE\n"}, {"file": "a.md", "search": "one\n", "replace": "x\n"}]
            with self.assertRaisesRegex(local_attempt.AttemptError, "found 0 times"):
                local_attempt.apply_edits(root, missed, ["a.md"])
            self.assertEqual((root / "a.md").read_text(), "one\ntwo\n")
            self.assertEqual(local_attempt.apply_edits(root, [{"file": "docs/new.md", "search": "", "replace": "body\n"}], ["docs/new.md"]), ["docs/new.md"])
            self.assertEqual((root / "docs" / "new.md").read_text(), "body\n")

    def test_a_search_the_file_lacks_applies_as_a_unique_fragment_or_wrapped_sentence(self):
        """Plan §9.7's replay: a one-line SEARCH that is part of one line, or (Markdown only) a sentence the file wraps, applies
        when it matches exactly once; anything ambiguous, short, multi-line or outside those rules stays malformed."""
        doc = "# T\n\n| **P0.3** Volume census | open since 2026-09-02 |\n\nThe reconciliation ran at 09:14 UTC and\n  found seven stale rows in the table.\n- The census holds forty entries today.\n- The census holds forty entries today.\n"
        sentence = "ran at 09:14 UTC and found seven stale rows"
        cases = [
            ("a.md", "Volume census | open since 2026-09-02\n", "Volume census | closed 2026-12-24\n", "fragment", doc.replace("open since 2026-09-02", "closed 2026-12-24")),
            ("a.md", sentence + "\n", "ran at 10:02 UTC and found six stale rows\n", "wrapped", doc.replace("ran at 09:14 UTC and\n  found seven", "ran at 10:02 UTC and found six")),
            ("a.md", "holds forty entries today\n", "holds forty-one entries\n", None, None),  # matches twice
            ("a.md", "Volume census\n", "Size census\n", None, None),  # under 20 characters
            ("a.md", "Volume census | open since 2026-09-02\n", "x\ny\n", None, None),  # a REPLACE of two lines
            ("a.py", sentence + "\n", "ran later\n", None, None),  # wrapped rule is Markdown only
            ("a.md", "stale rows in the table. - The census holds\n", "x\n", None, None),  # runs into a list item
        ]
        for rel, search, replace, rule, want in cases:
            with self.subTest(rel=rel, search=search):
                with tempfile.TemporaryDirectory() as d:
                    (Path(d) / rel).write_text(doc)
                    edit = {"file": rel, "search": search, "replace": replace}
                    if rule is None:
                        with self.assertRaisesRegex(local_attempt.AttemptError, "found 0 times"):
                            local_attempt.apply_edits(Path(d), [edit], [rel])
                        self.assertEqual((Path(d) / rel).read_text(), doc)
                    else:
                        local_attempt.apply_edits(Path(d), [edit], [rel])
                        self.assertEqual(((Path(d) / rel).read_text(), edit["match"]), (want, rule))
        # A sentence wrapped in two places, over two lines in one and three in the other, is ambiguous.
        twice = "Alpha beta gamma\ndelta epsilon zeta.\n\nAlpha beta\ngamma delta\nepsilon zeta.\n"
        self.assertIsNone(local_attempt.loose_match(twice, "beta gamma delta epsilon\n", "x\n", "b.md"))
        self.assertEqual(local_attempt.loose_match(twice.split("\n\n")[1], "beta gamma delta epsilon\n", "B G D E\n", "b.md"), ("wrapped", "Alpha B G D E zeta.\n"))

    def test_line_numbers_are_stripped_only_from_a_fully_numbered_search(self):
        numbered = "FILE: a.md\r\n<<<<<<< SEARCH\r\n1: one\r\n2: two\r\n=======\r\nboth\r\n>>>>>>> REPLACE\r\n"
        self.assertEqual(local_attempt.parse_edits(numbered), [{"file": "a.md", "search": "one\ntwo\n", "replace": "both\n"}])
        mixed = "FILE: a.md\n<<<<<<< SEARCH\n1: one\nplain\n=======\nx\n>>>>>>> REPLACE\n"
        self.assertEqual(local_attempt.parse_edits(mixed)[0]["search"], "1: one\nplain\n")
        self.assertEqual(local_attempt.parse_edits("FILE: `a.md`\n<<<<<<< SEARCH\none\n=======\nTWO\n>>>>>>> REPLACE\n")[0]["file"], "a.md")

    def test_excerpt_line_numbers_never_reach_the_file_through_a_replace(self):
        """Shadow round 3's attempt 182: a numbered SEARCH was stripped and its numbered REPLACE was written as is."""
        block = "FILE: a.md\n<<<<<<< SEARCH\n{s}=======\n{r}>>>>>>> REPLACE\n"
        both = local_attempt.parse_edits(block.format(s="942: one\n943: two\n", r="942: one\n943: TWO\n"))
        self.assertEqual((both[0]["search"], both[0]["replace"]), ("one\ntwo\n", "one\nTWO\n"))
        refused = [
            ("942: one\n943: two\n", "942: one\nTWO\n"),  # some REPLACE lines numbered after a numbered SEARCH
            ("one\ntwo\n", "942: one\n943: TWO\n"),  # a fully numbered REPLACE after a plain SEARCH
        ]
        for search, replace in refused:
            with self.subTest(replace=replace):
                with self.assertRaisesRegex(local_attempt.AttemptError, r"REPLACE lines start with an excerpt's line number \(`942:`\)"):
                    local_attempt.parse_edits(block.format(s=search, r=replace))
        # A plain SEARCH keeps a REPLACE whose content only partly looks numbered, such as a YAML mapping.
        kept = local_attempt.parse_edits(block.format(s="codes:\n", r="codes:\n  8: eight\n"))
        self.assertEqual(kept[0]["replace"], "codes:\n  8: eight\n")


class GateTests(unittest.TestCase):
    """The gate runner against known-good and known-bad diffs, with a stand-in pre-commit (CI has none)."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.repo, self.base = make_repo(self.root)
        self.tools = stand_in_tools(self.root)

    def run_gates(self, task, tools=None):
        return gates.run_gates(self.repo, self.base, task, CFG, gates.plain_runner, tools or self.tools)

    def test_a_good_docs_change_passes_and_an_empty_change_fails(self):
        self.assertFalse(self.run_gates({"check": "true"})["passed"])
        (self.repo / "notes.md").write_text("# Notes\n\n- old entry\n- new entry\n")
        result = self.run_gates({"check": "grep -q 'new entry' notes.md"})
        self.assertTrue(result["passed"], result)
        self.assertEqual({k: v["status"] for k, v in result["gates"].items()}, {"scope": "skip", "P3": "pass", "P4": "pass", "P5": "skip", "P6": "skip", "P7": "skip"})
        self.assertEqual(result["changed"], ["notes.md"])

    def test_bad_changes_fail_the_gate_that_owns_them(self):
        cases = [
            ("a hook fails", {"check": "true"}, stand_in_tools(self.root, hook_exit=1), "P3"),
            ("a hook rewrites a file", {"check": "true"}, stand_in_tools(self.root, rewrite="\n"), "P3"),
            ("conflict markers", {"check": "true", "marker": True}, None, "P3"),
            ("the check fails", {"check": "grep -q 'absent' notes.md"}, None, "P4"),
            ("no check and no tests", {}, None, "P4"),
            ("an integration command fails", {"check": "true", "gates": {"integration": ["false"]}}, None, "P7"),
        ]
        for name, task, tools, gate in cases:
            with self.subTest(name=name):
                git(self.repo, "reset", "-q", "--hard", self.base)
                text = "<<<<<<< SEARCH\n- new\n" if task.pop("marker", False) else "- new entry\n"
                (self.repo / "notes.md").write_text("# Notes\n\n" + text)
                result = self.run_gates(task, tools)
                self.assertFalse(result["passed"])
                self.assertEqual([k for k, v in result["gates"].items() if v["status"] == "fail"], [gate], result["gates"])

    def test_scope_fails_a_task_file_left_unchanged(self):
        """§9.5's two passes changed docs/REFERENCE.md and left CHANGELOG.md, the task's other file, alone."""
        (self.repo / "notes.md").write_text("# Notes\n\n- old entry\n- new entry\n")
        task = {"check": "true", "files": ["notes.md", "mod.py"]}
        result = self.run_gates(task)
        self.assertFalse(result["passed"])
        self.assertEqual([k for k, v in result["gates"].items() if v["status"] == "fail"], ["scope"], result["gates"])
        self.assertIn("left 1 of the task's 2 file(s) unchanged: mod.py", result["gates"]["scope"]["reason"])
        optional = self.run_gates({**task, "gates": {"optional_files": ["mod.py"]}})
        self.assertEqual((optional["passed"], optional["gates"]["scope"]["status"]), (True, "pass"), optional["gates"])
        # §9.6's attempt 137: an edit to a file the task only reads passed every gate. It fails scope now, alone.
        (self.repo / "mod.py").write_text(MODULE + "# a comment the task did not ask for\n")
        read_only = self.run_gates({**task, "gates": {"optional_files": ["mod.py"]}, "files": ["notes.md", "mod.py"]})
        self.assertEqual(read_only["gates"]["scope"]["status"], "fail", read_only["gates"])
        self.assertIn("changed 1 file(s) the task only reads: mod.py", read_only["gates"]["scope"]["reason"])
        self.assertNotIn("unchanged", read_only["gates"]["scope"]["reason"])
        (self.repo / "mod.py").write_text(MODULE)
        (self.repo / "docs").mkdir()
        (self.repo / "docs" / "new.md").write_text("# New\n")
        under = self.run_gates({"check": "true", "files": ["notes.md", "docs/"]})
        self.assertEqual(under["gates"]["scope"]["status"], "pass", under["gates"])
        absent = self.run_gates({"check": "true", "files": ["notes.md", "doc/"]})  # a prefix, not a directory
        self.assertEqual(absent["gates"]["scope"]["status"], "fail", absent["gates"])
        with self.assertRaisesRegex(ValueError, "gates.optional_files must be a list"):
            gates.check_spec({"optional_files": "mod.py"}, "task")

    def test_scope_with_three_required_files_and_a_read_only_directory(self):
        """Each required file is judged on its own: two of three changed is a fail naming the third."""
        task = {"check": "true", "files": ["notes.md", "CHANGES.md", "docs/", "ref/"], "gates": {"optional_files": ["ref/"]}}
        (self.repo / "notes.md").write_text("# Notes\n\n- old entry\n- new entry\n")
        (self.repo / "CHANGES.md").write_text("# Changes\n")
        partial = self.run_gates(task)
        self.assertEqual(partial["gates"]["scope"]["reason"], "the attempt left 1 of the task's 3 file(s) unchanged: docs/; the task needs a change to each")
        (self.repo / "docs").mkdir()
        (self.repo / "docs" / "a.md").write_text("# A\n")
        whole = self.run_gates(task)
        self.assertEqual((whole["passed"], whole["gates"]["scope"]["status"]), (True, "pass"), whole["gates"])
        self.assertIn("none of the 1 it only reads", whole["gates"]["scope"]["reason"])
        (self.repo / "CHANGES.md").unlink()
        (self.repo / "ref").mkdir()
        (self.repo / "ref" / "x.md").write_text("# X\n")
        both = self.run_gates(task)["gates"]["scope"]["reason"]  # a missing file and a read-only edit, both named
        self.assertIn("unchanged: CHANGES.md", both)
        self.assertIn("only reads: ref/x.md", both)
        only_reads = self.run_gates({"check": "true", "files": ["ref/"], "gates": {"optional_files": ["ref/"]}})
        self.assertEqual(only_reads["gates"]["scope"]["status"], "fail")  # no required file is no exemption

    def test_p5_needs_coverage_targets_when_python_changes(self):
        (self.repo / "mod.py").write_text(FIXED)
        result = self.run_gates({"check": "true"})
        self.assertEqual(result["gates"]["P5"]["status"], "fail")
        self.assertIn("no coverage targets", result["gates"]["P5"]["reason"])

    def test_p6_wants_a_test_that_fails_on_the_base_code(self):
        regression = {"check": "true", "gates": {"regression": f"{sys.executable} -m unittest -q test_mod"}}
        (self.repo / "mod.py").write_text(FIXED)
        (self.repo / "test_mod.py").write_text(TEST)
        result = self.run_gates(regression)
        self.assertEqual(result["gates"]["P6"]["status"], "pass", result["gates"]["P6"])
        self.assertEqual((self.repo / "mod.py").read_text(), FIXED)  # the base check put the attempt back
        # The same test with the code unfixed passes nowhere; a test that passes on the base proves nothing.
        for name, module, test in (("fails on the attempt", MODULE, TEST), ("passes on the base", FIXED, TEST.replace("1.5", "half(3)"))):
            with self.subTest(name=name):
                git(self.repo, "reset", "-q", "--hard", self.base)
                (self.repo / "mod.py").write_text(module + "# touched\n")
                (self.repo / "test_mod.py").write_text(test)
                self.assertEqual(self.run_gates(regression)["gates"]["P6"]["status"], "fail")
        git(self.repo, "reset", "-q", "--hard", self.base)
        (self.repo / "test_mod.py").write_text(TEST)
        self.assertIn("both a code change and a test change", self.run_gates(regression)["gates"]["P6"]["reason"])

    def test_p6_needs_a_test_file_and_puts_the_attempt_back(self):
        """Dropping the both-sides check would certify a code-only edit whose regression already fails on the base."""
        fixed_code = f"{sys.executable} -c \"import pathlib,sys; sys.exit(0 if 'return n / 2' in pathlib.Path('mod.py').read_text() else 1)\""
        git(self.repo, "reset", "-q", "--hard", self.base)
        (self.repo / "mod.py").write_text(FIXED)
        code_only = self.run_gates({"check": "true", "gates": {"regression": fixed_code}})
        self.assertEqual(code_only["gates"]["P6"]["status"], "fail")
        self.assertIn("both a code change and a test change", code_only["gates"]["P6"]["reason"])
        self.assertEqual((self.repo / "mod.py").read_text(), FIXED)

        git(self.repo, "reset", "-q", "--hard", self.base)
        (self.repo / "mod.py").unlink()
        (self.repo / "test_gone.py").write_text("print('gone')\n")
        deleted = f"{sys.executable} -c \"import pathlib,sys; sys.exit(0 if not pathlib.Path('mod.py').exists() else 1)\""
        gone = self.run_gates({"check": "true", "gates": {"regression": deleted}})
        self.assertEqual(gone["gates"]["P6"]["status"], "pass", gone["gates"]["P6"])
        self.assertFalse((self.repo / "mod.py").exists())  # the base check checked it out; the attempt had deleted it

        git(self.repo, "reset", "-q", "--hard", self.base)
        (self.repo / "helper.py").write_text("created-by-attempt\n")
        (self.repo / "test_helper.py").write_text("print('helper')\n")
        created = f"{sys.executable} -c \"import pathlib,sys; p=pathlib.Path('helper.py'); sys.exit(0 if p.is_file() and p.read_text().strip()=='created-by-attempt' else 1)\""
        new_file = self.run_gates({"check": "true", "gates": {"regression": created}})
        self.assertEqual(new_file["gates"]["P6"]["status"], "pass", new_file["gates"]["P6"])
        self.assertEqual((self.repo / "helper.py").read_text(), "created-by-attempt\n")

        # pkg/tests/check.py is a test only because it lives under tests/, not because of its name.
        git(self.repo, "reset", "-q", "--hard", self.base)
        (self.repo / "pkg").mkdir()
        (self.repo / "pkg" / "mod.py").write_text(MODULE)
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "pkg")
        base = git(self.repo, "rev-parse", "HEAD").strip()
        (self.repo / "pkg" / "mod.py").write_text(FIXED)
        (self.repo / "pkg" / "tests").mkdir()
        (self.repo / "pkg" / "tests" / "check.py").write_text("print('check')\n")
        half = f"{sys.executable} -c \"import pathlib,sys; sys.exit(0 if 'return n / 2' in pathlib.Path('pkg/mod.py').read_text() else 1)\""
        classified = gates.run_gates(self.repo, base, {"check": "true", "gates": {"regression": half}}, CFG, gates.plain_runner, self.tools)
        self.assertEqual(classified["gates"]["P6"]["status"], "pass", classified["gates"]["P6"])
        self.assertEqual((self.repo / "pkg" / "mod.py").read_text(), FIXED)

    def test_p5_stops_when_the_coverage_command_fails(self):
        (self.repo / "mod.py").write_text(FIXED)
        result = self.run_gates({"check": "true", "gates": {"coverage": ["test_mod_missing"]}})
        self.assertEqual(result["gates"]["P5"]["status"], "fail")
        self.assertIn("coverage run failed", result["gates"]["P5"]["reason"])
        self.assertEqual(result["gates"]["P5"]["log"].count("$ "), 1, result["gates"]["P5"]["log"])
        self.assertNotIn("$ false", result["gates"]["P5"]["log"])

    def test_one_passing_command_does_not_carry_a_failing_one(self):
        """P4 and P7 require every command. The last success must not hide an earlier failure, or the reverse."""
        (self.repo / "notes.md").write_text("# Notes\n\n- old entry\n- new entry\n")
        cases = [
            ("check passes, tests fail", {"check": "true", "gates": {"tests": ["false"]}}, "P4"),
            ("check fails, tests pass", {"check": "false", "gates": {"tests": ["true"]}}, "P4"),
            ("integration fails, then passes", {"check": "true", "gates": {"integration": ["false", "true"]}}, "P7"),
            ("integration passes, then fails", {"check": "true", "gates": {"integration": ["true", "false"]}}, "P7"),
        ]
        for name, task, gate in cases:
            with self.subTest(name=name):
                result = self.run_gates(task)
                self.assertEqual([k for k, v in result["gates"].items() if v["status"] == "fail"], [gate], result["gates"])
                self.assertGreaterEqual(result["gates"][gate]["log"].count("$ "), 2, result["gates"][gate]["log"])
        both = self.run_gates({"check": "true", "gates": {"tests": ["true"], "integration": ["true"]}})
        self.assertEqual([k for k, v in both["gates"].items() if v["status"] == "fail"], [], both)

    def test_p5_does_not_call_diff_cover_when_the_xml_step_fails(self):
        calls = []

        def runner(checkout, argv, timeout):
            calls.append(list(argv))
            if "xml" in argv:
                return subprocess.CompletedProcess(argv, 2, "", "xml failed")
            return subprocess.CompletedProcess(argv, 0, "", "")

        (self.repo / "mod.py").write_text(FIXED)
        result = gates.run_gates(self.repo, self.base, {"check": "true", "gates": {"coverage": ["test_mod"]}}, CFG, runner, self.tools)
        self.assertEqual(result["gates"]["P5"]["status"], "fail")
        self.assertIn("coverage run failed", result["gates"]["P5"]["reason"])
        self.assertIn("xml failed", result["gates"]["P5"]["log"])
        self.assertNotIn("fail-under", result["gates"]["P5"]["log"])
        self.assertFalse(any(argv and argv[0] == "false" for argv in calls), calls)

    def test_p6_reverts_a_code_file_whose_name_starts_with_test(self):
        """`testing.py` is production code. `mod_test.py` is the test side because of its suffix."""
        git(self.repo, "reset", "-q", "--hard", self.base)
        (self.repo / "testing.py").write_text(MODULE)
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "add testing module")
        base = git(self.repo, "rev-parse", "HEAD").strip()
        (self.repo / "testing.py").write_text(FIXED)
        (self.repo / "mod_test.py").write_text("print('covered')\n")
        command = f"{sys.executable} -c \"import pathlib,sys; sys.exit(0 if 'return n / 2' in pathlib.Path('testing.py').read_text() else 1)\""
        result = gates.run_gates(self.repo, base, {"check": "true", "gates": {"regression": command}}, CFG, gates.plain_runner, self.tools)
        self.assertEqual(result["gates"]["P6"]["status"], "pass", result["gates"]["P6"])
        self.assertEqual((self.repo / "testing.py").read_text(), FIXED)

    def test_p6_puts_the_attempt_back_when_the_base_check_raises(self):
        (self.repo / "mod.py").write_text(FIXED)
        (self.repo / "test_mod.py").write_text(TEST)
        seen = {"n": 0}

        def runner(checkout, argv, timeout):
            if argv and argv[0] == "sh" and any("unittest" in str(part) for part in argv):
                seen["n"] += 1
                if seen["n"] >= 2:
                    raise RuntimeError("base check died")
                return subprocess.CompletedProcess(argv, 0, "", "")
            return gates.plain_runner(checkout, argv, timeout)

        task = {"check": "true", "gates": {"regression": f"{sys.executable} -m unittest -q test_mod"}}
        with self.assertRaisesRegex(RuntimeError, "base check died"):
            gates.run_gates(self.repo, self.base, task, CFG, runner, self.tools)
        self.assertEqual(seen["n"], 2)
        self.assertEqual((self.repo / "mod.py").read_text(), FIXED)

    def test_a_timed_out_command_fails_the_gate(self):
        (self.repo / "notes.md").write_text("# Notes\n\n- old entry\n- new entry\n")
        result = self.run_gates({"check": f"{sys.executable} -c 'import time; time.sleep(3)'", "gates": {"timeout_seconds": 1}})
        self.assertEqual(result["gates"]["P4"]["status"], "fail", result["gates"].get("P4"))
        self.assertIn("exit 124", result["gates"]["P4"]["log"])
        self.assertIn("timed out", result["gates"]["P4"]["log"])

    def test_gate_specs_are_validated(self):
        for spec in ({"tests": "pytest"}, {"regression": ""}, {"timeout_seconds": 0}, {"timeout_seconds": True}, {"owner": "me"}, []):
            with self.subTest(spec=spec), self.assertRaises(ValueError):
                gates.check_spec(spec, "t")

    @unittest.skipUnless((gates.RUNNER_DIR / "bin" / "diff-cover").exists(), "the sandbox runner's environment (diff-cover) is installed only on yamaguchi")
    def test_p5_with_real_diff_cover_on_both_sides_of_the_floor(self):
        (self.repo / "mod.py").write_text(FIXED)
        (self.repo / "test_mod.py").write_text(TEST)
        covered = self.run_gates({"check": "true", "gates": {"coverage": ["test_mod"]}}, {**gates.default_tools(), "pre_commit": self.tools["pre_commit"]})
        self.assertEqual(covered["gates"]["P5"]["status"], "pass", covered["gates"]["P5"])
        (self.repo / "mod.py").write_text(FIXED + "\n\ndef untested(n):\n    return n\n")
        uncovered = self.run_gates({"check": "true", "gates": {"coverage": ["test_mod"]}}, {**gates.default_tools(), "pre_commit": self.tools["pre_commit"]})
        self.assertEqual(uncovered["gates"]["P5"]["status"], "fail", uncovered["gates"]["P5"])


def bwrap_works() -> bool:
    if not shutil.which("bwrap"):
        return False
    probe_ = subprocess.run(["bwrap", "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc", "--unshare-all", "--", "true"], capture_output=True)
    return probe_.returncode == 0


class SandboxTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.repo, self.base = make_repo(self.root)
        self.boxes = self.root / "worktrees"

    def test_a_sandbox_locks_its_own_pushes_and_leaves_the_repository_alone(self):
        box = sandbox.create(self.repo, "t8 docs", self.base, self.boxes)
        self.assertTrue(box.name.startswith("sandbox--proj--t8-docs--"))
        self.assertEqual(sandbox.verify(box, self.boxes), [])
        self.assertEqual(git(box, "rev-parse", "HEAD").strip(), self.base)
        self.assertEqual(git(box, "config", "remote.origin.pushurl").strip(), "DISABLED")
        self.assertEqual(subprocess.run(["git", "-C", str(self.repo), "config", "remote.origin.pushurl"], capture_output=True, env=GIT_ENV).returncode, 1)
        git(box, "config", "--unset", "remote.origin.pushurl")
        self.assertIn("push URL is unset", sandbox.verify(box, self.boxes)[0])
        sandbox.remove(box, self.boxes)
        self.assertFalse(box.exists())

    def test_verify_rejects_a_push_url_that_is_not_exactly_disabled(self):
        """Git pushes to every push URL. DISABLED plus a real URL still publishes the sandbox."""
        box = sandbox.create(self.repo, "t", self.base, self.boxes)
        real = "https://example.invalid/proj.git"
        git(box, "remote", "set-url", "--push", "origin", real)
        self.assertEqual(git(box, "config", "--get-all", "remote.origin.pushurl").split(), [real])
        self.assertTrue(sandbox.verify(box, self.boxes))
        git(box, "remote", "set-url", "--push", "origin", "DISABLED")
        self.assertEqual(sandbox.verify(box, self.boxes), [])
        git(box, "remote", "set-url", "--push", "--add", "origin", real)
        self.assertEqual(git(box, "config", "--get-all", "remote.origin.pushurl").split(), ["DISABLED", real])
        self.assertTrue(sandbox.verify(box, self.boxes))
        primary = subprocess.run(["git", "-C", str(self.repo), "config", "remote.origin.pushurl"], capture_output=True, env=GIT_ENV)
        self.assertNotEqual(primary.returncode, 0)
        self.assertTrue(box.exists())

    def test_remove_and_verify_refuse_anything_that_is_not_a_sandbox(self):
        for path in (self.repo, self.boxes / "proj", self.root / "sandbox--elsewhere"):
            with self.subTest(path=path.name):
                with self.assertRaises(sandbox.SandboxError):
                    sandbox.remove(path, self.boxes)
                self.assertTrue(sandbox.verify(path, self.boxes))
        self.assertTrue(self.repo.exists())

    def test_hooks_are_off_and_a_linked_worktree_or_symlink_is_not_removed(self):
        box = sandbox.create(self.repo, "t", self.base, self.boxes)
        self.assertEqual(git(box, "config", "--get", "core.hooksPath").strip(), "/dev/null")
        linked = self.boxes / "sandbox--proj--linked"
        linked.mkdir()
        (linked / ".git").write_text("gitdir: /nowhere\n")
        problems = sandbox.verify(linked, self.boxes)
        self.assertTrue(any("linked worktree" in p for p in problems), problems)
        precious = self.root / "precious"
        precious.mkdir()
        (precious / "keep.txt").write_text("safe")
        link = self.boxes / "sandbox--escape"
        link.symlink_to(precious)
        with self.assertRaises(sandbox.SandboxError):
            sandbox.remove(link, self.boxes)
        self.assertEqual((precious / "keep.txt").read_text(), "safe")
        self.assertTrue(link.is_symlink())
        sandbox.remove(box, self.boxes)

    @unittest.skipUnless(bwrap_works(), "bubblewrap with unprivileged namespaces is not available here")
    def test_commands_run_without_credentials_network_or_write_access_outside(self):
        box = sandbox.create(self.repo, "t", self.base, self.boxes)
        os.environ["ORCH_TEST_LEAK_CANARY"] = "canary-7f3a"
        self.addCleanup(os.environ.pop, "ORCH_TEST_LEAK_CANARY", None)
        out = sandbox.run(box, ["sh", "-c", f"env; touch {self.repo}/x 2>/dev/null || echo outside-ro; touch inside && echo inside-ok; git push -q origin HEAD:refs/heads/z 2>/dev/null || echo push-refused"], 60)
        self.assertNotIn("canary-7f3a", out.stdout)
        for line in ("outside-ro", "inside-ok", "push-refused"):
            self.assertIn(line, out.stdout)
        self.assertFalse((self.repo / "x").exists())


class ContextPackTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.juniper = Path(tmp.name)
        write_agents(self.juniper)
        self.ml = ML_AGENTS
        self.checkout = self.juniper / "co"
        self.checkout.mkdir()
        (self.checkout / "big.md").write_text("".join(f"line {i} filler text\n" for i in range(3000)) + "the frobnicate_widget entry\n" + "".join(f"tail {i}\n" for i in range(3000)))
        self.memory = self.juniper / "memory"
        self.memory.mkdir()
        (self.memory / "MEMORY.md").write_text("index\n")
        (self.memory / "frob.md").write_text("---\nname: frobnicate-widget-gotcha\ndescription: frobnicate_widget entries need a date\n---\nbody\n")
        (self.memory / "other.md").write_text("---\nname: unrelated\ndescription: nothing shared\n---\nbody\n")
        self.task = {"title": "Document frobnicate_widget", "description": "Update the `frobnicate_widget` entry.", "files": ["big.md"], "check": "true"}

    def build(self, budget=4000, **kw):
        return context_pack.build(self.task, "juniper-ml", self.juniper, self.checkout, budget, "T0", "m", self.memory, **kw)

    def test_every_hazard_is_verbatim_and_the_pack_fits_its_budget(self):
        pack = self.build()
        self.assertLessEqual(pack["tokens"], 4000)
        for heading in ("## Cross-Project Conventions\n\nNever write under the system temp dir.\n\n### Sub\n\nstill part\n", "- The reaper kills live runs.", "Use tmp/."):
            self.assertIn(heading, pack["text"])
        self.assertNotIn("not a hazard", pack["text"])
        self.assertIn("frobnicate_widget entry", pack["text"])  # the excerpt finds the line the task names
        self.assertNotIn("line 1500 filler", pack["text"])
        self.assertEqual(pack["memory"], ["frob.md"])

    def test_a_missing_hazard_or_a_budget_too_small_fails_the_pack(self):
        with self.assertRaisesRegex(context_pack.PackError, "over the budget"):
            self.build(budget=200)
        (self.juniper / "juniper-ml" / "AGENTS.md").write_text(self.ml.replace("## Hazards (resident — do not relocate)", "## Hazards"))
        with self.assertRaisesRegex(context_pack.PackError, "hazard section missing"):
            self.build()
        with self.assertRaisesRegex(context_pack.PackError, "no hazard map"):
            context_pack.build(self.task, "juniper-cascor", self.juniper, self.checkout, 4000, "T0", "m")

    def test_the_cache_returns_the_same_pack_until_an_input_changes(self):
        cache = self.juniper / "cache"
        first = self.build(cache_dir=cache)
        again = self.build(cache_dir=cache)
        self.assertEqual((again["cached"], again["text"]), (True, first["text"]))
        (self.memory / "other.md").write_text("---\nname: changed\ndescription: x\n---\n")
        self.assertFalse(self.build(cache_dir=cache)["cached"])

    def test_the_cache_misses_when_the_task_or_the_file_changes(self):
        cache = self.juniper / "cache"
        first = self.build(cache_dir=cache)
        self.task = {**self.task, "title": "Document something else"}
        retitled = self.build(cache_dir=cache)
        self.assertFalse(retitled["cached"])
        self.assertIn("## Document something else", retitled["text"])
        self.assertNotIn("## Document frobnicate_widget", retitled["text"])
        self.task = {"title": "Document frobnicate_widget", "description": "Update the `frobnicate_widget` entry.", "files": ["big.md"], "check": "true"}
        marker = "the frobnicate_widget entry"
        self.assertIn(marker, first["text"])
        text = (self.checkout / "big.md").read_text().replace(marker, marker + " REVISED", 1)
        (self.checkout / "big.md").write_text(text)
        revised = self.build(cache_dir=cache)
        self.assertFalse(revised["cached"])
        self.assertIn("REVISED", revised["text"])


class AttemptAndProbeTests(unittest.TestCase):
    """A local attempt end to end with a scripted model in place of Ollama, and the probe's difficulty mapping."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.juniper = self.root / "Juniper"
        write_agents(self.juniper)
        self.repo, self.base = make_repo(self.juniper / "checkouts", "juniper-ml")
        self.conn = db.connect(self.root / "s.db")
        self.addCleanup(self.conn.close)
        arc = db.add_arc(self.conn, "a", "A", "text")
        for title, files in (("Document the new entry", ["notes.md"]), ("Make the stop path killpg the group", ["notes.md"])):
            task_id = db.add_task(self.conn, arc, title, files=files, category="docs", check_cmd="grep -q 'new entry' notes.md")
            db.record_triage(self.conn, task_id, tri.triage(db.task_input(db.tasks(self.conn, arc)[-1]), CFG))
        self.docs, self.kill = db.tasks(self.conn, arc)
        self.kw = {"repo": self.repo, "juniper": self.juniper, "base": self.base, "sandbox_root": self.root / "worktrees", "results": self.root / "results", "runner": gates.plain_runner, "tools": stand_in_tools(self.root)}

    def chat(self, replies):
        calls = []

        def fake(model, messages, num_ctx, timeout):
            calls.append((model, messages[0]["content"], messages[-1]["content"], list(messages)))
            reply = replies[model]
            return {"message": {"content": reply.pop(0) if isinstance(reply, list) else reply}, "eval_count": 50, "prompt_eval_count": 900}

        return fake, calls

    def attempt(self, reply, task=None):
        fake, calls = self.chat({"m": reply})
        result = local_attempt.run(self.conn, CFG, task or self.docs, "m", chat=fake, **self.kw)
        return result, calls

    def test_a_good_reply_passes_and_a_malformed_one_is_recorded_and_cleaned_up(self):
        good = "FILE: notes.md\n<<<<<<< SEARCH\n- old entry\n=======\n- old entry\n- new entry\n>>>>>>> REPLACE\n"
        result, calls = self.attempt(good)
        self.assertEqual((result["state"], result["passed"]), ("passed", True), result)
        self.assertIn("Cross-Project Conventions", calls[0][1])  # the pack is the system prompt
        self.assertTrue(calls[0][2].rstrip().endswith("edit blocks only."))
        self.assertIn("+- new entry", (Path(result["results_dir"]) / "round-1" / "attempt.diff").read_text())
        self.assertFalse(Path(result["sandbox"]).exists())
        self.assertEqual((self.repo / "notes.md").read_text(), "# Notes\n\n- old entry\n")  # the repository never moved
        bad, _ = self.attempt("I updated the notes.")
        self.assertEqual((bad["state"], bad["passed"]), ("malformed", False))
        rows = db.attempts(self.conn, self.docs["id"])
        self.assertEqual([(r["state"], r["passed"], r["base_sha"]) for r in rows], [("passed", 1, self.base), ("malformed", 0, self.base)])

    def live(self, task) -> dict:
        """A config that certifies docs at T1 for model "m", with `task` triaged under it (phase O6's live route)."""
        cfg = copy.deepcopy(CFG)
        cfg["tiers"]["certified"] = [{"tier": "T1", "category": "docs", "model": "m", "since": "2000-01-01"}]
        db.record_triage(self.conn, task["id"], tri.triage(db.task_input(task), cfg, lambda *a: db.live_record(self.conn, *a)))
        return cfg

    def task_state(self, task) -> str:
        return self.conn.execute("SELECT state FROM tasks WHERE id = ?", (task["id"],)).fetchone()[0]

    def test_a_live_pass_waits_for_the_lead_and_a_live_failure_escalates_to_the_cloud(self):
        cfg = self.live(self.docs)
        good = "FILE: notes.md\n<<<<<<< SEARCH\n- old entry\n=======\n- old entry\n- new entry\n>>>>>>> REPLACE\n"
        fake, _ = self.chat({"m": good, "n": good})
        passed = local_attempt.run(self.conn, cfg, self.docs, "m", chat=fake, **self.kw)
        self.assertEqual((passed["kind"], passed["state"], self.task_state(self.docs)), ("live", "passed", "review"), passed)
        self.assertIn("+- new entry", (Path(passed["results_dir"]) / "round-1" / "attempt.diff").read_text())  # the lead lands this
        self.assertEqual((self.repo / "notes.md").read_text(), "# Notes\n\n- old entry\n")  # nothing reached the repository
        other = local_attempt.run(self.conn, cfg, self.docs, "n", chat=fake, **self.kw)  # not the certified model: shadow
        self.assertEqual((other["kind"], self.task_state(self.docs)), ("shadow", "review"))

        task_id = db.add_task(self.conn, self.docs["arc_id"], "Document the other entry", files=["notes.md"], category="docs", check_cmd="grep -q 'new entry' notes.md")
        task = next(t for t in db.tasks(self.conn, self.docs["arc_id"]) if t["id"] == task_id)
        self.live(task)
        wrong = "FILE: notes.md\n<<<<<<< SEARCH\n- old entry\n=======\n- still old\n>>>>>>> REPLACE\n"
        fake, _ = self.chat({"m": wrong})
        failed = local_attempt.run(self.conn, cfg, task, "m", chat=fake, **self.kw)
        self.assertEqual((failed["kind"], failed["state"], self.task_state(task)), ("live", "failed", "escalated"))
        now = db.latest_triage(self.conn, task_id)
        self.assertEqual((now["route_tier"], now["shadow_tier"], now["mode"], now["model"]), ("T2", None, "escalated", "opus"))
        self.assertIn(f"escalated to T2: live attempt {failed['attempt_id']} by m was failed", now["reasons"]["tier"])
        arc = self.conn.execute("SELECT * FROM arcs WHERE id = ?", (task["arc_id"],)).fetchone()
        self.assertEqual(cloud_dispatch._route(self.conn, cfg, arc, task)[:2], ("T2", "opus"))  # dispatch takes it from here
        self.assertEqual(db.live_record(self.conn, "m", "docs", "2000-01-01"), [False, True])

    def test_a_de_certified_model_is_refused_live_and_a_retriage_sends_the_task_to_the_cloud(self):
        cfg = self.live(self.docs)

        def add(state, created):
            self.conn.execute("INSERT INTO attempts (task_id, kind, model, base_sha, state, passed, created_at) VALUES (?, 'live', 'm', 'sha', ?, ?, ?)", (self.docs["id"], state, int(state == "passed"), created))
            self.conn.commit()

        def boom(*_a, **_k):
            raise AssertionError("model called")

        for state, created in (("failed", "2026-12-24T01:00:00Z"), ("error", "2026-12-24T02:00:00Z"), ("malformed", "1999-12-31T23:00:00Z"), ("malformed", "2026-12-24T03:00:00Z")):
            add(state, created)
        # The error is not the model's, and the 1999 failure predates the certification: two count.
        self.assertEqual(db.live_record(self.conn, "m", "docs", "2000-01-01"), [False, False])
        self.assertEqual(db.live_record(self.conn, "m", "unit-tests", "2000-01-01"), [])
        add("failed", "2026-12-24T04:00:00Z")
        with self.assertRaisesRegex(local_attempt.AttemptError, "m is de-certified for category docs: it failed 3 of its last 3 live attempts"):
            local_attempt.run(self.conn, cfg, self.docs, "m", chat=boom, **self.kw)
        r = tri.triage(db.task_input(self.docs), cfg, lambda *a: db.live_record(self.conn, *a))
        self.assertEqual((r["route_tier"], r["shadow_tier"], r["mode"]), ("T2", "T1", "shadow"))

    def test_a_names_line_live_attempt_is_refused_when_its_line_has_moved(self):
        def task_naming(number, title):
            description = f"The one line to change is line {number} of notes.md, which reads exactly:\n\n- old entry\n"
            task_id = db.add_task(self.conn, self.docs["arc_id"], title, description=description, files=["notes.md"], category="docs", check_cmd="grep -q 'new entry' notes.md")
            return next(t for t in db.tasks(self.conn, self.docs["arc_id"]) if t["id"] == task_id)

        cfg = copy.deepcopy(CFG)
        cfg["tiers"]["certified"] = [{"tier": "T1", "category": "docs", "model": "m", "since": "2000-01-01", "requires": ["names-line"]}]
        good = "FILE: notes.md\n<<<<<<< SEARCH\n- old entry\n=======\n- new entry\n>>>>>>> REPLACE\n"
        for task, want in ((task_naming(3, "Rename the entry"), None), (task_naming(2, "Rename the entry again"), "line 2 of notes.md at")):
            db.record_triage(self.conn, task["id"], tri.triage(db.task_input(task), cfg))
            fake, calls = self.chat({"m": good})
            if want is None:
                self.assertEqual(local_attempt.run(self.conn, cfg, task, "m", chat=fake, **self.kw)["state"], "passed")
            else:  # line 2 is blank at the base: refused before any sandbox or model call
                with self.assertRaisesRegex(local_attempt.AttemptError, want):
                    local_attempt.run(self.conn, cfg, task, "m", chat=fake, **self.kw)
                self.assertEqual(calls, [])

    def test_a_hard_exclusion_is_refused_before_any_sandbox_or_model(self):
        with self.assertRaisesRegex(local_attempt.AttemptError, "hard exclusion: process signaling"):
            self.attempt("unused", task=self.kill)
        with self.assertRaisesRegex(probe.ProbeError, "hard exclusion"):
            probe.run(self.conn, CFG, self.kill, ["m", "n"], **self.kw)
        self.assertFalse((self.root / "worktrees").exists() and any((self.root / "worktrees").iterdir()))

    def test_untriaged_and_pack_errors_skip_the_model_and_a_failed_gate_is_recorded(self):
        def boom(*_a, **_k):
            raise AssertionError("model called")

        task_id = db.add_task(self.conn, self.docs["arc_id"], "Untouched", files=["notes.md"], category="docs", check_cmd="true")
        row = next(t for t in db.tasks(self.conn, self.docs["arc_id"]) if t["id"] == task_id)
        with self.assertRaisesRegex(local_attempt.AttemptError, "has not been triaged"):
            local_attempt.run(self.conn, CFG, row, "m", chat=boom, **self.kw)
        self.assertEqual(list(db.attempts(self.conn, task_id)), [])
        self.assertFalse((self.root / "worktrees").exists() and any((self.root / "worktrees").iterdir()))

        failed_reply = "FILE: notes.md\n<<<<<<< SEARCH\n- old entry\n=======\n- still old\n>>>>>>> REPLACE\nNOTE: remember the date\n"
        failed, calls = self.attempt(failed_reply)
        self.assertEqual(calls[0][0], "m")
        self.assertEqual((failed["state"], failed["passed"], failed["note"]), ("failed", False, "remember the date"), failed)
        self.assertEqual(failed["gates"]["P4"]["status"], "fail")
        self.assertFalse(Path(failed["sandbox"]).exists())
        self.assertEqual((self.repo / "notes.md").read_text(), "# Notes\n\n- old entry\n")
        self.assertTrue((Path(failed["results_dir"]) / "round-2" / "attempt.diff").is_file())
        stored = db.attempts(self.conn, self.docs["id"])[-1]
        self.assertEqual((stored["state"], stored["passed"]), ("failed", 0))

        empty = self.root / "empty-juniper"
        empty.mkdir()
        errored = local_attempt.run(self.conn, CFG, self.docs, "m", chat=boom, **{**self.kw, "juniper": empty})
        self.assertEqual(errored["state"], "error")
        self.assertIn("hazard source", errored["error"])
        self.assertFalse(Path(errored["sandbox"]).exists())
        self.assertEqual(db.attempts(self.conn, self.docs["id"])[-1]["state"], "error")

    def test_a_malformed_reply_goes_back_to_the_model_with_its_reason(self):
        """O5's self-checking: the second round sees the first reply and why it was malformed; one attempt is recorded."""
        good = "FILE: notes.md\n<<<<<<< SEARCH\n- old entry\n=======\n- old entry\n- new entry\n>>>>>>> REPLACE\n"
        dotted = "FILE: notes.md\n<<<<<<< SEARCH\n...\n3: - old entry\n=======\n- old entry\n- new entry\n>>>>>>> REPLACE\n"
        result, calls = self.attempt([dotted, good])
        self.assertEqual((result["state"], result["passed"], len(calls)), ("passed", True, 2), result)
        history = calls[1][3]
        self.assertEqual([m["role"] for m in history], ["system", "user", "assistant", "user"])
        self.assertEqual(history[2]["content"], dotted)
        self.assertIn("SEARCH text found 0 times in notes.md", history[3]["content"])
        self.assertIn("holds a `...` line", history[3]["content"])
        self.assertIn("1 of its 2 lines starts with an excerpt's line number (`3:`)", history[3]["content"])
        self.assertIn("to copy exactly, is:\n\n- old entry\nCopy SEARCH", history[3]["content"])  # the file's lines 2 and 3, no period after
        self.assertEqual([r["state"] for r in result["rounds"]], ["malformed", "passed"])
        self.assertNotIn("malformed", result)  # the verdict is the last round's
        self.assertEqual(result["ollama"]["eval_count"], 100)
        out = Path(result["results_dir"])
        self.assertTrue((out / "round-1" / "feedback.txt").is_file())
        self.assertFalse((out / "round-2" / "feedback.txt").exists())
        rows = db.attempts(self.conn, self.docs["id"])
        self.assertEqual([(r["state"], r["passed"]) for r in rows], [("passed", 1)])
        self.assertEqual(len(json.loads(rows[0]["result"])["rounds"]), 2)

    def test_a_failed_gate_goes_back_with_its_log_and_the_sandbox_is_reset_first(self):
        """Round 2's SEARCH text is the base's, which round 1 replaced: it applies only if the sandbox was reset."""
        wrong = "FILE: notes.md\n<<<<<<< SEARCH\n- old entry\n=======\n- still old\n>>>>>>> REPLACE\n"
        good = "FILE: notes.md\n<<<<<<< SEARCH\n- old entry\n=======\n- old entry\n- new entry\n>>>>>>> REPLACE\n"
        result, calls = self.attempt([wrong, good])
        self.assertEqual((result["state"], result["passed"]), ("passed", True), result)
        feedback = calls[1][2]
        self.assertIn("## P4:", feedback)
        self.assertIn("grep -q 'new entry' notes.md", feedback)
        self.assertNotIn("## P3:", feedback)  # only failed gates go back
        self.assertEqual(result["rounds"][0]["gates"]["P4"]["status"], "fail")
        self.assertIn("+- still old", (Path(result["results_dir"]) / "round-1" / "attempt.diff").read_text())
        self.assertNotIn("still old", (Path(result["results_dir"]) / "round-2" / "attempt.diff").read_text())

    def test_rounds_stop_at_the_cap_and_a_dead_model_keeps_the_rounds_it_ran(self):
        bad, calls = self.attempt("I updated the notes.")
        self.assertEqual((bad["state"], len(calls), len(bad["rounds"])), ("malformed", CFG["gates"]["retry"]["max_local_attempts"], 2))
        good = "FILE: notes.md\n<<<<<<< SEARCH\n- old entry\n=======\n- old entry\n- new entry\n>>>>>>> REPLACE\n"
        _, calls = self.attempt(good)
        self.assertEqual(len(calls), 1)  # a passing round ends the attempt

        replies = iter([{"message": {"content": "no blocks"}, "eval_count": 50, "prompt_eval_count": 900}])

        def dies(*_args):
            try:
                return next(replies)
            except StopIteration:
                raise OSError("ollama unreachable") from None

        result = local_attempt.run(self.conn, CFG, self.docs, "m", chat=dies, **self.kw)
        self.assertEqual((result["state"], len(result["rounds"]), result["ollama"]["eval_count"]), ("error", 2, 50), result)
        self.assertEqual(result["rounds"][0]["state"], "malformed")
        self.assertFalse(Path(result["sandbox"]).exists())

    def test_a_task_with_two_required_files_is_told_which_one_it_missed(self):
        """Round 1 changes one of two required files; scope names the other, and round 2 changes both."""
        task_id = db.add_task(self.conn, self.docs["arc_id"], "Document the new entry and log it", files=["notes.md", "CHANGES.md", "mod.py"], category="docs", check_cmd="grep -q 'new entry' notes.md")
        db.set_task_gates(self.conn, task_id, {"optional_files": ["mod.py"]})
        row = next(t for t in db.tasks(self.conn, self.docs["arc_id"]) if t["id"] == task_id)
        db.record_triage(self.conn, task_id, tri.triage(db.task_input(row), CFG))
        notes = "FILE: notes.md\n<<<<<<< SEARCH\n- old entry\n=======\n- old entry\n- new entry\n>>>>>>> REPLACE\n"
        changes = "FILE: CHANGES.md\n<<<<<<< SEARCH\n=======\n# Changes\n\n- new entry\n>>>>>>> REPLACE\n"
        result, calls = self.attempt([notes, notes + changes], task=row)
        self.assertEqual((result["state"], result["passed"], len(calls)), ("passed", True, 2), result)
        self.assertIn("Files you must change, each of them: notes.md, CHANGES.md\nFiles to read but not change", calls[0][2])
        self.assertIn("## scope: the attempt left 1 of the task's 2 file(s) unchanged: CHANGES.md", calls[1][2])
        self.assertEqual([r["gates"]["scope"]["status"] for r in result["rounds"]], ["fail", "pass"])
        self.assertEqual(result["changed"], ["CHANGES.md", "notes.md"])

    def test_a_single_model_is_refused_and_a_skip_is_not_partway(self):
        with self.assertRaisesRegex(probe.ProbeError, "at least two models"):
            probe.run(self.conn, CFG, self.docs, ["only"], **self.kw)
        self.assertEqual(self.conn.execute("SELECT COUNT(*) FROM probes").fetchone()[0], 0)
        skipped = {"passed": False, "gates": {"P3": {"status": "skip"}, "P4": {"status": "skip"}}}
        failed = {"passed": False, "gates": {"P3": {"status": "fail"}}}
        self.assertFalse(probe.partway(skipped))
        self.assertTrue(probe.partway({"passed": False, "gates": {"P4": {"status": "pass"}}}))
        self.assertFalse(probe.partway({"passed": False, "gates": {"scope": {"status": "pass"}, "P4": {"status": "fail"}}}))
        self.assertEqual(probe.difficulty([skipped, failed])[0], 3)

    def test_a_dead_model_is_recorded_as_an_error_and_the_sandbox_is_removed(self):
        def down(*_args, **_kwargs):
            raise OSError("ollama unreachable")

        result = local_attempt.run(self.conn, CFG, self.docs, "m", chat=down, **self.kw)
        self.assertEqual((result["state"], result["passed"]), ("error", False), result)
        self.assertIn("ollama unreachable", result["error"])
        self.assertFalse(Path(result["sandbox"]).exists())
        row = db.attempts(self.conn, self.docs["id"])[-1]
        self.assertEqual((row["state"], row["passed"]), ("error", 0))

    def test_a_skipped_model_does_not_change_an_agreed_estimate(self):
        """Two models that pass with one diff are difficulty 0. A third that the clock skips is not a failure."""
        good = "FILE: notes.md\n<<<<<<< SEARCH\n- old entry\n=======\n- old entry\n- new entry\n>>>>>>> REPLACE\n"
        fake, calls = self.chat({"a": good, "b": good, "c": good})
        # clock: deadline, then once per model. 15 minutes is 900s, so the third model is past the cap.
        ticks = iter([0, 0, 0, 1000])
        agreed = probe.run(self.conn, CFG, self.docs, ["a", "b", "c"], chat=fake, clock=lambda: next(ticks), **self.kw)
        self.assertEqual(([c[0] for c in calls], agreed["skipped"], agreed["difficulty"]), (["a", "b"], ["c"], 0), agreed)
        self.assertEqual({a["diff_sha"] for a in agreed["attempts"]}, {agreed["attempts"][0]["diff_sha"]})
        stored = self.conn.execute("SELECT difficulty FROM probes WHERE id = ?", (agreed["probe_id"],)).fetchone()[0]
        self.assertEqual(stored, 0)

    def test_a_probe_that_ran_one_model_stores_no_estimate(self):
        good = "FILE: notes.md\n<<<<<<< SEARCH\n- old entry\n=======\n- old entry\n- new entry\n>>>>>>> REPLACE\n"
        fake, calls = self.chat({"a": good, "b": good})
        ticks = iter([0, 0, 1000])
        thin = probe.run(self.conn, CFG, self.docs, ["a", "b"], chat=fake, clock=lambda: next(ticks), **self.kw)
        self.assertEqual((thin["skipped"], thin["difficulty"], [c[0] for c in calls]), (["b"], None, ["a"]))
        stored = self.conn.execute("SELECT difficulty FROM probes WHERE id = ?", (thin["probe_id"],)).fetchone()[0]
        self.assertIsNone(stored)

    def test_the_probe_runs_models_in_turn_within_its_caps(self):
        good = "FILE: notes.md\n<<<<<<< SEARCH\n- old entry\n=======\n- new entry\n>>>>>>> REPLACE\n"
        fake, calls = self.chat({"a": good, "b": "no blocks", "c": good})
        summary = probe.run(self.conn, CFG, self.docs, ["a", "b", "c"], chat=fake, **self.kw)
        self.assertEqual(([c[0] for c in calls], summary["difficulty"]), (["a", "b", "c"], 1))
        row = self.conn.execute("SELECT difficulty FROM probes WHERE id = ?", (summary["probe_id"],)).fetchone()
        self.assertEqual(row[0], 1)
        with self.assertRaisesRegex(probe.ProbeError, "caps a probe at 3"):
            probe.run(self.conn, CFG, self.docs, ["a", "b", "c", "d"], chat=fake, **self.kw)
        ticks = iter([0, 0, 16 * 60, 16 * 60])
        late = probe.run(self.conn, CFG, self.docs, ["a", "b"], chat=fake, clock=lambda: next(ticks), **self.kw)
        self.assertEqual((late["skipped"], late["difficulty"]), (["b"], None))

    def test_difficulty_follows_the_plans_table(self):
        p = {"passed": True, "diff_sha": "x", "gates": {"P3": {"status": "pass"}}}
        cases = [
            ([p, p, p], 0),
            ([p, {**p, "diff_sha": "y"}], 1),
            ([p, {"passed": False, "gates": {}}], 1),
            ([{"passed": False, "gates": {"P3": {"status": "pass"}, "P4": {"status": "fail"}}}, {"passed": False}], 2),
            ([{"passed": False, "gates": {"P3": {"status": "fail"}}}, {"passed": False, "malformed": "x"}], 3),
            ([p], None),
        ]
        for results, level in cases:
            with self.subTest(level=level, n=len(results)):
                self.assertEqual(probe.difficulty(results)[0], level)


# ---------------------------------------------------------------------------------------------------------------------
# Phase O3: handoffs, cloud dispatch and follow-ups, reports and decisions, the persona.
# ---------------------------------------------------------------------------------------------------------------------

# It prints STUB_CLAUDE_SAY to the launcher's log first, flushed, so a test that saw its call also sees what it said.
STUB_CLAUDE = "#!{python}\nimport json, os, sys\nprint(os.environ.get('STUB_CLAUDE_SAY', ''), flush=True)\nwith open(os.environ['STUB_CLAUDE_LOG'], 'a') as f:\n    f.write(json.dumps({{'argv': sys.argv[1:], 'cwd': os.getcwd(), 'api_key': os.environ.get('ANTHROPIC_API_KEY')}}) + '\\n')\n"


class DispatchTests(unittest.TestCase):
    """Full and follow-up handoffs, launched through the real scripts/wake_the_claude.bash with a stub claude."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.juniper = self.root / "Juniper"
        write_agents(self.juniper)
        self.repo, _ = make_repo(self.juniper, "juniper-ml")  # the repository the standing references live in
        for ref in handoff.STANDING_REFS:  # the paths every full handoff cites
            path = self.repo / ref / "README.md" if ref.endswith("/") else self.repo / ref
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("stand-in\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "refs")
        self.base = git(self.repo, "rev-parse", "HEAD").strip()
        self.conn = db.connect(self.root / "s.db")
        self.addCleanup(self.conn.close)
        arc_id = db.add_arc(self.conn, "a", "Arc A", "text", str(ROW1_HANDOFF), "0" * 64)
        db.set_arc_triage(self.conn, arc_id, tri.triage_arc({"title": "Arc A", "description": "Fix the parser module", "files": ["mod.py"], "repos": []}, CFG))
        for title, files, category, check in (("Document the new entry", ["notes.md"], "docs", "grep -q 'new entry' notes.md"), ("Settle the design of the new page", ["new.md"], "design-review", None)):
            task_id = db.add_task(self.conn, arc_id, title, "Its description.", files=files, category=category, check_cmd=check)
            db.record_triage(self.conn, task_id, tri.triage(db.task_input(db.tasks(self.conn, arc_id)[-1]), CFG))
        db.add_decision(self.conn, arc_id, "Merge approval for this arc", "granted", "the source handoff")
        db.add_decision(self.conn, arc_id, "Cut the release", "waiting")
        self.arc = db.get_arc(self.conn, "a")
        self.docs, self.design = db.tasks(self.conn, arc_id)
        bindir = self.root / "bin"
        bindir.mkdir()
        (bindir / "claude").write_text(STUB_CLAUDE.format(python=sys.executable))
        (bindir / "claude").chmod(0o755)
        self.log = self.root / "claude.jsonl"
        # The stub exits at once; `alive` says whether the launch check (cloud.launch_settle_seconds) sees it running.
        self.kw = {"worktrees": self.root / "worktrees", "results": self.root / "results", "env": {"PATH": f"{bindir}:{os.environ['PATH']}", "STUB_CLAUDE_LOG": str(self.log)}, "running": lambda _: False, "alive": lambda _: True, "sleep": lambda _: None}

    def dispatch(self, task=None, **kw):
        return cloud_dispatch.dispatch(self.conn, CFG, self.arc, task, self.repo, self.juniper, **{"base": self.base, **self.kw, **kw})

    def test_a_handoff_for_another_target_cites_juniper_mls_files_by_absolute_path(self):
        """Plan §9.9: the plan, open_signed_pr.py and the handoff directory are juniper-ml's, and another target's
        base commit has none of them, so a relative citation failed the rubric's path check."""
        other, base = make_repo(self.juniper, "juniper-other")
        r = cloud_dispatch.dispatch(self.conn, CFG, self.arc, self.docs, other, self.juniper, **{**self.kw, "base": base, "dry_run": True})
        text = Path(r["handoff"]).read_text()
        for ref in (handoff.PLAN, handoff.SIGNED_PR):
            self.assertIn(f"`{self.juniper / 'juniper-ml' / ref}`", text)
        self.assertIn(f"`{self.juniper / 'juniper-ml' / handoff.HANDOFFS.rstrip('/')}/`", text)
        self.assertIn(f"`{handoff.PLAN}`", Path(self.dispatch(self.docs, dry_run=True)["handoff"]).read_text())  # juniper-ml's own: relative

    def calls(self, n):
        """The stub's first n invocations; nohup runs it in the background, so wait for them."""
        for _ in range(100):
            lines = self.log.read_text().splitlines() if self.log.exists() else []
            if len(lines) >= n:
                return [json.loads(line) for line in lines]
            subprocess.run(["sleep", "0.1"])
        raise self.failureException(f"claude was called {len(lines)} time(s), want {n}")

    def test_a_full_handoff_passes_the_rubric_checks_and_carries_the_arcs_state(self):
        r = self.dispatch(dry_run=True)
        text = Path(r["handoff"]).read_text()
        self.assertEqual(handoff.check(text, self.repo, self.base, r["cwd"]), [])
        self.assertEqual([line for line in text.splitlines() if line in handoff.SECTIONS], list(handoff.SECTIONS))
        self.assertIn(ROW1_HANDOFF.name, text)
        self.assertIn(f"report {r['session_id']} --seq <N>", text)
        self.assertIn("- Granted: Merge approval for this arc (source: the source handoff)", text)
        self.assertIn("- Waiting for the Overtoad, not granted: Cut the release", text)
        self.assertIn('The source handoff states the goal: "Continue the LMU follow-ups residue with Remaining work item 1', text)
        self.assertIn("- Task 1, Document the new entry: Its description.", text)
        self.assertIn(f"`new.md` ({handoff.ABSENT})", text)  # a file the base lacks is marked, not asserted
        self.assertIn("`grep -q 'new entry' notes.md` passes", text)
        self.assertRegex(text, r"Task 2 \(Settle the design of the new page\): no mechanical check exists, so a `done` report")
        self.assertFalse(Path(r["cwd"]).exists())  # a dry run creates no worktree and launches nothing
        self.assertFalse(self.log.exists())

    def test_a_session_reports_through_a_cli_that_has_report(self):
        own = str(REPO / "util" / "orchestrator" / "cli.py")
        cli_py = self.repo / "util" / "orchestrator" / "cli.py"
        cli_py.parent.mkdir(parents=True)
        for body, from_worktree in (('sub.add_parser("status")\n', False), ('sub.add_parser("report")\n', True)):
            with self.subTest(from_worktree=from_worktree):
                cli_py.write_text(body)
                git(self.repo, "add", "-A")
                git(self.repo, "commit", "-q", "-m", body)
                r = self.dispatch(self.docs, base="HEAD", dry_run=True)
                want = str(Path(r["cwd"]) / "util" / "orchestrator" / "cli.py") if from_worktree else own
                self.assertIn(f"python3 {want} --db {self.root / 's.db'} report {r['session_id']}", Path(r["handoff"]).read_text())

    def test_the_check_fails_each_defect_under_its_own_id(self):
        r = self.dispatch(self.docs, dry_run=True)
        good = Path(r["handoff"]).read_text()
        objective = good.index("## Primary Objective")
        directives = good.index("## Assigned Tasks / Directives")
        defects = {
            "R2.0 missing": ("R2.0", good[:objective] + good[directives:]),
            "R2.0 slot": ("R2.0", good.replace("Its description.", "{{!TASK: hint}}", 1)),
            "R2.0 order": ("R2.0", good.replace("## Role", "## Role-was", 1).replace("## Constraints", "## Constraints\n\n## Role\n\nx", 1)),
            "R2.2": ("R2.2", good.replace("## Key Deliverables & Requirements\n\n", "## Key Deliverables & Requirements\n\n- It works correctly.\n", 1)),
            "R3.2": ("R3.2", good.replace("stop and report rather than invent", "carry on")),
            "R3.4a": ("R3.4a", good.replace("files in scope: `notes.md`", "files in scope: `util/nowhere.py`", 1)),
        }
        for name, (rid, text) in defects.items():
            with self.subTest(name=name):
                self.assertNotEqual(text, good)
                self.assertIn(rid, {f["id"] for f in handoff.check(text, self.repo, self.base, r["cwd"])})

    def test_a_launch_and_a_follow_up_reach_the_same_session_in_its_worktree(self):
        r = self.dispatch(self.docs, skip_permissions=True)
        self.assertEqual(r["state"], "sent", r.get("output"))
        cwd = Path(r["cwd"])
        self.assertEqual((git(cwd, "rev-parse", "HEAD").strip(), git(cwd, "branch", "--show-current").strip()), (self.base, "feature/orch-a-t1"))
        first = self.calls(1)[0]
        argv = first["argv"]
        self.assertEqual(Path(first["cwd"]).resolve(), cwd.resolve())
        self.assertEqual(argv[argv.index("--session-id") + 1], r["claude_session_id"])
        self.assertEqual((argv[argv.index("--model") + 1], argv[argv.index("--effort") + 1]), ("opus", r["effort"]))
        self.assertIn("--print", argv)
        self.assertIn("--dangerously-skip-permissions", argv)
        self.assertEqual(argv[-1], Path(r["handoff"]).read_text().rstrip("\n"))  # the launcher reads it with $(...)
        session = db.get_session(self.conn, r["session_id"])
        self.assertEqual((session["state"], handoff.choose_kind(self.conn, session)), ("active", "follow-up"))

        db.add_report(self.conn, session, self.docs["id"], "done", {"note": "added the entry"})
        db.decide(self.conn, 2, "granted")
        f = cloud_dispatch.follow_up(self.conn, session, self.design, "Take task 2 next.", **{k: self.kw[k] for k in ("env", "running", "alive", "sleep")})
        self.assertEqual(f["state"], "sent", f.get("output"))
        second = self.calls(2)[1]
        self.assertEqual(Path(second["cwd"]).resolve(), cwd.resolve())
        self.assertEqual(second["argv"][second["argv"].index("--resume") + 1], r["claude_session_id"])
        self.assertNotIn("--session-id", second["argv"])
        prompt = second["argv"][-1]
        self.assertIn("Task 1: session", prompt)
        self.assertIn('reported `done`, noting "added the entry"', prompt)
        self.assertNotIn("--dangerously-skip-permissions", second["argv"])  # not replayed from a --skip-permissions dispatch
        self.assertIn("Take task 2 next.", prompt)
        self.assertIn('- Decision 2 is granted: "Cut the release"', prompt)
        self.assertNotIn("Merge approval", prompt)  # granted before the launch: not a change
        self.assertNotIn("## Role", prompt)  # only what changed, not the arc again
        self.assertEqual([m["kind"] for m in db.messages(self.conn, session["id"])], ["full", "follow-up"])
        self.assertEqual(db.tasks(self.conn, self.arc["id"])[0]["state"], "done")

    def test_refusals(self):
        r = self.dispatch(self.docs)
        session = db.get_session(self.conn, r["session_id"])
        with self.assertRaisesRegex(cloud_dispatch.DispatchError, "still running"):
            cloud_dispatch.follow_up(self.conn, session, None, running=lambda _: True)
        with self.assertRaisesRegex(cloud_dispatch.DispatchError, "max_running_sessions of 1"):
            self.dispatch(self.design, running=lambda _: True)
        with self.assertRaisesRegex(cloud_dispatch.DispatchError, "branch feature/orch-a-t1 exists"):
            self.dispatch(self.docs)
        with self.assertRaisesRegex(cloud_dispatch.DispatchError, "effort 'max' is not one of tier T2"):
            self.dispatch(self.docs, effort="max", dry_run=True)
        db.set_session_state(self.conn, session["id"], "handed-off")
        with self.assertRaisesRegex(cloud_dispatch.DispatchError, "holds no full handoff"):
            cloud_dispatch.follow_up(self.conn, db.get_session(self.conn, session["id"]), None, running=lambda _: False)
        dry = db.get_session(self.conn, self.dispatch(self.design, dry_run=True)["session_id"])
        self.assertEqual(handoff.choose_kind(self.conn, dry), "full")
        db.add_report(self.conn, db.get_session(self.conn, r["session_id"]), self.docs["id"], "done", {})
        with self.assertRaisesRegex(cloud_dispatch.DispatchError, "task 1 is done"):
            self.dispatch(db.tasks(self.conn, self.arc["id"])[0], dry_run=True)
        git(self.repo, "rm", "-q", handoff.SIGNED_PR)
        git(self.repo, "commit", "-q", "-m", "drop a cited file")
        with self.assertRaisesRegex(cloud_dispatch.DispatchError, f"R3.4a {handoff.SIGNED_PR} does not exist"):
            self.dispatch(self.design, base="HEAD", running=lambda _: False)
        self.assertFalse(any((self.root / "worktrees").glob("*orch-a-t2*")))  # refused before any worktree
        self.assertEqual(len(self.calls(1)), 1)  # only the first launch reached claude

    def test_a_launch_whose_claude_dies_is_failed_from_its_log_and_the_api_key_stays_out(self):
        """2026-12-19: an exported ANTHROPIC_API_KEY with no credit killed the first real launch at once, and
        dispatch recorded it sent, because the launcher's exit only says it started claude under nohup."""
        env = {**self.kw["env"], "STUB_CLAUDE_SAY": "Credit balance is too low"}
        with unittest.mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": "sk-test"}):
            r = self.dispatch(self.docs, env=env, alive=lambda _: False, sleep=lambda _: self.calls(1))
            self.assertEqual(r["state"], "failed")
            self.assertIn("Credit balance is too low", r["output"])
            self.assertEqual(db.get_session(self.conn, r["session_id"])["state"], "failed")
            self.assertEqual([m["state"] for m in db.messages(self.conn, r["session_id"])], ["failed"])
            self.assertIsNone(self.calls(1)[0]["api_key"])
            # gates.yaml's cloud.keep_anthropic_api_key passes it on; a live claude is sent
            cfg = copy.deepcopy(CFG)
            cfg["gates"]["cloud"]["keep_anthropic_api_key"] = True
            r = cloud_dispatch.dispatch(self.conn, cfg, self.arc, self.design, self.repo, self.juniper, **{"base": self.base, **self.kw})
        self.assertEqual(r["state"], "sent", r.get("output"))
        self.assertEqual(self.calls(2)[1]["api_key"], "sk-test")

    def test_a_full_handoff_quotes_every_finished_task_it_follows(self):
        """Task 4 follows task 3, which follows 1 and 2: the handoff quotes the notes of 1, 2 and 3, not of 5."""
        arc_id = self.arc["id"]
        third = db.add_task(self.conn, arc_id, "Wire it in", "x", files=["notes.md"], depends_on=[1, 2])
        fourth = db.add_task(self.conn, arc_id, "Document the wiring", "x", files=["notes.md"], category="docs", depends_on=[3])
        fifth = db.add_task(self.conn, arc_id, "Unrelated", "x", files=["notes.md"])
        for task_id in (third, fourth, fifth):
            db.record_triage(self.conn, task_id, tri.triage(db.task_input(self.conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()), CFG))
        r = self.dispatch(self.design, dry_run=True)
        session = db.get_session(self.conn, r["session_id"])
        for task_id, note in ((self.docs["id"], "added the entry in `util/nowhere.py`"), (self.design["id"], "settled it"), (third, "wired in 0605ea37"), (fifth, "not quoted")):
            db.add_report(self.conn, session, task_id, "done", {"note": note})
        db.add_report(self.conn, session, self.docs["id"], "progress", {})  # a later report without a note
        r = self.dispatch(db.tasks(self.conn, arc_id)[3], dry_run=True)
        text = Path(r["handoff"]).read_text()
        self.assertEqual(handoff.check(text, self.repo, self.base, r["cwd"]), [])  # a quoted path is not asserted
        self.assertIn(f'- Task 1 (Document the new entry): session {session["id"]} noted "added the entry in \'util/nowhere.py\'"', text)
        self.assertIn("- Task 2 (Settle the design of the new page): session", text)
        self.assertIn('noted "wired in 0605ea37"', text)
        self.assertNotIn("not quoted", text)

    def test_a_closed_arc_a_verifying_task_and_an_external_session_are_refused(self):
        with self.conn:
            self.conn.execute("UPDATE tasks SET state = 'verifying' WHERE id = ?", (self.docs["id"],))
        with self.assertRaisesRegex(cloud_dispatch.DispatchError, "task 1 is verifying"):
            self.dispatch(db.tasks(self.conn, self.arc["id"])[0], dry_run=True)
        sid = db.add_session(self.conn, arc_id=self.arc["id"], task_id=None, tier="external", model="a thread", effort=None, claude_session_id="external-x", repo=str(self.repo), cwd=str(self.repo), branch=None, base_sha=self.base, skip_permissions=0, state="active", results_dir=str(self.root / "ext"), kind="external")
        with self.assertRaisesRegex(cloud_dispatch.DispatchError, "is external"):
            cloud_dispatch.follow_up(self.conn, db.get_session(self.conn, sid), None, running=lambda _: False)
        with self.conn:
            self.conn.execute("UPDATE arcs SET state = 'closed' WHERE id = ?", (self.arc["id"],))
        with self.assertRaisesRegex(cloud_dispatch.DispatchError, "arc a is closed"):
            cloud_dispatch.dispatch(self.conn, CFG, db.get_arc(self.conn, "a"), self.design, self.repo, self.juniper, **{"base": self.base, **self.kw, "dry_run": True})

    def test_is_running_matches_a_session_flag_not_any_mention_of_the_id(self):
        sid = "6cb0dd35-8e84-4c63-a648-4df7f74555b4"
        code = "import time; time.sleep(30)"
        mention = subprocess.Popen([sys.executable, "-c", code, f"tmp/orchestrator/sessions/{sid}/followup-1.md"])
        self.addCleanup(mention.wait)
        self.addCleanup(mention.kill)
        for _ in range(50):  # until it has exec'd, its argv is this process's
            if sid.encode() in Path(f"/proc/{mention.pid}/cmdline").read_bytes():
                break
            subprocess.run(["sleep", "0.05"])
        self.assertIn(sid.encode(), Path(f"/proc/{mention.pid}/cmdline").read_bytes())
        self.assertFalse(cloud_dispatch.is_running(sid))  # a shell naming the session's log path (2026-12-20)
        for flag in ("--session-id", "--resume"):
            with self.subTest(flag=flag):
                proc = subprocess.Popen([sys.executable, "-c", code, flag, sid])
                try:
                    for _ in range(50):  # the child's argv appears once it has exec'd
                        if cloud_dispatch.is_running(sid):
                            break
                        subprocess.run(["sleep", "0.05"])
                    self.assertTrue(cloud_dispatch.is_running(sid))
                finally:
                    proc.kill()
                    proc.wait()

    def test_row1s_real_handoff_passes_the_rubric_checks(self):
        conn = db.connect(self.root / "row1.db")
        self.addCleanup(conn.close)
        arc_id = db.add_arc(conn, "row1", "Row 1", ROW1_HANDOFF.read_text(), str(ROW1_HANDOFF), "0" * 64)
        db.set_arc_triage(conn, arc_id, tri.triage_arc({"title": "Row 1", "description": ROW1_HANDOFF.read_text(), "files": [], "repos": []}, CFG))
        for item in yaml.safe_load(ROW1_TASKS.read_text())["tasks"]:
            task_id = db.add_task(conn, arc_id, item["title"], item.get("description", ""), item.get("repos", []), item.get("files", []), item.get("category"), item.get("check"), item.get("raises", {}), item.get("after", []), item.get("judged_by"))
            db.record_triage(conn, task_id, tri.triage(db.task_input(db.tasks(conn, arc_id)[-1]), CFG))
        arc = db.get_arc(conn, "row1")
        for task in [None, *db.tasks(conn, arc_id)]:
            with self.subTest(task=task and task["seq"]):
                r = cloud_dispatch.dispatch(conn, CFG, arc, task, REPO, self.juniper, base="HEAD", dry_run=True, worktrees=self.root / "worktrees", results=self.root / "results")
                self.assertIn(r["tier"], ("T2", "T3", "T4"))
                if task is not None and task["seq"] == 2:  # judged by task 5's check, with the worktree written out
                    text = Path(r["handoff"]).read_text()
                    self.assertIn(f"""report `done` only once task 5's check passes (`mkdir -p "{r['cwd']}/tmp/orch-run" && bwrap""", text)
                    self.assertIn(f'--bind "{r["cwd"]}/tmp"', text)
                    self.assertNotIn("$PWD", text)

    def test_reports_and_decisions_through_the_cli(self):
        r = self.dispatch(self.docs, dry_run=True)
        dbpath = str(self.root / "s.db")

        def run(*argv):
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                return cli.main(["--db", dbpath, *argv]), out.getvalue() + err.getvalue()

        self.assertEqual(run("report", str(r["session_id"]), "--seq", "2", "--state", "blocked", "--note", "needs a ruling")[0], 0)
        self.assertEqual(run("decision", "add", "a", "--seq", "2", "--text", "Which layout?")[0], 0)
        code, out = run("status")
        self.assertEqual(code, 0)
        self.assertLess(out.index("waiting for the Overtoad:"), out.index("a [open]"))
        self.assertIn("Which layout?", out)
        self.assertEqual(db.tasks(self.conn, self.arc["id"])[1]["state"], "blocked")
        self.assertEqual(run("decision", "set", "99", "granted")[0], 2)
        with self.assertRaises(SystemExit):  # `add` records only waiting; only the operator's `set` grants
            run("decision", "add", "a", "--text", "Merge it", "--state", "granted")
        with self.assertRaises(ValueError):
            db.add_arc(self.conn, "x;$(id)", "t", "d")  # a slug becomes a branch, a directory and a shell word
        self.assertEqual(run("report", "99", "--seq", "1", "--state", "done", "--note", "x")[0], 2)


GPU_FREE = {"ok": True, "free_mib": 8000, "available_mib": 8000, "loaded": None}
GPU_BUSY = {"ok": False, "free_mib": 900, "available_mib": 900, "loaded": None}


def quiet(*_):
    pass


class QueueTests(unittest.TestCase):
    """The queue of §7.4: one holder per lease, renewal and finishing by that holder only, expiry back to the queue."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.conn = db.connect(Path(tmp.name) / "s.db")
        self.addCleanup(self.conn.close)
        arc = db.add_arc(self.conn, "a", "A", "text")
        self.task = db.add_task(self.conn, arc, "t")

    def test_a_lease_has_one_holder_who_alone_renews_or_finishes_it(self):
        first = db.enqueue(self.conn, self.task, "attempt", "/r", "sha", "m1")
        second = db.enqueue(self.conn, self.task, "attempt", "/r", "sha", "m1")
        self.assertEqual(db.lease(self.conn, "A", 300)["id"], first)
        self.assertEqual(db.lease(self.conn, "B", 300)["id"], second)
        self.assertIsNone(db.lease(self.conn, "C", 300))
        self.assertFalse(db.renew(self.conn, first, "B", 300))
        self.assertTrue(db.renew(self.conn, first, "A", 300))
        self.assertFalse(db.finish_job(self.conn, first, "B", "done", {}))
        self.assertTrue(db.finish_job(self.conn, first, "A", "done", {"ok": 1}))
        self.assertFalse(db.renew(self.conn, first, "A", 300))  # a finished job holds no lease
        self.assertEqual([j["state"] for j in db.queue_rows(self.conn)], ["done", "leased"])

    def test_verify_first_then_the_loaded_model_and_only_verify_while_the_gpu_is_busy(self):
        m1 = db.enqueue(self.conn, self.task, "attempt", "/r", "sha", "m1")
        m2 = db.enqueue(self.conn, self.task, "attempt", "/r", "sha", "m2")
        self.assertIsNone(db.lease(self.conn, "A", 300, local_ok=False))
        check = db.enqueue(self.conn, self.task, "verify", "/r", "sha")
        self.assertEqual(db.lease(self.conn, "A", 300, local_ok=False)["id"], check)
        self.assertEqual(db.lease(self.conn, "A", 300, prefer_model="m2")["id"], m2)
        self.assertEqual(db.lease(self.conn, "A", 300, prefer_model="m2")["id"], m1)

    def test_an_expired_lease_returns_to_the_queue_until_max_leases_then_fails(self):
        job = db.enqueue(self.conn, self.task, "probe", "/r", "sha")
        db.lease(self.conn, "A", -5)
        self.assertEqual(db.expire_leases(self.conn, 2), [{"job": job, "worker": "A", "state": "queued"}])
        db.lease(self.conn, "B", 300)
        self.assertTrue(db.release_job(self.conn, job, "B"))  # a clean stop does not count toward the limit
        db.lease(self.conn, "B", -5)
        self.assertEqual(db.expire_leases(self.conn, 2), [{"job": job, "worker": "B", "state": "failed"}])
        row = db.queue_rows(self.conn)[0]
        self.assertEqual((row["state"], row["leases"]), ("failed", 2))
        self.assertIn("expired 2 time(s)", row["result"])
        self.assertEqual(db.expire_leases(self.conn, 2), [])

    def test_version_3_rows_survive_migration_4_as_cloud_sessions(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "s.db"
            conn = sqlite3.connect(path)
            for script in db.MIGRATIONS[:3]:
                conn.executescript(script)
            conn.execute("PRAGMA user_version = 3")
            conn.execute("INSERT INTO arcs (slug, title, description, created_at) VALUES ('a', 'A', 'text', '2026-12-18T00:00:00Z')")
            conn.execute("INSERT INTO sessions (arc_id, tier, model, claude_session_id, repo, cwd, base_sha, state, results_dir, created_at) VALUES (1, 'T2', 'opus', 'u', '/r', '/r', 'sha', 'closed', '/x', '2026-12-19T00:00:00Z')")
            conn.commit()
            conn.close()
            conn = db.connect(path)
            self.addCleanup(conn.close)
            self.assertEqual(conn.execute("PRAGMA user_version").fetchone()[0], len(db.MIGRATIONS))
            self.assertEqual((db.get_session(conn, 1)["kind"], db.get_session(conn, 1)["state"]), ("cloud", "closed"))
            self.assertEqual(db.queue_rows(conn), [])


class WorkerTests(unittest.TestCase):
    """The serial worker: a session's `done` waits for the worker's run of the task's check (phase O4)."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.repo, self.base = make_repo(self.root, "juniper-ml")  # `queue add` resolves an arc's target, juniper-ml by default
        self.dbpath = str(self.root / "s.db")
        self.conn = db.connect(self.dbpath)
        self.addCleanup(self.conn.close)
        arc = db.add_arc(self.conn, "a", "A", "text")
        db.add_task(self.conn, arc, "Fix it", check_cmd="grep -q fixed notes.md")
        db.add_task(self.conn, arc, "Judged later", judged_by=3)
        db.add_task(self.conn, arc, "The judge", check_cmd='test -f "$PWD/marker"')
        db.add_task(self.conn, arc, "Unchecked")
        code, out = self.cli("session", "external", "a", "--cwd", str(self.repo), "--name", "the ml#2763 thread")
        self.assertEqual(code, 0, out)
        self.sid = db.sessions(self.conn)[-1]["id"]

    def cli(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = cli.main(["--db", self.dbpath, *argv])
        return code, out.getvalue()

    def state(self, seq):
        return self.conn.execute("SELECT state FROM tasks WHERE seq = ?", (seq,)).fetchone()[0]

    def drain(self, **kw):
        return worker.serve(self.conn, CFG, "w", drain=True, gpu=lambda: GPU_FREE, log=quiet, **kw)

    def test_a_done_report_on_a_checked_task_waits_for_the_workers_run_of_the_check(self):
        session = db.get_session(self.conn, self.sid)
        self.assertEqual((session["kind"], session["state"], session["base_sha"]), ("external", "active", self.base))
        code, out = self.cli("report", str(self.sid), "--seq", "1", "--state", "done", "--note", "fixed it")
        self.assertEqual(code, 0, out)
        self.assertIn("verifying", out)
        self.assertEqual(self.state(1), "verifying")
        self.assertEqual(self.drain(), 1)
        self.assertEqual(self.state(1), "failed")  # the check does not pass on what the session left
        verify = self.conn.execute("SELECT * FROM attempts WHERE kind = 'verify'").fetchone()
        self.assertEqual((verify["passed"], verify["session_id"], verify["base_sha"]), (0, self.sid, self.base))
        self.assertIn("exit 1", json.loads(verify["result"])["note"])
        self.assertTrue(Path(json.loads(verify["result"])["log"]).is_file())

        (self.repo / "notes.md").write_text("fixed\n")
        self.cli("report", str(self.sid), "--seq", "1", "--state", "done", "--note", "fixed it, really")
        self.drain()
        self.assertEqual(self.state(1), "done")
        self.assertIn("with uncommitted changes", json.loads(self.conn.execute("SELECT result FROM attempts WHERE kind = 'verify' ORDER BY id DESC").fetchone()[0])["note"])

    def test_judged_by_runs_the_judges_check_and_an_unchecked_done_stands(self):
        self.cli("report", str(self.sid), "--seq", "4", "--state", "done", "--note", "nothing to check")
        self.assertEqual(self.state(4), "done")
        self.assertEqual(db.queue_rows(self.conn), [])
        (self.repo / "marker").write_text("")
        self.cli("report", str(self.sid), "--seq", "2", "--state", "done", "--note", "judged by 3")
        self.assertEqual(self.state(2), "verifying")
        self.drain()
        self.assertEqual(self.state(2), "done")
        self.assertIn("task 3's check", self.conn.execute("SELECT result FROM attempts WHERE kind = 'verify'").fetchone()[0])

    def test_a_raising_job_fails_alone_and_a_stop_puts_its_job_back_uncounted(self):
        task = db.tasks(self.conn, 1)[3]["id"]
        first = db.enqueue(self.conn, task, "attempt", str(self.repo), self.base, "m")
        db.enqueue(self.conn, task, "attempt", str(self.repo), self.base, "m")

        def run(conn, cfg, job):
            if job["id"] == first:
                raise RuntimeError("boom")
            return "done", {"ok": True}

        self.assertEqual(self.drain(run=run), 2)
        self.assertEqual([(j["state"], json.loads(j["result"])) for j in db.queue_rows(self.conn)], [("failed", {"error": "RuntimeError: boom"}), ("done", {"ok": True})])

        third = db.enqueue(self.conn, task, "attempt", str(self.repo), self.base, "m")

        def stopped(conn, cfg, job):
            raise SystemExit(143)

        with self.assertRaises(SystemExit):
            self.drain(run=stopped)
        row = db.queue_rows(self.conn)[-1]
        self.assertEqual((row["id"], row["state"], row["leases"], row["leased_by"]), (third, "queued", 0, None))

    def test_queue_add_from_a_deployed_copy_resolves_the_base_in_the_checkout_it_names(self):
        """deploy_services.bash unpacks a copy that is not a repository; on 2026-12-20 `queue add` run from it found no commit."""
        self.assertEqual(self.cli("task", "triage", "a", "--seq", "4")[0], 0)
        app = self.root / "app"
        for part in ("util/orchestrator", "util/local_llm", "conf/orchestrator"):
            shutil.copytree(REPO / part, app / part, ignore=shutil.ignore_patterns("__pycache__"))
        argv = [sys.executable, str(app / "util" / "orchestrator" / "cli.py"), "--db", self.dbpath, "queue", "add", "a", "4", "--kind", "attempt", "--model", "m", "--base", "HEAD"]
        env = RedactedEnv(os.environ, GIT_CEILING_DIRECTORIES=str(self.root.parent))  # TMPDIR may sit in a checkout
        bare = subprocess.run(argv, capture_output=True, text=True, env=env)
        self.assertEqual(bare.returncode, 2, bare.stdout + bare.stderr)
        (app / config.DEPLOYED_FROM).write_text(f"{self.repo}\n")
        marked = subprocess.run(argv, capture_output=True, text=True, env=env)
        self.assertEqual(marked.returncode, 0, marked.stdout + marked.stderr)
        job = db.queue_rows(self.conn)[-1]
        self.assertEqual((job["repo"], job["base_sha"]), (str(self.repo), self.base))

    def test_a_worker_that_lost_its_lease_records_nothing(self):
        task = db.tasks(self.conn, 1)[3]["id"]
        job = db.enqueue(self.conn, task, "attempt", str(self.repo), self.base, "m")

        def taken(conn, cfg, j):  # the watchdog expired the lease and another worker leased it meanwhile
            with conn:
                conn.execute("UPDATE queue SET leased_by = 'other' WHERE id = ?", (j["id"],))
            return "done", {"mine": True}

        self.drain(run=taken)
        row = db.queue_rows(self.conn)[0]
        self.assertEqual((row["id"], row["state"], row["leased_by"], row["result"]), (job, "leased", "other", None))

    def test_a_busy_gpu_holds_local_jobs_but_not_checks(self):
        task = db.tasks(self.conn, 1)[3]["id"]
        db.enqueue(self.conn, task, "attempt", str(self.repo), self.base, "m")
        (self.repo / "notes.md").write_text("fixed\n")
        self.cli("report", str(self.sid), "--seq", "1", "--state", "done", "--note", "x")
        ran = worker.serve(self.conn, CFG, "w", drain=True, gpu=lambda: GPU_BUSY, log=quiet)
        self.assertEqual(ran, 1)
        self.assertEqual([(j["kind"], j["state"]) for j in db.queue_rows(self.conn)], [("attempt", "queued"), ("verify", "done")])
        beat = db.workers(self.conn)[0]
        self.assertEqual((beat["name"], beat["state"]), ("w", "waiting-gpu"))
        self.assertIn("900 MiB available", beat["detail"])
        # what Ollama already holds counts as available: its model is the one the job will use
        loaded = [{"name": "m", "size_vram": 3000 * 1024 * 1024}]
        self.assertTrue(worker.gpu_state(5500, free_vram=lambda: 3000, loaded=lambda: loaded)["ok"])
        self.assertFalse(worker.gpu_state(5500, free_vram=lambda: 3000, loaded=lambda: [])["ok"])
        self.assertTrue(worker.gpu_state(5500, free_vram=lambda: None, loaded=lambda: None)["ok"])  # no nvidia-smi

    def test_a_check_past_its_timeout_dies_with_its_whole_process_group_and_sees_no_api_key(self):
        pidfile = self.root / "bg.pid"
        started = time.monotonic()
        code, out = worker.run_check(self.root, f"sleep 60 & echo $! > {pidfile}; wait", 1)
        # Killing only the shell leaves the sleep holding the output pipe, and the worker waits out its 60 s.
        self.assertLess(time.monotonic() - started, 15)
        self.assertEqual(code, 124)
        self.assertIn("timed out after 1s", out)
        pid = int(pidfile.read_text())

        def gone():  # exited, or a zombie awaiting its reaper
            try:
                return Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[0] == "Z"
            except (FileNotFoundError, ProcessLookupError):  # reaped before the open, or between the open and the read
                return True

        for _ in range(50):
            if gone():
                break
            subprocess.run(["sleep", "0.05"])
        self.assertTrue(gone())  # the background sleep, not only the shell that started it
        with unittest.mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": "sk-test"}):
            self.assertEqual(worker.run_check(self.root, 'test -z "$ANTHROPIC_API_KEY"', 10)[0], 0)

    def test_external_sessions_arc_close_and_queue_add_through_the_cli(self):
        self.assertEqual(self.cli("arc", "close", "a"), (2, "juniper-orch: arc a has tasks not done: #1 new, #2 new, #3 new, #4 new\n"))
        with self.conn:
            self.conn.execute("UPDATE tasks SET state = 'done'")
        self.assertEqual(self.cli("arc", "close", "a")[0], 0)
        self.assertEqual(db.get_arc(self.conn, "a")["state"], "closed")
        code, out = self.cli("queue", "add", "a", "4", "--kind", "attempt", "--model", "m")
        self.assertEqual(code, 2)
        self.assertIn("refused: the task has not been triaged", out)
        with unittest.mock.patch.dict(os.environ, {"GIT_CEILING_DIRECTORIES": str(self.root.parent)}):  # TMPDIR may sit in a checkout
            code, out = self.cli("session", "external", "a", "--cwd", str(self.root), "--name", "x")
        self.assertEqual(code, 2)
        self.assertIn("is not a git checkout", out)


class WatchdogTests(unittest.TestCase):
    """One watchdog pass (§7.5): each check fires on its own fault, a healthy state has no finding."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.worktrees = self.root / "worktrees"
        self.worktrees.mkdir()
        self.conn = db.connect(self.root / "s.db")
        self.addCleanup(self.conn.close)
        arc = db.add_arc(self.conn, "a", "A", "text")
        self.task = db.add_task(self.conn, arc, "t")
        self.probes = {"up": lambda: True, "gpu": lambda: GPU_FREE, "disk": lambda p: shutil._ntuple_diskusage(100 * 1024**3, 0, 100 * 1024**3)}

    def inspect(self, **probes):
        return watchdog.inspect(self.conn, CFG, self.worktrees, self.root, **{**self.probes, **probes})

    def test_a_healthy_state_has_no_finding_and_each_fault_its_own(self):
        db.heartbeat(self.conn, "w", 1, "idle")
        findings, metrics = self.inspect()
        self.assertEqual(findings, [])
        self.assertEqual(metrics["ollama_up"], [({}, 1)])

        old = "2026-01-01T00:00:00Z"
        with self.conn:
            self.conn.execute("UPDATE workers SET heartbeat_at = ?", (old,))
            self.conn.execute("INSERT INTO attempts (task_id, kind, model, base_sha, created_at) VALUES (?, 'shadow', 'm', 'sha', ?)", (self.task, old))
            self.conn.execute("UPDATE tasks SET state = 'verifying' WHERE id = ?", (self.task,))
        db.enqueue(self.conn, self.task, "attempt", "/r", "sha", "m")
        stale = self.worktrees / f"{sandbox.PREFIX}proj--t1--20260101-000000"
        stale.mkdir()
        os.utime(stale, (0, 0))
        (self.worktrees / f"{sandbox.PREFIX}proj--t2--fresh").mkdir()
        findings, metrics = self.inspect(up=lambda: False, disk=lambda p: shutil._ntuple_diskusage(100 * 1024**3, 99 * 1024**3, 1024**3))
        got = {(f["check"], f["severity"]) for f in findings}
        self.assertEqual(got, {("worker", "alert"), ("ollama", "alert"), ("attempts", "alert"), ("verifying", "alert"), ("sandboxes", "alert"), ("disk", "alert")})
        self.assertEqual(sum(1 for f in findings if f["check"] == "sandboxes"), 1)  # the fresh one is not orphaned
        self.assertEqual({lab["stale"]: n for lab, n in metrics["sandboxes"]}, {"false": 1, "true": 1})

    def test_expired_leases_are_returned_and_a_gpu_wait_is_reported(self):
        db.heartbeat(self.conn, "w", 1, "waiting-gpu", "900 MiB available, 5500 needed")
        job = db.enqueue(self.conn, self.task, "attempt", "/r", "sha", "m")
        with self.conn:
            self.conn.execute("UPDATE queue SET created_at = '2026-01-01T00:00:00Z' WHERE id = ?", (job,))
        db.enqueue(self.conn, self.task, "verify", "/r", "sha")
        db.lease(self.conn, "w", -5, local_ok=False)
        findings, _ = self.inspect()
        self.assertEqual([(f["check"], f["severity"]) for f in findings], [("leases", "warn"), ("gpu", "warn")])
        self.assertEqual([j["state"] for j in db.queue_rows(self.conn)], ["queued", "queued"])

    def test_the_cli_records_the_pass_writes_the_textfile_and_exits_1_on_an_alert(self):
        try:
            import prometheus_client  # noqa: F401
        except ImportError:
            self.skipTest("prometheus_client is not installed")
        textfile = self.root / "metrics" / "juniper_orch.prom"
        db.enqueue(self.conn, self.task, "verify", "/r", "sha")
        out = io.StringIO()
        with unittest.mock.patch.object(watchdog, "ollama_up", lambda: True), unittest.mock.patch.object(watchdog.worker, "gpu_state", lambda _: GPU_FREE), contextlib.redirect_stdout(out):
            code = cli.main(["--db", str(self.root / "s.db"), "watchdog", "--worktrees", str(self.worktrees), "--textfile", str(textfile)])
        self.assertEqual(code, 1)  # no worker has run: an alert
        self.assertIn("alert worker: no worker has ever run", out.getvalue())
        text = textfile.read_text()
        self.assertIn('juniper_orch_queue_jobs{kind="verify",state="queued"} 1.0', text)
        self.assertIn("juniper_orch_ollama_up 1.0", text)
        self.assertIn('juniper_orch_watchdog_findings{severity="alert"} 1.0', text)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            cli.main(["--db", str(self.root / "s.db"), "status"])
        self.assertIn("queue: queued 1", out.getvalue())
        self.assertIn("1 alert(s)\n  alert worker: no worker has ever run", out.getvalue())


class PersonaTests(unittest.TestCase):
    def test_every_command_the_persona_runs_exists(self):
        text = (REPO / ".claude" / "agents" / "orchestrator.md").read_text()
        procedure = text[text.index("## Procedure") : text.index("## Never")]
        choices = set(next(a for a in cli.build_parser()._actions if isinstance(a, argparse._SubParsersAction)).choices)
        named = {span.split()[0] for span in re.findall(r"`([^`]+)`", procedure) if not span.startswith(("-", "~")) and "/" not in span.split()[0]}
        self.assertTrue(named)
        self.assertEqual(named - choices, set())


if __name__ == "__main__":
    unittest.main()

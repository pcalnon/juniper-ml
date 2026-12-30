#!/usr/bin/env python3
"""Regression gate: only Dependabot alerts on timestamped lockfile snapshots are dismissed.

``conf/requirements_ci_<stamp>.txt`` records a past CI environment and nothing installs from it, yet
an alert on one makes Dependabot's security update rewrite every snapshot and lower the live pin
(juniper-ml#3062, #3184). ``util/dependabot_snapshot_alert_dismiss.py`` dismisses those alerts. It
must never dismiss an alert on the live ``conf/requirements_ci.txt`` or on any other manifest, must
change nothing without ``--apply``, and must report a refused dismissal. The daily workflow must run
it with a GitHub App token, because the built-in token cannot write Dependabot alerts.

The script is run against a fake ``gh`` that records every call.

Run: python3 -m unittest -v tests/test_dependabot_snapshot_alert_dismiss.py

Project: juniper-ml
Author: Paul Calnon (authored via Amp)
Created: 2026-12-29
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

from tests.redacted_env import RedactedEnv

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "util" / "dependabot_snapshot_alert_dismiss.py"
WORKFLOW = REPO_ROOT / ".github" / "workflows" / "dependabot-snapshot-alerts.yml"

# number -> manifest path. 2, 5 and 9 are snapshots; every other alert must stay open.
ALERTS = {
    1: "conf/requirements_ci.txt",
    2: "conf/requirements_ci_2026-05-25_09-31-00.txt",
    3: "pyproject.toml",
    5: "conf/conda_environment_ci_2026-08-10_08-37-22.yaml",
    6: "conf/conda_environment_ci.yaml",
    7: "juniper-service-core/requirements.lock",
    9: "conf/requirements_ci_2026-12-28_08-14-04.txt",
}
SNAPSHOT_ALERTS = [2, 5, 9]

# Stands in for `gh`: logs its argv, serves the alert list (already in the script's --jq shape), and
# refuses the PATCH for any alert number listed in FAKE_GH_REFUSE.
FAKE_GH = """#!{python}
import json, os, sys
args = sys.argv[1:]
with open(os.environ["FAKE_GH_LOG"], "a", encoding="utf-8") as log:
    log.write(json.dumps(args) + "\\n")
if "PATCH" in args:
    number = next(a for a in args if "/dependabot/alerts/" in a).rsplit("/", 1)[1]
    if number in os.environ.get("FAKE_GH_REFUSE", "").split():
        sys.stderr.write("gh: Resource not accessible by integration (HTTP 403)\\n")
        sys.exit(1)
    sys.exit(0)
if os.environ.get("FAKE_GH_LIST_FAILS"):
    sys.stderr.write("gh: Not Found (HTTP 404)\\n")
    sys.exit(1)
sys.stdout.write(os.environ["FAKE_GH_ALERTS"])
"""


class DependabotSnapshotAlertDismissTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="dependabot-snapshot-alerts-"))
        self.addCleanup(lambda: shutil.rmtree(self.tmp, ignore_errors=True))
        bindir = self.tmp / "bin"
        bindir.mkdir()
        gh = bindir / "gh"
        gh.write_text(FAKE_GH.format(python=sys.executable), encoding="utf-8")
        gh.chmod(0o755)
        self.log = self.tmp / "gh.log"
        self.log.touch()
        listing = "".join(json.dumps({"number": n, "manifest_path": p, "package": "pip", "ghsa": f"GHSA-{n:04d}"}) + "\n" for n, p in ALERTS.items())
        self.env = RedactedEnv(os.environ, PATH=f"{bindir}{os.pathsep}{os.environ['PATH']}", FAKE_GH_LOG=str(self.log), FAKE_GH_ALERTS=listing)
        self.env.pop("GITHUB_REPOSITORY", None)

    def run_script(self, *args: str, **env: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True, timeout=120, env=RedactedEnv(self.env, **env))

    def calls(self) -> list[list[str]]:
        return [json.loads(line) for line in self.log.read_text(encoding="utf-8").splitlines()]

    def patched(self) -> list[int]:
        return [int(next(a for a in call if "/dependabot/alerts/" in a).rsplit("/", 1)[1]) for call in self.calls() if "PATCH" in call]

    def assert_exit(self, cp: subprocess.CompletedProcess, code: int) -> None:
        self.assertEqual(cp.returncode, code, f"stdout:\n{cp.stdout}\nstderr:\n{cp.stderr}")

    def test_without_apply_it_lists_the_snapshot_alerts_and_changes_nothing(self) -> None:
        cp = self.run_script("--repo", "octo/repo")
        self.assert_exit(cp, 0)
        self.assertEqual(self.patched(), [])
        self.assertEqual([line.split()[2] for line in cp.stdout.splitlines() if line.startswith("WOULD DISMISS:")], [f"#{n}" for n in SNAPSHOT_ALERTS])
        self.assertIn("7 open alert(s): 3 on lockfile snapshots, 4 on other manifests left open.", cp.stdout)
        (listing,) = self.calls()
        self.assertIn("--paginate", listing)
        self.assertTrue(any(a.startswith("repos/octo/repo/dependabot/alerts?") and "state=open" in a for a in listing), listing)

    def test_apply_dismisses_exactly_the_snapshot_alerts_as_not_used(self) -> None:
        cp = self.run_script("--apply", GITHUB_REPOSITORY="octo/repo")  # the workflow's default repo
        self.assert_exit(cp, 0)
        self.assertEqual(self.patched(), SNAPSHOT_ALERTS)
        for call in self.calls():
            if "PATCH" not in call:
                continue
            self.assertTrue(any(a.startswith("repos/octo/repo/dependabot/alerts/") for a in call), call)
            fields = dict(a.split("=", 1) for a in call if "=" in a)
            self.assertEqual((fields["state"], fields["dismissed_reason"]), ("dismissed", "not_used"))
            self.assertTrue(0 < len(fields["dismissed_comment"]) <= 280, "GitHub caps dismissed_comment at 280 characters")
        self.assertEqual(cp.stdout.count("DISMISSED: #"), 3)

    def test_a_refused_dismissal_is_reported_and_the_rest_still_run(self) -> None:
        cp = self.run_script("--repo", "octo/repo", "--apply", FAKE_GH_REFUSE="5")
        self.assert_exit(cp, 1)
        self.assertEqual(self.patched(), SNAPSHOT_ALERTS)
        self.assertIn("FAILED: #5 conf/conda_environment_ci_2026-08-10_08-37-22.yaml", cp.stderr)
        self.assertIn("Resource not accessible by integration", cp.stderr)
        self.assertEqual(cp.stdout.count("DISMISSED: #"), 2)

    def test_a_failed_listing_exits_2_and_dismisses_nothing(self) -> None:
        cp = self.run_script("--repo", "octo/repo", "--apply", FAKE_GH_LIST_FAILS="1")
        self.assert_exit(cp, 2)
        self.assertEqual(self.patched(), [])
        self.assertIn("listing Dependabot alerts for octo/repo failed", cp.stderr)

    def test_no_repository_is_a_usage_error(self) -> None:
        cp = self.run_script("--apply")
        self.assert_exit(cp, 2)
        self.assertEqual(self.calls(), [])


class DependabotSnapshotAlertsWorkflowTest(unittest.TestCase):
    """The daily run: an App token that may write Dependabot alerts, and no pull-request trigger."""

    def test_the_workflow_applies_the_script_with_an_app_token_and_never_runs_on_a_pull_request(self) -> None:
        doc = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
        triggers = doc.get("on", doc.get(True))  # PyYAML reads the bare key `on` as True
        self.assertEqual(set(triggers), {"schedule", "workflow_dispatch"})
        self.assertEqual(doc["permissions"], {"contents": "read"})
        steps = doc["jobs"]["dismiss"]["steps"]
        (mint,) = [s for s in steps if s.get("uses", "").startswith("actions/create-github-app-token@")]
        # GITHUB_TOKEN can only read Dependabot alerts; the PATCH needs the App's vulnerability-alerts: write.
        self.assertEqual(mint["with"]["permission-vulnerability-alerts"], "write")
        self.assertEqual([k for k in mint["with"] if k.startswith("permission-")], ["permission-vulnerability-alerts"])
        self.assertNotIn("owner", mint["with"])
        self.assertNotIn("repositories", mint["with"])
        (run,) = [s for s in steps if "dependabot_snapshot_alert_dismiss.py" in s.get("run", "")]
        self.assertIn("--apply", run["run"])
        self.assertEqual(run["env"]["GH_TOKEN"], f"${{{{ steps.{mint['id']}.outputs.token }}}}")


if __name__ == "__main__":
    unittest.main()

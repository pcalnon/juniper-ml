#!/usr/bin/env python3
"""Create or update the standard ruleset pair on the four private Juniper repos, copied from juniper-ml's.

Project:     juniper-ml
Sub-Project: ecosystem rulesets
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-27
Status:      ad-hoc, single use (ruleset parity for the private repos)
Related:     notes/JUNIPER_2026-12-27_JUNIPER-ECOSYSTEM_RULESET-PARITY-ALL-14-REPOS.md

Usage:       python3 util/ad-hoc/2026-12-27_private_repo_rulesets.py [--repo NAME ...] [--apply]

Reads juniper-ml's live rulesets and builds each private repo's pair from them. Without --apply it prints the
bodies it would send (the dry run) and changes nothing. A ruleset a repo already has is compared with the body
built here: one that matches is left alone, so a second run changes nothing, and one that differs is replaced
(PUT). The first run (2026-12-27) created all eight; the second gave juniper-k8s and juniper-slacker their
required checks once their first workflows had run.

`<repo>-rules` keeps juniper-ml-rules' conditions, rules and bypass actors, with these differences:

* `code_scanning` and `code_quality` are left out. Code scanning is not enabled on these repos (the code-scanning
  API answers 403 "Code scanning is not enabled for this repository", 2026-12-27), and the account is a user
  account, which cannot buy GitHub Code Security for a private repo. Either rule would wait forever on a result
  no tool uploads.
* `required_status_checks` names the contexts the repo's own workflows publish (CHECKS). A repo with an empty
  list gets no such rule: a required context nothing reports would block every merge.
* The juniper-release-train app is not a bypass actor. Its installation covers the 8 publishing repos only, and
  GitHub refuses an Integration actor whose app is not installed on the repository (422).

`juniper-no-direct-push` is copied as is.

Before anything else, each required context is checked against the check runs of the repo's three most recently
updated pull requests: a context GitHub Actions published on none of them stops the script.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys

OWNER, SOURCE = "pcalnon", "juniper-ml"
ACTIONS_APP = 15368  # GitHub Actions, as juniper-ml's contexts name it
DROPPED_RULES = {"code_scanning", "code_quality"}
NARROW = ["~DEFAULT_BRANCH"]

_PYTHONS = ("3.12", "3.13", "3.14")
CHECKS: dict[str, list[str]] = {
    # ci.yml and pr-base-branch-guard.yml. The Python 3.15 leg is informational (continue-on-error) and stays out.
    "juniper-harcot": [
        "Quality Gate",
        "Pre-commit",
        "Documentation Lints",
        *(f"Unit Tests + Coverage (Python {v})" for v in _PYTHONS),
        "Contract Tests (juniper-ml runner)",
        "Build Package",
        "Guard PR base branch",
    ],
    "juniper-cambium": [
        "Quality Gate",
        "Pre-commit",
        *(f"Unit Tests + Coverage ({target}, Python {v})" for target in ("model", "bench") for v in _PYTHONS),
        "Guard PR base branch",
    ],
    # ci.yml and pr-base-branch-guard.yml, both added on 2026-12-27 (juniper-k8s#16, juniper-slacker#2). Before
    # that neither repo had a workflow, and these two lists were empty.
    "juniper-k8s": ["Quality Gate", "Shell Scripts", "Inventory and Python", "Guard PR base branch"],
    "juniper-slacker": ["Quality Gate", *(f"Tests (Python {v})" for v in _PYTHONS), "Guard PR base branch"],
}


def gh(*args: str, body: dict | None = None) -> object:
    out = subprocess.run(["gh", "api", *args, *(["--input", "-"] if body is not None else [])], input=json.dumps(body) if body is not None else None, capture_output=True, text=True, check=False)
    if out.returncode != 0:
        sys.exit(f"gh api {' '.join(args)}: {out.stderr.strip()}")
    return json.loads(out.stdout) if out.stdout.strip() else None


def unpublished(repo: str, checks: list[str]) -> list[str]:
    """The contexts in `checks` that GitHub Actions published on none of the repo's three most recently updated pull requests."""
    seen: set[str] = set()
    for pull in gh(f"repos/{OWNER}/{repo}/pulls?state=all&sort=updated&direction=desc&per_page=3"):
        runs = gh(f"repos/{OWNER}/{repo}/commits/{pull['head']['sha']}/check-runs?per_page=100")["check_runs"]
        seen |= {r["name"] for r in runs if r["app"]["id"] == ACTIONS_APP}
    return [c for c in checks if c not in seen]


def comparable(ruleset: dict) -> str:
    """The fields a body sets, in one canonical form, so a live ruleset can be compared with a built one."""
    kept = {k: ruleset.get(k) for k in ("name", "target", "enforcement", "conditions", "bypass_actors")}
    kept["rules"] = sorted(({"type": r["type"], "parameters": r.get("parameters")} for r in ruleset["rules"]), key=lambda r: r["type"])
    return json.dumps(kept, sort_keys=True)


def bodies(repo: str, source: dict[str, dict]) -> list[dict]:
    made = []
    for name, new_name in ((f"{SOURCE}-rules", f"{repo}-rules"), ("juniper-no-direct-push", "juniper-no-direct-push")):
        src = source[name]
        if src["conditions"]["ref_name"]["include"] != NARROW:
            sys.exit(f"{SOURCE}'s {name} is scoped {src['conditions']['ref_name']['include']}, not {NARROW}: refusing to copy it")
        rules = []
        for rule in src["rules"]:
            if new_name != name and rule["type"] in DROPPED_RULES:
                continue
            if rule["type"] == "required_status_checks":
                if not CHECKS[repo]:
                    continue
                rule = {**rule, "parameters": {**rule["parameters"], "required_status_checks": [{"context": c, "integration_id": ACTIONS_APP} for c in CHECKS[repo]]}}
            rules.append(rule)
        actors = [a for a in src.get("bypass_actors", []) if a["actor_type"] != "Integration"]
        made.append({"name": new_name, "target": src["target"], "enforcement": src["enforcement"], "conditions": src["conditions"], "bypass_actors": actors, "rules": rules})
    return made


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repo", action="append", choices=sorted(CHECKS), help="limit to this repo (repeatable; default: all four)")
    ap.add_argument("--apply", action="store_true", help="create or replace the rulesets (default: print the bodies)")
    args = ap.parse_args()
    repos = args.repo or list(CHECKS)

    for repo in repos:
        if missing := unpublished(repo, CHECKS[repo]):
            sys.exit(f"{repo}: its most recently closed pull request did not publish {missing}; requiring them would block every merge")

    source = {r["name"]: gh(f"repos/{OWNER}/{SOURCE}/rulesets/{r['id']}") for r in gh(f"repos/{OWNER}/{SOURCE}/rulesets")}
    for repo in repos:
        present = {r["name"]: r["id"] for r in gh(f"repos/{OWNER}/{repo}/rulesets")}
        for body in bodies(repo, source):
            live_id = present.get(body["name"])
            if live_id is not None and comparable(gh(f"repos/{OWNER}/{repo}/rulesets/{live_id}")) == comparable(body):
                print(f"{repo}: {body['name']} ({live_id}) already matches, left alone")
                continue
            method, path = ("POST", f"repos/{OWNER}/{repo}/rulesets") if live_id is None else ("PUT", f"repos/{OWNER}/{repo}/rulesets/{live_id}")
            if args.apply:
                made = gh("-X", method, path, body=body)
                print(f"{repo}: {body['name']} {'created' if live_id is None else 'replaced'}, id {made['id']}")
            else:
                print(f"# {repo}: {method} {path}")
                print(json.dumps(body, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

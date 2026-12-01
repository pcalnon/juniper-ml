#!/usr/bin/env python3
"""
List every juniper-ci-tools install range in a repo's workflows and pyproject.toml files, and flag the two engine traps.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon (authored via Claude Code)
Created: 2026-11-29
Status: ad-hoc -- investigation (run_tests rollout: the engine-gap survey's pin census)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-EXTRACTION-PROPOSAL.md (section 2.4, the earlier
         census); util/ad-hoc/2026-11-29_run_tests_engine_gap_survey_probe.py (the gap census this accompanies)

What it reports, per checkout (read from disk; no git, no network):

* every non-comment workflow line that names ``juniper-ci-tools`` with a version range, as ``file:line > job > step``,
  and whether the range admits 0.10.0 (the first release with ``juniper_ci_tools.run_tests``);
* every ``juniper-ci-tools`` requirement in a ``pyproject.toml`` of the checkout (root and one level down), by table;
* TRAP 1 -- a job that installs a local project with extras that (through self-references too) pull juniper-ci-tools,
  and later installs juniper-ci-tools again with a DIFFERENT range: the lane's requirements then hold two ranges;
* TRAP 2 -- a job that runs a ``python3 -m unittest`` suite in a workflow a pull request or push starts, whose
  "Install..." steps pin juniper-ci-tools below 0.10.0: the unittest lane merges every such job's installs, so the
  lane asks for a range the engine's own interpreter can never satisfy, and its install hint downgrades the engine.

Usage::

    python3 util/ad-hoc/2026-11-29_run_tests_engine_gap_survey_pin_census.py --checkout WT [--checkout WT ...]

Needs PyYAML and ``packaging`` (the survey venv has both). Exit 0 always: a census, not a gate.
"""

from __future__ import annotations

import argparse
import re
import sys
import tomllib
from pathlib import Path

import yaml
from packaging.requirements import InvalidRequirement, Requirement
from packaging.version import Version

ENGINE = Version("0.10.0")
NAME = re.compile(r"juniper[-_.]ci[-_.]tools", re.I)
QUOTED = re.compile(r"""["']?(juniper[-_.]ci[-_.]tools\s*(?:\[[^\]]*\])?\s*[<>=!~][^"'\s]*)["']?""", re.I)
JOB_KEY = re.compile(r"^  ([A-Za-z0-9_-]+):\s*(?:#.*)?$")
STEP_NAME = re.compile(r"^\s*-\s*name:\s*(.+?)\s*$")


def admits(text: str) -> str:
    try:
        req = Requirement(text)
    except InvalidRequirement:
        return "unparseable"
    return "admits 0.10.0" if req.specifier.contains(ENGINE, prereleases=True) else "EXCLUDES 0.10.0"


def workflow_pins(checkout: Path) -> list[dict]:
    rows: list[dict] = []
    for path in sorted((checkout / ".github" / "workflows").glob("*.y*ml")):
        job, step = "", ""
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            match = JOB_KEY.match(line)
            if match:
                job, step = match.group(1), ""
            match = STEP_NAME.match(line)
            if match:
                step = match.group(1).strip("'\"")
            if line.strip().startswith("#") or not NAME.search(line):
                continue
            for found in QUOTED.finditer(line.split(" #")[0]):
                text = found.group(1)
                rows.append({"where": f"{path.relative_to(checkout).as_posix()}:{number}", "job": job, "step": step, "range": text, "verdict": admits(text), "pip": "pip" in line and "install" in line})
    return rows


def pyproject_pins(checkout: Path) -> list[dict]:
    rows: list[dict] = []
    for path in sorted([checkout / "pyproject.toml", *checkout.glob("*/pyproject.toml")]):
        if not path.is_file():
            continue
        data = tomllib.loads(path.read_text(encoding="utf-8"))
        project = data.get("project") or {}
        lines = path.read_text(encoding="utf-8").splitlines()
        tables = {"dependencies": project.get("dependencies") or [], **{f"optional-dependencies.{key}": value for key, value in (project.get("optional-dependencies") or {}).items()}}
        for table, reqs in tables.items():
            for req in reqs:
                if NAME.match(str(req).strip()):
                    number = next((index + 1 for index, text in enumerate(lines) if str(req) in text), 0)
                    rows.append({"where": f"{path.relative_to(checkout).as_posix()}:{number}", "table": table, "range": str(req), "verdict": admits(str(req))})
    return rows


def extras_closure(package_dir: Path, extras: list[str]) -> list[str]:
    """Requirements an install of package_dir[extras] pulls, following self-references (name[extra,...])."""
    try:
        project = tomllib.loads((package_dir / "pyproject.toml").read_text(encoding="utf-8")).get("project") or {}
    except OSError:
        return []
    name = re.sub(r"[-_.]+", "-", str(project.get("name") or "")).lower()
    optional = project.get("optional-dependencies") or {}
    out = [str(item) for item in project.get("dependencies") or []]
    todo, seen = list(extras), set()
    while todo:
        extra = todo.pop()
        if extra in seen:
            continue
        seen.add(extra)
        for item in optional.get(extra) or []:
            try:
                req = Requirement(str(item))
            except InvalidRequirement:
                out.append(str(item))
                continue
            if re.sub(r"[-_.]+", "-", req.name).lower() == name:
                todo.extend(req.extras)
            else:
                out.append(str(item))
    return out


def traps(checkout: Path) -> list[str]:
    found: list[str] = []
    for path in sorted((checkout / ".github" / "workflows").glob("*.y*ml")):
        workflow = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        events = workflow.get(True, workflow.get("on")) or {}
        events = {events} if isinstance(events, str) else set(events)
        gating = bool(events & {"pull_request", "push"})
        rel = path.relative_to(checkout).as_posix()
        for job_id, job in (workflow.get("jobs") or {}).items():
            if not isinstance(job, dict):
                continue
            default_dir = ((job.get("defaults") or {}).get("run") or {}).get("working-directory") or ""
            via_extra: list[str] = []
            direct: list[tuple[str, str]] = []
            unittest = False
            install_ranges: list[tuple[str, str]] = []
            for step in job.get("steps") or []:
                if not isinstance(step, dict) or "run" not in step:
                    continue
                title = str(step.get("name") or "")
                run = str(step.get("run") or "")
                cwd = checkout / str(step.get("working-directory") or default_dir)
                if re.search(r"-m\s+unittest\b", run) and not title.startswith("Install"):
                    unittest = True
                for spec in re.findall(r"""pip3?\s+install\b[^\n]*?(?:-e\s+)?["']?(\.(?:/[^\s"'\[]*)?\[[^\]]+\])["']?""", run):
                    target, _, inner = spec.partition("[")
                    closure = extras_closure((cwd / target).resolve(), [part.strip() for part in inner.rstrip("]").split(",") if part.strip()])
                    via_extra += [req for req in closure if NAME.match(req.strip())]
                for match in QUOTED.finditer(run):
                    direct.append((title, match.group(1)))
                    if title.startswith("Install"):
                        install_ranges.append((title, match.group(1)))
            for title, text in direct:
                for extra_req in via_extra:
                    if Requirement(extra_req).specifier != Requirement(text).specifier:
                        found.append(f"TRAP 1  {rel} > {job_id}: the project's extras pull {extra_req!r}, and step {title!r} installs {text!r} again (two ranges in one lane's requirements)")
            if unittest and gating:
                for title, text in install_ranges:
                    if admits(text) == "EXCLUDES 0.10.0":
                        found.append(f"TRAP 2  {rel} > {job_id}: runs a python3 -m unittest suite and its step {title!r} installs {text!r}: the unittest lane requires it, the engine's interpreter (>=0.10.0) can never satisfy it, and the install hint downgrades the engine")
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("--checkout", action="append", required=True, type=Path)
    args = parser.parse_args()
    for checkout in args.checkout:
        checkout = checkout.resolve()
        print(f"\n######## {checkout.name}")
        print("workflows:")
        for row in workflow_pins(checkout):
            print(f"  {row['where']:<48} {row['job'] + ' > ' + row['step']:<80} {row['range']:<36} {row['verdict']}{'' if row['pip'] else '  (not a pip install line)'}")
        print("pyproject.toml:")
        rows = pyproject_pins(checkout)
        for row in rows:
            print(f"  {row['where']:<48} [{row['table']}] {row['range']:<36} {row['verdict']}")
        if not rows:
            print("  (no juniper-ci-tools requirement)")
        print("traps:")
        for line in traps(checkout) or ["(none)"]:
            print(f"  {line}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

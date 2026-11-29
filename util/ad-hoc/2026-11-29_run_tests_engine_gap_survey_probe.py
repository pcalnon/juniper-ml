#!/usr/bin/env python3
"""
Census every test-running workflow job of a Juniper repo through the published run_tests engine, then probe a candidate spec.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon (authored via Claude Code)
Created: 2026-11-29
Status: ad-hoc -- investigation (run_tests rollout: the engine-gap survey before one ci-tools release carries every fix)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-EXTRACTION-PROPOSAL.md (sections 2.3, 4.2-4.4);
         util/ad-hoc/2026-11-29_run_tests_juniper_data_engine_probe.py in worktree agent-a5fbf8ef4fbc39ad8 (the
         juniper-data probe this generalizes)

Why: ``rt.discover`` stops at the first ``UsageError``, so a candidate spec shows one gap per repo. ``census`` walks
every job of every workflow through the engine's own readers one job at a time -- ``lane_from_job`` for a pytest job,
``unittest_jobs`` for each ``python3 -m unittest`` step -- and catches each refusal with the engine line that raised
it. It also flags what a lane that IS read carries wrong: a ``$`` left in a requirement, an argv token or a hint (an
unexpanded variable), a package that is a symlink or a directory inside a test tree, a lane directory that is not the
root ``tests/``, a self-referencing extra the preflight does not expand, and the ``juniper-ci-tools`` ranges a lane
would ask the preflight to satisfy.

``probe`` loads a candidate thin spec (a file defining ``SPEC``) and runs ``rt.main`` in this process with
``--help``, ``--list``, ``--list all optional``, ``--dry-run all`` and ``--dry-run <lane>`` for every lane, writing
each output to ``--out``. ``--dry-run`` runs the engine's preflight (an interpreter probe that imports nothing from
the checkout) and writes nothing: no run directory, no TMPDIR. No test runs.

Usage (the venv that holds juniper-ci-tools 0.10.0 from PyPI)::

    <venv>/bin/python util/ad-hoc/2026-11-29_run_tests_engine_gap_survey_probe.py census --checkout WT
    <venv>/bin/python util/ad-hoc/2026-11-29_run_tests_engine_gap_survey_probe.py probe --checkout WT \\
        --spec tmp/run-tests-gap-survey/specs/juniper-x_run_tests.py --out tmp/run-tests-gap-survey/out/juniper-x \\
        [--python /opt/miniforge3/envs/X/bin/python] [--spec-attr SPEC]

Read-only on the checkout. Writes only under ``--out``. Refuses an engine whose sha256 is not 0.10.0's.
"""

from __future__ import annotations

import argparse
import contextlib
import hashlib
import importlib.util
import io
import itertools
import os
import re
import sys
import traceback
from pathlib import Path

PUBLISHED_SHA256 = "007a78b030879337dc769061c01d8bf26c8d98f49016b7bf66a318f28c92a3c5"  # juniper-ci-tools 0.10.0's run_tests.py
TEST_TEXT = re.compile(r"\bpytest\b|-m\s+unittest\b|coverage\s+report|--coverage-json|run_tests\.py|playwright")


def load_engine():
    from juniper_ci_tools import run_tests as rt

    digest = hashlib.sha256(Path(rt.__file__).read_bytes()).hexdigest()
    if digest != PUBLISHED_SHA256:
        raise SystemExit(f"{rt.__file__}: sha256 {digest[:12]}..., not juniper-ci-tools 0.10.0's run_tests.py")
    return rt


def raised_at(exc: BaseException) -> str:
    """The engine line that raised: the innermost frame in run_tests.py."""
    frames = [frame for frame in traceback.extract_tb(exc.__traceback__) if frame.filename.endswith("run_tests.py")]
    frame = frames[-1] if frames else traceback.extract_tb(exc.__traceback__)[-1]
    return f"run_tests.py:{frame.lineno} ({frame.name})"


def locate(path: Path, job_id: str, title: str = "") -> int:
    """The line of a job key (two-space indent under jobs:) and, given a title, of that step's name: line in it."""
    lines = path.read_text(encoding="utf-8").splitlines()
    start = next((index for index, line in enumerate(lines) if re.fullmatch(rf"  {re.escape(job_id)}:\s*(#.*)?", line)), None)
    if start is None:
        return 0
    if not title:
        return start + 1
    for index in range(start + 1, len(lines)):
        if re.match(r"  [A-Za-z0-9_-]+:\s*(#.*)?$", lines[index]):
            break  # the next job
        stripped = lines[index].strip()
        if stripped.startswith("- name:") or stripped.startswith("name:"):
            value = stripped.split("name:", 1)[1].strip().strip("'\"")
            if value == title:
                return index + 1
    return start + 1


def self_references(rt, checkout: Path, job: dict) -> list[str]:
    """Extras an editable install of this checkout pulls in only through a requirement naming the project itself."""
    found: list[str] = []
    for step in job.get("steps") or []:
        if not isinstance(step, dict):
            continue
        for line in rt.logical_lines(str(step.get("run") or "")):
            if not rt._PIP_INSTALL_TEXT.search(line):
                continue
            try:
                parts = rt.install_parts(rt.split_command(line, ""))
            except rt.UsageError:
                continue
            for part in parts:
                args = rt.pip_install_args(part)
                if args is None:
                    continue
                reqs, editables = rt.parse_pip_install(args)
                for spec in [*editables, *(req for req in reqs if rt.is_local_path(req))]:
                    target, extras = rt.editable_target(spec, rt._step_cwd(checkout, job, step))
                    if not (target / "pyproject.toml").is_file():
                        continue
                    project, deps = rt.project_requirements(target, extras)
                    for dep in deps:
                        if project and rt.requirement_name(dep) == rt.normalize(project):
                            inner = re.search(r"\[([^\]]*)\]", dep)
                            missing = [extra.strip() for extra in (inner.group(1) if inner else "").split(",") if extra.strip() and extra.strip() not in extras]
                            if missing:
                                found.append(f"{spec} -> {dep} (extras not expanded: {', '.join(missing)})")
    return sorted(set(found))


def census(rt, checkout: Path) -> int:
    wf_dir = checkout / rt.WORKFLOWS
    paths = sorted([*wf_dir.glob("*.yml"), *wf_dir.glob("*.yaml")])
    print(f"engine: {rt.__file__} ({rt.ENGINE_VERSION})")
    print(f"checkout: {checkout}")
    refusals = 0
    for path in paths:
        rel = path.relative_to(checkout).as_posix()
        workflow = rt.load_workflow(path)
        events = rt.workflow_events(workflow)
        gating = bool(events & rt.GATING_EVENTS)
        jobs_map = workflow.get("jobs") or {}
        workflow_env = rt.env_block(workflow.get("env"), {})
        for job_id, job in jobs_map.items():
            if not isinstance(job, dict):
                continue
            text = "\n".join(str(step.get("run") or "") for step in job.get("steps") or [] if isinstance(step, dict))
            if not TEST_TEXT.search(text):
                continue
            where = f"{rel}:{locate(path, str(job_id))} > {job_id}"
            other = rt.other_event_only(job)
            print(f"\n== {where}  events={','.join(sorted(events))}{'' if gating else ' (NOT gating: its lanes are optional)'}{f'  if-only={other}' if other else ''}")
            # the unittest reader, step by step
            for step in job.get("steps") or []:
                if not isinstance(step, dict) or "run" not in step:
                    continue
                title = str(step.get("name") or "")
                script = str(step.get("run") or "")
                if not re.search(r"-m\s+unittest\b", script) or title.startswith("Install"):
                    continue
                at = f"{rel}:{locate(path, str(job_id), title)}"
                try:
                    found = rt.unittest_jobs(script, rt._step_cwd(checkout, job, step), f"{rel} > {job_id} > {title}", itertools.count())
                except rt.UsageError as exc:
                    refusals += 1
                    print(f"   UNITTEST-REFUSED  step {title!r} ({at}) at {raised_at(exc)}: {exc}")
                else:
                    print(f"   unittest  step {title!r} ({at}): {len(found)} suite(s){' (other-event-only: ' + rt.other_event_only(step) + ')' if rt.other_event_only(step) else ''}")
            # the pytest-lane reader
            try:
                lane = rt.lane_from_job(str(job_id), path, str(job_id), job, checkout, itertools.count(), workflow_env)
            except rt.UsageError as exc:
                refusals += 1
                print(f"   LANE-REFUSED at {raised_at(exc)}: {exc}")
                continue
            if lane is None:
                print("   no lane: lane_from_job found no pytest step it reads (pytest only in a left-out, other-event or unittest step?)")
                continue
            flags: list[str] = []
            for step in lane.jobs[0].steps:
                bad = [token for token in step.argv if "$" in token]
                if bad:
                    flags.append(f"argv of {step.label} keeps {bad}")
                bad_hints = [hint for hint in step.hints if "$" in hint]
                if bad_hints:
                    flags.append(f"hints of {step.label} keep {bad_hints}")
            bad_reqs = [req for req in lane.requirements if "$" in req or "{{" in req]
            if bad_reqs:
                flags.append(f"requirements keep unexpanded text: {bad_reqs}")
            for name, pkg in lane.packages.items():
                if pkg.is_symlink():
                    flags.append(f"package {name} is a symlink ({pkg.relative_to(checkout).as_posix()} -> {os.readlink(pkg)})")
                elif "tests" in pkg.relative_to(checkout).parts:
                    flags.append(f"package {name} is a directory inside a test tree ({pkg.relative_to(checkout).as_posix()})")
            ci_tools = [req for req in lane.requirements if rt.requirement_name(req) == "juniper-ci-tools"]
            if ci_tools:
                flags.append(f"juniper-ci-tools ranges the preflight checks: {ci_tools}")
            selfref = self_references(rt, checkout, job)
            if selfref:
                flags.append("self-referencing extras: " + "; ".join(selfref))
            pdir = lane.package_dir.relative_to(checkout).as_posix() if lane.package_dir else None
            if pdir not in (None, "tests"):
                flags.append(f"lane directory is {pdir}, not the root tests/")
            print(f"   lane ok: {len(lane.jobs[0].steps)} step(s) {[step.label for step in lane.jobs[0].steps]}; dir {pdir}; packages {sorted(lane.packages)}; pythonpath {[p.relative_to(checkout).as_posix() or '.' for p in lane.pythonpath]}; {len(lane.requirements)} requirement(s)")
            for step in lane.jobs[0].steps:
                rule = f"  [exit {','.join(map(str, step.tolerated))} passes]" if step.tolerated else ""
                env = "".join(f"{key}={value} " for key, value in step.env.items())
                print(f"      $ {env}{' '.join(step.argv)}  (in {step.cwd.relative_to(checkout).as_posix() or '.'}){rule}")
            if lane.left_out:
                print(f"      left out: {'; '.join(lane.left_out)}")
            if lane.env:
                print(f"      lane env keys: {sorted(lane.env)}")
            for flag in flags:
                print(f"   FLAG  {flag}")
    print(f"\n{refusals} refusal(s)")
    return 1 if refusals else 0


def run_main(rt, spec, argv: list[str]) -> tuple[int, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = rt.main(spec, argv)
        except SystemExit as exc:  # --help, argparse errors
            code = exc.code if isinstance(exc.code, int) else 0
        except Exception as exc:  # noqa: BLE001 -- an engine crash is a finding, not a probe failure
            code = -1
            err.write(f"ENGINE CRASH {type(exc).__name__}: {exc}\n{traceback.format_exc()}")
    return code, out.getvalue() + (("\n[stderr]\n" + err.getvalue()) if err.getvalue() else "")


def probe(rt, checkout: Path, spec_path: Path, attr: str, out_dir: Path, python: str | None) -> int:
    module_spec = importlib.util.spec_from_file_location(f"candidate_{spec_path.stem.replace('-', '_')}", spec_path)
    module = importlib.util.module_from_spec(module_spec)
    sys.modules[module_spec.name] = module
    module_spec.loader.exec_module(module)
    spec = getattr(module, attr)
    out_dir.mkdir(parents=True, exist_ok=True)
    base = ["--checkout", str(checkout), "--color", "never"]
    py = ["--python", python] if python else []
    runs: list[tuple[str, list[str]]] = [("help", ["--help"]), ("list", [*base, "--list"]), ("list-all-optional", [*base, "--list", "all", "optional"]), ("dry-run-all", [*base, *py, "--dry-run", "all"])]
    try:
        lanes = rt.discover(checkout, spec)
    except rt.UsageError as exc:
        lanes = {}
        print(f"discover refused at {raised_at(exc)}: {exc}")
    runs += [(f"dry-run-{name}", [*base, *py, "--dry-run", name]) for name in lanes]
    print(f"spec {spec_path.name}:{attr}; {len(lanes)} lane(s): {', '.join(lanes) or '-'}")
    worst = 0
    for label, argv in runs:
        code, text = run_main(rt, spec, argv)
        (out_dir / f"{attr}_{label}.out").write_text(f"$ run_tests.py {' '.join(argv)}\n[exit {code}]\n{text}", encoding="utf-8")
        refused = [line.strip() for line in text.splitlines() if "REFUSED" in line and not line.strip().startswith("[")]
        unavailable = [line.strip() for line in text.splitlines() if line.strip().startswith("UNAVAILABLE:")]
        print(f"  {label:<34} exit {code}" + (f"  {len(refused)} REFUSED line(s)" if refused else "") + (f"  {len(unavailable)} UNAVAILABLE step(s)" if unavailable else ""))
        if code not in (0,):
            first = next((line for line in text.splitlines() if line.startswith("run_tests.py:") or "ENGINE CRASH" in line), "")
            if first:
                print(f"      {first[:400]}")
        worst = max(worst, 0 if code == 0 else 1)
    return worst


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    sub = parser.add_subparsers(dest="cmd", required=True)
    one = sub.add_parser("census")
    one.add_argument("--checkout", required=True, type=Path)
    two = sub.add_parser("probe")
    two.add_argument("--checkout", required=True, type=Path)
    two.add_argument("--spec", required=True, type=Path)
    two.add_argument("--spec-attr", default="SPEC")
    two.add_argument("--out", required=True, type=Path)
    two.add_argument("--python", help="the interpreter the dry runs' preflight asks (default: this one)")
    args = parser.parse_args()
    rt = load_engine()
    checkout = args.checkout.resolve()
    if args.cmd == "census":
        return census(rt, checkout)
    return probe(rt, checkout, args.spec.resolve(), args.spec_attr, args.out.resolve(), args.python)


if __name__ == "__main__":
    sys.exit(main())

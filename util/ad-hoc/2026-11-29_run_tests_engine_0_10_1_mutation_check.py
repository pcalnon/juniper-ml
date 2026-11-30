#!/usr/bin/env python3
"""
Prove juniper-ci-tools' tests/test_run_tests.py binds each of the run_tests 0.10.1 fixes, and a few half-fixes.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon (authored via Claude Code)
Created: 2026-11-29
Status: ad-hoc -- the run_tests engine 0.10.1 fixes (juniper_ci_tools.run_tests; reports/2026-11-29_run-tests-engine-gap-survey/findings.txt § 1 and § 4)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-26_run_tests_engine_mutation_check.py (the 0.10.0 engine's 41 mutants, which this is
         modelled on and which still apply); juniper-ci-tools/CHANGELOG.md [Unreleased] (the fixes)

A green suite proves the engine and its suite agree; it does not prove the suite would notice a fix being undone.
For the control and for each mutant this copies ``--package`` (``juniper_ci_tools/``, ``tests/`` and
``pyproject.toml``) into ``--work/<name>/juniper-ci-tools/``, applies one textual mutation to the copy's
``juniper_ci_tools/run_tests.py`` (refused unless the old text occurs exactly once), and runs the copy's
``tests/test_run_tests.py`` with ``-x``, the copy first on PYTHONPATH. A mutant the suite fails is KILLED, and the
first failing test is named; one it passes SURVIVED. The unmutated control must pass, or nothing the mutants say
means anything. Each mutant reverts one fix of the survey's 0.10.1 list (G1, G2, G4, G5a, G9, G10, G11, G12, G16-G20)
or makes one of the half-fixes a reviewer could mistake for it (the narrower GAP2 patch of
util/ad-hoc/2026-11-29_run_tests_juniper_data_patched_engine_trial.py among them). The ``g10-`` mutants after
``g10-upper-bound`` cover G10's direction, from the review of the first push: a juniper-ci-tools range of newer
releases only is offered, since installing it upgrades the engine (``g10-upgrade-withheld`` withholds it again), and
a ``!=`` hole around the engine is withheld without the move-the-pin advice. ``--select`` runs only the tests a
pytest ``-k`` expression selects, which shows that those tests kill a mutant on their own, not just the first
test ``-x`` stops at.

Every run has an address-space limit (``--memory-limit``, default 4 GiB) and a timeout. A TIMEOUT counts as not
killed, except for a mutant in ``HANGS``: one whose undone fix is a loop guard (G11's cycle guard), so the suite can
only notice it by never finishing. Those get ``--hang-timeout`` (default 90 s, the suite takes about 30), and a
timeout is reported as ``KILLED (hung)``: CI would fail the job on its timeout. The suite's fake checkouts land in
the per-mutant directory's own ``tmp``.

Usage: python3 util/ad-hoc/2026-11-29_run_tests_engine_0_10_1_mutation_check.py --work DIR [--package DIR] [-j N] [--only NAME ...] [--select EXPR]
Exit: 0 when the control passes and every mutant is killed; 1 otherwise. Writes nothing under the system temp dir.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess  # nosec B404 - runs pytest on a copy, fixed argv
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ENGINE = Path("juniper_ci_tools") / "run_tests.py"
# Set an address-space limit (argv[1], bytes) on this process, then exec the interpreter with the rest of argv.
_LIMITED = "import os, resource, sys; limit = int(sys.argv[1]); resource.setrlimit(resource.RLIMIT_AS, (limit, limit)); os.execv(sys.executable, [sys.executable, *sys.argv[2:]])"

# (name, old text, new text): each undoes one fix, or makes one half-fix.
MUTANTS = [
    # G1: rc=0; CMD || rc=$?; blocks that report or exit 0; exit "$rc"
    ("g1-initialised-form", "    elif len(text) > 1 and _RC_INIT.fullmatch(text[0]):", "    elif False:"),
    ("g1-report-only-blocks", '            elif initialised and text[index + 1] == "fi":', '            elif False and text[index + 1] == "fi":'),
    ("g1-report-only-everywhere", '            elif initialised and text[index + 1] == "fi":', '            elif text[index + 1] == "fi":'),
    ("g1-no-codes-everywhere", "        if (codes or initialised) and index == len(text) - 1", "        if index == len(text) - 1"),
    ("g1-any-initial-value", '_RC_INIT = re.compile(r"([A-Za-z_]\\w*)=0")', '_RC_INIT = re.compile(r"([A-Za-z_]\\w*)=\\d+")'),
    # G2: pytest's prepend rule for a lane directory inside packages
    ("g2-no-walk", "    while top.parent not in (checkout, top) and (top.parent / \"__init__.py\").is_file():", "    while False:"),
    ("g2-no-base-check", " and top.name not in packages and (top.parent == checkout or top.parent in pythonpath):", " and top.name not in packages:"),
    ("g2-replaces-an-install", " and top.name not in packages and (top.parent == checkout or top.parent in pythonpath):", " and (top.parent == checkout or top.parent in pythonpath):"),
    ("g2-trial-patch", "    top = _top_package(package_dir, checkout) if package_dir is not None else None", "    top = package_dir if package_dir is not None and (package_dir / \"__init__.py\").is_file() else None"),
    # G4: a job's own checkout under a path:
    ("g4-no-own-path", "    here = _own_checkout_path(job, project)\n    pythonpath", '    here = ""\n    pythonpath'),
    ("g4-any-checkout-is-own", '        if repository and repository != "${{ github.repository }}" and not (project and normalize(repository.rsplit("/", 1)[-1]) == normalize(project)):', "        if False:"),
    ("g4-repo-by-name", 'and not (project and normalize(repository.rsplit("/", 1)[-1]) == normalize(project)):', "and not False:"),
    ("g4-prefix-not-path", '    if own and (text == own or text.startswith(own + "/")):', "    if own and text.startswith(own):"),
    ("g4-unittest-lane", "                here = _own_checkout_path(job, found.project)\n                job_env", '                here = ""\n                job_env'),
    # G5a: a requirement that still names a variable is unchecked
    ("g5a-vacuous-pass", '    if "$" in requirement:\n        names', '    if False:\n        names'),
    ("g5a-install-offers-it", '            verdict.install = shlex.join([python, "-m", "pip", "install", *(item["requirement"] for item in found)])', '            verdict.install = shlex.join([python, "-m", "pip", "install", *(item["requirement"] for item in verdict.problems)])'),
    ("g5a-not-a-problem", "        verdict.problems = found + withheld", "        verdict.problems = found"),
    ("g5a-hints-offer-it", "                            reason = _withheld(requirement)", "                            reason = None"),
    ("g5a-hint-says-nothing", '            told += [f"not offered: {note}" for note in withheld]', "            told += []"),
    # G9: pip install -r FILE
    ("g9-files-skipped", "                requirements.extend(_requirements_file(cwd / name))", "                pass"),
    ("g9-nested-skipped", "            found.extend(_requirements_file(path.parent / next(group for group in nested.groups() if group), seen))", "            pass"),
    ("g9-hash-kept", "            found.append(_REQ_FILE_OPTION.split(line, maxsplit=1)[0].strip())", "            found.append(line)"),
    ("g9-step-dir-dropped", "                reqs, editables = parse_pip_install(args, cwd)", "                reqs, editables = parse_pip_install(args)"),
    # G10: never offer an install that excludes the running engine
    ("g10-pin-offered", "    note = _engine_pin_note(requirement)\n    return", '    note = ""\n    return'),
    ("g10-always-excludes", "if _has_no_engine(clauses) else f\"a range that excludes", "if False else f\"a range that excludes"),
    ("g10-minor-range", "<{major}.{minor + 1}.0", "<{major}.{minor}.1"),
    ("g10-marker-unread", '    head = requirement.split(";", 1)[0]  # a marker', "    head = requirement  # a marker"),
    ("g10-tilde-prefix", "        return left >= right and _padded(version, release[:-1])[0][: len(release) - 1] == release[:-1]", "        return left >= right"),
    ("g10-wildcard", "        return same if operator == \"==\" else not same", "        return same"),
    ("g10-upper-bound", '        if (operator == "<" and left <= right) or (operator == "<=" and left < right)', '        if (operator == "<" and left < right) or (operator == "<=" and left < right)'),
    # G10's direction: a range of newer releases only is offered (installing it upgrades the engine); a range that
    # admits older and newer releases (a != hole) is withheld, and is not told to move its pin
    ("g10-upgrade-withheld", '    if newer and not older:\n        return ""  # every release it admits is newer', '    if False:\n        return ""  # every release it admits is newer'),
    ("g10-hole-offered", "    if newer and not older:\n", "    if newer:\n"),
    ("g10-hole-moves-the-pin", "    if newer:\n", "    if False:\n"),
    ("g10-directions-swapped", "    return any(version < at for version in admitted), any(version > at for version in admitted)", "    return any(version > at for version in admitted), any(version < at for version in admitted)"),
    ("g10-no-release-just-above", "    near = ordered | {point[:-1] + (1,) for point in ordered}", "    near = ordered"),
    ("g10-no-prefix-end", "            points.add(prefix[:-1] + (prefix[-1] + 1,))", "            pass"),
    ("g10-no-zero", "    points = {(0,), engine}", "    points = {engine}"),
    # G11: self-referencing extras
    ("g11-self-reference-kept", "            if own and nested and normalize(nested.group(1)) == own:", "            if False:"),
    ("g11-extras-not-normalized", "    pending = [normalize(extra) for extra in extras]", "    pending = list(extras)"),
    ("g11-cycle-guard", "        if extra in done:\n            continue\n", ""),
    # G12: a job its if: runs only on a schedule or by hand is optional
    ("g12-job-gating", "                off_gate = _off_gate_events(job)  #", '                off_gate = ""  #'),
    ("g12-local-events", "def _off_gate_events(item: dict, gating: Iterable[str] = GATING_EVENTS) -> str:", "def _off_gate_events(item: dict, gating: Iterable[str] = LOCAL_EVENTS) -> str:"),
    ("g12-unittest-lane", " or other_event_only(job) or _off_gate_events(job, self.events):", " or other_event_only(job):"),
    # G16: test roots from the lanes' directories
    ("g16-dotted-tests-only", " if len(parts) > 1 and parts[0] in {root.split(\"/\")[0] for root in roots} else None", " if len(parts) > 1 and parts[0] == \"tests\" else None"),
    ("g16-unwired-tests-only", '        if rel.endswith(".py") and _under(rel, roots) and not held:', '        if rel.endswith(".py") and rel.startswith("tests/") and not held:'),
    ("g16-optional-holder", '        if rel.endswith(".py") and _under(rel, roots) and not held:', '        if rel.endswith(".py") and _under(rel, roots):'),
    ("g16-changed-tests-only", '        if _under(name, roots) and name.endswith(".py") and not base.startswith("test_"):', '        if name.startswith("tests/") and name.endswith(".py") and not base.startswith("test_"):'),
    ("g16-no-roots", '            roots.append("/".join(parts[: cut + 1]))', "            pass"),
    # G17: a symlinked package directory
    ("g17-links-are-packages", "            if child.is_symlink():\n                links.append(child)", "            if False:\n                links.append(child)"),
    ("g17-links-unchecked", "    targets = {path.resolve() for path in found.values()}", "    targets = set()"),
    # G18: the verdict of a run that ran nothing
    ("g18-always-k", '"NO TESTS RAN (-k matched nothing)" if keywords else "NO TESTS RAN (no test matched the selection)"', '"NO TESTS RAN (-k matched nothing)"'),
    ("g18-main-ignores-k", "    code, verdict = exit_code(ordered, interrupted, bool(args.keywords))", "    code, verdict = exit_code(ordered, interrupted)"),
    # G19: inside double quotes, any value bash reads literally
    ("g19-no-double-quotes", "        if quote == '\"':\n            return None if any(char in value for char in _DOUBLE_QUOTE_UNSAFE) else value\n", ""),
    ("g19-nothing-unsafe", "_DOUBLE_QUOTE_UNSAFE = frozenset('\"\\\\$`\\n')", "_DOUBLE_QUOTE_UNSAFE = frozenset()"),
    # G20: step_lane() applies the env: blocks and expand()
    ("g20-no-lane-env", "        return [Lane(self.name, source, path, jobs, _dedupe(requirements), env=env_set, groups=self.groups)]", "        return [Lane(self.name, source, path, jobs, _dedupe(requirements), groups=self.groups)]"),
    ("g20-no-expand", "        line = expand(line, env) if env is not None else line\n", ""),
    ("g20-unittest-step-env", "            planned.append(Planned(step.label, argv, step.cwd, step_env, step_delta, log))\n            continue", "            planned.append(Planned(step.label, argv, step.cwd, env, delta, log))\n            continue"),
    ("g20-secret-accepted", '        if unknown:\n            raise UsageError(f"{source}: sets', '        if False:\n            raise UsageError(f"{source}: sets'),
    ("g20-deps-unexpanded", "                for part in segments(split_command(expand(line, deps_env), f\"{rel} > {self.job} > {self.deps}\")):", "                for part in segments(split_command(line, f\"{rel} > {self.job} > {self.deps}\")):"),
    # Carried over: the 0.10.0 set's lane-directory mutant (util/ad-hoc/2026-11-26_run_tests_engine_mutation_check.py),
    # whose text G4 changed (_lane_dir() takes the job's own checkout path), re-anchored. Its other 40 apply unchanged.
    ("carried-lane-directory", "    package_dir = Path(os.path.normpath(checkout / directory.format(name=name))) if directory else _lane_dir(checkout, job, steps, here)", "    package_dir = _lane_dir(checkout, job, steps, here)"),
]


# Mutants the suite can only catch by hanging: the undone fix is a loop guard.
HANGS = frozenset({"g11-cycle-guard"})


def copy_package(package: Path, dest: Path) -> None:
    dest.mkdir(parents=True)
    for name in ("juniper_ci_tools", "tests"):
        shutil.copytree(package / name, dest / name, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    shutil.copy2(package / "pyproject.toml", dest / "pyproject.toml")


def run_one(name: str, old: str | None, new: str | None, package: Path, work: Path, timeout: float, memory: int, select: str | None = None) -> tuple[str, str, float, str]:
    root = work / name
    copy = root / "juniper-ci-tools"
    copy_package(package, copy)
    engine = copy / ENGINE
    if old is not None:
        text = engine.read_text(encoding="utf-8")
        if text.count(old) != 1:
            return name, f"BAD-MUTANT (old text occurs {text.count(old)} times)", 0.0, ""
        engine.write_text(text.replace(old, new), encoding="utf-8")
    env = {key: value for key, value in os.environ.items() if key not in ("PYTHONPATH", "LD_LIBRARY_PATH")}
    env["PYTHONPATH"] = str(copy)
    started = time.monotonic()
    try:
        # The child limits its own address space, then becomes pytest: no preexec_fn, which is unsafe beside threads.
        chosen = ["-k", select] if select else []
        proc = subprocess.run([sys.executable, "-c", _LIMITED, str(memory), "-m", "pytest", "-x", "-q", "-p", "no:cacheprovider", "--no-header", *chosen, "tests/test_run_tests.py"], cwd=copy, env=env, capture_output=True, text=True, timeout=timeout, check=False)  # nosec B603 - pytest on a copy, fixed argv
    except subprocess.TimeoutExpired:
        if name in HANGS:
            return name, "KILLED", time.monotonic() - started, f"(hung: no result in {timeout:.0f}s, as a loop with its guard undone does)"
        return name, "TIMEOUT", time.monotonic() - started, ""
    took = time.monotonic() - started
    tail = (proc.stdout.strip().splitlines() or [""])[-1]
    failed = next((line for line in proc.stdout.splitlines() if line.startswith("FAILED ")), "")
    if old is None:
        return name, "PASS" if proc.returncode == 0 else f"FAIL (exit {proc.returncode})", took, tail
    return name, "SURVIVED" if proc.returncode == 0 else "KILLED", took, failed or tail


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0].strip())
    parser.add_argument("--package", default=str(Path(__file__).resolve().parents[2] / "juniper-ci-tools"))
    parser.add_argument("--work", required=True, help="a new directory under a repo's gitignored tmp/")
    parser.add_argument("-j", "--jobs", type=int, default=4)
    parser.add_argument("--timeout", type=float, default=600.0)
    parser.add_argument("--hang-timeout", type=float, default=90.0, help="the timeout of a mutant in HANGS")
    parser.add_argument("--memory-limit", type=int, default=4 * 1024**3, help="address-space limit per run, in bytes")
    parser.add_argument("--only", nargs="*", default=None)
    parser.add_argument("--select", default=None, help="a pytest -k expression: run only the tests it selects, to show they kill a mutant on their own")
    args = parser.parse_args()
    package = Path(args.package).resolve()
    work = Path(args.work).absolute()
    if str(work).startswith(("/tmp", "/var/tmp")):  # tmp-path-literal: allow -- the refusal itself
        raise SystemExit(f"--work {work}: never under the system temp directory")
    if work.exists():
        raise SystemExit(f"--work {work} exists: give a new directory")
    work.mkdir(parents=True)
    chosen = [mutant for mutant in MUTANTS if args.only is None or mutant[0] in args.only]
    control = run_one("control", None, None, package, work, args.timeout, args.memory_limit, args.select)
    print(f"{control[0]:<28} {control[1]:<10} {control[2]:6.1f}s  {control[3]}", flush=True)
    if control[1] != "PASS":
        print("the unmutated control did not pass: no mutant result means anything")
        return 1
    survived = 0
    with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        for name, verdict, took, detail in pool.map(lambda mutant: run_one(*mutant, package, work, args.hang_timeout if mutant[0] in HANGS else args.timeout, args.memory_limit, args.select), chosen):
            survived += verdict != "KILLED"
            print(f"{name:<28} {verdict:<10} {took:6.1f}s  {detail}", flush=True)
    print(f"{len(chosen) - survived} of {len(chosen)} mutants killed")
    return 1 if survived else 0


if __name__ == "__main__":
    sys.exit(main())

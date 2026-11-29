#!/usr/bin/env python3
"""
Trial juniper-data's runner spec on a scratch copy of the run_tests engine with its two juniper-data gaps patched.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon (authored via Claude Code)
Created: 2026-11-29
Status: ad-hoc -- investigation (run_tests rollout, step 5.3 of section 4.3: juniper-data)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-EXTRACTION-PROPOSAL.md (section 2.3);
         util/ad-hoc/2026-11-29_run_tests_juniper_data_engine_probe.py (finds the two gaps in the published engine)

Why: juniper-ci-tools 0.10.0's engine cannot run juniper-data, for two reasons the probe script reports. This script
answers the follow-up question, before any engine release is asked for: are those two the only blockers? It reads the
INSTALLED engine (refusing anything but the published 0.10.0 file, by sha256), applies one minimal patch per gap,
writes the patched copy into ``--scratch`` (never into the engine's package, never into a conda env), and runs
``main()`` from that copy with juniper-data's spec, built in memory:

- gap 1, ``exit_rule``: also read the "capture, report, re-raise" idiom (``rc=0``; ``cmd || rc=$?``; any number of
  ``if [ "${rc}" -eq N ]; then`` blocks that only print; ``exit "${rc}"``) as the command with no accepted code;
- gap 2, ``lane_from_job``: register a lane directory as a top-level package only when its parent is the checkout
  root or one of the lane's install directories, so ``juniper_data/tests/unit`` is not the package ``unit``.

Usage (the venv that has the published engine; every argument after ``--`` goes to the engine)::

    <venv>/bin/python util/ad-hoc/2026-11-29_run_tests_juniper_data_patched_engine_trial.py \\
        --checkout <juniper-data worktree> --scratch tmp/run-tests-seven/juniper-data -- --list all optional

``--log-dir`` and ``--tmpdir`` default to ``<scratch>/runs`` and ``<scratch>/childtmp``, so a run writes nothing into
the checkout's or its primary's ``tmp/``. The exit code is the engine's.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import sys
from pathlib import Path

PUBLISHED_SHA256 = "007a78b030879337dc769061c01d8bf26c8d98f49016b7bf66a318f28c92a3c5"  # juniper-ci-tools 0.10.0's run_tests.py

GAP1_ANCHOR = """    raise UsageError(f'{where}: captures an exit code in a shape {ENGINE_MODULE} cannot read"""
GAP1_PATCH = """    init = re.fullmatch(r"([A-Za-z_]\\w*)=0", text[0]) if text else None
    if init is not None and len(text) >= 3:
        var = re.escape(init.group(1))
        command = re.fullmatch(rf"(.*\\S)\\s*\\|\\|\\s*{var}=\\$\\?\\s*", lines[1])
        test = re.compile(rf'if \\[\\[? "?\\$\\{{?{var}\\}}?"? (?:==?|-eq) "?(\\d+)"? \\]\\]?; then')
        index = 2
        while command is not None and index + 1 < len(text) and test.fullmatch(text[index]) and text[index + 1] == "fi":
            index += 2  # a block that only reports (its echo lines are gone already): the command's code stands
        if command is not None and index == len(text) - 1 and re.fullmatch(rf'exit "?\\$\\{{?{var}\\}}?"?', text[index]):
            return [command.group(1)], ()
"""
GAP2_ANCHOR = """    if package_dir is not None and package_dir not in pythonpath and package_dir.name.isidentifier() and package_dir.name not in ("tests", "test") and (package_dir / "__init__.py").is_file():"""
GAP2_PATCH = """    if package_dir is not None and package_dir not in pythonpath and package_dir.name.isidentifier() and package_dir.name not in ("tests", "test") and (package_dir / "__init__.py").is_file() and (package_dir.parent == checkout or package_dir.parent in pythonpath):"""

OPT_IN = {
    "security": "needs the gitleaks binary on PATH (or GITLEAKS_BIN): GITLEAKS_PARITY_REQUIRED makes its skip a failure",
    "slow-tests": "CI runs it only on a schedule or by hand, never on a pull request, and its MNIST test downloads from the Hugging Face Hub",
}


def patched_source(source: str) -> str:
    for anchor, patch, where in ((GAP1_ANCHOR, GAP1_PATCH + GAP1_ANCHOR, "exit_rule"), (GAP2_ANCHOR, GAP2_PATCH, "lane_from_job")):
        count = source.count(anchor)
        if count != 1:
            raise SystemExit(f"the {where} anchor occurs {count} times in the engine, not once: this is not the engine the patch was written for")
        source = source.replace(anchor, patch)
    return source


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("--checkout", required=True, type=Path, help="a juniper-data checkout (a worktree)")
    parser.add_argument("--scratch", required=True, type=Path, help="where the patched engine, the run directories and the children's TMPDIR go")
    raw = sys.argv[1:]
    split = raw.index("--") if "--" in raw else len(raw)
    own, engine_args = raw[:split], raw[split + 1 :]
    args = parser.parse_args(own)
    checkout = args.checkout.resolve()
    scratch = args.scratch.resolve()

    from juniper_ci_tools import run_tests as installed

    original = Path(installed.__file__).read_bytes()
    digest = hashlib.sha256(original).hexdigest()
    if digest != PUBLISHED_SHA256:
        raise SystemExit(f"{installed.__file__}: sha256 {digest[:12]}..., not juniper-ci-tools 0.10.0's run_tests.py")
    target = scratch / "patched-engine"
    target.mkdir(parents=True, exist_ok=True)
    module_path = target / "run_tests.py"
    module_path.write_text(patched_source(original.decode("utf-8")), encoding="utf-8")
    (target / "_version.py").write_text('__version__ = "0.10.0+juniper-data-trial"\n', encoding="utf-8")

    spec_ = importlib.util.spec_from_file_location("run_tests_juniper_data_trial", module_path)
    rt = importlib.util.module_from_spec(spec_)
    sys.modules[spec_.name] = rt  # @dataclass resolves annotations through sys.modules
    spec_.loader.exec_module(rt)

    spec = rt.RepoSpec(
        project="juniper-data",
        script=str(checkout / "util" / "run_tests.py"),
        lanes=(rt.unittest_lane(), rt.job_lanes()),
        opt_in=OPT_IN,
        strip_suffix="-tests",
        docs="docs/REFERENCE.md, 'Running Tests Locally'",
        description="juniper-data's spec on a patched engine (a trial; see this script's docstring)",
    )
    argv = ["--checkout", str(checkout), *engine_args]
    if not any(arg in ("-l", "--list", "-h", "--help") for arg in engine_args):
        if "--log-dir" not in engine_args:
            argv[2:2] = ["--log-dir", str(scratch / "runs")]
        if "--tmpdir" not in engine_args:
            argv[2:2] = ["--tmpdir", str(scratch / "childtmp")]
    print(f"[trial] engine: patched copy of {installed.__file__} -> {module_path}", flush=True)
    return rt.main(spec, argv)


if __name__ == "__main__":
    sys.exit(main())

"""run_tests -- run any subset of a Juniper repo's tests locally, with the commands its CI runs.

Project: juniper-ml
Sub-Project: juniper-ci-tools
Author: Paul Calnon (authored via Claude Code)
Created: 2026-11-26
Status: library (the engine behind every Juniper repo's ``util/run_tests.py``)
Related: juniper-ml ``notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-EXTRACTION-PROPOSAL.md`` (the
         design, option A, which the Overtoad ruled on 2026-11-26); ``tests/test_run_tests.py`` (the engine's
         fake-checkout suite). Extracted from juniper-data-client's ``util/run_tests.py`` (juniper-data-client#273),
         the superset of the three per-repo copies (juniper-ml#2629, juniper-recurrence#240, juniper-data-client#273).

Why this exists
---------------
A Juniper repo's CI runs its tests in workflow steps: a hand-maintained list of ``python3 -m unittest`` commands,
pytest with a coverage floor, a per-file coverage gate, an rc-capture rule that accepts pytest's exit 5. Running
any of that locally meant copying commands out of the workflows. This engine reads the commands from the
workflows on every run, so its lists cannot drift from CI's, and runs any subset of them: everything, a lane, a
suite, one test file or test, the lanes a change touches, or the failures of the last run.

Each repo keeps a thin ``util/run_tests.py`` that declares only what is its own, as a :class:`RepoSpec`::

    from juniper_ci_tools import run_tests as rt

    SPEC = rt.RepoSpec(
        project="juniper-data-client",              # its pyproject.toml name: the checkout check and the header
        script=__file__,                            # its checkout is the default --checkout
        lanes=(rt.unittest_lane(), rt.job_lanes()), # how it finds its lanes (below)
        opt_in={"security": "needs the gitleaks binary on PATH"},
        strip_suffix="-tests",                      # unit-tests is also "unit"
        docs="docs/REFERENCE.md, 'Running Tests Locally'",
        description=..., epilog=...,                # --help, which the repo's docs test pins
    )

    if __name__ == "__main__":
        raise SystemExit(rt.main(SPEC))

The public API is what ``__all__`` names: :class:`RepoSpec`, :class:`EnvFlag`, the three lane strategies
(:func:`unittest_lane`, :func:`step_lane`, :func:`job_lanes`) and the naming helpers (:data:`JOB_ID`,
:func:`workflow_stem`), the :class:`Step` / :class:`Job` / :class:`Lane` records, :func:`discover`,
:func:`build_parser`, :func:`main`, :class:`UsageError` and the exit codes. It follows SemVer. Every other name is
internal and may change in any release.

What a lane is
--------------
A spec lists lane strategies; each finds lanes in the workflows, in order:

- :func:`unittest_lane`: every ``python3 -m unittest`` suite any workflow runs on a pull request or push, one job
  per suite (the ``unittest`` lane).
- :func:`step_lane`: one named step's commands as a lane: one job per unittest suite, and one per other command
  (``bash scripts/test_x.bash``). juniper-ml's ``unittest`` and ``bash`` lanes are two.
- :func:`job_lanes`: every workflow job that runs pytest, one lane each, named by its job id (``unit-tests``) or
  by its workflow (``ci-doc-tools.yml`` is ``doc-tools``). Its steps are the ones that run tests or gate them:
  pytest, ``coverage report`` and a command given ``--coverage-json`` (the per-file gate). Every other step (Bandit,
  pip-audit, the Gitleaks scan, an import probe, a build) is left out, and ``--list`` names it; a step the spec
  names in ``keep`` runs too. A left-out step that runs a test is refused instead, so no test is dropped unseen.

A step's commands are read as CI's bash would run them: ``${{ env.NAME }}`` and ``$NAME`` / ``${NAME}`` become the
value the workflow, the job or the step sets, the step runs with the variables those three ``env:`` blocks set, and
the rc-capture idiom (``set +e``; the command; ``rc=$?``; ``if [ "$rc" = "5" ]; then exit 0; fi``; ``exit "$rc"``,
or ``rc=0``; the command ``|| rc=$?``; blocks that exit 0 or only report; ``exit "$rc"``) runs the command alone and
accepts the exit codes it names. A command that still needs a shell is a usage error that names it: write it in a
shape the engine reads, or teach the engine the shape. A job that checks this repo out under a ``path:`` has the
working directories under that path read from the checkout root.

``all`` is every lane outside ``optional``. A lane is optional when the spec's ``opt_in`` names it (with why), when
its workflow is one no pull request runs (a schedule), when its job's ``if:`` runs it only on such events, or when
its strategy makes it one. Every optional lane runs when named, or with ``optional``. Steps CI runs only on another
event, and steps whose name starts with "Report" (the informational Python 3.15 summary), are left out.

How it runs a command
---------------------
- Each command is its own process, as in CI, started in the directory CI starts it in. ``python``, ``python3`` and
  ``pytest`` in a workflow command become the selected interpreter (``--python``; default: the lane's own one when
  the spec's ``lane_python`` names it, else the one running this script). A console script is looked for next to that
  interpreter, then on PATH.
- Every child gets stdin from /dev/null and its own session and process group. The group is killed on a timeout,
  on Ctrl-C, and when a step ends with processes still in it. ``DBUS_SESSION_BUS_ADDRESS`` names a socket that
  does not exist, so no test can raise a desktop notification (juniper-ml#2559). ``DISPLAY``,
  ``WAYLAND_DISPLAY``, ``PYTHONPATH`` and ``PYTHONHOME`` are removed, and ``PYTHONUNBUFFERED=1`` keeps a log in
  the order its lines were written. ``TMPDIR`` is the primary checkout's gitignored ``tmp/`` unless it already
  names a directory outside the system temp directory, and is prepended to ``GIT_CEILING_DIRECTORIES``. Nothing
  is ever written under the system temp directory (Overtoad directive, 2026-10-26).
- A lane runs with ``PYTHONPATH`` set to the directories its job installs from this checkout (``pip install -e
  ".[test]"``), so it tests this checkout's code whatever the environment has installed, and the preflight refuses
  the lane (UNAVAILABLE) when the package would still import from somewhere else. Coverage data, every
  ``--cov-report`` file and the ``--junitxml`` report go to the run directory, never into the checkout.
- The workflows' ``pip install`` commands are never run: this script installs nothing. The preflight names what
  is missing and the command that installs it (``pip install -r FILE`` included). It never offers to install a
  requirement whose version names a variable only CI knows (``torch==${TORCH_VERSION}``: unchecked), nor a
  juniper-ci-tools range that could downgrade or remove this engine (pinned): it says to move that pin, or to
  install a newer release, instead. A range of newer releases only is offered: installing it upgrades the engine.
- CI stops at the first failing command; this script runs every selected job and reports every failure. ``-x``
  restores stop-at-first-failure. With ``-j`` above 1, a job that fails is re-run alone once the others are done,
  and a job that passes then is reported as RERUN-PASSED (``--no-rerun`` turns this off).

Run ``python3 util/run_tests.py --help`` in a repo for its selectors, options, examples and exit codes. The engine
imports only the standard library and PyYAML, and nothing from its own package, so a repo that vendors it (juniper-ml
loads it from its own ``juniper-ci-tools/`` tree) needs nothing else installed.
"""

from __future__ import annotations

import argparse
import dataclasses
import datetime as dt
import difflib
import fnmatch
import itertools
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import threading
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any, Callable, Iterable, Iterator, Mapping

if sys.version_info < (3, 11):  # tomllib
    sys.stderr.write("run_tests.py: Python 3.11 or newer is required\n")
    raise SystemExit(2)

import tomllib  # noqa: E402

__all__ = [
    "EXIT_FAILED",
    "EXIT_INTERRUPTED",
    "EXIT_NOTHING_RAN",
    "EXIT_OK",
    "EXIT_UNAVAILABLE",
    "EXIT_USAGE",
    "JOB_ID",
    "EnvFlag",
    "Job",
    "Lane",
    "RepoSpec",
    "Step",
    "UsageError",
    "build_parser",
    "discover",
    "job_lanes",
    "main",
    "step_lane",
    "unittest_lane",
    "workflow_stem",
]

SCHEMA = 1

WORKFLOWS = Path(".github") / "workflows"
CHANGES_JOB = "changes"
# The events a pull request's CI run has; a step or job that runs only on another event is left out.
LOCAL_EVENTS = frozenset({"pull_request", "push", "workflow_dispatch"})
# A workflow none of these start runs on a schedule or by hand: its lanes are optional.
GATING_EVENTS = frozenset({"pull_request", "push"})

LANE_UNITTEST = "unittest"
GROUP_ALL = "all"
GROUP_OPTIONAL = "optional"
BUILTIN_GROUPS = (GROUP_ALL, GROUP_OPTIONAL)
# Where a usage error says a workflow shape the engine cannot read is to be taught.
ENGINE_MODULE = "juniper_ci_tools.run_tests"

DEFAULT_TIMEOUT = 900.0
DEFAULT_TAIL = 30
DEFAULT_BASE = "origin/main"
KILL_GRACE = 5.0
HEARTBEAT = 60.0
NO_TESTS_RC = 5

PASSED = "PASS"
FAIL = "FAIL"
TIMEOUT = "TIMEOUT"
NO_TESTS = "NO-TESTS"
UNAVAILABLE = "UNAVAILABLE"
RERUN_PASSED = "RERUN-PASS"
NOT_RUN = "NOT-RUN"
SKIPPED = "SKIPPED"  # a step only: a coverage gate with coverage off
STATUS_ORDER = (FAIL, TIMEOUT, UNAVAILABLE, NOT_RUN, RERUN_PASSED, NO_TESTS, PASSED)
STATUS_WORDS = {FAIL: "failed", TIMEOUT: "timed out", UNAVAILABLE: "unavailable", NOT_RUN: "not run", RERUN_PASSED: "passed on re-run", NO_TESTS: "no matching tests", PASSED: "passed"}

EXIT_OK = 0
EXIT_FAILED = 1
EXIT_USAGE = 2
EXIT_UNAVAILABLE = 3
EXIT_NOTHING_RAN = 5
EXIT_INTERRUPTED = 130

BUS_GUARD = "unix:path=/nonexistent/juniper-run-tests/no-session-bus"
ALWAYS_REMOVED = ("PYTHONPATH", "PYTHONHOME", "DISPLAY", "WAYLAND_DISPLAY")
CLEAN_ENV_PREFIXES = ("CLAUDE", "JUNIPER_", "WTC_")
# The system temp roots this script never lets a child use as TMPDIR (Overtoad directive, 2026-10-26).
SYSTEM_TEMP_ROOTS = ("/tmp", "/var/tmp", "/private/tmp", "/private/var/tmp", "/var/folders", "/private/var/folders")  # tmp-path-literal: allow

STAMP_RE = re.compile(r"\d{8}T\d{6}Z(?:-\d+)?")
LOG_HEADER = "# run_tests:"

_PYTHON_NAME = re.compile(r"python(?:3(?:\.\d+)?)?")
_OPERATOR = re.compile(r"[();<>|&]+")
_ASSIGNMENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*=.*")
_SHELL_ONLY = frozenset({"cd", "pushd", "popd", "export", "source", ".", "eval", "exec", "if", "then", "fi", "for", "while", "until", "do", "done", "case", "esac", "unset", "alias", "function", "trap"})
_IGNORED_COMMANDS = frozenset({"echo", "printf", "set", "true", ":"})
# Prepares the report directories CI writes into the checkout; this script writes every report to the run directory.
_PREP_COMMANDS = frozenset({"mkdir"})
_GATE_LABELS = ("coverage-floor", "coverage-gate")
# A value substituted for $NAME before shlex reads the line, with no character that would change how bash splits it.
_SAFE_VALUE = re.compile(r"[A-Za-z0-9._,:/@%+=-]*")
# Inside double quotes bash reads every character literally but these (and a newline would split the line we show).
_DOUBLE_QUOTE_UNSAFE = frozenset('"\\$`\n')
_GH_ENV_EXPR = re.compile(r"\$\{\{\s*env\.([A-Za-z_][A-Za-z0-9_]*)\s*\}\}")
_SHELL_VAR = re.compile(r"\$(?:\{([A-Za-z_][A-Za-z0-9_]*)\}|([A-Za-z_][A-Za-z0-9_]*))")
_PIP_INSTALL_TEXT = re.compile(r"\bpip3?\s+install\b")
_PIP_VALUE_OPTIONS = frozenset(
    {
        "-r",
        "--requirement",
        "-c",
        "--constraint",
        "-i",
        "--index-url",
        "--extra-index-url",
        "-f",
        "--find-links",
        "-t",
        "--target",
        "--prefix",
        "--root",
        "--platform",
        "--python-version",
        "--implementation",
        "--abi",
        "--src",
        "--upgrade-strategy",
        "--progress-bar",
        "--trusted-host",
        "--cache-dir",
        "--log",
        "--report",
        "-C",
        "--config-settings",
        "--global-option",
        "--no-binary",
        "--only-binary",
    }
)
_REQ_NAME = re.compile(r"\s*([A-Za-z0-9][A-Za-z0-9._-]*)")
# A requirements file (pip install -r): a comment starts with # at the start of a line or after whitespace, a nested
# file is -r / --requirement, and a requirement's own options (--hash) follow it after whitespace.
_REQ_FILE_COMMENT = re.compile(r"(?:^|\s)#")
_REQ_FILE_NESTED = re.compile(r"(?:-r|--requirement)\s+(\S+)|--requirement=(\S+)|-r(\S+)")
_REQ_FILE_OPTION = re.compile(r"\s+-")
# A requirement that still names a variable once the env: blocks are applied: only CI knows its value.
_UNEXPANDED = re.compile(r"\$\{\{.*?\}\}|\$\{[A-Za-z_][A-Za-z0-9_]*\}|\$[A-Za-z_][A-Za-z0-9_]*")
# A requirement's name and extras, before its specifier (``juniper-ci-tools[x] >=0.10.0``).
_REQ_HEAD = re.compile(r"^\s*[A-Za-z0-9][A-Za-z0-9._-]*\s*(?:\[[^\]]*\])?")
# A version specifier clause on a plain release (``>=0.10.0``, ``==0.9.*``): what the engine-pin check reads.
_SPEC_CLAUSE = re.compile(r"\s*(~=|==|!=|<=|>=|<|>)\s*([0-9]+(?:\.[0-9]+)*)(\.\*)?\s*")
# An extra's item that may name the package itself, with extras: ``juniper-data[api,test]``.
_SELF_EXTRAS = re.compile(r"\s*([A-Za-z0-9][A-Za-z0-9._-]*)\s*\[([^\]]*)\]")
# This engine's own distribution, and the first release of it that has run_tests.
_ENGINE_DISTRIBUTION = "juniper-ci-tools"
_FIRST_ENGINE_RELEASE = (0, 10, 0)


def _engine_version() -> str:
    """The package version, read from ``_version.py`` beside this file.

    Not imported: a repo that loads this file from its own tree (juniper-ml) may have another juniper-ci-tools
    installed, whose version is not this file's.
    """
    try:
        text = Path(__file__).with_name("_version.py").read_text(encoding="utf-8")
    except OSError:
        return "unknown"
    match = re.search(r'^__version__\s*=\s*"([^"]+)"', text, re.M)
    return match.group(1) if match else "unknown"


ENGINE_VERSION = _engine_version()


class UsageError(Exception):
    """A usage or configuration error: exit 2."""


class _Env(dict):
    """A child environment whose repr never shows a value (tests/redacted_env.py's rule, for this script)."""

    def __repr__(self) -> str:
        return f"<child env: {len(self)} vars (values redacted)>"

    __str__ = __repr__


# ---------------------------------------------------------------------------------------------------------------
# Reading the workflows
# ---------------------------------------------------------------------------------------------------------------


def strip_comment(line: str) -> str:
    """Drop a trailing shell comment: an unquoted ``#`` that starts a word, as bash reads it."""
    quote = ""
    escaped = False
    prev = " "
    for index, char in enumerate(line):
        if escaped:
            escaped = False
        elif char == "\\" and quote != "'":
            escaped = True
        elif quote:
            if char == quote:
                quote = ""
        elif char in "'\"":
            quote = char
        elif char == "#" and prev.isspace():
            return line[:index].rstrip()
        prev = char
    return line


def logical_lines(script: str) -> list[str]:
    """The command lines of a ``run:`` block: comment lines dropped, backslash continuations joined."""
    lines: list[str] = []
    parts: list[str] = []
    for raw in (script or "").splitlines():
        text = raw.strip()
        if not parts and (not text or text.startswith("#")):
            continue
        if text.endswith("\\") and not text.endswith("\\\\"):
            parts.append(text[:-1].strip())
            continue
        parts.append(text)
        lines.append(" ".join(part for part in parts if part))
        parts = []
    if parts:
        lines.append(" ".join(part for part in parts if part))
    return lines


def split_command(line: str, where: str) -> list[str]:
    """Shell words of one command line; operators such as ``&&`` and ``|`` come back as their own tokens."""
    lexer = shlex.shlex(strip_comment(line), posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    lexer.commenters = ""
    try:
        return list(lexer)
    except ValueError as exc:
        raise UsageError(f"{where}: cannot parse {line!r} ({exc})") from None


def shell_need(tokens: list[str]) -> str | None:
    """Why a command needs a shell this script does not provide, or None."""
    for token in tokens:
        if _OPERATOR.fullmatch(token):
            return f"the shell operator {token!r}"
        if "$" in token or "`" in token:
            return f"shell expansion in {token!r}"
    if tokens and (tokens[0] in _SHELL_ONLY or _ASSIGNMENT.fullmatch(tokens[0])):
        return f"the shell construct {tokens[0]!r}"
    return None


def segments(tokens: list[str]) -> list[list[str]]:
    """Split a command's tokens on shell operators (``a && b`` -> ``[a], [b]``)."""
    out: list[list[str]] = []
    current: list[str] = []
    for token in tokens:
        if _OPERATOR.fullmatch(token):
            if current:
                out.append(current)
            current = []
        else:
            current.append(token)
    if current:
        out.append(current)
    return out


def install_parts(tokens: list[str]) -> list[list[str]]:
    """The commands an install line runs when it succeeds: in ``a || b``, ``b`` runs only when ``a`` fails."""
    return segments(list(itertools.takewhile(lambda token: token != "||", tokens)))


def env_block(mapping: Any, outer: dict[str, str | None]) -> dict[str, str | None]:
    """An ``env:`` block layered over the scope outside it (workflow, then job, then step), as CI sets the variables.

    ``${{ env.NAME }}`` in a value reads the outer scope. A value with any other GitHub expression (a secret, the matrix,
    a step's output) is None: CI sets the variable, and only CI knows its value.
    """
    env = dict(outer)
    if not isinstance(mapping, dict):
        return env
    for key, value in mapping.items():
        text = ("true" if value else "false") if isinstance(value, bool) else ("" if value is None else str(value))
        unknown = False

        def outer_value(match: re.Match) -> str:
            nonlocal unknown
            known = outer.get(match.group(1))
            unknown = unknown or (match.group(1) in outer and known is None)
            return known or ""

        resolved = _GH_ENV_EXPR.sub(outer_value, text)
        env[str(key)] = None if unknown or "${{" in resolved else resolved
    return env


def expand(line: str, env: dict[str, str | None]) -> str:
    """A command line as CI hands it to bash and bash expands it.

    ``${{ env.NAME }}`` (CI substitutes it) and ``$NAME`` / ``${NAME}`` outside single quotes (bash does) become the value
    the workflow sets, when this script can know it and it holds no character that would change how the line splits:
    outside quotes, only the characters of a plain word; inside double quotes, anything but ``"``, ``\\``, ``$``, a
    backtick and a newline (``"${PIN}"`` with ``PIN=pkg>=1,<2``). Anything else is left as written, so shell_need()
    names what still needs a shell.
    """

    def known(name: str | None, quote: str) -> str | None:
        value = env.get(name or "")
        if value is None:
            return None
        if quote == '"':
            return None if any(char in value for char in _DOUBLE_QUOTE_UNSAFE) else value
        return value if _SAFE_VALUE.fullmatch(value) else None

    out: list[str] = []
    quote = ""
    index = 0
    while index < len(line):
        char = line[index]
        github = _GH_ENV_EXPR.match(line, index) if char == "$" else None
        if github is not None:  # CI substitutes it before bash reads the line, inside single quotes too
            value = known(github.group(1), quote)
            out.append(github.group(0) if value is None else value)
            index = github.end()
            continue
        if char == "\\" and quote != "'":
            if _GH_ENV_EXPR.match(line, index + 1):  # CI substitutes after a backslash too: bash escapes the value
                out.append(char)
                index += 1
                continue
            out.append(line[index : index + 2])
            index += 2
            continue
        if char == "'" and quote != '"':
            quote = "" if quote == "'" else "'"
        elif char == '"' and quote != "'":
            quote = "" if quote == '"' else '"'
        elif char == "$" and quote != "'":
            match = _SHELL_VAR.match(line, index)
            value = known(match.group(1) or match.group(2), quote) if match else None
            if match and value is not None:
                out.append(value)
                index = match.end()
                continue
        out.append(char)
        index += 1
    return "".join(out)


def pip_install_args(tokens: list[str]) -> list[str] | None:
    """The arguments of a ``pip install`` / ``python -m pip install`` command, else None."""
    if len(tokens) >= 2 and tokens[0] in ("pip", "pip3") and tokens[1] == "install":
        return tokens[2:]
    if len(tokens) >= 4 and _PYTHON_NAME.fullmatch(tokens[0]) and tokens[1:4] == ["-m", "pip", "install"]:
        return tokens[4:]
    return None


def parse_pip_install(args: list[str], cwd: Path | None = None) -> tuple[list[str], list[str]]:
    """(requirements, editable specs) named by ``pip install`` arguments.

    With ``cwd`` (the step's directory), a ``-r FILE`` / ``--requirement FILE`` adds the file's requirement lines
    (_requirements_file()); without it, the file is skipped, as every other option's value is.
    """
    requirements: list[str] = []
    editables: list[str] = []
    index = 0
    while index < len(args):
        token = args[index]
        if token in ("-e", "--editable"):
            if index + 1 < len(args):
                editables.append(args[index + 1])
            index += 2
        elif token.startswith("--editable="):
            editables.append(token.split("=", 1)[1])
            index += 1
        elif cwd is not None and (token in ("-r", "--requirement") or token.startswith("--requirement=") or (token.startswith("-r") and not token.startswith("--"))):
            name = (args[index + 1] if index + 1 < len(args) else "") if token in ("-r", "--requirement") else (token.split("=", 1)[1] if token.startswith("--") else token[2:])
            if name:
                requirements.extend(_requirements_file(cwd / name))
            index += 2 if token in ("-r", "--requirement") else 1
        elif token in _PIP_VALUE_OPTIONS:
            index += 2
        elif token.startswith("-"):
            index += 1
        else:
            requirements.append(token)
            index += 1
    return requirements, editables


def _requirements_file(path: Path, seen: set[Path] | None = None) -> list[str]:
    """The requirements a pip requirements file names (``pip install -r FILE``), as pip reads them.

    Comment and blank lines are dropped and backslash continuations joined. A nested ``-r`` is read relative to the
    file that names it, each file once; every other option (``-c``, ``-e``, ``--index-url``, a requirement's own
    ``--hash``) is ignored. A file that cannot be read gives nothing: CI may write it in an earlier step.
    """
    seen = set() if seen is None else seen
    key = Path(os.path.normpath(path.absolute()))
    if key in seen:
        return []
    seen.add(key)
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return []
    found: list[str] = []
    for raw in logical_lines(text):
        line = _REQ_FILE_COMMENT.split(raw, maxsplit=1)[0].strip()
        if not line:
            continue
        nested = _REQ_FILE_NESTED.fullmatch(line)
        if nested:
            found.extend(_requirements_file(path.parent / next(group for group in nested.groups() if group), seen))
        elif not line.startswith("-"):
            found.append(_REQ_FILE_OPTION.split(line, maxsplit=1)[0].strip())
    return found


def normalize(name: str) -> str:
    """PEP 503 name normalisation."""
    return re.sub(r"[-_.]+", "-", name).lower()


def requirement_name(text: str) -> str:
    match = _REQ_NAME.match(text)
    return normalize(match.group(1) if match else text)


def _release(text: str) -> tuple[int, ...] | None:
    """A plain release version (``0.10.0``) as numbers; None for anything else (``0.10.1.dev0``, ``unknown``)."""
    return tuple(int(part) for part in text.split(".")) if re.fullmatch(r"[0-9]+(?:\.[0-9]+)*", text.strip()) else None


def _padded(left: tuple[int, ...], right: tuple[int, ...]) -> tuple[tuple[int, ...], tuple[int, ...]]:
    size = max(len(left), len(right))
    return left + (0,) * (size - len(left)), right + (0,) * (size - len(right))


def _spec_clauses(specifier: str) -> list[tuple[str, tuple[int, ...], bool]] | None:
    """A specifier's clauses as (operator, release, wildcard); None when one is not on a plain release (``===``,
    a pre-release, a local version): the engine-pin check then does not judge it."""
    text = specifier.strip().strip("()")
    if not text:
        return []
    clauses: list[tuple[str, tuple[int, ...], bool]] = []
    for part in text.split(","):
        match = _SPEC_CLAUSE.fullmatch(part)
        if match is None or (match.group(3) and match.group(1) not in ("==", "!=")) or (match.group(1) == "~=" and "." not in match.group(2)):
            return None
        clauses.append((match.group(1), tuple(int(number) for number in match.group(2).split(".")), bool(match.group(3))))
    return clauses


def _clause_admits(operator: str, release: tuple[int, ...], wildcard: bool, version: tuple[int, ...]) -> bool:
    """Does one clause admit a plain release version (PEP 440, for releases without pre, post or local parts)?"""
    if wildcard:
        same = _padded(version, release)[0][: len(release)] == release
        return same if operator == "==" else not same
    left, right = _padded(version, release)
    if operator == "~=":
        return left >= right and _padded(version, release[:-1])[0][: len(release) - 1] == release[:-1]
    return {"==": left == right, "!=": left != right, "<=": left <= right, ">=": left >= right, "<": left < right, ">": left > right}[operator]


def _has_no_engine(clauses: list[tuple[str, tuple[int, ...], bool]]) -> bool:
    """Does a range stop below the first release with run_tests (an upper bound under 0.10.0)?"""
    first = _FIRST_ENGINE_RELEASE
    for operator, release, wildcard in clauses:
        left, right = _padded(release, first)
        if (operator == "<" and left <= right) or (operator == "<=" and left < right) or (operator == "==" and not wildcard and left < right):
            return True
        prefix = release if operator == "==" and wildcard else (release[:-1] if operator == "~=" else None)
        if prefix is not None and prefix < _padded(first, prefix)[0][: len(prefix)]:
            return True
    return False


def _older_and_newer(clauses: list[tuple[str, tuple[int, ...], bool]], engine: tuple[int, ...]) -> tuple[bool, bool]:
    """Does a range admit a release older than ``engine``, and one newer? Exact on plain releases: what a clause admits
    changes only at its own release and, for a prefix (``==0.10.*``, ``~=0.10.1``), at the next prefix up, so testing
    each such point (and 0, and the engine) and a release just above each one tests every stretch between them."""
    points = {(0,), engine}
    for operator, release, wildcard in clauses:
        points.add(release)
        prefix = release if wildcard else (release[:-1] if operator == "~=" else ())
        if prefix:
            points.add(prefix[:-1] + (prefix[-1] + 1,))
    size = max(len(point) for point in points) + 1
    ordered = {point + (0,) * (size - len(point)) for point in points}
    near = ordered | {point[:-1] + (1,) for point in ordered}  # padded one past the longest: its last 0 made 1 is just above it
    admitted = [version for version in near if all(_clause_admits(*clause, version) for clause in clauses)]
    at = engine + (0,) * (size - len(engine))
    return any(version < at for version in admitted), any(version > at for version in admitted)


def _engine_pin_note(requirement: str) -> str:
    """Why the engine never offers to install ``requirement``, which pins juniper-ci-tools (this engine's own
    distribution) to a range without the running engine; '' when it may be offered. By the releases the range admits:

    - newer ones only: '' -- installing it upgrades the engine, so it is checked and offered as any requirement is;
    - none newer (older ones, or none at all): installing it would downgrade or remove the engine, so the note says to
      move the workflow's pin to the engine's minor range;
    - older and newer ones (a ``!=`` hole around the engine): pip takes the newest release the index holds, so it
      could go either way; the note says to install a newer release the range admits, not to move a pin that leaves
      this release out on purpose.

    '' too for a range the engine is in, and for a range or an engine version the check does not read."""
    if requirement_name(requirement) != _ENGINE_DISTRIBUTION:
        return ""
    engine = _release(ENGINE_VERSION)
    head = requirement.split(";", 1)[0]  # a marker does not change the range the install would take
    clauses = _spec_clauses(_REQ_HEAD.sub("", head, count=1))
    if engine is None or clauses is None or all(_clause_admits(*clause, engine) for clause in clauses):
        return ""
    older, newer = _older_and_newer(clauses, engine)
    if newer and not older:
        return ""  # every release it admits is newer: installing it upgrades the engine
    if newer:
        return f"the workflow pins a range that excludes this engine ({ENGINE_VERSION}) and admits older and newer releases, so pip may install an older one: install a newer release it admits"
    major, minor = engine[0], (engine[1] if len(engine) > 1 else 0)
    what = f"a range with no run_tests engine (this engine is {ENGINE_VERSION})" if _has_no_engine(clauses) else f"a range that excludes this engine ({ENGINE_VERSION})"
    return f"the workflow pins {what}: move the pin to {_ENGINE_DISTRIBUTION}>={major}.{minor}.0,<{major}.{minor + 1}.0"


def _withheld(requirement: str) -> tuple[str, str] | None:
    """(status, why) for a requirement the engine neither checks nor offers to install, else None:

    - ``unchecked``: it still names a variable once the env: blocks are applied (``torch==${TORCH_VERSION}``, which
      the step computes), so checking its name alone would pass whatever version is installed;
    - ``pinned``: it pins juniper-ci-tools to a range that could downgrade or remove this engine (_engine_pin_note()).
    """
    if "$" in requirement:
        names = _dedupe(match.group(0) for match in _UNEXPANDED.finditer(requirement)) or ["$"]
        return "unchecked", f"it names {', '.join(names)}, {'a value' if len(names) == 1 else 'values'} only CI knows"
    note = _engine_pin_note(requirement)
    return ("pinned", note) if note else None


def is_local_path(spec: str) -> bool:
    """Is a ``pip install`` argument a path in the checkout (``.``, ``./sub/package[test]``), not a requirement?"""
    text = spec.strip()
    if "://" in text:
        return False
    return text.startswith((".", "/", "~")) or "/" in text.split("[", 1)[0]


def editable_target(spec: str, base: Path) -> tuple[Path, list[str]]:
    """The directory and extras of a ``pip install -e`` spec such as ``".[test]"`` or ``juniper-service-core/.[test]``."""
    match = re.fullmatch(r"(.*?)(?:\[([^\]]*)\])?", spec.strip())
    path_text = (match.group(1) if match else spec) or "."
    extras = [extra.strip() for extra in ((match.group(2) if match else "") or "").split(",") if extra.strip()]
    return Path(os.path.normpath(base / path_text)), extras


def project_requirements(package_dir: Path, extras: list[str]) -> tuple[str | None, list[str]]:
    """A package's project name and the requirements an install with ``extras`` pulls in, from its pyproject.toml.

    An extra that names the package itself (``all = ["juniper-data[api,test]"]``) pulls in those extras, as pip
    resolves it: recursively, each extra once.
    """
    pyproject = package_dir / "pyproject.toml"
    try:
        data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as exc:
        raise UsageError(f"{pyproject}: {exc}") from None
    project = data.get("project") or {}
    own = normalize(str(project.get("name") or ""))
    requirements = [str(item) for item in project.get("dependencies") or []]
    optional = {normalize(str(key)): value for key, value in (project.get("optional-dependencies") or {}).items()}
    pending = [normalize(extra) for extra in extras]
    done: set[str] = set()
    while pending:
        extra = pending.pop(0)
        if extra in done:
            continue
        done.add(extra)
        for item in optional.get(extra) or []:
            nested = _SELF_EXTRAS.match(str(item))
            if own and nested and normalize(nested.group(1)) == own:
                pending.extend(normalize(part.strip()) for part in nested.group(2).split(",") if part.strip())
            else:
                requirements.append(str(item))
    return project.get("name"), requirements


def import_packages(package_dir: Path) -> dict[str, Path]:
    """The importable top-level packages a source directory provides (``tests`` excluded).

    A child that is a symlink to a package already found is that package again (juniper-data's ``src`` ->
    ``juniper_data``), so it is skipped.
    """
    found: dict[str, Path] = {}
    try:
        children = sorted(package_dir.iterdir())
    except OSError:
        return found
    links: list[Path] = []
    for child in children:
        if child.is_dir() and child.name.isidentifier() and child.name not in ("tests", "test") and (child / "__init__.py").is_file():
            if child.is_symlink():
                links.append(child)
            else:
                found[child.name] = child
    targets = {path.resolve() for path in found.values()}
    for child in links:
        if child.resolve() not in targets:
            found[child.name] = child
            targets.add(child.resolve())
    return dict(sorted(found.items()))


def _dedupe(items: Iterable[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for item in items:
        if item not in seen:
            seen.add(item)
            out.append(item)
    return out


def load_workflow(path: Path) -> dict:
    try:
        import yaml
    except ImportError:
        raise UsageError("PyYAML is needed to read the workflows: python3 -m pip install 'pyyaml>=6.0'") from None
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        raise UsageError(f"cannot read {path}: {exc}") from None
    if not isinstance(data, dict):
        raise UsageError(f"{path}: not a workflow (no mapping at the top level)")
    return data


def _workflow_job(workflow: dict, name: str, path: Path) -> dict:
    job = (workflow.get("jobs") or {}).get(name)
    if not isinstance(job, dict):
        raise UsageError(f"{path} has no {name!r} job (renamed?); the spec in util/run_tests.py must be updated with it")
    return job


def _step_named(job: dict, name: str, path: Path) -> dict:
    for step in job.get("steps") or []:
        if isinstance(step, dict) and step.get("name") == name:
            return step
    raise UsageError(f"{path} has no step named {name!r} (renamed?); the spec in util/run_tests.py must be updated with it")


_EVENT_TEST = re.compile(r"github\.event_name\s*==\s*'([A-Za-z_]+)'")
_GREP_FILTER = re.compile(r"\bgrep\s+-[A-Za-z]*E[A-Za-z]*\s+'([^']+)'")
_UNITTEST_TEXT = re.compile(r"-m\s+unittest\b")


def workflow_events(workflow: dict) -> set[str]:
    """The events that start a workflow. YAML 1.1 reads the bare key ``on`` as True, so both keys are looked up."""
    on = workflow.get(True, workflow.get("on"))
    if isinstance(on, str):
        return {on}
    if isinstance(on, (list, dict)):
        return {str(event) for event in on}
    return set()


def _if_events(item: dict) -> set[str]:
    """The events a step's or job's ``if:`` limits it to (each ``github.event_name == '...'`` it tests); empty when it
    tests none, or tests one with ``!=``."""
    condition = str(item.get("if") or "")
    events = set(_EVENT_TEST.findall(condition))
    return events if "!=" not in condition else set()


def other_event_only(item: dict) -> str:
    """The event a step's or job's ``if:`` limits it to, when a pull request's run never has it; else ''."""
    events = _if_events(item)
    if events and not events & LOCAL_EVENTS:
        return sorted(events)[0]
    return ""


def _off_gate_events(item: dict, gating: Iterable[str] = GATING_EVENTS) -> str:
    """The events a job's ``if:`` limits it to when none of them gates a pull request (``schedule``,
    ``workflow_dispatch``), as one comma-joined string; else ''."""
    events = _if_events(item)
    return ", ".join(sorted(events)) if events and not events & set(gating) else ""


def changes_filter(job: Any) -> str:
    """The path regex a lane workflow's ``changes`` job greps the PR's changed files with, or ''."""
    if not isinstance(job, dict):
        return ""
    for step in job.get("steps") or []:
        if not isinstance(step, dict):
            continue
        match = _GREP_FILTER.search(str(step.get("run") or ""))
        if match:
            try:
                re.compile(match.group(1))
            except re.error:
                return ""
            return match.group(1)
    return ""


def _own_checkout_path(job: Any, project: str = "") -> str:
    """Where a job checks this repo out, relative to the workspace: the ``path:`` of its first ``actions/checkout``
    step that takes no other ``repository:`` (none, ``${{ github.repository }}``, or one named ``project``); '' when
    that is the workspace itself, as in a job that checks only this repo out."""
    for step in (job.get("steps") if isinstance(job, dict) else None) or []:
        if not isinstance(step, dict) or not str(step.get("uses") or "").startswith("actions/checkout"):
            continue
        options = step.get("with") if isinstance(step.get("with"), dict) else {}
        repository = " ".join(str(options.get("repository") or "").split())
        if repository and repository != "${{ github.repository }}" and not (project and normalize(repository.rsplit("/", 1)[-1]) == normalize(project)):
            continue  # another repo, beside this one (0.11.0's siblings)
        path = os.path.normpath(str(options.get("path") or "."))
        return "" if path == "." else path
    return ""


def _work_dir(checkout: Path, directory: str, own: str = "") -> Path:
    """A ``working-directory`` in this checkout: one under the job's own checkout ``path:`` (``own``) is read from the
    checkout root, since this checkout is that path."""
    text = os.path.normpath(directory or ".")
    if own and (text == own or text.startswith(own + "/")):
        text = os.path.relpath(text, own)
    return Path(os.path.normpath(checkout / text))


def _step_cwd(checkout: Path, job: dict, step: dict, own: str = "") -> Path:
    default = ((job.get("defaults") or {}).get("run") or {}).get("working-directory") or ""
    return _work_dir(checkout, str(step.get("working-directory") or default), own)


def _is_unittest(tokens: list[str]) -> bool:
    return len(tokens) >= 3 and bool(_PYTHON_NAME.fullmatch(tokens[0])) and tokens[1:3] == ["-m", "unittest"]


def _is_pytest(tokens: list[str]) -> bool:
    return bool(tokens) and (tokens[0] == "pytest" or (len(tokens) >= 3 and bool(_PYTHON_NAME.fullmatch(tokens[0])) and tokens[1:3] == ["-m", "pytest"]))


def _split_unittest(rest: list[str]) -> tuple[list[str], list[str]]:
    """(options, test names) of the arguments after ``-m unittest``."""
    options: list[str] = []
    targets: list[str] = []
    index = 0
    while index < len(rest):
        token = rest[index]
        if token in ("-k", "-p", "-s", "-t"):
            options.extend(rest[index : index + 2])
            index += 2
        elif token.startswith("-"):
            options.append(token)
            index += 1
        else:
            targets.append(token)
            index += 1
    return options, targets


def _is_coverage_report(tokens: list[str]) -> bool:
    """``coverage report`` / ``python -m coverage report``: the coverage floor, read from the data file."""
    return tokens[:2] == ["coverage", "report"] or (len(tokens) >= 4 and bool(_PYTHON_NAME.fullmatch(tokens[0])) and tokens[1:4] == ["-m", "coverage", "report"])


def _is_gap_gate(tokens: list[str]) -> bool:
    """A command given the coverage JSON report: the per-file coverage gate (juniper-coverage-gap-map)."""
    return any(arg == "--coverage-json" or arg.startswith("--coverage-json=") for arg in tokens)


def _is_lane_command(tokens: list[str]) -> bool:
    """What makes a step a lane's test step: pytest, the coverage floor or the per-file gate."""
    return _is_pytest(tokens) or _is_coverage_report(tokens) or _is_gap_gate(tokens)


_TEST_TEXT = re.compile(r"(?:^|[\s;&|(])(?:pytest|coverage\s+report)(?=$|[\s;&|)])|--coverage-json\b")
_RC_CAPTURE = re.compile(r"([A-Za-z_]\w*)=\$\?")
_RC_INIT = re.compile(r"([A-Za-z_]\w*)=0")


def _parts(line: str) -> list[list[str]] | None:
    """A line's commands, split on shell operators; None when shlex cannot read it."""
    try:
        return segments(split_command(line, ""))
    except UsageError:
        return None


def _quiet_line(line: str) -> bool:
    """A line that runs nothing a lane needs: banners, ``set``, or a mkdir of the report directories."""
    parts = _parts(line)
    return parts is not None and all(part[0] in _IGNORED_COMMANDS or part[0] in _PREP_COMMANDS for part in parts)


def _runs_lane_command(line: str) -> bool:
    """Does a line run pytest or a coverage gate? Read as tokens; a line shlex cannot read, by its text."""
    parts = _parts(line)
    if parts is None:
        return bool(_TEST_TEXT.search(line))
    return any(part[0] not in _IGNORED_COMMANDS and _is_lane_command(part) for part in parts)


def _runs_unittest(line: str) -> bool:
    parts = _parts(line)
    return parts is not None and any(_is_unittest(part) for part in parts)


def exit_rule(lines: list[str], where: str) -> tuple[list[str], tuple[int, ...]]:
    """A step's commands, and the exit codes other than 0 its workflow accepts (CI's rc-capture idiom), in either of
    two shapes::

        python -m pytest ...           the command, run under ``set +e``
        rc=$?                          its exit code
        if [ "$rc" = "5" ]; then       for each code the workflow accepts,
          exit 0                       the step passes
        fi
        exit "$rc"                     and any other code is the step's own

        rc=0                           initialised first,
        python -m pytest ... || rc=$?  the command's exit code
        if [ "${rc}" -eq 5 ]; then     any number of blocks: one that exits 0 accepts its code,
          echo "::error::..."          and one that only reports (its echo lines are gone already)
        fi                             leaves the code the step's own
        exit "${rc}"

    ``lines`` holds the step's lines without banners and ``set``. Capturing ``$?`` in any other shape is a usage error;
    so is ``cmd || rc=$?`` with ``rc`` never set first, since an ``rc`` set elsewhere would decide the step.
    """
    if not any("$?" in line for line in lines):
        return lines, ()
    text = [" ".join(line.split()) for line in lines]
    command, var, initialised = None, "", False
    capture = _RC_CAPTURE.fullmatch(text[1]) if len(text) > 1 else None
    if capture is not None:
        command, var = lines[0], capture.group(1)
    elif len(text) > 1 and _RC_INIT.fullmatch(text[0]):
        var, initialised = _RC_INIT.fullmatch(text[0]).group(1), True
        ran = re.fullmatch(rf"(.*\S)\s*\|\|\s*{re.escape(var)}=\$\?", lines[1].strip())
        command = ran.group(1) if ran else None
    if command is not None:
        name = re.escape(var)
        test = re.compile(rf'if \[\[? "?\$\{{?{name}\}}?"? (?:==?|-eq) "?(\d+)"? \]\]?; then')
        codes: list[int] = []
        index = 2
        while index + 1 < len(text):
            match = test.fullmatch(text[index])
            if match is None:
                break
            if index + 2 < len(text) and text[index + 1] == "exit 0" and text[index + 2] == "fi":
                codes.append(int(match.group(1)))
                index += 3
            elif initialised and text[index + 1] == "fi":
                index += 2  # a block that only reports: the command's code stands
            else:
                break
        if (codes or initialised) and index == len(text) - 1 and re.fullmatch(rf'exit "?\$\{{?{name}\}}?"?', text[index]):
            return [command], tuple(codes)
    raise UsageError(f'{where}: captures an exit code in a shape {ENGINE_MODULE} cannot read (it reads: the command; rc=$?; `if [ "$rc" = "N" ]; then exit 0; fi` for each accepted code; `exit "$rc"`; or: rc=0; the command || rc=$?; blocks that exit 0 or only report; `exit "$rc"`). Write it in one of those shapes, or teach the engine this one.')


# ---------------------------------------------------------------------------------------------------------------
# Lanes and jobs
# ---------------------------------------------------------------------------------------------------------------


@dataclasses.dataclass
class Step:
    """One command of a job, as the workflow writes it."""

    label: str  # pytest | coverage-floor | coverage-gate | unittest
    argv: list[str]
    cwd: Path
    coverage_gate: bool = False
    hints: list[str] = dataclasses.field(default_factory=list)  # what the workflow pip-installs for this step (an install the engine may offer)
    env: dict[str, str] = dataclasses.field(default_factory=dict)  # the step's own env: block
    tolerated: tuple[int, ...] = ()  # exit codes other than 0 the step's rc-capture rule accepts


class _Hints(list):
    """``Step.hints`` as discovery builds it: the requirements an install hint may name, and in ``withheld`` the ones
    it must not, each with why (_withheld()). A plain list works as well: it withholds nothing."""

    def __init__(self, items: Iterable[str] = (), withheld: Iterable[str] = ()) -> None:
        super().__init__(items)
        self.withheld = list(withheld)

    def __eq__(self, other: object) -> bool:
        """Equal hints, and, when both sides are ``_Hints``, equal ``withheld`` notes. Against a plain list only the
        hints are compared, since a plain list holds no notes to compare. Defining this leaves the class unhashable,
        as a list is."""
        if isinstance(other, _Hints) and self.withheld != other.withheld:
            return False
        return list.__eq__(self, other)

    def __ne__(self, other: object) -> bool:
        # list defines its own __ne__, which would compare the hints alone; keep != the negation of ==.
        equal = self.__eq__(other)
        return equal if equal is NotImplemented else not equal


@dataclasses.dataclass
class Job:
    """What one status line reports: a unittest suite, a command, or a lane's whole test job."""

    lane: str
    id: str
    kind: str  # "unittest" | "command" | "pytest"
    steps: list[Step]
    order: int
    unittest_options: list[str] = dataclasses.field(default_factory=list)
    targets: list[str] = dataclasses.field(default_factory=list)  # narrowing: unittest names / pytest node ids
    select: list[str] = dataclasses.field(default_factory=list)  # selector tokens that reproduce it (--failed)
    reason: str = ""  # why --changed or --failed chose it
    origin: str = ""  # the workflow > job > step a unittest suite comes from


@dataclasses.dataclass
class Lane:
    """What a selector names: the unittest suites, one step's commands, or a workflow job that runs pytest."""

    name: str
    source: str
    workflow: Path
    jobs: list[Job]
    requirements: list[str] = dataclasses.field(default_factory=list)
    pythonpath: list[Path] = dataclasses.field(default_factory=list)
    packages: dict[str, Path] = dataclasses.field(default_factory=dict)
    package_dir: Path | None = None  # the test directory its pytest names (tests/)
    optional: bool = False  # outside `all`: runs only when named
    path_filter: str = ""  # the regex the workflow's changes job uses to decide whether a PR touches the lane
    why: str = ""  # why an optional lane is optional
    left_out: list[str] = dataclasses.field(default_factory=list)  # the job's steps that run no test
    env: dict[str, str] = dataclasses.field(default_factory=dict)  # the workflow's and the job's env: blocks
    groups: tuple[str, ...] = ()  # the spec's groups it is in, besides all (or optional)

    @property
    def is_package(self) -> bool:
        return bool(self.jobs) and self.jobs[0].kind == "pytest"


def unittest_jobs(script: str, cwd: Path, source: str, counter: Iterable[int], lane: str = LANE_UNITTEST) -> list[Job]:
    """One job per suite of a step's ``python3 -m unittest`` commands; [] when the step runs none."""
    lines = logical_lines(script)
    if not any(_UNITTEST_TEXT.search(line) for line in lines):
        return []
    numbers = iter(counter)
    jobs: list[Job] = []
    for line in lines:
        tokens = split_command(line, source)
        if not tokens or tokens[0] in _IGNORED_COMMANDS:
            continue
        need = shell_need(tokens)
        if need:
            raise UsageError(f"{source}: {line!r} needs a shell ({need}). {ENGINE_MODULE} runs CI's commands without one: write the line in a shape it reads, or teach it this one.")
        if not _is_unittest(tokens):
            raise UsageError(f"{source}: {line!r} shares a step with a unittest command and is not one. {ENGINE_MODULE} runs a unittest step's suites alone: move the line to a step of its own, or teach the engine this shape.")
        options, targets = _split_unittest(tokens[3:])
        if not targets:
            raise UsageError(f"{source}: {line!r} names no test suite")
        for target in targets:
            step = Step("unittest", [*tokens[:3], *options, target], cwd)
            jobs.append(Job(lane, target, "unittest", [step], next(numbers), unittest_options=options, select=[target], origin=source))
    return jobs


def command_jobs(lane: str, script: str, cwd: Path, source: str, counter: Iterable[int], env: dict[str, str | None] | None = None, own: Mapping[str, str] | None = None) -> list[Job]:
    """One job per command of a step (a step lane); one per suite of a ``python3 -m unittest`` command.

    ``env`` is what the workflow's, the job's and the step's ``env:`` blocks set, which each line is expanded with
    (expand()); ``own`` is the step's own block, which each job's step runs with.
    """
    numbers = iter(counter)
    jobs: list[Job] = []
    for line in logical_lines(script):
        line = expand(line, env) if env is not None else line
        tokens = split_command(line, source)
        if not tokens or tokens[0] in _IGNORED_COMMANDS:
            continue
        need = shell_need(tokens)
        if need:
            raise UsageError(f"{source}: {line!r} needs a shell ({need}). {ENGINE_MODULE} runs CI's commands without one: write the line in a shape it reads, or teach it this one.")
        if _is_unittest(tokens):
            options, targets = _split_unittest(tokens[3:])
            if not targets:
                raise UsageError(f"{source}: {line!r} names no test suite")
            for target in targets:
                step = Step("unittest", [*tokens[:3], *options, target], cwd, env=dict(own or {}))
                jobs.append(Job(lane, target, "unittest", [step], next(numbers), unittest_options=options, select=[target]))
            continue
        program = tokens[0]
        ident = " ".join(tokens[1:] if (_PYTHON_NAME.fullmatch(program) or program in ("bash", "sh")) and len(tokens) > 1 else tokens)
        jobs.append(Job(lane, ident, "command", [Step(Path(program).name, tokens, cwd, env=dict(own or {}))], next(numbers), select=[ident]))
    return jobs


def _top_package(directory: Path, checkout: Path) -> Path | None:
    """The package pytest imports a lane directory through (its prepend import mode): the directory when it is a
    package, else None, walked up through each parent that is a package too, never above the checkout. pytest puts
    that package's parent on sys.path, so the package is what the lane imports from there."""
    if not (directory / "__init__.py").is_file():
        return None
    top = directory
    while top.parent not in (checkout, top) and (top.parent / "__init__.py").is_file():
        top = top.parent
    return top


def _lane_dir(checkout: Path, job: dict, steps: list[Step], own: str = "") -> Path | None:
    """A lane's test directory: its job's working directory, else the first directory its pytest command names (tests/)."""
    default = ((job.get("defaults") or {}).get("run") or {}).get("working-directory")
    if default:
        return _work_dir(checkout, str(default), own)
    for step in steps:
        if _is_pytest(step.argv):
            for token in step.argv[3:] if step.argv[0] != "pytest" else step.argv[1:]:
                if not token.startswith("-") and (step.cwd / token).is_dir():
                    return Path(os.path.normpath(step.cwd / token))
    return None


def lane_from_job(name: str, workflow_path: Path, job_id: str, job: dict, checkout: Path, counter: Iterable[int], workflow_env: dict[str, str | None], optional: bool = False, why: str = "", path_filter: str = "", keep: tuple[str, ...] = (), directory: str = "", kept: set[str] | None = None, groups: tuple[str, ...] = (), project: str = "") -> Lane | None:
    """A workflow job that runs pytest, as a lane; None for a job that runs none (pre-commit, build, the gates).

    Its pip installs say what is tested. Its test steps -- pytest, ``coverage report`` and the per-file gate -- are the
    commands, and so is a step whose name matches a ``keep`` glob (an environment check the tests depend on); every
    other step is left out and named in ``Lane.left_out``. A left-out step's pip installs still count: CI makes them
    before the tests run. A step that runs a test and cannot be read is a usage error. ``kept`` collects the ``keep``
    globs that matched a step. The lane's directory is ``directory`` (``{name}`` is the lane's name) when given, else
    its job's working directory, else the first directory its pytest command names. A job that checks this repo
    (``project``) out under a ``path:`` has its working directories under that path read from the checkout root.
    """
    numbers = iter(counter)
    source = f"{workflow_path.relative_to(checkout).as_posix()} > {job_id}"
    job_env = env_block(job.get("env"), workflow_env)
    here = _own_checkout_path(job, project)
    pythonpath: list[Path] = []
    packages: dict[str, Path] = {}
    requirements: list[str] = []
    in_repo: set[str] = {"pip"}
    steps: list[Step] = []
    left_out: list[str] = []

    def installs(lines: list[str], cwd: Path, where: str) -> None:
        for line in lines:
            if not _PIP_INSTALL_TEXT.search(line):
                continue
            for part in install_parts(split_command(line, where)):
                args = pip_install_args(part)
                if args is None:
                    continue
                reqs, editables = parse_pip_install(args, cwd)
                requirements.extend(req for req in reqs if not is_local_path(req))
                for spec in [*editables, *(req for req in reqs if is_local_path(req))]:
                    target, extras = editable_target(spec, cwd)
                    if not (target / "pyproject.toml").is_file():
                        raise UsageError(f"{where}: the install of {spec!r} names {target}, which has no pyproject.toml")
                    project, deps = project_requirements(target, extras)
                    if project:
                        in_repo.add(normalize(project))
                    requirements.extend(deps)
                    if target not in pythonpath:
                        pythonpath.append(target)
                    packages.update(import_packages(target))

    for step in job.get("steps") or []:
        if not isinstance(step, dict) or "run" not in step:
            continue
        title = str(step.get("name") or "")
        if title.startswith("Report") or other_event_only(step):
            continue
        where = f"{source} > {title or '(unnamed step)'}"
        env = env_block(step.get("env"), job_env)
        cwd = _step_cwd(checkout, job, step, here)
        lines = [expand(line, env) for line in logical_lines(str(step.get("run") or ""))]
        if any(_runs_unittest(line) for line in lines):
            continue  # the unittest lane's
        keeps = {pattern for pattern in keep if fnmatch.fnmatchcase(title, pattern)}
        if kept is not None:
            kept.update(keeps)
        if not keeps and (title.startswith("Install") or not any(_runs_lane_command(line) for line in lines)):
            installs(lines, cwd, where)
            if not title.startswith("Install") and any(not _quiet_line(line) and not _PIP_INSTALL_TEXT.search(line) for line in lines):
                left_out.append(title or "(unnamed step)")
            continue
        own = {str(key): env[str(key)] for key in (step.get("env") or {})}
        unknown = sorted(key for key, value in own.items() if value is None)
        if unknown:
            raise UsageError(f"{where}: sets {', '.join(unknown)} from a GitHub expression only CI can evaluate, and its test runs with it")
        if any("${{" in line for line in lines):
            raise UsageError(f"{where}: uses a GitHub expression, which only CI can evaluate")
        commands, tolerated = exit_rule([line for line in lines if not _quiet_line(line)], where)
        hints: list[str] = []
        withheld: list[str] = []
        for line in commands:
            tokens = split_command(line, where)
            parts = segments(tokens)
            if parts and pip_install_args(parts[0]) is not None:
                for part in parts:
                    args = pip_install_args(part)
                    if args is not None:
                        for requirement in parse_pip_install(args, cwd)[0]:
                            reason = _withheld(requirement)
                            if reason is None:
                                hints.append(requirement)
                            else:
                                withheld.append(f"{requirement} -- {reason[1]}")
                continue
            need = shell_need(tokens)
            if need:
                raise UsageError(f"{where}: {line!r} needs a shell ({need}). {ENGINE_MODULE} runs CI's commands without one: write the line in a shape it reads, or teach it this one.")
            if not keeps and not _is_lane_command(tokens):
                raise UsageError(f"{where}: {line!r} shares a step with a test command and is not one. {ENGINE_MODULE} runs a test step's commands alone: move the line to a step of its own, or teach the engine this shape.")
            label = "pytest" if _is_pytest(tokens) else ("coverage-floor" if _is_coverage_report(tokens) else ("coverage-gate" if _is_gap_gate(tokens) else Path(tokens[0]).name))
            steps.append(Step(label, tokens, cwd, coverage_gate=label in _GATE_LABELS, hints=_Hints(hints, withheld), env={key: str(value) for key, value in own.items()}, tolerated=tolerated))
    if not any(step.label == "pytest" for step in steps):
        return None
    package_dir = Path(os.path.normpath(checkout / directory.format(name=name))) if directory else _lane_dir(checkout, job, steps, here)
    top = _top_package(package_dir, checkout) if package_dir is not None else None
    if top is not None and top not in pythonpath and top.name.isidentifier() and top.name not in ("tests", "test") and top.name not in packages and (top.parent == checkout or top.parent in pythonpath):
        packages[top.name] = top  # pytest imports the lane directory through this package, from the checkout or an install
    lane_job = Job(name, name, "pytest", steps, next(numbers), select=[name])
    wanted = _dedupe(req for req in requirements if requirement_name(req) not in in_repo)
    env_set = {key: value for key, value in job_env.items() if value is not None}
    return Lane(name, source, workflow_path, [lane_job], wanted, pythonpath, packages, package_dir if package_dir is not None and package_dir.is_dir() else None, optional, path_filter, why, left_out, env_set, groups)


# ---------------------------------------------------------------------------------------------------------------
# The repo's spec, and the lane strategies
# ---------------------------------------------------------------------------------------------------------------


def lane_name_from_job(workflow: Path, job_id: str) -> str:
    """A lane named by its job id: ci.yml's ``unit-tests`` job is the ``unit-tests`` lane."""
    return job_id


JOB_ID = lane_name_from_job


def workflow_stem(prefix: str = "ci-", primary: str = "test", strip: str = "test-") -> Callable[[Path, str], str]:
    """Name lanes by their workflow: ``ci-doc-tools.yml``'s ``test`` job is ``doc-tools``, its ``test-x`` job ``doc-tools-x``.

    ``prefix`` is taken off the workflow's stem; the ``primary`` job takes the stem alone, and any other job the stem,
    a hyphen and its id without ``strip``.
    """

    def name(workflow: Path, job_id: str) -> str:
        base = workflow.stem[len(prefix) :] if workflow.stem.startswith(prefix) else workflow.stem
        if job_id == primary:
            return base
        return f"{base}-{job_id[len(strip) :] if job_id.startswith(strip) else job_id}"

    return name


@dataclasses.dataclass
class Discovery:
    """What a lane strategy reads: the checkout, its workflows (each parsed once, when a strategy first asks for it),
    the job counter that keeps every job in discovery order, and the spec's project (which repo is "this" one)."""

    checkout: Path
    counter: Iterator[int]
    paths: list[Path]
    parsed: dict[Path, dict] = dataclasses.field(default_factory=dict)
    project: str = ""

    def workflow(self, path: Path) -> dict:
        if path not in self.parsed:
            self.parsed[path] = load_workflow(path)
        return self.parsed[path]

    def matching(self, patterns: Iterable[str]) -> list[Path]:
        """The workflows whose file names match any of the globs, in file order."""
        globs = tuple(patterns)
        return [path for path in self.paths if any(fnmatch.fnmatchcase(path.name, glob) for glob in globs)]


@dataclasses.dataclass(frozen=True)
class UnittestLane:
    """Every ``python3 -m unittest`` suite any workflow started by ``events`` runs, as one lane (see unittest_lane())."""

    name: str = LANE_UNITTEST
    events: frozenset[str] = GATING_EVENTS
    groups: tuple[str, ...] = ()

    def discover(self, found: Discovery) -> list[Lane]:
        suites: list[Job] = []
        seen: set[str] = set()
        requirements: list[str] = []
        sources: list[str] = []
        for path in found.paths:
            workflow = found.workflow(path)
            if not workflow_events(workflow) & self.events:
                continue
            rel = path.relative_to(found.checkout).as_posix()
            jobs_map = workflow.get("jobs") or {}
            if not isinstance(jobs_map, dict):
                continue
            workflow_env = env_block(workflow.get("env"), {})
            for job_id, job in jobs_map.items():
                if not isinstance(job, dict) or other_event_only(job) or _off_gate_events(job, self.events):
                    continue  # a job CI runs only on another event, or only on events outside the lane's
                here = _own_checkout_path(job, found.project)
                job_env = env_block(job.get("env"), workflow_env)
                jobs: list[Job] = []
                installs: list[tuple[str, str, dict[str, str | None], Path]] = []
                for step in job.get("steps") or []:
                    if not isinstance(step, dict) or "run" not in step or other_event_only(step):
                        continue
                    title = str(step.get("name") or "")
                    where = f"{rel} > {job_id} > {title or '(unnamed step)'}"
                    if title.startswith("Install"):
                        installs.append((str(step.get("run") or ""), where, env_block(step.get("env"), job_env), _step_cwd(found.checkout, job, step, here)))
                        continue
                    jobs.extend(unittest_jobs(str(step.get("run") or ""), _step_cwd(found.checkout, job, step, here), where, found.counter, self.name))
                if not jobs:
                    continue
                sources.append(f"{rel} > {job_id}")
                for script, where, env, cwd in installs:
                    for line in logical_lines(script):
                        for part in segments(split_command(expand(line, env), where)):
                            args = pip_install_args(part)
                            if args is not None:
                                requirements.extend(req for req in parse_pip_install(args, cwd)[0] if requirement_name(req) != "pip" and not is_local_path(req))
                for job_ in jobs:
                    if job_.id not in seen:  # a suite two workflows run is one job, from the first
                        seen.add(job_.id)
                        suites.append(job_)
        source = "; ".join(sources) or "no workflow runs python3 -m unittest"
        return [Lane(self.name, source, found.checkout / WORKFLOWS, suites, _dedupe(requirements), groups=self.groups)]


@dataclasses.dataclass(frozen=True)
class StepLane:
    """One named step's commands as one lane (see step_lane())."""

    name: str
    workflow: str
    job: str
    step: str
    deps: str = ""
    groups: tuple[str, ...] = ()

    def discover(self, found: Discovery) -> list[Lane]:
        path = found.checkout / WORKFLOWS / self.workflow
        if not path.is_file():
            raise UsageError(f"{path}: no such workflow (renamed?); the spec in util/run_tests.py must be updated with it")
        workflow = found.workflow(path)
        job = _workflow_job(workflow, self.job, path)
        rel = (WORKFLOWS / self.workflow).as_posix()
        here = _own_checkout_path(job, found.project)
        job_env = env_block(job.get("env"), env_block(workflow.get("env"), {}))
        requirements: list[str] = []
        if self.deps:
            deps = _step_named(job, self.deps, path)
            deps_env = env_block(deps.get("env"), job_env)
            deps_cwd = _step_cwd(found.checkout, job, deps, here)
            for line in logical_lines(deps.get("run") or ""):
                for part in segments(split_command(expand(line, deps_env), f"{rel} > {self.job} > {self.deps}")):
                    args = pip_install_args(part)
                    if args is not None:
                        requirements.extend(req for req in parse_pip_install(args, deps_cwd)[0] if requirement_name(req) != "pip")
        step = _step_named(job, self.step, path)
        source = f"{rel} > {self.job} > {self.step}"
        env = env_block(step.get("env"), job_env)
        own = {str(key): env[str(key)] for key in (step.get("env") or {})}
        unknown = sorted(key for key, value in own.items() if value is None)
        if unknown:
            raise UsageError(f"{source}: sets {', '.join(unknown)} from a GitHub expression only CI can evaluate, and its commands run with it")
        jobs = command_jobs(self.name, str(step.get("run") or ""), _step_cwd(found.checkout, job, step, here), source, found.counter, env, {key: str(value) for key, value in own.items()})
        if not jobs:
            raise UsageError(f"{source}: found no command (emptied or reshaped?)")
        env_set = {key: value for key, value in job_env.items() if value is not None}  # the workflow's and the job's env: blocks, as for a job lane
        return [Lane(self.name, source, path, jobs, _dedupe(requirements), env=env_set, groups=self.groups)]


@dataclasses.dataclass(frozen=True)
class JobLanes:
    """Every workflow job that runs pytest, as one lane each (see job_lanes())."""

    workflows: tuple[str, ...] = ("*.yml", "*.yaml")
    jobs: tuple[str, ...] | None = None
    name: Callable[[Path, str], str] = lane_name_from_job
    optional: Mapping[str, str] = dataclasses.field(default_factory=dict)
    directory: str = ""
    keep: tuple[str, ...] = ()
    groups: tuple[str, ...] = ()

    def discover(self, found: Discovery) -> list[Lane]:
        lanes: list[Lane] = []
        kept: set[str] = set()
        for path in found.matching(self.workflows):
            workflow = found.workflow(path)
            jobs_map = workflow.get("jobs") or {}
            if not isinstance(jobs_map, dict):
                continue
            events = workflow_events(workflow)
            scheduled = "" if events & GATING_EVENTS else f"{path.name}: CI runs it on {', '.join(sorted(events)) or 'no event'}, never on a pull request"
            workflow_env = env_block(workflow.get("env"), {})
            path_filter = changes_filter(jobs_map.get(CHANGES_JOB))
            for job_id, job in jobs_map.items():
                job_name = str(job_id)
                if self.jobs is not None and not any(fnmatch.fnmatchcase(job_name, glob) for glob in self.jobs):
                    continue
                if not isinstance(job, dict) or other_event_only(job):
                    continue
                name = self.name(path, job_name)
                off_gate = _off_gate_events(job)  # a job whose if: runs it only on schedule / workflow_dispatch
                why = scheduled or (f"CI runs it only on {off_gate}" if off_gate else "") or next((text.format(workflow=path.name, job=job_name) for glob, text in self.optional.items() if fnmatch.fnmatchcase(job_name, glob)), "")
                lane = lane_from_job(name, path, job_name, job, found.checkout, found.counter, workflow_env, bool(why), why, path_filter, self.keep, self.directory, kept, self.groups, found.project)
                if lane is not None:
                    lanes.append(lane)
                elif self.jobs is not None and job_name in self.jobs:
                    raise UsageError(f"{path.relative_to(found.checkout).as_posix()} > {job_name}: found no pytest command (renamed or reshaped?); the spec in util/run_tests.py must be updated with it")
        stale = sorted(set(self.keep) - kept)
        if stale:
            raise UsageError(f"the spec keeps {', '.join(repr(glob) for glob in stale)}, which names no step of its lanes: rename or remove it in util/run_tests.py in the same change")
        return lanes


def unittest_lane(name: str = LANE_UNITTEST, events: Iterable[str] = GATING_EVENTS, groups: Iterable[str] = ()) -> UnittestLane:
    """A strategy: every ``python3 -m unittest`` suite that a workflow started by ``events`` runs, one job per suite.

    The lane's requirements are what those jobs' "Install..." steps pip-install. A suite two workflows run is one
    job. The lane exists, empty, when no workflow runs one (selecting it then says so). ``events`` defaults to the
    gating events (``pull_request``, ``push``): a suite only a schedule or a dispatch runs is not in it, whether its
    workflow's ``on:`` or its job's ``if:`` says so.
    """
    return UnittestLane(name, frozenset(events), tuple(groups))


def step_lane(name: str, workflow: str, job: str, step: str, deps: str = "", groups: Iterable[str] = ()) -> StepLane:
    """A strategy: the commands of one named step of one job, as a lane.

    Each ``python3 -m unittest`` suite is a job, and so is each other command (``python3 util/check.py verify``,
    ``bash scripts/test_x.bash``). ``deps`` names the job's step whose pip installs are the lane's requirements. A
    workflow, job or step that is missing, or a step that runs nothing, is a usage error: the spec names them. As for
    a job lane, the commands run with the variables the workflow's, the job's and the step's ``env:`` blocks set, and
    ``${{ env.NAME }}`` / ``$NAME`` in them become those values.
    """
    return StepLane(name, workflow, job, step, deps, tuple(groups))


def job_lanes(workflows: Iterable[str] = ("*.yml", "*.yaml"), jobs: Iterable[str] | None = None, name: Callable[[Path, str], str] = JOB_ID, optional: Mapping[str, str] | None = None, directory: str = "", keep: Iterable[str] = (), groups: Iterable[str] = ()) -> JobLanes:
    """A strategy: every job that runs pytest in the workflows whose file names match ``workflows``, one lane each.

    - ``jobs``: job-id globs to read (default: every job; a job that runs no pytest is not a lane). A job named
      exactly here that runs no pytest is a usage error.
    - ``name``: the lane's name from (workflow path, job id): :data:`JOB_ID` (the default) or :func:`workflow_stem`.
    - ``optional``: job-id glob -> why its lanes are optional (``{workflow}`` and ``{job}`` are filled in).
    - ``directory``: the lane's directory (``juniper-{name}``), which selects its test files and aliases it. The
      default is its job's working directory, else the first directory its pytest command names.
    - ``keep``: step-name globs of steps that run although they run no test (an environment check the tests depend
      on). A glob that names no step is a usage error.
    - ``groups``: the spec's groups its lanes are in.

    A lane of a workflow that no pull request or push starts is optional: CI runs it on a schedule or by hand. So is
    a job whose ``if:`` runs it only on such events (``github.event_name == 'schedule' || ... 'workflow_dispatch'``).
    """
    return JobLanes(tuple(workflows), None if jobs is None else tuple(jobs), name, dict(optional or {}), directory, tuple(keep), tuple(groups))


@dataclasses.dataclass(frozen=True)
class EnvFlag:
    """A command-line option that sets an environment variable for every child (juniper-ml's ``--force-drift``)."""

    option: str  # "--force-drift"
    variable: str  # "JUNIPER_DRIFT_TEST_FORCE_LOCAL"
    help: str  # what the variable does, for --help
    value: str = "1"

    @property
    def dest(self) -> str:
        return self.option.lstrip("-").replace("-", "_")


@dataclasses.dataclass(frozen=True)
class RepoSpec:
    """What a repo's ``util/run_tests.py`` declares: everything the engine cannot read from the workflows.

    - ``project``: its pyproject.toml name, the checkout check and the header line.
    - ``script``: the thin script's ``__file__``; the directory above its own is the default ``--checkout``.
    - ``lanes``: the lane strategies (:func:`unittest_lane`, :func:`step_lane`, :func:`job_lanes`), in order.
    - ``marker``: a workflow glob every checkout of the repo has (the checkout check).
    - ``pyproject``: whether the checkout's root pyproject.toml must name ``project`` (False for a repo without one).
    - ``opt_in``: lane name -> why ``all`` leaves it out. A name no lane has is a usage error.
    - ``lane_python``: lane name -> the interpreter that lane runs under, when no ``--python`` is given; a relative
      path is resolved against the primary checkout. For a lane whose CI job installs what the default interpreter
      cannot hold (a major version the other lanes do not take). A path that is not there leaves the lane on the
      default interpreter, with a note. A name no lane has is a usage error.
    - ``strip_suffix``: a lane-name suffix whose absence also names the lane (``-tests``: ``unit`` is ``unit-tests``).
    - ``docs``: where the operator documentation is, for the preflight's refusals.
    - ``description`` / ``epilog``: ``--help``'s text, which the repo's docs test pins.
    - ``flags``: :class:`EnvFlag` options.
    - ``unwired_hint``: what to say about a ``tests/*.py`` file no lane runs (which check fails until one does).
    """

    project: str
    script: str
    lanes: tuple[Any, ...]
    marker: str = "ci.yml"
    pyproject: bool = True
    opt_in: Mapping[str, str] = dataclasses.field(default_factory=dict)
    lane_python: Mapping[str, str] = dataclasses.field(default_factory=dict)
    strip_suffix: str = ""
    docs: str = "docs/REFERENCE.md, 'Running Tests Locally'"
    description: str = ""
    epilog: str = ""
    flags: tuple[EnvFlag, ...] = ()
    unwired_hint: str = ""

    def __post_init__(self) -> None:
        object.__setattr__(self, "lanes", tuple(self.lanes))
        object.__setattr__(self, "flags", tuple(self.flags))
        object.__setattr__(self, "opt_in", dict(self.opt_in))
        object.__setattr__(self, "lane_python", dict(self.lane_python))
        if not self.project:
            raise ValueError("RepoSpec: project is empty")
        if not self.lanes:
            raise ValueError("RepoSpec: no lane strategy")
        for strategy in self.lanes:
            if not callable(getattr(strategy, "discover", None)):
                raise ValueError(f"RepoSpec: {strategy!r} is not a lane strategy (use unittest_lane(), step_lane() or job_lanes())")
        for flag in self.flags:
            if not flag.option.startswith("--") or not flag.variable:
                raise ValueError(f"RepoSpec: {flag!r} needs a --long option and a variable")

    @property
    def groups(self) -> tuple[str, ...]:
        """Every group name: all, the strategies' own groups in the order they first appear, then optional."""
        own = _dedupe(group for strategy in self.lanes for group in getattr(strategy, "groups", ()) if group not in BUILTIN_GROUPS)
        return (GROUP_ALL, *own, GROUP_OPTIONAL)


def discover(checkout: Path, spec: RepoSpec) -> dict[str, Lane]:
    """Every lane the spec's strategies find, in their order, with the spec's opt-in table applied."""
    wf_dir = checkout / WORKFLOWS
    found = Discovery(checkout, itertools.count(), sorted([*wf_dir.glob("*.yml"), *wf_dir.glob("*.yaml")]), project=spec.project)
    groups = spec.groups
    lanes: dict[str, Lane] = {}
    for strategy in spec.lanes:
        for lane in strategy.discover(found):
            if lane.name in lanes or lane.name in groups:
                raise UsageError(f"{lane.source}: the lane name {lane.name!r} collides with another lane or a group")
            lanes[lane.name] = lane
    for name, why in spec.opt_in.items():
        lane = lanes.get(name)
        if lane is not None and not lane.optional:
            lane.optional, lane.why = True, why
    stale = sorted(set(spec.opt_in) - set(lanes))
    if stale:
        raise UsageError(f"the spec's opt_in names {', '.join(stale)}, which no lane has: rename or remove it in util/run_tests.py in the same change")
    stale = sorted(set(spec.lane_python) - set(lanes))
    if stale:
        raise UsageError(f"the spec's lane_python names {', '.join(stale)}, which no lane has: rename or remove it in util/run_tests.py in the same change")
    return lanes


def package_lanes(lanes: dict[str, Lane], optional: bool = False) -> list[Lane]:
    """The pytest lanes: the gating ones, or (``optional=True``) the ones `all` leaves out."""
    return [lane for lane in lanes.values() if lane.is_package and lane.optional == optional]


def group_lanes(group: str, lanes: dict[str, Lane]) -> list[str]:
    """The lanes a group selects: ``optional``'s are the optional lanes; ``all``'s, and a spec group's, the others."""
    if group == GROUP_OPTIONAL:
        return [lane.name for lane in lanes.values() if lane.optional]
    return [lane.name for lane in lanes.values() if not lane.optional and lane.jobs and (group == GROUP_ALL or group in lane.groups)]


def lane_aliases(lanes: dict[str, Lane], checkout: Path, spec: RepoSpec) -> dict[str, str]:
    """Other names for a lane: its name without the spec's suffix (unit-tests -> unit), and a gating lane's directory
    (tests, juniper-doc-tools)."""
    aliases: dict[str, str] = {}
    suffix = spec.strip_suffix
    if suffix:
        for lane in lanes.values():
            if lane.name.endswith(suffix) and len(lane.name) > len(suffix):
                aliases.setdefault(lane.name[: -len(suffix)], lane.name)
    for lane in package_lanes(lanes):
        if lane.package_dir is not None:
            aliases.setdefault(_display_path(lane.package_dir, checkout), lane.name)
    groups = spec.groups
    return {alias: name for alias, name in aliases.items() if alias not in lanes and alias not in groups}


# Directories a lane's test-file scan never enters: what a build, an install or a tool leaves inside a package.
_SKIPPED_DIRS = frozenset({"build", "dist", "node_modules", "__pycache__", "site-packages"})


def _test_files(directory: Path) -> list[Path]:
    """The ``test_*.py`` files under a directory, skipping hidden, build and install directories."""
    found: list[Path] = []
    for root, dirs, files in os.walk(directory):
        dirs[:] = sorted(name for name in dirs if not name.startswith(".") and name not in _SKIPPED_DIRS and not name.endswith(".egg-info"))
        found.extend(Path(root) / name for name in files if fnmatch.fnmatchcase(name, "test_*.py"))
    return sorted(found)


def lane_files(lanes: dict[str, Lane]) -> list[tuple[Lane, Path]]:
    """Each test file under a gating lane's directory, with the first lane that holds it."""
    found: dict[Path, Lane] = {}
    for lane in package_lanes(lanes):
        if lane.package_dir is not None:
            for path in _test_files(lane.package_dir):
                found.setdefault(path, lane)
    return [(lane, path) for path, lane in found.items()]


def _test_roots(lanes: dict[str, Lane], checkout: Path) -> list[str]:
    """The checkout-relative directories test modules live under: ``tests``, and each gating lane directory's nearest
    ``tests`` or ``test`` directory (``juniper_data/tests`` for ``juniper_data/tests/unit``). A lane directory with
    none in its path (``juniper-doc-tools``) adds nothing: its files are the lane's own."""
    roots = ["tests"]
    for lane in package_lanes(lanes):
        rel = _display_path(lane.package_dir, checkout) if lane.package_dir is not None else "."
        if rel == "." or rel.startswith("/"):
            continue  # no directory, or one outside the checkout
        parts = rel.split("/")
        cut = max((index for index, part in enumerate(parts) if part in ("tests", "test")), default=None)
        if cut is not None:
            roots.append("/".join(parts[: cut + 1]))
    return _dedupe(roots)


def _under(name: str, roots: Iterable[str]) -> bool:
    return any(name.startswith(root + "/") for root in roots)


def _suites(lanes: dict[str, Lane]) -> list[Job]:
    """Every unittest suite, of every lane, in discovery order."""
    return [job for lane in lanes.values() for job in lane.jobs if job.kind == "unittest"]


def _commands(lanes: dict[str, Lane]) -> list[Job]:
    """Every command job (a step lane's non-unittest commands), in discovery order."""
    return [job for lane in lanes.values() for job in lane.jobs if job.kind == "command"]


# ---------------------------------------------------------------------------------------------------------------
# Selection
# ---------------------------------------------------------------------------------------------------------------


class Picker:
    """The selected jobs. A whole job wins over a narrowed copy of it; narrowed copies merge their targets."""

    def __init__(self, lanes: dict[str, Lane]) -> None:
        self.lanes = lanes
        self.chosen: dict[tuple[str, str], Job] = {}

    def whole(self, job: Job, reason: str = "") -> None:
        key = (job.lane, job.id)
        old = self.chosen.get(key)
        self.chosen[key] = dataclasses.replace(job, targets=[], select=list(job.select), reason=(old.reason if old and old.reason else reason))

    def narrow(self, job: Job, target: str, token: str, reason: str = "") -> None:
        key = (job.lane, job.id)
        old = self.chosen.get(key)
        if old is not None and not old.targets:
            return  # the whole job is already selected
        if old is None:
            self.chosen[key] = dataclasses.replace(job, targets=[target], select=[token], reason=reason)
            return
        if target not in old.targets:
            old.targets.append(target)
            old.select.append(token)

    def jobs(self) -> list[Job]:
        return sorted(self.chosen.values(), key=lambda job: job.order)


def _has_glob(text: str) -> bool:
    return any(char in text for char in "*?[")


def repo_relative(text: str, checkout: Path, cwd: Path) -> str:
    """A path the user typed, relative to the checkout (tried against the current directory, then the checkout)."""
    path = Path(text).expanduser()
    candidates = [path] if path.is_absolute() else [cwd / path, checkout / path]
    root = checkout.resolve()
    for candidate in candidates:
        if candidate.exists():
            resolved = candidate.resolve()
            try:
                return resolved.relative_to(root).as_posix() or "."
            except ValueError:
                raise UsageError(f"{text}: outside the checkout {checkout}") from None
    raise UsageError(f"{text}: no such file or directory (looked in {cwd} and {checkout})")


def resolve_selector(token: str, lanes: dict[str, Lane], checkout: Path, cwd: Path, picker: Picker, spec: RepoSpec) -> None:
    """Add what one selector names to ``picker``; raise UsageError when it names nothing."""
    groups = spec.groups
    if token in groups:
        for lane_name in group_lanes(token, lanes):
            for job in lanes[lane_name].jobs:
                picker.whole(job)
        return
    lane_name = token if token in lanes else lane_aliases(lanes, checkout, spec).get(token.rstrip("/"))
    if lane_name is not None:
        if not lanes[lane_name].jobs:
            raise UsageError(f"{token}: the {lane_name} lane is empty ({lanes[lane_name].source})")
        for job in lanes[lane_name].jobs:
            picker.whole(job)
        return
    suites = _suites(lanes)
    by_id: dict[str, Job] = {}
    for job in suites:
        by_id.setdefault(job.id, job)
    commands = _commands(lanes)
    files = lane_files(lanes)
    roots = _test_roots(lanes, checkout)
    path_part, separator, node = token.partition("::")
    parts = token.split(".")
    # A dotted name under a test root (tests.test_x.Class, juniper_data.tests.unit.test_x): the longest prefix that is
    # a file is the module, the rest its node. Under tests/, a name that is no file still names tests/<part>.py.
    size = next((size for size in range(len(parts), 1, -1) if (checkout / Path(*parts[:size])).with_suffix(".py").is_file()), None) if len(parts) > 1 and parts[0] in {root.split("/")[0] for root in roots} else None
    if not separator and re.fullmatch(r"[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)+", token) and (size is not None or parts[0] == "tests"):
        size = size or 2
        rel, rest = "/".join(parts[:size]) + ".py", parts[size:]
        job = by_id.get(rel)
        holder = next((lane for lane, path in files if path == checkout / rel), None)
        if job is None and holder is None:
            raise UsageError(f"{token}: {rel} is not a suite any workflow runs, or a test file under a lane's directory")
        if job is not None and not rest:
            picker.whole(job)
        elif job is not None:
            picker.narrow(job, token, f"{rel}::" + "::".join(rest))
        elif holder is not None:
            suffix = "::" + "::".join(rest) if rest else ""
            picker.narrow(holder.jobs[0], str(checkout / rel) + suffix, rel + suffix)
        return
    # A bare file name (test_run_tests.py) is a path only when it exists here; otherwise it is a suite name.
    pathlike = bool(separator) or "/" in path_part or (path_part.endswith((".py", ".bash", ".sh")) and (cwd / path_part).exists())
    if pathlike:
        rel = repo_relative(path_part, checkout, cwd)
        canonical = f"{rel}::{node}" if node else rel
        job = by_id.get(rel)
        if job is not None:
            if node:
                picker.narrow(job, rel[: -len(".py")].replace("/", ".") + "." + node.replace("::", "."), canonical)
            else:
                picker.whole(job)
            return
        for command in commands:
            if not node and rel in (command.id, command.id.split()[0]):
                picker.whole(command)
                return
        for package in package_lanes(lanes):
            if package.package_dir is None:
                continue
            target = checkout / rel
            try:
                target.resolve().relative_to(package.package_dir.resolve())
            except ValueError:
                continue
            if target.resolve() == package.package_dir.resolve() and not node:
                picker.whole(package.jobs[0])
            else:
                picker.narrow(package.jobs[0], str(target) + (f"::{node}" if node else ""), canonical)
            return
        held = [lane for lane in package_lanes(lanes, optional=True) if lane.package_dir is not None and _under(rel, [_display_path(lane.package_dir, checkout)])]
        if rel.endswith(".py") and _under(rel, roots) and not held:
            hint = f" ({spec.unwired_hint})" if spec.unwired_hint else ""
            raise UsageError(f"{token}: {rel} is not a suite any lane runs{hint}")
        raise UsageError(f"{token}: not a suite a lane runs, a command of one, or a path under a gating lane's directory")
    if _has_glob(token):
        matched = [job for job in suites if any(fnmatch.fnmatchcase(name, token) for name in (job.id, Path(job.id).stem, Path(job.id).stem[len("test_") :]))]
        hits = [] if matched else [(lane, path) for lane, path in files if any(fnmatch.fnmatchcase(name, token) for name in (path.name, path.stem, path.stem[len("test_") :]))]
        if not matched and not hits:
            raise UsageError(f"{token!r} matches no test file or unittest suite (--list shows the lanes)")
        for job in matched:
            picker.whole(job)
        for lane, path in hits:
            picker.narrow(lane.jobs[0], str(path), _display_path(path, checkout))
        return
    stem = token[: -len(".py")] if token.endswith(".py") else token
    by_stem = {Path(job.id).stem: job for job in suites}
    for candidate in (stem, f"test_{stem}"):
        if candidate in by_stem:
            picker.whole(by_stem[candidate])
            return
    by_file: dict[str, list[tuple[Lane, Path]]] = {}
    for lane, path in files:
        by_file.setdefault(path.stem, []).append((lane, path))
    for candidate in (stem, f"test_{stem}"):
        if candidate in by_file:
            if len(by_file[candidate]) > 1:
                where = ", ".join(_display_path(path, checkout) for _, path in by_file[candidate])
                raise UsageError(f"{token}: {len(by_file[candidate])} test files are named {candidate}.py ({where}): name one by its path")
            lane, path = by_file[candidate][0]
            picker.narrow(lane.jobs[0], str(path), _display_path(path, checkout))
            return
    names = sorted({*lanes, *groups, *lane_aliases(lanes, checkout, spec), *by_stem, *(name[len("test_") :] for name in by_stem), *by_file, *(name[len("test_") :] for name in by_file)})
    close = difflib.get_close_matches(token, names, n=4, cutoff=0.6)
    hint = f"; did you mean {', '.join(close)}?" if close else ""
    raise UsageError(f"unknown selector {token!r}{hint} (--list shows every lane; quote a glob: '*name*')")


def changed_files(checkout: Path, base: str) -> tuple[list[str], str]:
    """Files that differ from the merge base with ``base``: committed, staged, unstaged and untracked."""
    if not _is_checkout_root(checkout):
        raise UsageError(f"--changed needs a git checkout; {checkout} is not one")
    merge_base = _git(checkout, "merge-base", base, "HEAD")
    if not merge_base:
        raise UsageError(f"--changed: no merge base between {base} and HEAD (fetch it, or name another --base)")
    diff = _git(checkout, "diff", "--name-only", merge_base, "--") or ""
    untracked = _git(checkout, "ls-files", "--others", "--exclude-standard") or ""
    names = sorted({name.strip() for name in (diff + "\n" + untracked).splitlines() if name.strip()})
    return names, merge_base


def touches_lane(lane: Lane, name: str, checkout: Path) -> bool:
    """Does a changed file touch a whole lane? Its workflow's path filter decides, as in CI; without one, a change to
    its workflow, a package or pyproject.toml it installs from this checkout, or anything under its directory."""
    if lane.path_filter:
        return re.search(lane.path_filter, name) is not None
    places = [_display_path(path, checkout) for path in [*lane.packages.values(), *([lane.package_dir] if lane.package_dir else [])]]
    exact = {_display_path(lane.workflow, checkout), *(_display_path(path / "pyproject.toml", checkout) for path in lane.pythonpath)}
    return name in exact or any(name == place or name.startswith(place + "/") for place in places)


def jobs_for_changes(names: list[str], lanes: dict[str, Lane], checkout: Path) -> list[tuple[Job, str, str | None, str]]:
    """The jobs a set of changed files touches: (job, reason, the target that narrows it or None, its selector).

    CI runs every lane on every pull request; this chooses what a change can affect. A unittest suite is chosen when
    it is changed or names a changed file, and a command when it runs one. A gating lane runs whole when the change
    touches it (touches_lane()). A changed file that touches none narrows the gating lanes to the test files that
    name it. All of it is a heuristic. Optional lanes are never chosen.
    """
    picks: list[tuple[Job, str, str | None, str]] = []
    suites = _suites(lanes)
    commands = _commands(lanes)
    files = lane_files(lanes)
    roots = _test_roots(lanes, checkout)
    texts: dict[Path, str] = {}

    def text(path: Path) -> str:
        if path not in texts:
            try:
                texts[path] = path.read_text(encoding="utf-8", errors="replace")
            except OSError:
                texts[path] = ""
        return texts[path]

    for name in names:
        base = Path(name).name
        needles = {name} | ({base} if base not in ("__init__.py", "conftest.py") else set())
        if _under(name, roots) and name.endswith(".py") and not base.startswith("test_"):
            needles.add(Path(name).stem)  # a helper module: suites import it by name
        for job in suites:
            if job.id == name:
                picks.append((job, "changed", None, job.id))
            elif any(needle in text(checkout / job.id) for needle in needles):
                picks.append((job, f"mentions {name}", None, job.id))
        for job in commands:
            if name in job.id.split():
                picks.append((job, f"runs {name}", None, job.id))
        whole = [lane for lane in package_lanes(lanes) if touches_lane(lane, name, checkout)]
        for lane in whole:
            picks.append((lane.jobs[0], f"changed {name}", None, lane.name))
        if whole:
            continue
        for lane, path in files:
            if any(needle in text(path) for needle in needles):
                picks.append((lane.jobs[0], f"mentions {name}", str(path), _display_path(path, checkout)))
    return picks


def _run_dir_key(name: str) -> tuple[str, int]:
    """``STAMP``, then ``STAMP-2``, then ``STAMP-10``. String order puts ``-10`` before ``-2``."""
    stamp, separator, suffix = name.partition("-")
    return stamp, int(suffix) if separator else 0


def run_dirs(log_root: Path) -> list[Path]:
    try:
        found = [path for path in log_root.iterdir() if path.is_dir() and STAMP_RE.fullmatch(path.name) and (path / "summary.json").is_file()]
    except OSError:
        return []
    return sorted(found, key=lambda path: _run_dir_key(path.name))


def last_summary(log_root: Path) -> tuple[Path, dict] | None:
    for path in reversed(run_dirs(log_root)):
        try:
            return path, json.loads((path / "summary.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
    return None


# ---------------------------------------------------------------------------------------------------------------
# Environment
# ---------------------------------------------------------------------------------------------------------------


def _git(checkout: Path, *args: str) -> str | None:
    env = {key: value for key, value in os.environ.items() if key not in ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE")}
    try:
        proc = subprocess.run(["git", "-C", str(checkout), *args], capture_output=True, text=True, env=env, check=False, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return proc.stdout.strip() if proc.returncode == 0 else None


def _is_checkout_root(checkout: Path) -> bool:
    """Is ``checkout`` the top of its own git checkout (not a directory inside some other one)?"""
    top = _git(checkout, "rev-parse", "--show-toplevel")
    return bool(top) and Path(top).resolve() == checkout.resolve()


def primary_checkout(checkout: Path) -> Path:
    """The checkout holding the common .git: the primary of a linked worktree, else ``checkout`` itself."""
    if not _is_checkout_root(checkout):
        return checkout
    common = _git(checkout, "rev-parse", "--path-format=absolute", "--git-common-dir")
    if common and Path(common).name == ".git":
        return Path(common).parent
    return checkout


def git_state(checkout: Path) -> dict[str, Any]:
    if not _is_checkout_root(checkout):
        return {}
    status = _git(checkout, "status", "--porcelain") or ""
    return {
        "branch": _git(checkout, "rev-parse", "--abbrev-ref", "HEAD"),
        "head": _git(checkout, "rev-parse", "HEAD"),
        "uncommitted": len([line for line in status.splitlines() if line.strip()]),
    }


def under_system_temp(path: Path) -> bool:
    try:
        resolved = path.resolve()
    except OSError:
        resolved = path
    for root in SYSTEM_TEMP_ROOTS:
        base = Path(root)
        if resolved == base or base in resolved.parents or path == base or base in path.parents:
            return True
    return False


def choose_tmpdir(requested: str | None, primary: Path, create: bool = True) -> tuple[Path, str]:
    """The children's TMPDIR, and a note when the inherited one was replaced."""
    if requested:
        path = Path(requested).expanduser().absolute()
        if under_system_temp(path):
            raise UsageError(f"--tmpdir {requested}: under the system temp directory, which no Juniper test may use (Overtoad directive, 2026-10-26)")
        if create:
            path.mkdir(parents=True, exist_ok=True)
        return path, ""
    current = os.environ.get("TMPDIR", "")
    if current and Path(current).is_dir() and not under_system_temp(Path(current)):
        return Path(current), ""
    path = primary / "tmp"
    if create:
        path.mkdir(parents=True, exist_ok=True)
    why = "unset" if not current else ("under the system temp directory" if under_system_temp(Path(current)) else "not a directory")
    return path, f"TMPDIR was {why}; the children get {path}"


def resolve_lane_python(spec: RepoSpec, lanes: list[Lane], primary: Path, requested: str | None, default: str, notes: list[str]) -> tuple[dict[str, str], dict[str, str]]:
    """The selected lanes' own interpreters (RepoSpec.lane_python) and their versions. ``--python`` overrides them all;
    a lane whose interpreter is missing or broken runs under the default one, and ``notes`` says so."""
    found: dict[str, str] = {}
    versions: dict[str, str] = {}
    if requested:
        return found, versions
    for lane in lanes:
        text = spec.lane_python.get(lane.name)
        if not text:
            continue
        path = Path(text).expanduser()
        path = path if path.is_absolute() else primary / path
        try:
            if not (path.is_file() and os.access(path, os.X_OK)):
                raise UsageError(f"{path}: not an executable file")
            executable, version = resolve_python(str(path))
        except UsageError as exc:
            notes.append(f"the {lane.name} lane runs under {default}: its own interpreter is unusable ({exc}; see {spec.docs})")
            continue
        found[lane.name], versions[lane.name] = executable, version
    return found, versions


def resolve_python(requested: str | None) -> tuple[str, str]:
    """(interpreter path, its version). The path is not resolved, so a venv's interpreter stays the venv's."""
    if requested:
        candidate = requested if os.sep in requested else (shutil.which(requested) or requested)
        python = os.path.abspath(os.path.expanduser(candidate))
    else:
        python = sys.executable
    if not (os.path.isfile(python) and os.access(python, os.X_OK)):
        raise UsageError(f"--python {requested}: not an executable file")
    try:
        proc = subprocess.run([python, "-c", "import sys; print('%d.%d.%d' % sys.version_info[:3])"], capture_output=True, text=True, check=False, timeout=60)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise UsageError(f"{python}: cannot run it ({exc})") from None
    if proc.returncode != 0 or not re.fullmatch(r"\d+\.\d+\.\d+", proc.stdout.strip()):
        raise UsageError(f"{python}: does not run as a Python interpreter")
    return python, proc.stdout.strip()


def activation_dir(python: str) -> Path | None:
    """The interpreter's directory when its ``python3`` is this interpreter (a venv's or conda env's bin/)."""
    directory = Path(python).parent
    sibling = directory / "python3"
    try:
        if sibling.exists() and os.path.samefile(sibling, python):
            return directory
    except OSError:
        return None
    return None


def build_base_env(args: argparse.Namespace, tmpdir: Path, python: str, flags: Iterable[EnvFlag] = ()) -> tuple[_Env, dict[str, str], list[str]]:
    """The environment every child starts from: (env, the variables set, the variables removed)."""
    env = _Env(os.environ)
    removed = [key for key in ALWAYS_REMOVED if key in env]
    if args.clean_env:
        removed += sorted(key for key in env if key.startswith(CLEAN_ENV_PREFIXES))
    for key in removed:
        env.pop(key, None)
    ceilings = [part for part in env.get("GIT_CEILING_DIRECTORIES", "").split(os.pathsep) if part]
    if str(tmpdir) not in ceilings:
        ceilings.insert(0, str(tmpdir))
    changes = {
        "DBUS_SESSION_BUS_ADDRESS": BUS_GUARD,
        "PYTHONUNBUFFERED": "1",
        "TMPDIR": str(tmpdir),
        "GIT_CEILING_DIRECTORIES": os.pathsep.join(ceilings),
    }
    for flag in flags:
        if getattr(args, flag.dest, False):
            changes[flag.variable] = flag.value
    if args.python:
        bindir = activation_dir(python)
        path = env.get("PATH", "")
        if bindir is not None and path.split(os.pathsep)[0] != str(bindir):
            changes["PATH"] = str(bindir) + os.pathsep + path
    env.update(changes)
    shown = dict(changes)
    if "PATH" in shown:
        shown["PATH"] = shown["PATH"].split(os.pathsep)[0] + os.pathsep + "..."
    return env, shown, removed


# ---------------------------------------------------------------------------------------------------------------
# Preflight
# ---------------------------------------------------------------------------------------------------------------

_PROBE = r"""
import importlib.metadata as md, importlib.util, json, re, sys
spec = json.load(sys.stdin)
out = {"requirements": [], "packages": {}, "packaging": True}
try:
    from packaging.requirements import Requirement
except Exception:
    Requirement = None
    out["packaging"] = False
for text in spec["requirements"]:
    item = {"requirement": text, "status": "ok", "have": None}
    name, wanted = None, None
    if Requirement is not None:
        try:
            req = Requirement(text)
        except Exception:
            req = None
        if req is not None:
            if req.marker is not None and not req.marker.evaluate():
                item["status"] = "not-applicable"
                out["requirements"].append(item)
                continue
            name, wanted = req.name, req.specifier
    if name is None:
        match = re.match(r"\s*([A-Za-z0-9][A-Za-z0-9._-]*)", text)
        name = match.group(1) if match else text
    try:
        item["have"] = md.version(name)
    except md.PackageNotFoundError:
        item["status"] = "missing"
    else:
        if wanted is not None and len(wanted) and not wanted.contains(item["have"], prereleases=True):
            item["status"] = "unsatisfied"
    out["requirements"].append(item)
for name in spec["packages"]:
    try:
        found = importlib.util.find_spec(name)
    except Exception as exc:
        out["packages"][name] = {"origin": None, "error": "%s: %s" % (type(exc).__name__, exc)}
        continue
    origin = None
    if found is not None:
        origin = found.origin
        if origin in (None, "namespace") and found.submodule_search_locations:
            origin = list(found.submodule_search_locations)[0]
    out["packages"][name] = {"origin": origin, "error": None}
print(json.dumps(out))
"""


@dataclasses.dataclass
class LaneCheck:
    """The preflight verdict for one lane."""

    lane: str
    refused: str = ""  # non-empty: the lane cannot run (its jobs are UNAVAILABLE)
    notes: list[str] = dataclasses.field(default_factory=list)
    problems: list[dict] = dataclasses.field(default_factory=list)  # requirement entries that are not ok
    install: str = ""


def origin_verdict(name: str, origin: str | None, expected: Path) -> str:
    """'' when ``name`` imports from ``expected`` (this checkout), else why not."""
    if not origin:
        return f"{name} is not importable"
    try:
        Path(origin).resolve().relative_to(expected.resolve())
    except ValueError:
        return f"{name} imports from {origin}, not from this checkout's {expected}"
    return ""


def lane_env(lane: Lane, base_env: _Env) -> tuple[_Env, dict[str, str]]:
    env = _Env(base_env)
    delta: dict[str, str] = dict(lane.env)  # what the workflow's and the job's env: blocks set, as on the runner
    if lane.is_package and lane.pythonpath:
        delta["PYTHONPATH"] = os.pathsep.join(str(path) for path in lane.pythonpath)
    env.update(delta)
    return env, delta


def lane_python_env(env: _Env, python: str, default: str) -> dict[str, str]:
    """PATH with a lane interpreter's activation directory first, when it is not the default interpreter."""
    bindir = activation_dir(python) if python != default else None
    path = env.get("PATH", "")
    if bindir is None or path.split(os.pathsep)[0] == str(bindir):
        return {}
    return {"PATH": str(bindir) + os.pathsep + path}


def preflight(lanes: list[Lane], python: str, base_env: _Env, docs: str = "", lane_python: Mapping[str, str] | None = None) -> dict[str, LaneCheck]:
    """Ask the interpreter what each lane needs: its requirements, and where its packages import from. A lane of
    commands only (a bash step) needs its programs on PATH.

    A requirement that still names a variable only CI knows is ``unchecked``, and one that pins juniper-ci-tools to a
    range that could downgrade or remove this engine is ``pinned`` (_withheld()): both are problems (the lane WARNs),
    neither is asked of the interpreter, and neither is in the install command, which would otherwise install a
    placeholder or downgrade the engine. A range of newer releases only is checked and offered as any requirement is:
    installing it upgrades the engine."""

    def check(lane: Lane) -> LaneCheck:
        verdict = LaneCheck(lane.name)
        python_ = (lane_python or {}).get(lane.name, python)
        if lane.jobs and all(job.kind == "command" for job in lane.jobs):
            programs = _dedupe(job.steps[0].argv[0] for job in lane.jobs)
            missing = [program for program in programs if not _PYTHON_NAME.fullmatch(program) and "/" not in program and not shutil.which(program, path=base_env.get("PATH"))]
            if missing:
                verdict.refused = f"{', '.join(missing)} {'is' if len(missing) == 1 else 'are'} not on PATH"
            return verdict
        reasons = [(text, _withheld(text)) for text in lane.requirements]
        withheld = [{"requirement": text, "status": reason[0], "have": None, "why": reason[1]} for text, reason in reasons if reason is not None]
        checkable = [text for text, reason in reasons if reason is None]
        verdict.problems = list(withheld)
        if not checkable and not lane.packages:
            if withheld:
                verdict.notes.append(f"{len(withheld)} not checked")
            return verdict
        env, _ = lane_env(lane, base_env)
        env.update(lane_python_env(env, python_, python))
        cwd = next((step.cwd for step in lane.jobs[0].steps if _is_pytest(step.argv)), lane.jobs[0].steps[0].cwd)
        payload = json.dumps({"requirements": checkable, "packages": sorted(lane.packages)})
        try:
            proc = subprocess.run([python_, "-c", _PROBE], input=payload, capture_output=True, text=True, env=env, cwd=cwd, check=False, timeout=120)
        except (OSError, subprocess.TimeoutExpired) as exc:
            verdict.notes.append(f"preflight could not run ({exc}); nothing was checked")
            return verdict
        try:
            report = json.loads(proc.stdout)
        except ValueError:
            tail = (proc.stderr.strip().splitlines() or ["no output"])[-1]
            verdict.notes.append(f"preflight could not run ({tail}); nothing was checked")
            return verdict
        for name in sorted(lane.packages):
            entry = report["packages"].get(name) or {}
            why = entry.get("error") or origin_verdict(name, entry.get("origin"), lane.packages[name])
            if why:
                verdict.refused = why + f" -- the lane would test other code (see {docs or 'the repo documentation'})"
                break
        if lane.packages and not verdict.refused:
            verdict.notes.append(", ".join(sorted(lane.packages)) + " from this checkout")
        found = [item for item in report["requirements"] if item["status"] in ("missing", "unsatisfied")]
        verdict.problems = found + withheld
        checked = [item for item in report["requirements"] if item["status"] != "not-applicable"]
        if checked:
            verdict.notes.append(f"{len(checked) - len(found)} of {len(checked)} requirements satisfied")
        if withheld:
            verdict.notes.append(f"{len(withheld)} not checked")
        if not report.get("packaging"):
            verdict.notes.append("versions not compared: packaging is not installed in this interpreter")
        if found:
            verdict.install = shlex.join([python_, "-m", "pip", "install", *(item["requirement"] for item in found)])
        return verdict

    with ThreadPoolExecutor(max_workers=max(1, min(8, len(lanes)))) as pool:
        return {check_.lane: check_ for check_ in pool.map(check, lanes)}


# ---------------------------------------------------------------------------------------------------------------
# Planning
# ---------------------------------------------------------------------------------------------------------------


@dataclasses.dataclass
class Planned:
    """One step, ready to run."""

    label: str
    argv: list[str]
    cwd: Path
    env: _Env
    env_delta: dict[str, str]
    log: Path
    skip: str = ""  # non-empty: not run (a coverage gate with coverage off)
    unavailable: str = ""
    tolerated: tuple[int, ...] = ()  # exit codes other than 0 the workflow accepts from this step


def _slug(text: str) -> str:
    """A log file stem: tests/test_x.py -> test_x; util/check.py verify -> util_check.py_verify."""
    text = text[len("tests/") :] if text.startswith("tests/") else text
    text = text[: -len(".py")] if text.endswith(".py") else text
    return re.sub(r"[^A-Za-z0-9._-]+", "_", text).strip("_") or "job"


def _is_cov_option(arg: str) -> bool:
    return arg == "--cov" or arg.startswith(("--cov=", "--cov-", "--no-cov"))


def resolve_program(argv: list[str], python: str, env: _Env) -> tuple[list[str], str]:
    """The argv with its program made runnable, and why it cannot be when it is missing."""
    program = argv[0]
    if _PYTHON_NAME.fullmatch(program):
        return [python, *argv[1:]], ""
    if program == "pytest":
        return [python, "-m", "pytest", *argv[1:]], ""
    if "/" in program:
        return list(argv), ""
    beside = Path(python).parent / program
    if beside.is_file() and os.access(beside, os.X_OK):
        return [str(beside), *argv[1:]], ""
    found = shutil.which(program, path=env.get("PATH"))
    if found:
        return [found, *argv[1:]], ""
    return list(argv), f"{program} is not installed next to {python} or on PATH"


_COV_FILE_REPORTS = frozenset({"html", "xml", "json", "lcov", "annotate", "markdown", "markdown-append"})  # term:skip-covered is no path
_JUNIT_OPTIONS = ("--junitxml", "--junit-xml")


def _report_path(spec: str, lane_dir: Path) -> str:
    """A ``--cov-report`` value with its file moved into the run directory (``xml:reports/coverage.xml``)."""
    kind, colon, target = spec.partition(":")
    return f"{kind}:{lane_dir / Path(target).name}" if colon and kind in _COV_FILE_REPORTS and target else spec


def pytest_argv(argv: list[str], step: Step, job: Job, coverage: bool, lane_dir: Path, keywords: list[str], passthrough: list[str]) -> list[str]:
    """The workflow's pytest command, adjusted: report paths moved or coverage dropped, narrowing, -k, extras."""
    head, rest = argv[:3], argv[3:]
    out: list[str] = []
    skip_next = False
    for index, token in enumerate(rest):
        if skip_next:
            skip_next = False
            continue
        following = rest[index + 1] if index + 1 < len(rest) else None
        if not coverage and _is_cov_option(token):
            if token in ("--cov", "--cov-report", "--cov-fail-under", "--cov-config", "--cov-context") and following is not None and not following.startswith("-"):
                skip_next = True
            continue
        if token in _JUNIT_OPTIONS and following is not None:
            out += [token, str(lane_dir / Path(following).name)]
            skip_next = True
            continue
        if token.startswith(tuple(f"{option}=" for option in _JUNIT_OPTIONS)):
            option, _, target = token.partition("=")
            token = f"{option}={lane_dir / Path(target).name}"
        if coverage and token == "--cov-report" and following is not None:
            out += [token, _report_path(following, lane_dir)]
            skip_next = True
            continue
        if coverage and token.startswith("--cov-report="):
            token = "--cov-report=" + _report_path(token.split("=", 1)[1], lane_dir)
        if job.targets and not token.startswith("-") and (step.cwd / token).exists():
            continue  # the workflow's own test path: the narrowed targets replace it
        out.append(token)
    if keywords:
        out += ["-k", keywords[0] if len(keywords) == 1 else " or ".join(f"({keyword})" for keyword in keywords)]
    return [*head, *out, *passthrough, *job.targets]


def gate_argv(argv: list[str], lane_dir: Path) -> list[str]:
    out: list[str] = []
    replace_next = False
    for arg in argv:
        if replace_next:
            out.append(str(lane_dir / Path(arg).name))
            replace_next = False
        elif arg == "--coverage-json":
            out.append(arg)
            replace_next = True
        elif arg.startswith("--coverage-json="):
            out.append("--coverage-json=" + str(lane_dir / Path(arg.split("=", 1)[1]).name))
        else:
            out.append(arg)
    return out


@dataclasses.dataclass
class Options:
    keywords: list[str]
    passthrough: list[str]
    no_coverage: bool
    python: str
    run_dir: Path
    lane_python: dict[str, str] = dataclasses.field(default_factory=dict)  # lane -> its own interpreter (RepoSpec.lane_python)


def plan_job(job: Job, lane: Lane, base_env: _Env, opts: Options, suffix: str = "") -> list[Planned]:
    lane_dir = opts.run_dir / job.lane
    env, delta = lane_env(lane, base_env)
    python = opts.lane_python.get(lane.name, opts.python)
    path = lane_python_env(env, python, opts.python)
    if path:
        delta = {**delta, **path}
        env.update(path)
    coverage = job.kind == "pytest" and not (opts.no_coverage or job.targets or opts.keywords)
    if coverage:
        delta = {**delta, "COVERAGE_FILE": str(lane_dir / ".coverage")}
        env["COVERAGE_FILE"] = delta["COVERAGE_FILE"]
    planned: list[Planned] = []
    for number, step in enumerate(job.steps, 1):
        name = f"{number}-{_slug(step.label)}" if job.kind == "pytest" else _slug(job.id)
        log = lane_dir / f"{name}{suffix}.log"
        own = {key: value for key, value in step.env.items() if key not in ("PYTHONPATH", "COVERAGE_FILE")}  # the runner's own win
        step_env = _Env({**env, **own}) if own else env
        step_delta = {**delta, **own}
        if job.kind == "unittest":
            keyword_args = [part for keyword in opts.keywords for part in ("-k", keyword)]
            argv = [python, "-m", "unittest", *job.unittest_options, *keyword_args, *opts.passthrough, *(job.targets or [job.id])]
            planned.append(Planned(step.label, argv, step.cwd, step_env, step_delta, log))
            continue
        argv, missing = resolve_program(step.argv, python, step_env)
        withheld = getattr(step.hints, "withheld", [])
        if missing and (step.hints or withheld):
            told = ["the workflow installs it with: pip install " + " ".join(shlex.quote(hint) for hint in step.hints)] if step.hints else []
            told += [f"not offered: {note}" for note in withheld]  # an unexpanded variable, or a range that could downgrade this engine
            missing += " (" + "; ".join(told) + ")"
        if job.kind == "pytest" and _is_pytest(step.argv):
            argv = pytest_argv(argv, step, job, coverage, lane_dir, opts.keywords, opts.passthrough)
        elif step.coverage_gate:
            if not coverage:
                why = "--no-coverage" if opts.no_coverage else "a partial run (a path, a node id or -k)"
                planned.append(Planned(step.label, argv, step.cwd, step_env, step_delta, log, skip=f"skipped: coverage is off for {why}"))
                continue
            argv = gate_argv(argv, lane_dir)
        planned.append(Planned(step.label, argv, step.cwd, step_env, step_delta, log, unavailable=missing, tolerated=step.tolerated))
    return planned


# ---------------------------------------------------------------------------------------------------------------
# Running
# ---------------------------------------------------------------------------------------------------------------


def _signal_group(pgid: int, sig: int) -> bool:
    """Signal a step's process group. False when there was nothing to signal: the group is gone, or not ours."""
    try:
        os.killpg(pgid, sig)
    except (ProcessLookupError, PermissionError):
        return False
    return True


def _group_alive(pgid: int) -> bool:
    try:
        os.killpg(pgid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def _pump(source: Any, log: Any) -> None:
    """Copy a step's output to the terminal and its log as it arrives (stream mode).

    Stops at end of output, or when either end is closed under it (the step's log is closed once the step has ended,
    and a process the step left behind may still hold the pipe until sweep_group() kills it).
    """
    try:
        for chunk in iter(lambda: source.read1(65536), b""):
            sys.stdout.buffer.write(chunk)
            sys.stdout.flush()
            log.write(chunk)
    except (OSError, ValueError):
        return  # a closed pipe, terminal or log: the step is over, so there is nothing left to copy


def sweep_group(pgid: int) -> bool:
    """Kill what a finished step left in its process group. True when something was left."""
    if not _group_alive(pgid):
        return False
    time.sleep(0.2)  # a grandchild that just exited is a zombie until its new parent reaps it
    if not _group_alive(pgid):
        return False
    _signal_group(pgid, signal.SIGTERM)
    deadline = time.monotonic() + 2.0
    while time.monotonic() < deadline and _group_alive(pgid):
        time.sleep(0.05)
    _signal_group(pgid, signal.SIGKILL)
    return True


_UT_RAN = re.compile(r"^Ran (\d+) tests? in [\d.]+s\s*$", re.M)
_UT_RESULT = re.compile(r"^(OK|FAILED)(?: \(([^)]*)\))?\s*$", re.M)
_UT_PROBLEM = re.compile(r"^(?:FAIL|ERROR): (\S+) \(([^)\s]*)\)", re.M)
_PT_TOTALS = re.compile(r"(\d+) (passed|failed|errors?|skipped|xfailed|xpassed|deselected)\b")
_PT_PROBLEM = re.compile(r"^(?:FAILED|ERROR|SUBFAILED(?:\(.*?\))?) (\S+::\S+|\S+\.py)", re.M)  # SUBFAILED: pytest 9's subTest
_COV_FLOOR = re.compile(r"Required test coverage of (?P<floor>[\d.]+)% not reached\. Total coverage: (?P<total>[\d.]+)%")  # pytest-cov
_COV_REPORT_FLOOR = re.compile(r"Coverage failure: total of (?P<total>[\d.]+) is less than fail-under=(?P<floor>[\d.]+)")  # coverage report


def unittest_counts(text: str) -> tuple[dict[str, int], list[str]]:
    counts: dict[str, int] = {}
    ran = _UT_RAN.findall(text)
    if ran:
        counts["ran"] = int(ran[-1])
    results = _UT_RESULT.findall(text)
    if results:
        for part in (results[-1][1] or "").split(","):
            key, _, value = part.strip().partition("=")
            if value.strip().isdigit():
                counts[key.strip().replace(" ", "_")] = int(value)
    failed: list[str] = []
    for name, where in _UT_PROBLEM.findall(text):
        ident = where if where.endswith("." + name) else f"{where}.{name}"
        if ident not in failed:
            failed.append(ident)
    return counts, failed


def pytest_counts(text: str) -> tuple[dict[str, int], list[str]]:
    counts: dict[str, int] = {}
    for line in reversed(text.splitlines()):
        if re.search(r"\bin [\d.]+s\b", line) and (_PT_TOTALS.search(line) or "no tests ran" in line):
            for number, word in _PT_TOTALS.findall(line):
                key = "errors" if word.startswith("error") else word
                counts[key] = counts.get(key, 0) + int(number)
            break
    return counts, _dedupe(_PT_PROBLEM.findall(text))


def describe_counts(kind: str, counts: dict[str, int]) -> str:
    if kind == "unittest" and "ran" in counts:
        bad = [f"{counts[key]} {word}" for key, word in (("failures", "failed"), ("errors", "errors"), ("unexpected_successes", "unexpected successes")) if counts.get(key)]
        text = f"{counts['ran']} tests"
        if bad:
            text = ", ".join(bad) + f" of {counts['ran']}"
        if counts.get("skipped"):
            text += f", {counts['skipped']} skipped"
        return text
    if kind == "pytest" and counts:
        order = ("passed", "failed", "errors", "skipped", "xfailed", "xpassed", "deselected")
        return ", ".join(f"{counts[key]} {key}" for key in order if counts.get(key))
    return ""


def fmt_duration(seconds: float) -> str:
    if seconds < 60:
        return f"{seconds:.1f}s"
    if seconds < 3600:
        return f"{int(seconds // 60)}m{int(seconds % 60):02d}s"
    return f"{int(seconds // 3600)}h{int(seconds % 3600 // 60):02d}m"


@dataclasses.dataclass
class Result:
    job: Job
    status: str
    detail: str
    duration: float
    steps: list[dict]
    counts: dict[str, int] = dataclasses.field(default_factory=dict)
    failed_tests: list[str] = dataclasses.field(default_factory=list)
    first_pass: "Result | None" = None

    @property
    def name(self) -> str:
        """The job as the user would select it: a suite, a command, a package, or the narrowed selectors."""
        if self.job.targets:
            return ", ".join(self.job.select)
        return self.job.id

    def logs(self) -> list[str]:
        return [step["log"] for step in self.steps if step.get("log") and step.get("status") not in (SKIPPED, None)]

    def to_json(self) -> dict:
        doc = {
            "lane": self.job.lane,
            "id": self.job.id,
            "kind": self.job.kind,
            "select": self.job.select,
            "targets": self.job.targets,
            "reason": self.job.reason,
            "status": self.status,
            "detail": self.detail,
            "duration_s": round(self.duration, 3),
            "counts": self.counts,
            "failed_tests": self.failed_tests,
            "steps": self.steps,
        }
        if self.first_pass is not None:
            doc["first_pass"] = {"status": self.first_pass.status, "detail": self.first_pass.detail, "steps": self.first_pass.steps}
        return doc


class Engine:
    """Runs steps as process groups, tracks them for Ctrl-C, and turns their outcomes into results."""

    def __init__(self, timeout: float | None, fail_fast: bool, filtered: bool) -> None:
        self.timeout = timeout
        self.fail_fast = fail_fast
        self.filtered = filtered
        self.lock = threading.Lock()
        self.running: dict[int, tuple[subprocess.Popen, str, float]] = {}
        self.interrupted = threading.Event()
        self.halted = threading.Event()

    def interrupt(self) -> None:
        self.interrupted.set()
        with self.lock:
            procs = [proc for proc, _, _ in self.running.values()]
        for proc in procs:
            _signal_group(proc.pid, signal.SIGTERM)

        def escalate() -> None:
            for proc in procs:
                if proc.returncode is None:
                    _signal_group(proc.pid, signal.SIGKILL)

        if procs:
            timer = threading.Timer(KILL_GRACE, escalate)
            timer.daemon = True
            timer.start()

    def snapshot(self) -> list[tuple[str, float]]:
        now = time.monotonic()
        with self.lock:
            return sorted(((label, now - started) for _, label, started in self.running.values()), key=lambda item: -item[1])

    def run_step(self, planned: Planned, label: str, stream: bool) -> dict:
        record: dict[str, Any] = {"label": planned.label, "argv": planned.argv, "cwd": str(planned.cwd), "env": planned.env_delta, "log": str(planned.log), "rc": None, "status": None, "detail": "", "duration_s": 0.0, "leftovers": False}
        if planned.skip:
            record.update(status=SKIPPED, detail=planned.skip, log=None)
            return record
        if planned.unavailable:
            record.update(status=UNAVAILABLE, detail=planned.unavailable, log=None)
            return record
        planned.log.parent.mkdir(parents=True, exist_ok=True)
        started = time.monotonic()
        expired = threading.Event()
        done = threading.Event()
        with open(planned.log, "ab") as log:  # O_APPEND: the footer lands after the child's own writes
            header = [f"{LOG_HEADER} job={label} step={planned.label}", f"{LOG_HEADER} cwd={planned.cwd}", f"{LOG_HEADER} argv={shlex.join(planned.argv)}"]
            header += [f"{LOG_HEADER} env {key}={value}" for key, value in planned.env_delta.items()]
            header.append(f"{LOG_HEADER} started={dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')}")
            log.write(("\n".join(header) + "\n").encode())
            log.flush()
            try:
                proc = subprocess.Popen(planned.argv, cwd=planned.cwd, env=planned.env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE if stream else log, stderr=subprocess.STDOUT, start_new_session=True)
            except OSError as exc:
                record.update(status=UNAVAILABLE, detail=f"cannot start {planned.argv[0]}: {exc.strerror or exc}")
                log.write(f"{LOG_HEADER} {record['detail']}\n".encode())
                return record
            with self.lock:
                self.running[proc.pid] = (proc, label, started)
            timer = None
            if self.timeout:

                def kill_if_running() -> None:
                    if not done.is_set():
                        _signal_group(proc.pid, signal.SIGKILL)

                def expire() -> None:
                    expired.set()
                    _signal_group(proc.pid, signal.SIGTERM)
                    escalate = threading.Timer(KILL_GRACE, kill_if_running)
                    escalate.daemon = True
                    escalate.start()

                timer = threading.Timer(self.timeout, expire)
                timer.daemon = True
                timer.start()
            # Stream mode reads the pipe on its own thread. The step ends when its leader exits, not when the pipe
            # closes: a process the step leaves behind would hold the pipe open, and sweep_group() is what ends it.
            pump = None
            if stream and proc.stdout is not None:
                pump = threading.Thread(target=_pump, args=(proc.stdout, log), daemon=True)
                pump.start()
            try:
                rc = proc.wait()
            except KeyboardInterrupt:  # only the main thread sees it: the -j 1 and stream paths
                self.interrupt()
                rc = proc.wait()
            finally:
                if timer is not None:
                    timer.cancel()
                record["leftovers"] = sweep_group(proc.pid)
                done.set()
                if pump is not None:
                    pump.join(timeout=KILL_GRACE)
                with self.lock:
                    self.running.pop(proc.pid, None)
            duration = time.monotonic() - started
            if self.interrupted.is_set() and rc != 0:
                status, detail = NOT_RUN, "interrupted"
            elif expired.is_set():
                status, detail = TIMEOUT, f"timed out after {fmt_duration(self.timeout or 0)}"
            elif rc == 0:
                status, detail = PASSED, ""
            elif rc == NO_TESTS_RC and self.filtered:
                status, detail = NO_TESTS, "no test matched"
            elif rc in planned.tolerated:
                status, detail = PASSED, ("no tests collected: the workflow accepts pytest's exit 5" if rc == NO_TESTS_RC else f"exit {rc}, which the workflow accepts")
            else:
                status, detail = FAIL, f"exit {rc}"
            record.update(rc=rc, status=status, detail=detail, duration_s=round(duration, 3))
            log.write(f"\n{LOG_HEADER} exit={rc} status={status} duration={duration:.2f}s{' leftovers-killed' if record['leftovers'] else ''}\n".encode())
        return record

    def run_job(self, job: Job, planned: list[Planned], stream: bool, rerun: bool = False) -> Result:
        if not rerun and (self.halted.is_set() or self.interrupted.is_set()):
            return Result(job, NOT_RUN, "interrupted" if self.interrupted.is_set() else "not started: an earlier job failed (-x)", 0.0, [])
        started = time.monotonic()
        records: list[dict] = []
        stopped = ""
        for step in planned:
            if stopped:
                records.append({"label": step.label, "argv": step.argv, "cwd": str(step.cwd), "log": None, "rc": None, "status": NOT_RUN, "detail": stopped, "duration_s": 0.0, "leftovers": False})
                continue
            record = self.run_step(step, job.id if job.kind != "pytest" else job.lane, stream)
            records.append(record)
            if record["status"] not in (PASSED, SKIPPED, NO_TESTS):
                stopped = "interrupted" if self.interrupted.is_set() else "an earlier step did not pass"
        result = summarize(job, records, time.monotonic() - started)
        if result.status == PASSED and self.filtered and job.kind == "unittest" and result.counts.get("ran") == 0:
            # Python 3.11's unittest exits 0 when -k matches nothing ("Ran 0 tests"); 3.12 and later exit 5.
            result = dataclasses.replace(result, status=NO_TESTS, detail="no test matched")
        if result.status in (FAIL, TIMEOUT) and self.fail_fast:
            self.halted.set()
        return result


def summarize(job: Job, records: list[dict], duration: float) -> Result:
    ran = [record for record in records if record["status"] not in (SKIPPED, NOT_RUN)]
    statuses = [record["status"] for record in records]
    for status in (FAIL, TIMEOUT, UNAVAILABLE, NOT_RUN, NO_TESTS):
        if status in statuses:
            break
    else:
        status = PASSED
    counts: dict[str, int] = {}
    failed: list[str] = []
    texts = []
    for record in ran:
        if record.get("log"):
            try:
                texts.append(Path(record["log"]).read_text(encoding="utf-8", errors="replace"))
            except OSError:
                texts.append("")
    text = "\n".join(texts)
    if job.kind == "unittest":
        counts, failed = unittest_counts(text)
    elif job.kind == "pytest":
        counts, failed = pytest_counts(text)
    parts = [describe_counts(job.kind, counts)]
    worst = next((record for record in records if record["status"] == status and status != PASSED), None)
    floor = (_COV_FLOOR.search(text) or _COV_REPORT_FLOOR.search(text)) if job.kind == "pytest" else None
    if floor:
        parts.append(f"coverage {floor.group('total')}% is under the {floor.group('floor')}% floor")
    if worst is not None:
        if status in (TIMEOUT, UNAVAILABLE, NOT_RUN, NO_TESTS):
            parts.append(worst["detail"])
        elif worst["label"] == "coverage-gate":
            parts.append("the per-file coverage gate failed")
        elif worst["label"] == "coverage-floor":
            parts.append("" if floor else f"the coverage floor failed ({worst['detail']}; see the log)")
        elif job.kind == "unittest" and "ran" not in counts:
            parts.append(f"{worst['detail']}: no unittest result line, so it died before or while loading (see the log)")
        elif job.kind == "pytest" and not counts:
            parts.append(f"{worst['detail']}: no pytest summary line (see the log)")
        elif job.kind == "command":
            parts.append(worst["detail"])
    if job.kind == "pytest" and status == PASSED:
        gates = [record for record in records if record["label"] in _GATE_LABELS]
        if gates and all(gate["status"] == SKIPPED for gate in gates):
            parts.append("coverage gates off")
        elif gates:
            parts.append("coverage gates passed")
    parts.extend(record["detail"] for record in records if record["status"] == PASSED and record.get("detail"))
    if job.kind == "command" and status == PASSED:
        parts.append("exit 0")
    if any(record.get("leftovers") for record in records):
        parts.append("killed processes it left behind")
    return Result(job, status, "; ".join(part for part in parts if part), duration, records, counts, failed)


# ---------------------------------------------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------------------------------------------


class Output:
    STYLES = {PASSED: "32", FAIL: "1;31", TIMEOUT: "1;31", UNAVAILABLE: "35", NOT_RUN: "2", RERUN_PASSED: "33", NO_TESTS: "33", "dim": "2", "head": "1", "warn": "33", "bad": "31"}

    def __init__(self, color: bool, quiet: bool) -> None:
        self.color = color
        self.quiet = quiet
        self.lock = threading.Lock()
        self.last = time.monotonic()

    def paint(self, text: str, style: str) -> str:
        code = self.STYLES.get(style)
        return f"\033[{code}m{text}\033[0m" if self.color and code else text

    def line(self, text: str = "") -> None:
        with self.lock:
            sys.stdout.write(text + "\n")
            sys.stdout.flush()
            self.last = time.monotonic()

    def error(self, text: str) -> None:
        with self.lock:
            sys.stdout.flush()
            sys.stderr.write(f"run_tests.py: {text}\n")
            sys.stderr.flush()


def tail_lines(path: str | None, count: int) -> list[str]:
    if not path or count <= 0:
        return []
    try:
        lines = Path(path).read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return []
    body = [line for line in lines if not line.startswith(LOG_HEADER)]
    while body and not body[-1].strip():
        body.pop()
    return body[-count:]


class Reporter:
    def __init__(self, out: Output, total: int, width: int, tail: int, stream: bool) -> None:
        self.out = out
        self.total = total
        self.width = width
        self.tail = tail
        self.stream = stream
        self.count = 0

    def result(self, result: Result) -> None:
        self.count += 1
        if result.status == NO_TESTS or (self.out.quiet and result.status in (PASSED, RERUN_PASSED)):
            return  # -k across many suites: the suites it matched nothing in are counted in the summary only
        digits = len(str(self.total))
        status = self.out.paint(f"{result.status:<11}", result.status)
        self.out.line(f"[{self.count:>{digits}}/{self.total}] {status} {result.name:<{self.width}}  {result.detail}  {self.out.paint(fmt_duration(result.duration), 'dim')}")
        if result.status in (FAIL, TIMEOUT) and not self.stream:
            failing = [step for step in result.steps if step.get("status") in (FAIL, TIMEOUT)]
            for step in failing[:1]:
                for text in tail_lines(step.get("log"), self.tail):
                    self.out.line(self.out.paint("      │ ", "dim") + text)
            for step in failing:
                self.out.line(self.out.paint(f"      log: {step['log']}", "dim"))
        elif result.status == UNAVAILABLE:
            for step in result.steps:
                if step.get("status") == UNAVAILABLE:
                    self.out.line(self.out.paint(f"      {step['detail']}", "dim"))


class Heartbeat(threading.Thread):
    """Every minute without output, name the jobs still running."""

    def __init__(self, engine: Engine, out: Output) -> None:
        super().__init__(daemon=True)
        self.engine = engine
        self.out = out
        self.done = threading.Event()

    def run(self) -> None:
        while not self.done.wait(HEARTBEAT / 4):
            if time.monotonic() - self.out.last < HEARTBEAT:
                continue
            running = self.engine.snapshot()
            if running:
                shown = ", ".join(f"{label} {fmt_duration(age)}" for label, age in running[:4])
                more = f" and {len(running) - 4} more" if len(running) > 4 else ""
                self.out.line(self.out.paint(f"      ... still running ({len(running)}): {shown}{more}", "dim"))


def _display_path(path: Path, checkout: Path) -> str:
    try:
        return path.relative_to(checkout).as_posix() or "."
    except ValueError:
        return str(path)


# ---------------------------------------------------------------------------------------------------------------
# The command line
# ---------------------------------------------------------------------------------------------------------------


def _jobs_value(text: str) -> int:
    if text == "auto":
        return max(1, min(8, (os.cpu_count() or 2) // 2))
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"not a number or 'auto': {text!r}") from None
    if value < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return value


def _nonnegative(text: str) -> float:
    try:
        value = float(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"not a number: {text!r}") from None
    if value < 0:
        raise argparse.ArgumentTypeError("must be 0 or more")
    return value


def build_parser(spec: RepoSpec) -> argparse.ArgumentParser:
    """The command line: the engine's options, the spec's flags, and the spec's --help text."""
    parser = argparse.ArgumentParser(prog="run_tests.py", usage="python3 util/run_tests.py [options] [SELECTOR ...] [-- RUNNER-ARGS ...]", description=spec.description or None, epilog=spec.epilog or None, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("selectors", nargs="*", metavar="SELECTOR", help="what to run (below); default: all")
    what = parser.add_argument_group("choosing")
    what.add_argument("-k", dest="keywords", action="append", default=[], metavar="EXPR", help="run only tests whose name matches EXPR (pytest -k / unittest -k; repeatable: any match). Turns a lane's coverage gates off")
    what.add_argument("--changed", action="store_true", help="add what a change touches: each gating lane whose path filter (without one: whose workflow, installed package, pyproject.toml or directory) a changed file is in, else the test files that name a changed file; the unittest suites that name one, and the commands that run one. A heuristic: CI runs every lane on every pull request")
    what.add_argument("--base", default=DEFAULT_BASE, metavar="REF", help=f"what --changed compares against, through the merge base (default {DEFAULT_BASE})")
    what.add_argument("--failed", "--lf", dest="failed", action="store_true", help="add the jobs that failed or timed out in the last recorded run of this checkout")
    what.add_argument("-l", "--list", action="store_true", help="list what the selectors select, by lane, and exit")
    run = parser.add_argument_group("running")
    run.add_argument("-j", "--jobs", type=_jobs_value, default="auto", metavar="N", help="jobs to run at once, or 'auto' (half the CPUs, at most 8; the default). 1 runs them in CI's order")
    run.add_argument("-x", "--fail-fast", action="store_true", help="start nothing new after the first failure, as CI's bash -e does")
    run.add_argument("--timeout", type=_nonnegative, default=DEFAULT_TIMEOUT, metavar="SECONDS", help=f"per step; the step's process group is killed when it expires (default {DEFAULT_TIMEOUT:.0f}; 0: none)")
    run.add_argument("--no-rerun", action="store_true", help="with -j above 1, do not re-run a failed job alone")
    run.add_argument("--no-coverage", action="store_true", help="run pytest without coverage and skip the coverage gates")
    run.add_argument("--python", metavar="PATH", help="the interpreter for every command (default: the one running this script). Its directory goes first on PATH when its python3 is this interpreter (a venv's or conda env's bin/)")
    run.add_argument("-n", "--dry-run", action="store_true", help="print the environment, the preflight and every command; run and write nothing")
    env = parser.add_argument_group("environment")
    env.add_argument("--clean-env", action="store_true", help="also remove CLAUDE*, JUNIPER_* and WTC_* variables from the children, as on a CI runner")
    for flag in spec.flags:
        env.add_argument(flag.option, dest=flag.dest, action="store_true", help=f"set {flag.variable}={flag.value}: {flag.help}")
    env.add_argument("--tmpdir", metavar="DIR", help="the children's TMPDIR (default: the inherited one, else the primary checkout's tmp/; never the system temp directory)")
    show = parser.add_argument_group("output")
    show.add_argument("-s", "--stream", action="store_true", help="show each step's output live (implies -j 1; the default when one job is selected)")
    show.add_argument("-q", "--quiet", action="store_true", help="print only failures and the summary")
    show.add_argument("--tail", type=int, default=DEFAULT_TAIL, metavar="N", help=f"lines of a failing step's output to print (default {DEFAULT_TAIL}; 0: none)")
    show.add_argument("--color", choices=("auto", "always", "never"), default="auto", help="colour the status words (default auto: a terminal, without NO_COLOR)")
    show.add_argument("--log-dir", metavar="DIR", help="where run directories go (default: the primary checkout's tmp/run-tests/<checkout name>)")
    show.add_argument("--checkout", metavar="DIR", help="the checkout to test (default: the one holding this script)")
    return parser


def is_project_checkout(checkout: Path, spec: RepoSpec) -> bool:
    """Is ``checkout`` a checkout of the spec's repo: a workflow its marker matches, and (unless the spec says the repo
    has none) a pyproject.toml whose project it is?"""
    if not any((checkout / WORKFLOWS).glob(spec.marker)):
        return False
    if not spec.pyproject:
        return True
    try:
        data = tomllib.loads((checkout / "pyproject.toml").read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError):
        return False
    return (data.get("project") or {}).get("name") == spec.project


def _raise_interrupt(signum: int, frame: object) -> None:
    """SIGTERM ends a run the way Ctrl-C does: every running step's group is killed and the summary written."""
    raise KeyboardInterrupt


def split_passthrough(argv: list[str]) -> tuple[list[str], list[str]]:
    if "--" in argv:
        index = argv.index("--")
        return argv[:index], argv[index + 1 :]
    return argv, []


def _color(choice: str) -> bool:
    if choice == "always":
        return True
    if choice == "never":
        return False
    return sys.stdout.isatty() and not os.environ.get("NO_COLOR") and os.environ.get("TERM") != "dumb"


def print_list(jobs: list[Job], lanes: dict[str, Lane], out: Output, checkout: Path, spec: RepoSpec) -> None:
    by_lane: dict[str, list[Job]] = {}
    for job in jobs:
        by_lane.setdefault(job.lane, []).append(job)
    for name, lane_jobs in by_lane.items():
        lane = lanes[name]
        noun = "job" if len(lane_jobs) == 1 else "jobs"
        flag = out.paint(f"  optional: runs only when named ({lane.why})", "warn") if lane.optional else ""
        out.line(out.paint(f"{name}", "head") + f"  {len(lane_jobs)} {noun}  ({lane.source}){flag}")
        for job in lane_jobs:
            extra = ("  only: " + ", ".join(job.targets)) if job.targets else ""
            extra += f"  ({job.reason})" if job.reason else ""
            if job.kind == "pytest":
                if extra:
                    out.line(f"  {extra.strip()}")
                for step in job.steps:
                    env_text = "".join(f"{key}={shlex.quote(value)} " for key, value in step.env.items())
                    rule = f"; exit {', '.join(str(code) for code in step.tolerated)} passes" if step.tolerated else ""
                    out.line(f"  $ {env_text}{shlex.join(step.argv)}" + out.paint(f"   (in {_display_path(step.cwd, checkout)}{rule})", "dim"))
                if lane.left_out:
                    out.line(out.paint("  left out, running no test: " + "; ".join(lane.left_out), "dim"))
            else:
                out.line(f"  {job.id}{extra}" + (out.paint(f"   ({job.origin})", "dim") if job.origin and not extra else ""))
    shown = "; ".join(f"{group} = {' '.join(group_lanes(group, lanes)) or 'none'}" for group in spec.groups)
    out.line(out.paint(f"groups: {shown}", "dim"))


def write_summary(path: Path, doc: dict) -> None:
    temporary = path.with_name(f".{path.name}.{os.getpid()}")
    temporary.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    os.replace(temporary, path)


def point_latest(log_root: Path, run_dir: Path) -> bool:
    """Point ``<log_root>/latest`` at the run directory. False when the filesystem refuses (no symlinks there): only
    the convenience link is missing, and --failed reads the newest summary.json, never the link."""
    link = log_root / "latest"
    temporary = log_root / f".latest-{os.getpid()}"
    try:
        if temporary.is_symlink() or temporary.exists():
            temporary.unlink()
        os.symlink(run_dir.name, temporary)
        os.replace(temporary, link)
    except OSError:
        return False
    return True


def make_run_dir(log_root: Path) -> Path:
    log_root.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    for number in range(1, 1000):
        candidate = log_root / (stamp if number == 1 else f"{stamp}-{number}")
        try:
            candidate.mkdir()
            return candidate
        except FileExistsError:
            continue
    raise UsageError(f"cannot create a run directory under {log_root}")


def summary_lines(results: list[Result], lanes: dict[str, Lane], paint: Callable[[str, str], str], verdict: str, wall: float, workers: int, run_dir: Path | None, changed: bool) -> list[str]:
    lines = ["", paint("Summary", "head")]
    by_lane: dict[str, list[Result]] = {}
    for result in sorted(results, key=lambda item: item.job.order):
        by_lane.setdefault(result.job.lane, []).append(result)
    width = max((len(name) for name in by_lane), default=8)
    for name, lane_results in by_lane.items():
        statuses = Counter(result.status for result in lane_results)
        parts = ", ".join(f"{statuses[status]} {STATUS_WORDS[status]}" for status in STATUS_ORDER if statuses[status])
        totals: Counter = Counter()
        for result in lane_results:
            totals.update(result.counts)
        kind = lane_results[0].job.kind
        tests = ""
        if kind == "unittest" or totals.get("ran"):
            tests = f"{totals.get('ran', 0)} tests" + (f", {totals['skipped']} skipped" if totals.get("skipped") else "")
        elif kind == "pytest":
            tests = describe_counts("pytest", dict(totals))
        noun = "job " if len(lane_results) == 1 else "jobs"
        lines.append(f"  {name:<{width}}  {len(lane_results):>4} {noun}  {parts}" + (paint(f"   ({tests})", "dim") if tests else ""))
    problems = [result for result in sorted(results, key=lambda item: item.job.order) if result.status in (FAIL, TIMEOUT, UNAVAILABLE)]
    if problems:
        lines += ["", paint("Problems", "head")]
        for result in problems:
            lines.append(f"  {paint(f'{result.status:<11}', result.status)} {result.name}  {result.detail}")
            for test in result.failed_tests[:10]:
                lines.append(f"      {test}")
            if len(result.failed_tests) > 10:
                lines.append(f"      ... and {len(result.failed_tests) - 10} more")
            for log in [step["log"] for step in result.steps if step.get("status") in (FAIL, TIMEOUT) and step.get("log")]:
                lines.append(paint(f"      log: {log}", "dim"))
            for step in result.steps:
                if step.get("status") == UNAVAILABLE and not result.detail.endswith(step["detail"]):
                    lines.append(paint(f"      {step['detail']}", "dim"))
    reruns = [result for result in results if result.status == RERUN_PASSED]
    if reruns:
        lines += ["", paint("Passed only when re-run alone", "head") + " (each failed alongside other jobs; CI runs one at a time -- interference or a flaky test)"]
        for result in sorted(reruns, key=lambda item: item.job.order):
            first = result.first_pass.detail if result.first_pass else ""
            lines.append(f"  {paint(f'{RERUN_PASSED:<11}', RERUN_PASSED)} {result.name}  first pass: {first}")
    not_run = [result for result in results if result.status == NOT_RUN]
    if not_run:
        lines.append(paint(f"  {len(not_run)} job(s) not run: {not_run[0].detail}", "dim"))
    lines += ["", f"{len(results)} jobs in {fmt_duration(wall)} (-j {workers}): {verdict}"]
    if any(result.status in (FAIL, TIMEOUT) for result in results):
        lines.append(paint("Run the failures again: python3 util/run_tests.py --failed", "dim"))
    if changed:
        lines.append(paint("--changed chose the lanes by the files they install and test, and the suites, commands and test files by what they name; CI runs every lane on every pull request. Run all before trusting green.", "dim"))
    if run_dir is not None:
        lines.append(f"Logs: {run_dir}")
    return lines


def exit_code(results: list[Result], interrupted: bool, keywords: bool = True) -> tuple[int, str]:
    """The exit code and the verdict. ``keywords``: whether -k was given, which a run that ran nothing names as the
    cause; without it, the selection (a path or node id) matched no test."""
    statuses = Counter(result.status for result in results)
    if interrupted:
        return EXIT_INTERRUPTED, "INTERRUPTED"
    bad = statuses[FAIL] + statuses[TIMEOUT]
    if bad:
        return EXIT_FAILED, f"FAILED ({bad} of {len(results)})"
    if statuses[UNAVAILABLE]:
        return EXIT_UNAVAILABLE, f"INCOMPLETE ({statuses[UNAVAILABLE]} unavailable)"
    if results and statuses[NO_TESTS] == len(results):
        return EXIT_NOTHING_RAN, "NO TESTS RAN (-k matched nothing)" if keywords else "NO TESTS RAN (no test matched the selection)"
    if statuses[RERUN_PASSED]:
        return EXIT_OK, f"PASSED ({statuses[RERUN_PASSED]} only on a re-run alone)"
    return EXIT_OK, "PASSED"


def main(spec: RepoSpec, argv: list[str] | None = None) -> int:
    """Run the selected tests of the spec's repo: ``raise SystemExit(rt.main(SPEC))`` in its ``util/run_tests.py``."""
    raw = list(sys.argv[1:] if argv is None else argv)
    own, passthrough = split_passthrough(raw)
    parser = build_parser(spec)
    args = parser.parse_args(own)
    if args.stream and args.quiet:
        parser.error("--stream and --quiet do not go together")
    out = Output(_color(args.color), args.quiet)
    try:
        return _main(args, passthrough, out, spec, raw)
    except UsageError as exc:
        out.error(str(exc))
        return EXIT_USAGE


def _main(args: argparse.Namespace, passthrough: list[str], out: Output, spec: RepoSpec, raw: list[str]) -> int:
    if os.name != "posix":
        raise UsageError("POSIX only: every step runs in its own process group")
    checkout = Path(args.checkout).expanduser().resolve() if args.checkout else Path(spec.script).resolve().parents[1]
    if not is_project_checkout(checkout, spec):
        needs = (WORKFLOWS / spec.marker).as_posix() + (f" and a pyproject.toml whose project is {spec.project}" if spec.pyproject else "")
        raise UsageError(f"{checkout} is not a {spec.project} checkout: it needs {needs} (--checkout)")
    lanes = discover(checkout, spec)
    primary = primary_checkout(checkout)
    log_root = Path(args.log_dir).expanduser().absolute() if args.log_dir else primary / "tmp" / "run-tests" / checkout.name
    if under_system_temp(log_root):
        raise UsageError(f"--log-dir {log_root}: under the system temp directory, which no Juniper tool may use")

    picker = Picker(lanes)
    selectors = list(args.selectors) or ([] if (args.changed or args.failed) else [GROUP_ALL])
    cwd = Path.cwd()
    for token in selectors:
        resolve_selector(token, lanes, checkout, cwd, picker, spec)
    notes: list[str] = []
    if args.changed:
        names, merge_base = changed_files(checkout, args.base)
        picks = jobs_for_changes(names, lanes, checkout)
        for job, reason, target, token in picks:
            if target is None:
                picker.whole(job, reason)
            else:
                picker.narrow(job, target, token, reason)
        notes.append(f"--changed: {len(names)} file(s) differ from {args.base} (merge base {merge_base[:10]}); {len({(job.lane, job.id) for job, _, _, _ in picks})} job(s) touch them")
    if args.failed:
        found = last_summary(log_root)
        if found is None:
            raise UsageError(f"--failed: no recorded run under {log_root}")
        last_dir, summary = found
        failed = [job for job in summary.get("jobs") or [] if job.get("status") in (FAIL, TIMEOUT)]
        for entry in failed:
            for token in entry.get("select") or []:
                before = set(picker.chosen)
                try:
                    resolve_selector(token, lanes, checkout, checkout, picker, spec)
                except UsageError as exc:
                    notes.append(f"--failed: skipped {token!r} ({exc})")
                    continue
                for key in set(picker.chosen) - before:
                    picker.chosen[key].reason = picker.chosen[key].reason or f"failed in {last_dir.name}"
        notes.append(f"--failed: {len(failed)} job(s) failed in {last_dir.name}")
    jobs = picker.jobs()
    if args.keywords:
        dropped = [job for job in jobs if job.kind == "command"]
        if dropped:
            jobs = [job for job in jobs if job.kind != "command"]
            notes.append(f"-k selects tests by name: skipping {len(dropped)} command job(s) that have none ({', '.join(job.id for job in dropped)})")
    if passthrough and {"unittest", "pytest"} <= {job.kind for job in jobs}:
        raise UsageError("arguments after -- go to one runner: select only unittest suites or only lanes that run pytest")

    if args.list:
        for note in notes:
            out.line(out.paint(note, "dim"))
        print_list(jobs, lanes, out, checkout, spec)
        return EXIT_OK
    if not jobs:
        for note in notes:
            out.line(note)
        out.line("Nothing selected.")
        return EXIT_OK

    python, version = resolve_python(args.python)
    tmpdir, tmp_note = choose_tmpdir(args.tmpdir, primary, create=not args.dry_run)
    base_env, env_set, env_removed = build_base_env(args, tmpdir, python, spec.flags)
    stream = args.stream or (len(jobs) == 1 and not args.quiet)
    workers = 1 if stream else min(args.jobs, len(jobs))
    timeout = args.timeout or None
    run_dir = make_run_dir(log_root) if not args.dry_run else log_root / "<UTC stamp>"
    selected_lanes = [lanes[name] for name in dict.fromkeys(job.lane for job in jobs)]
    lane_python, lane_versions = resolve_lane_python(spec, selected_lanes, primary, args.python, python, notes)
    opts = Options(args.keywords, passthrough, args.no_coverage, python, run_dir, lane_python)
    checks = preflight(selected_lanes, python, base_env, spec.docs, lane_python)
    git = git_state(checkout)
    lane_counts = Counter(job.lane for job in jobs)
    out.line(out.paint(f"{spec.project} tests", "head") + f": {len(jobs)} job(s) -- " + ", ".join(f"{name} {count}" for name, count in lane_counts.items()))
    where = f"  ({git.get('branch')} @ {str(git.get('head'))[:10]}, {git.get('uncommitted')} uncommitted)" if git else ""
    out.line(f"  checkout  {checkout}{where}")
    out.line(f"  python    {version}  {python}")
    for name, executable in lane_python.items():
        out.line(f"  python    {lane_versions[name]}  {executable}  (the {name} lane)")
    out.line(f"  TMPDIR    {tmpdir}" + (out.paint(f"  ({tmp_note})", "warn") if tmp_note else ""))
    changes = ", ".join(f"{key}={value}" for key, value in env_set.items() if key not in ("TMPDIR", "GIT_CEILING_DIRECTORIES"))
    out.line(f"  env       set {changes}; removed {', '.join(env_removed) or 'nothing'}")
    mode = f"-j {workers}, timeout {fmt_duration(timeout) if timeout else 'none'} per step, " + ("stop at the first failure" if args.fail_fast else "past failures")
    if workers > 1 and not args.no_rerun:
        mode += ", failures re-run alone"
    out.line(f"  mode      {mode}")
    out.line(f"  logs      {run_dir}" + (out.paint("  (dry run: nothing is written)", "dim") if args.dry_run else ""))
    for note in notes:
        out.line(out.paint(f"  {note}", "dim"))
    out.line(out.paint("Preflight", "head"))
    for lane in selected_lanes:
        check = checks[lane.name]
        if check.refused:
            out.line(f"  {out.paint('REFUSED', 'bad')}  {lane.name}: {check.refused}")
            continue
        word = out.paint("WARN   ", "warn") if check.problems else out.paint("ok     ", PASSED)
        out.line(f"  {word}  {lane.name}" + (": " + "; ".join(check.notes) if check.notes else ""))
        for item in check.problems:
            have = f" (have {item['have']})" if item.get("have") else ""
            why = f" -- {item['why']}" if item.get("why") else ""
            out.line(f"           {item['status']}: {item['requirement']}{have}{why}")
        if check.install:
            out.line(out.paint(f"           install: {check.install}", "dim"))

    plans = {(job.lane, job.id): plan_job(job, lanes[job.lane], base_env, opts) for job in jobs}
    if args.dry_run:
        out.line(out.paint("Plan", "head"))
        for job in jobs:
            out.line(f"  [{job.lane}] {job.id}" + (f"  ({job.reason})" if job.reason else "") + (out.paint("  REFUSED by the preflight", "bad") if checks[job.lane].refused else ""))
            for step in plans[(job.lane, job.id)]:
                if step.skip:
                    out.line(out.paint(f"      {step.label}: {step.skip}", "dim"))
                    continue
                env_text = " ".join(f"{key}={shlex.quote(value)}" for key, value in step.env_delta.items())
                out.line(f"      $ (cd {shlex.quote(_display_path(step.cwd, checkout))} && {env_text + ' ' if env_text else ''}{shlex.join(step.argv)})")
                if step.unavailable:
                    out.line(out.paint(f"        UNAVAILABLE: {step.unavailable}", "bad"))
        return EXIT_OK

    filtered = bool(args.keywords) or any(job.targets for job in jobs)
    engine = Engine(timeout, args.fail_fast, filtered)
    width = min(64, max(len(job.id) + (len(", ".join(job.targets)) + 3 if job.targets and job.kind == "unittest" else 0) for job in jobs))
    reporter = Reporter(out, len(jobs), width, args.tail, stream)
    previous = last_summary(log_root)
    durations: dict[tuple[str, str], float] = {}
    if previous is not None:
        for entry in previous[1].get("jobs") or []:
            durations[(entry.get("lane"), entry.get("id"))] = float(entry.get("duration_s") or 0)
    default_cost = {"pytest": 60.0, "unittest": 10.0, "command": 1.0}
    schedule = sorted(jobs, key=lambda job: (-durations.get((job.lane, job.id), default_cost[job.kind]), job.order)) if workers > 1 else jobs
    out.line(out.paint("Running", "head") + f" {len(jobs)} job(s)")
    started = time.monotonic()
    started_utc = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    results: dict[tuple[str, str], Result] = {}

    def refused(job: Job) -> Result:
        return Result(job, UNAVAILABLE, checks[job.lane].refused, 0.0, [])

    def record(result: Result) -> None:
        results[(result.job.lane, result.job.id)] = result
        reporter.result(result)

    previous_handler = signal.signal(signal.SIGTERM, _raise_interrupt)
    heartbeat = Heartbeat(engine, out) if not stream else None
    if heartbeat is not None:
        heartbeat.start()
    try:
        if workers == 1:
            for job in schedule:
                if engine.interrupted.is_set():
                    break
                record(refused(job) if checks[job.lane].refused else engine.run_job(job, plans[(job.lane, job.id)], stream))
        else:
            with ThreadPoolExecutor(max_workers=workers) as pool:
                futures = {}
                for job in schedule:
                    if checks[job.lane].refused:
                        record(refused(job))
                    else:
                        futures[pool.submit(engine.run_job, job, plans[(job.lane, job.id)], False)] = job
                collected: set = set()

                def collect(future: Any) -> None:
                    collected.add(future)
                    try:
                        record(future.result())
                    except Exception as exc:  # noqa: BLE001 -- one job's internal error must not lose the run's summary
                        record(Result(futures[future], FAIL, f"run_tests.py internal error: {type(exc).__name__}: {exc}", 0.0, []))

                try:
                    for future in as_completed(futures):
                        collect(future)
                except KeyboardInterrupt:
                    engine.interrupt()
                    for future in futures:
                        future.cancel()
                    for future in futures:
                        if future not in collected and not future.cancelled():
                            collect(future)
            failures = [results[(job.lane, job.id)] for job in jobs if (job.lane, job.id) in results and results[(job.lane, job.id)].status in (FAIL, TIMEOUT)]
            if failures and not args.no_rerun and not engine.interrupted.is_set() and not engine.halted.is_set():
                out.line(out.paint("Re-running", "head") + f" {len(failures)} failed job(s) alone, one at a time")
                reporter.total += len(failures)
                for first in failures:
                    if engine.interrupted.is_set():
                        break
                    job = first.job
                    again = engine.run_job(job, plan_job(job, lanes[job.lane], base_env, opts, suffix=".rerun"), False, rerun=True)
                    if again.status == PASSED:
                        again = dataclasses.replace(again, status=RERUN_PASSED, detail=f"passed alone ({again.detail})" if again.detail else "passed alone")
                    again.first_pass = first
                    record(again)
    except KeyboardInterrupt:
        engine.interrupt()
    finally:
        signal.signal(signal.SIGTERM, previous_handler)
        if heartbeat is not None:
            heartbeat.done.set()
    interrupted = engine.interrupted.is_set()
    for job in jobs:
        results.setdefault((job.lane, job.id), Result(job, NOT_RUN, "interrupted" if interrupted else "not started", 0.0, []))
    ordered = [results[(job.lane, job.id)] for job in jobs]
    wall = time.monotonic() - started
    code, verdict = exit_code(ordered, interrupted, bool(args.keywords))
    plain = summary_lines(ordered, lanes, lambda text, style: text, verdict, wall, workers, run_dir, args.changed)
    painted = summary_lines(ordered, lanes, out.paint, out.paint(verdict, PASSED if code == EXIT_OK else FAIL), wall, workers, run_dir, args.changed)
    for text in painted:
        out.line(text)
    doc = {
        "schema": SCHEMA,
        "tool": "util/run_tests.py",
        "engine": {"module": ENGINE_MODULE, "version": ENGINE_VERSION},
        "started_utc": started_utc,
        "duration_s": round(wall, 3),
        "exit_code": code,
        "verdict": verdict,
        "interrupted": interrupted,
        "checkout": str(checkout),
        "git": git,
        "python": {"executable": python, "version": version},
        "lane_python": {name: {"executable": executable, "version": lane_versions[name]} for name, executable in lane_python.items()},
        "argv": raw,
        "selectors": selectors,
        "keywords": args.keywords,
        "passthrough": passthrough,
        "options": {"jobs": workers, "timeout_s": timeout, "fail_fast": args.fail_fast, "rerun": not args.no_rerun, "coverage": not args.no_coverage, "changed": args.changed, "base": args.base if args.changed else None, "failed": args.failed, "clean_env": args.clean_env, **{flag.dest: getattr(args, flag.dest) for flag in spec.flags}},
        "env": {"set": env_set, "removed": env_removed},
        "preflight": {name: dataclasses.asdict(check) for name, check in checks.items()},
        "jobs": [result.to_json() for result in ordered],
    }
    write_summary(run_dir / "summary.json", doc)
    (run_dir / "summary.txt").write_text("\n".join(plain).lstrip("\n") + "\n", encoding="utf-8")
    point_latest(log_root, run_dir)
    return code

#!/usr/bin/env python3
"""Fix pass 12's equivalence check: the port checker and the round-2 probes differ from their landed bytes only where CodeQL asked, and read_regular() answers every case as it did.

Project: juniper-ml
Sub-Project: ad-hoc tooling (publish artifact identity)
Author: Paul Calnon
Created: 2026-11-29
Status: ad-hoc -- one-off (plan v1.15.19: fix pass 12, CodeQL alerts 1145 and 1144)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (policy of 2026-08-25)
Related: util/ad-hoc/2026-11-23_publish_port_template_identity.py (the checker; alert 1145, in read_regular());
         util/ad-hoc/2026-11-23_publish_sweep_r2_review_probes.py (the round-2 probes; alert 1144, in suite());
         notes/JUNIPER_2026-10-04_JUNIPER-ECOSYSTEM_CONSOLIDATED-DEVELOPMENT-PLAN.md (v1.15.19 records this run)

Why
---
Every port was checked with the checker's fix-pass-11 bytes (sha256 a452db3d..., landed at juniper-ml 26915cbb), and
the sweep's record says any later change to it is a new pass. Fix pass 12 changes one statement in each of two files to
clear two CodeQL alerts. This shows, rather than says, that nothing else changed and that what the changed function
returns or raises did not change:

1. Statement diff. Both versions of each file are parsed and their statements compared body by body, descending into
   a compound statement whose other fields are equal. The differences allowed are exactly the expected ones: each
   module docstring (each header gains a ``Changed:`` line); in the checker, read_regular()'s docstring and one
   inserted ``raw = b''``; in the probes, suite()'s ``text = saved.setdefault(...)`` turned into the bare call, the
   call itself unchanged. Anything else fails. For suite(), every read of the name ``text`` must sit inside the
   ``for`` loop whose target binds it, so no read could have seen the binding that went.
2. Differential run. read_regular() of each checker version runs on the same cases: regular files under, at and over
   the bound; an empty file; a symlink to a regular file; a dangling symlink; a directory; a FIFO; a socket; a
   character device; a missing path; a file with no permissions; and an fstat that reports a FIFO where lstat found a
   regular file (the swap the function refuses). Each outcome, the bytes returned or the exception's type and words,
   must be equal between the two.

    PYTHON=<an interpreter with PyYAML> "$PYTHON" -I util/ad-hoc/2026-11-29_checker_fix_pass_12_equivalence.py [--old-ref 26915cbb]

The old bytes are read with ``git show <old-ref>:<path>`` in this checkout; the new ones are the working tree's. The
cases are built in a new directory, tmp/fix-pass-12-equivalence/<UTC stamp>-<random>/, under this checkout's root, which also
keeps the copies of both checker versions that are imported. Once its cases have run, or its build has stopped part
way, the run's FIFO, socket and dangling symlink are removed and its unreadable file is made readable again (mode
0600); nothing else is deleted. The run directory then holds regular files, one empty directory and one symlink to a
regular file beside it, which a copy that follows links or one that keeps them both take. ``--new-dir DIR`` reads the
new bytes from DIR/<file name> instead, so a mutated copy can show that the check fails.

Exit status: 0 when both checks pass; 1 when either fails (each difference is printed); 2 on a usage error.
"""

from __future__ import annotations

import argparse
import ast
import difflib
import hashlib
import importlib.util
import os
import socket
import stat
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CHECKER = "util/ad-hoc/2026-11-23_publish_port_template_identity.py"
PROBES = "util/ad-hoc/2026-11-23_publish_sweep_r2_review_probes.py"
#: The bound every differential case is read under.
LIMIT = 64
#: The statement lists of a compound statement, compared one by one; every other field is compared whole.
STMT_LISTS = ("body", "orelse", "handlers", "finalbody")
EXPECTED = {
    CHECKER: {("", "docstring"), ("/read_regular", "docstring"), ("/read_regular", "inserted Assign: raw = b'' (after: kind = file_kind(os.lstat(path).st_mode))")},
    PROBES: {("", "docstring"), ("/suite/For/For", "replaced Assign: text = saved.setdefault(rel, path.read_text(encoding='utf-8')) with Expr: saved.setdefault(rel, path.read_text(encoding='utf-8'))")},
}


def is_docstring(node: ast.AST) -> bool:
    """Whether NODE is a statement that is a string constant alone (a docstring, where it stands first)."""
    return isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str)


def shell(node: ast.AST) -> str:
    """NODE's fields as text, its statement lists left out."""
    fields = []
    for name in node._fields:
        if name in STMT_LISTS:
            continue
        value = getattr(node, name)
        if isinstance(value, ast.AST):
            fields.append(f"{name}={ast.dump(value)}")
        elif isinstance(value, list):
            fields.append(f"{name}=[{', '.join(ast.dump(v) if isinstance(v, ast.AST) else repr(v) for v in value)}]")
        else:
            fields.append(f"{name}={value!r}")
    return f"{type(node).__name__}({', '.join(fields)})"


def pair_diff(old: ast.AST, new: ast.AST, where: str, out: list) -> None:
    """Record how OLD and NEW, two statements in the same place, differ; descend when only their statements do."""
    if is_docstring(old) and is_docstring(new):
        same_first = old.value.value.splitlines()[:1] == new.value.value.splitlines()[:1]  # a module's first line is its --help description
        out.append((where, "docstring" if same_first else "docstring, first line changed", old.lineno, new.lineno))
        return
    if type(old) is type(new) and hasattr(old, "body") and shell(old) == shell(new):
        label = getattr(old, "name", None) or type(old).__name__
        for name in STMT_LISTS:
            if hasattr(old, name):
                body_diff(getattr(old, name), getattr(new, name), f"{where}/{label}" + ("" if name == "body" else f"[{name}]"), out)
        return
    out.append((where, f"replaced {type(old).__name__}: {ast.unparse(old).splitlines()[0][:80]} with {type(new).__name__}: {ast.unparse(new).splitlines()[0][:80]}", old.lineno, new.lineno))


def body_diff(old: list, new: list, where: str, out: list) -> None:
    """Record every statement that differs between the statement lists OLD and NEW."""
    matcher = difflib.SequenceMatcher(None, [ast.dump(s) for s in old], [ast.dump(s) for s in new], autojunk=False)
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            continue
        if tag == "replace" and i2 - i1 == j2 - j1:
            for one, other in zip(old[i1:i2], new[j1:j2], strict=True):
                pair_diff(one, other, where, out)
            continue
        for one in old[i1:i2]:
            out.append((where, f"deleted {type(one).__name__}: {ast.unparse(one)[:80]}", one.lineno, 0))
        for index in range(j1, j2):
            other = new[index]
            after = ast.unparse(new[index - 1])[:80] if index else "nothing: it is first"
            out.append((where, f"inserted {type(other).__name__}: {ast.unparse(other)[:80]} (after: {after})", 0, other.lineno))


def function(tree: ast.Module, name: str) -> "ast.FunctionDef | None":
    """The module-level function NAME in TREE, or None."""
    return next((node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == name), None)


def text_reads_bound_by_loop(fn: ast.FunctionDef) -> "tuple[list[int], list[int]]":
    """The lines of every read of ``text`` in FN, and of those inside a ``for`` loop whose target binds ``text``."""
    reads = [n.lineno for n in ast.walk(fn) if isinstance(n, ast.Name) and n.id == "text" and isinstance(n.ctx, ast.Load)]
    bound = []
    for loop in (n for n in ast.walk(fn) if isinstance(n, ast.For)):
        if any(isinstance(t, ast.Name) and t.id == "text" for t in ast.walk(loop.target)):
            bound += [n.lineno for s in loop.body for n in ast.walk(s) if isinstance(n, ast.Name) and n.id == "text" and isinstance(n.ctx, ast.Load)]
    return reads, bound


def statement_check(rel: str, old_src: bytes, new_src: bytes) -> bool:
    """Part 1 for the file REL: the statement diff, against EXPECTED, and for the probes the reads of ``text``."""
    old_tree, new_tree = ast.parse(old_src), ast.parse(new_src)
    found: list = []
    body_diff(old_tree.body, new_tree.body, "", found)
    for where, what, old_line, new_line in found:
        print(f"  {rel}: {where or '<module>'}: {what} (old line {old_line}, new line {new_line})")
    ok = {(where, what) for where, what, _, _ in found} == EXPECTED[rel] and len(found) == len(EXPECTED[rel])
    if rel == PROBES:
        old_suite, new_suite = function(old_tree, "suite"), function(new_tree, "suite")
        if old_suite is None or new_suite is None:
            print(f"  {rel}: statement diff NOT as expected (no suite() in the {'old' if old_suite is None else 'new'} version)")
            return False
        old_stmt = next((n for n in ast.walk(old_suite) if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "text" for t in n.targets)), None)
        new_stmt = next((n for n in ast.walk(new_suite) if old_stmt and isinstance(n, ast.Expr) and ast.dump(n.value) == ast.dump(old_stmt.value)), None)
        if old_stmt is None or new_stmt is None:
            print(f"  {rel}: statement diff NOT as expected (the {'binding' if old_stmt is None else 'bare call'} is not found)")
            return False
        print(f"  {rel}: the call kept: {ast.unparse(new_stmt.value)} (old line {old_stmt.lineno}, new line {new_stmt.lineno})")
        for label, suite in (("old", old_suite), ("new", new_suite)):
            reads, bound = text_reads_bound_by_loop(suite)
            print(f"  {rel}: {label} suite(): reads of text at lines {reads}; inside the loop that binds it: {bound}")
            if label == "new":
                ok = ok and reads == bound
    print(f"  {rel}: statement diff {'as expected' if ok else 'NOT as expected'}")
    return ok


def load(path: Path, name: str):
    """The module at PATH, imported under NAME (registered while it runs, as a dataclass needs)."""
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


class FstatSaysFifo:
    """``os`` as read_regular() sees it, except that ``fstat`` reports a FIFO: a swap between the lstat and the open."""

    def __getattr__(self, name: str):
        return getattr(os, name)

    @staticmethod
    def fstat(descriptor: int) -> os.stat_result:
        real = tuple(os.fstat(descriptor))
        return os.stat_result((stat.S_IFIFO | 0o644,) + real[1:])


def outcome(module, path: Path) -> tuple:
    """What MODULE's read_regular() does with PATH under LIMIT: the bytes it returns, or its exception's type and words."""
    try:
        data = module.read_regular(path, LIMIT, "the case's bound")
    except (Exception, SystemExit) as exc:  # every outcome is compared, an exception's type and words among them; a
        # SystemExit too, which would otherwise end this check with the checker's status and no RESULT line
        return ("raised", type(exc).__name__, str(exc))
    return ("returned", len(data), hashlib.sha256(data).hexdigest()[:16])


def build_cases(work: Path) -> "list[tuple[str, Path, bool]]":
    """The cases, built under WORK: (label, path, whether fstat is to report a FIFO). If building stops part way, on an
    error or a Ctrl-C, what was built is cleaned (``clean_cases()``) before the exception goes on."""
    try:
        (work / "under").write_bytes(b"x" * 10)
        (work / "empty").write_bytes(b"")
        (work / "at-bound").write_bytes(b"y" * LIMIT)
        (work / "over-bound").write_bytes(b"z" * (LIMIT + 1))
        os.symlink("under", work / "link-to-regular")
        os.symlink("nowhere", work / "dangling-link")
        (work / "directory").mkdir()
        os.mkfifo(work / "fifo")
        (work / "no-permissions").write_bytes(b"secretless")
        os.chmod(work / "no-permissions", 0)
        here = Path.cwd()
        try:
            os.chdir(work)  # a socket's path is bound relative: the absolute one is longer than AF_UNIX allows
            with socket.socket(socket.AF_UNIX) as sock:
                sock.bind("socket")
        finally:
            os.chdir(here)
    except (Exception, KeyboardInterrupt):  # a Ctrl-C part way too, or the FIFO and the mode-000 file stay behind
        clean_cases(work)
        raise
    cases = [(name, work / name, False) for name in ("under", "empty", "at-bound", "over-bound", "link-to-regular", "dangling-link", "directory", "fifo", "socket", "no-permissions")]
    cases += [("character device", Path("/dev/null"), False), ("missing", work / "missing", False), ("fstat says FIFO", work / "under", True)]
    return cases


def clean_cases(work: Path) -> None:
    """Remove the FIFO, the socket and the dangling symlink under WORK, and make the unreadable file readable again
    (mode 0600): a copy that reads every file would block on the FIFO and be refused the unreadable file, and one that
    follows links refuses a link that names nothing. Each case's outcome is printed, not kept in them."""
    for name in ("fifo", "socket", "dangling-link"):
        (work / name).unlink(missing_ok=True)
    unreadable = work / "no-permissions"
    if unreadable.exists():
        unreadable.chmod(0o600)


def main(argv: "list[str] | None" = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--old-ref", default="26915cbb", help="the commit holding the landed bytes (default: 26915cbb)")
    parser.add_argument("--new-dir", type=Path, help="read the new bytes from DIR/<file name>, not util/ad-hoc/ (a mutated copy, to show this check fails)")
    args = parser.parse_args(argv)
    sources = {}
    for rel in (CHECKER, PROBES):
        shown = subprocess.run(["git", "-C", str(ROOT), "show", f"{args.old_ref}:{rel}"], capture_output=True, check=False)
        if shown.returncode != 0:
            print(f"REFUSED: git show {args.old_ref}:{rel} failed: {shown.stderr.decode(errors='replace').strip()}")
            return 2
        sources[rel] = (shown.stdout, (args.new_dir / Path(rel).name if args.new_dir else ROOT / rel).read_bytes())
        print(f"{rel}: old sha256 {hashlib.sha256(sources[rel][0]).hexdigest()}, new sha256 {hashlib.sha256(sources[rel][1]).hexdigest()}")
    print("Part 1: statement diff")
    ok_statements = all([statement_check(rel, old, new) for rel, (old, new) in sources.items()])  # bytes: ast.parse honours a coding cookie, as the import does
    base = ROOT / "tmp" / "fix-pass-12-equivalence"
    base.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix=time.strftime("%Y%m%dT%H%M%SZ-", time.gmtime()), dir=base))  # always a new directory
    old_copy = work / "old_checker.py"
    old_copy.write_bytes(sources[CHECKER][0])
    new_copy = work / "new_checker.py"
    new_copy.write_bytes(sources[CHECKER][1])
    try:
        old_module, new_module = load(old_copy, "fix_pass_11_checker"), load(new_copy, "fix_pass_12_checker")
    except (Exception, SystemExit) as exc:  # a version that cannot be imported, or exits on import, fails the check
        print(f"RESULT: FAIL (a checker version did not import: {type(exc).__name__}: {exc})")
        return 1
    cases_dir = work / "cases"
    cases_dir.mkdir()
    print(f"Part 2: read_regular() on each case, bound {LIMIT} bytes (cases in {cases_dir.relative_to(ROOT)})")
    equal = 0
    cases = build_cases(cases_dir)
    try:
        for label, path, swap in cases:
            results = []
            for module in (old_module, new_module):
                real_os = module.os
                module.os = FstatSaysFifo() if swap else real_os
                try:
                    results.append(outcome(module, path))
                finally:
                    module.os = real_os
            same = results[0] == results[1]
            equal += same
            shown_old, shown_new = (str(result)[:110] for result in results)
            print(f"  {label}: EQUAL: {shown_old}" if same else f"  {label}: DIFFERENT: old {shown_old}; new {shown_new}")
    finally:
        clean_cases(cases_dir)
    ok_run = equal == len(cases)
    print(f"Part 2: {equal} of {len(cases)} cases equal")
    print(f"RESULT: {'PASS' if ok_statements and ok_run else 'FAIL'} (statement diff {'as expected' if ok_statements else 'NOT as expected'}; {equal} of {len(cases)} cases equal)")
    return 0 if ok_statements and ok_run else 1


if __name__ == "__main__":
    sys.exit(main())

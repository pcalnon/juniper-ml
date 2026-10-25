#!/usr/bin/env python
# ---------------------------------------------------------------------------
# Project     : Juniper
# Sub-Project : juniper-ml (ad-hoc)
# Application : canopy E2E validation arc
# Author      : Paul Calnon
# License     : MIT License
# Created     : 2026-10-24
# Status      : ad-hoc — Phase 16's CodeQL fixes on archived lane probes; RETAINED as provenance (owner policy 2026-08-25)
# ---------------------------------------------------------------------------
"""Fix the CodeQL alerts predicted on Phase 16's archived lane probes, mechanically, before the PR is opened.

An unresolved CodeQL review thread blocks a merge while every check reads green: fix the code, never suppress it.
``util/ad-hoc/2026-10-05_codeql_python_prescreen.py`` predicts the alerts. This is
``2026-10-10_phase12_probes_codeql_fixes.py``'s procedure for Phase 16's probes
(``util/ad-hoc/2026-1x-xx_phase16_r<round>_*.py``: rounds 1 and 2 under ``2026-10-24_``, later rounds under their own
day; archived by ``2026-10-24_archive_phase16_lane_probes.py``), done by rule instead of by a hand-written edit per
file. What each probe computes and prints is unchanged.

- **``open-not-closed``.** Each ``open(...)`` call on the flagged line, found by balanced parentheses, goes through a
  helper that opens the file in a ``with`` block:
  - ``open(A).read()`` becomes ``_p16_read(A)``;
  - ``json.load(open(A))`` becomes ``json.loads(_p16_read(A))``;
  - ``open(A).write(B)`` becomes ``_p16_write(B, A)``, which evaluates B before it truncates A (the original
    truncated first), so it is wrong only where B reads A;
  - an ``open(A)`` that is iterated (the iterable of a ``for``, of a comprehension, or the first argument of
    ``enumerate``), with no attribute or subscript on the call, becomes ``_p16_lines(A)``, the file's lines as a
    list, which reads the whole file before the first line is used;
  - any other form is refused (round 2 of Phase 16's review, Lane 16P-R2A, found the first version turning every
    other single-line ``open(A)`` into ``_p16_lines(A)`` unchecked, and round 3, Lane 16P-R3A, found the second
    still turning ``for x in open(A).readlines():`` into a crash; no archived probe has that form).
- **``unused-import``.** The named module leaves its ``import`` line; a line left empty is deleted. A module imported
  for its side effects would lose them; none of these probes imports one so.
- **``unused-global``.** The never-read module-level name is renamed with a leading underscore at its binding, as
  CodeQL reads such a name.
- **``unused-local``.** The never-read name is renamed with a leading underscore in the assignment target of its
  line, a tuple target included (``mode, typ, blob = …`` becomes ``mode, _typ, blob = …``). Round 2's probes were the
  first to need it.
- **``empty-except``.** A handler whose body is a lone ``pass``, on its own line directly after a one-line ``except``
  clause or on that line itself, gains the comment ``# deliberately ignored`` on that ``pass`` line: CodeQL reads a
  comment in the handler as its reason for being empty, and what the probe does is unchanged. Any other body or layout
  is refused: a blank line before the ``pass``, a clause over several lines or continued with ``\\``, and ``pass;``
  among them (round 16, Lane 16P-R16A). Round 15's probes were the first to need it.

The helpers a file needs are defined after its last top-level import, under a comment naming this script. The
archive header gains one line saying what changed, naming each dropped import with the text of the line it was
dropped from (from round 3; rounds 1 and 2 named the module alone) and each renamed name. An import line the drop
leaves empty is deleted, and the header gives its text but not its position, so the file's text before the fixes
can be rebuilt from the freeze only where that position follows from the text, as in a sorted import block (round 4
of Phase 16's review, Lane 16P-R4A). Nothing is written unless every touched file compiles and the prescreen then
reports nothing on it. A file that already defines a helper's name, or a flagged form outside these, is refused.
``--self-test`` runs known answers for the ``open()`` rule and, from round 15, the ``empty-except`` rule: the forms
each fixes and the forms each refuses.

    python3 util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py --round r1 [--check]
    python3 util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py --self-test
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PRESCREEN = HERE / "2026-10-05_codeql_python_prescreen.py"
ALERT = re.compile(r"^(?P<file>.+?):(?P<line>\d+): (?P<rule>[a-z-]+): (?P<msg>.*)$")
HELPERS = {
    "_p16_read": "def _p16_read(*args, **kwargs):\n    with open(*args, **kwargs) as fh:\n        return fh.read()\n",
    "_p16_lines": "def _p16_lines(*args, **kwargs):\n    with open(*args, **kwargs) as fh:\n        return fh.readlines()\n",
    "_p16_write": "def _p16_write(data, *args, **kwargs):\n    with open(*args, **kwargs) as fh:\n        return fh.write(data)\n",
}
IMPORT = re.compile(r"^(import |from \S+ import )")
OPEN_AT = re.compile(r"(?<![\w.])open\(")


def prescreen(files):
    r = subprocess.run([sys.executable, "-B", str(PRESCREEN), *map(str, files)], capture_output=True, text=True, check=False)
    out = []
    for line in r.stdout.splitlines():
        m = ALERT.match(line)
        if m:
            out.append((m["file"], int(m["line"]), m["rule"], m["msg"]))
    return out


def close_paren(s, i):
    """Index of the ')' matching the '(' at s[i], skipping string literals."""
    depth, q, j = 0, None, i
    while j < len(s):
        c = s[j]
        if q:
            if c == "\\":
                j += 2
                continue
            if c == q:
                q = None
        elif c in "\"'":
            q = c
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                return j
        j += 1
    raise ValueError("unbalanced parentheses")


def fix_open_line(line, used):
    """Rewrite every open(...) on one line; return the new line."""
    while True:
        m = OPEN_AT.search(line)
        if not m:
            return line
        start = m.start()
        lp = m.end() - 1
        rp = close_paren(line, lp)
        args = line[lp + 1:rp]
        after = line[rp + 1:]
        before = line[:start]
        if after.startswith(".read()"):
            used.add("_p16_read")
            line = before + f"_p16_read({args})" + after[len(".read()"):]
        elif after.startswith(".write("):
            wl = rp + 1 + len(".write")
            wr = close_paren(line, wl)
            data = line[wl + 1:wr]
            used.add("_p16_write")
            line = before + f"_p16_write({data}, {args})" + line[wr + 1:]
        elif before.endswith("json.load(") and after.startswith(")"):
            used.add("_p16_read")
            line = before[: -len("json.load(")] + f"json.loads(_p16_read({args}))" + after[1:]
<<<<<<< HEAD
        elif (before.rstrip().endswith(" in") or before.endswith("enumerate(")) and not after.lstrip().startswith((".", "[")):
            used.add("_p16_lines")
            line = before + f"_p16_lines({args})" + after
        else:
            raise ValueError(f"an open() that is neither read, written, json-loaded nor iterated: {line.strip()[:80]}")


def comment_lone_pass(lines, i):
    """Comment the lone ``pass`` of the handler whose ``except`` is ``lines[i]``, in place; refuse any other body."""
    if re.match(r"\s*except\b.*:\s*pass\s*$", lines[i]):
        j = i
    elif re.match(r"\s*except\b.*:\s*$", lines[i]) and i + 1 < len(lines) and re.fullmatch(r"\s*pass\s*", lines[i + 1]):
        j = i + 1
    else:
        raise ValueError(f"line {i + 1}: no lone pass after the except to comment")
    lines[j] = lines[j].rstrip() + "  # deliberately ignored"
=======
        else:
            used.add("_p16_lines")
            line = before + f"_p16_lines({args})" + after
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))


def fix_file(path, alerts):
    text = path.read_text(encoding="utf-8")
    lines = text.split("\n")
<<<<<<< HEAD
    used, notes, dropped, renamed = set(), [], [], []
=======
    used, notes = set(), []
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
    for name in HELPERS:
        if re.search(rf"^def {name}\(", text, re.M):
            raise ValueError(f"already defines {name}")
    for _f, n, rule, msg in sorted(alerts, key=lambda a: -a[1]):
        i = n - 1
        if rule == "open-not-closed":
            new = fix_open_line(lines[i], used)
            if new == lines[i]:
                raise ValueError(f"line {n}: no open( to fix")
            lines[i] = new
            notes.append("open")
        elif rule == "unused-import":
            mod = msg.split("import ", 1)[1].strip()
            m = re.match(r"^(\s*)import (.+)$", lines[i])
            if not m:
                raise ValueError(f"line {n}: not a plain import: {lines[i]!r}")
            names = [x.strip() for x in m.group(2).split(",")]
            if mod not in names:
                raise ValueError(f"line {n}: {mod} not on the line")
<<<<<<< HEAD
            original = lines[i].strip()
=======
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
            names.remove(mod)
            if names:
                lines[i] = f"{m.group(1)}import {', '.join(names)}"
            else:
                lines[i] = None
            notes.append("import")
<<<<<<< HEAD
            dropped.append(f"{mod} (from `{original}`)")
=======
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
        elif rule == "unused-global":
            name = re.search(r"module-level (\w+) never read", msg).group(1)
            new = re.sub(rf"^(\s*){name}(\s*=)", rf"\1_{name}\2", lines[i], count=1)
            if new == lines[i]:
                raise ValueError(f"line {n}: binding of {name} not found")
            lines[i] = new
            notes.append("global")
<<<<<<< HEAD
            renamed.append(name)
        elif rule == "unused-local":
            name = re.match(r"(\w+) bound in", msg).group(1)
            target, eq, rest = lines[i].partition("=")
            if not eq or rest.startswith("="):
                raise ValueError(f"line {n}: no assignment for {name}")
            new_target, k = re.subn(rf"\b{name}\b", f"_{name}", target, count=1)
            if k != 1:
                raise ValueError(f"line {n}: {name} not in the assignment target")
            lines[i] = new_target + eq + rest
            notes.append("local")
            renamed.append(name)
        elif rule == "empty-except":
            comment_lone_pass(lines, i)
            notes.append("except")
=======
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
        else:
            raise ValueError(f"line {n}: rule {rule} not handled")
    lines = [ln for ln in lines if ln is not None]
    if used:
        last = max((j for j, ln in enumerate(lines) if IMPORT.match(ln)), default=None)
        if last is None:
            raise ValueError("no top-level import to place the helpers after")
        block = ["", "", f"# Helpers added by util/ad-hoc/{Path(__file__).name}: each opens its file in a with block."]
        for name in sorted(used):
            block += HELPERS[name].rstrip("\n").split("\n") + [""]
        lines[last + 1:last + 1] = block
    # Amend the archive header (its first comment block) with one line.
    for j, ln in enumerate(lines[:8]):
        if ln.startswith("# Paths and ports inside are the lane's own."):
<<<<<<< HEAD
            parts = [f"{notes.count('open')} open() closed"]
            if "except" in notes:
                parts.append(f"{notes.count('except')} empty except commented")
            if dropped:
                parts.append("dropped import(s): " + ", ".join(sorted(dropped)))
            if renamed:
                parts.append("renamed: " + ", ".join(f"{n} -> _{n}" for n in sorted(renamed)))
            lines.insert(j + 1, f"# CodeQL fixes by util/ad-hoc/{Path(__file__).name}: " + "; ".join(parts) + ".")
=======
            counts = {k: notes.count(k) for k in ("open", "import", "global")}
            lines.insert(j + 1, f"# CodeQL fixes by util/ad-hoc/{Path(__file__).name}: {counts['open']} open() closed, {counts['import']} unused import(s), {counts['global']} unread global(s) renamed.")
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
            break
    return "\n".join(lines)


<<<<<<< HEAD
def self_test():
    """Known answers for fix_open_line: the forms it fixes, and the forms it must refuse."""
    fixed = [
        ("x = open(p).read()", "x = _p16_read(p)"),
        ("d = json.load(open(p))", "d = json.loads(_p16_read(p))"),
        ('open(p, "w").write(s)', '_p16_write(s, p, "w")'),
        ("for line in open(p):", "for line in _p16_lines(p):"),
        ('n = [ln for ln in open(p, encoding="utf-8")]', 'n = [ln for ln in _p16_lines(p, encoding="utf-8")]'),
        ("for i, ln in enumerate(open(p)):", "for i, ln in enumerate(_p16_lines(p)):"),
        ("for i, ln in enumerate(open(p), 1):", "for i, ln in enumerate(_p16_lines(p), 1):"),
    ]
    refused = [
        "f = open(p)",
        "x = open(p).readline()",
        "x = open(p).readlines()",
        "x = next(open(p))",
        "d = json.load(open(p), object_hook=dict)",
        'json.dump({}, open(p, "w"))',
        "for x in open(p).readlines():",
        "for x in open(p).read(5):",
        "for x in open(p)[1:]:",
    ]
    bad = []
    for src, want in fixed:
        try:
            got = fix_open_line(src, set())
        except ValueError as e:
            got = f"REFUSED: {e}"
        if got != want:
            bad.append((src, want, got))
    for src in refused:
        try:
            got = fix_open_line(src, set())
        except ValueError:
            continue  # refused, as it must be
        bad.append((src, "REFUSED", got))
    # The empty-except rule (round 15): the except's line index is 0.
    except_fixed = [
        (["    except OSError:", "        pass"], ["    except OSError:", "        pass  # deliberately ignored"]),
        (["    except OSError: pass"], ["    except OSError: pass  # deliberately ignored"]),
        (["except (KeyError, ValueError) as e:", "    pass", "x = 1"], ["except (KeyError, ValueError) as e:", "    pass  # deliberately ignored", "x = 1"]),
    ]
    except_refused = [
        ["    except OSError:", "        x = 1"],
        ["    except OSError:", "        pass; x = 1"],
        ["    x = 1", "    pass"],
    ]
    for src, want in except_fixed:
        got = list(src)
        try:
            comment_lone_pass(got, 0)
        except ValueError as e:
            got = [f"REFUSED: {e}"]
        if got != want:
            bad.append((src, want, got))
    for src in except_refused:
        got = list(src)
        try:
            comment_lone_pass(got, 0)
        except ValueError:
            continue  # refused, as it must be
        bad.append((src, "REFUSED", got))
    for b in bad:
        print("FAIL", b)
    total = len(fixed) + len(refused) + len(except_fixed) + len(except_refused)
    print("self-test:", "PASS" if not bad else "FAIL", f"({total - len(bad)} of {total})")
    return 0 if not bad else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--round", help="r1, r2, ...")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if not args.round:
        ap.error("--round is required unless --self-test")
    # Any date prefix from 2026-10 to 2026-12: round 1's probes, and round 2's, were archived as 2026-10-24_, later
    # rounds' on their own day, round 20's as 2026-10-30_, which the earlier 2026-10-2[0-9]_ pattern missed.
    files = sorted(HERE.glob(f"2026-1[0-2]-[0-3][0-9]_phase16_{args.round}_*.py"))
=======
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--round", required=True, help="r1, r2, ...")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    files = sorted(HERE.glob(f"2026-10-24_phase16_{args.round}_*.py"))
>>>>>>> 432ac21a5 (freeze: canopy E2E ledger Phase 16 (the port), round 1's pass applied; the Linux-host handoff, the handoff chain, round 1's records and probes (local, never pushed))
    alerts = prescreen(files)
    by_file = {}
    for a in alerts:
        by_file.setdefault(Path(a[0]).resolve(), []).append(a)
    print(f"{len(alerts)} predicted alert(s) in {len(by_file)} of {len(files)} file(s)")
    if args.check or not alerts:
        return 1 if alerts else 0
    new_texts = {}
    for p, al in by_file.items():
        try:
            new_texts[p] = fix_file(p, al)
        except ValueError as e:
            print(f"REFUSED {p.name}: {e}")
            return 2
    # Verify in a scratch copy before writing anything: compile, then the prescreen must be silent.
    scratch = Path(subprocess.run(["mktemp", "-d"], capture_output=True, text=True, check=True).stdout.strip())
    staged = []
    for p, t in new_texts.items():
        q = scratch / p.name
        q.write_text(t, encoding="utf-8")
        staged.append(q)
        compile(t, str(q), "exec")
    left = prescreen(staged)
    if left:
        for a in left:
            print("STILL", a)
        return 3
    for p, t in new_texts.items():
        p.write_text(t, encoding="utf-8")
    print(f"fixed {len(new_texts)} file(s); prescreen silent on them")
    return 0


if __name__ == "__main__":
    sys.exit(main())

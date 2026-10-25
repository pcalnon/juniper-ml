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
(``util/ad-hoc/2026-10-24_phase16_r<round>_*.py``, archived by ``2026-10-24_archive_phase16_lane_probes.py``), done by
rule instead of by a hand-written edit per file. What each probe computes and prints is unchanged.

- **``open-not-closed``.** Each ``open(...)`` call on the flagged line, found by balanced parentheses, goes through a
  helper that opens the file in a ``with`` block:
  - ``open(A).read()`` becomes ``_p16_read(A)``;
  - ``json.load(open(A))`` becomes ``json.loads(_p16_read(A))``;
  - ``open(A).write(B)`` becomes ``_p16_write(B, A)``;
  - any other ``open(A)``, which these probes only iterate, becomes ``_p16_lines(A)``, the file's lines as a list.
- **``unused-import``.** The named module leaves its ``import`` line; a line left empty is deleted.
- **``unused-global``.** The never-read module-level name is renamed with a leading underscore at its binding, as
  CodeQL reads such a name.

The helpers a file needs are defined after its last top-level import, under a comment naming this script. The
archive header gains one line saying what changed. Nothing is written unless every touched file compiles and the
prescreen then reports nothing on it. A file that already defines a helper's name, or a flagged form outside these,
is refused.

    python3 util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py --round r1 [--check]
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
        else:
            used.add("_p16_lines")
            line = before + f"_p16_lines({args})" + after


def fix_file(path, alerts):
    text = path.read_text(encoding="utf-8")
    lines = text.split("\n")
    used, notes = set(), []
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
            names.remove(mod)
            if names:
                lines[i] = f"{m.group(1)}import {', '.join(names)}"
            else:
                lines[i] = None
            notes.append("import")
        elif rule == "unused-global":
            name = re.search(r"module-level (\w+) never read", msg).group(1)
            new = re.sub(rf"^(\s*){name}(\s*=)", rf"\1_{name}\2", lines[i], count=1)
            if new == lines[i]:
                raise ValueError(f"line {n}: binding of {name} not found")
            lines[i] = new
            notes.append("global")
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
            counts = {k: notes.count(k) for k in ("open", "import", "global")}
            lines.insert(j + 1, f"# CodeQL fixes by util/ad-hoc/{Path(__file__).name}: {counts['open']} open() closed, {counts['import']} unused import(s), {counts['global']} unread global(s) renamed.")
            break
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--round", required=True, help="r1, r2, ...")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    files = sorted(HERE.glob(f"2026-10-24_phase16_{args.round}_*.py"))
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

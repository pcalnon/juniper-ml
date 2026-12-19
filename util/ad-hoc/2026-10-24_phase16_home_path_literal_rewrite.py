#!/usr/bin/env python
# ---------------------------------------------------------------------------
# Project     : Juniper
# Sub-Project : juniper-ml (ad-hoc)
# Application : canopy E2E validation arc
# Author      : Paul Calnon
# License     : MIT License
# Created     : 2026-10-24
# Status      : ad-hoc — Phase 16's rewrite of archived probes' home-path literals; RETAINED as provenance (owner policy 2026-08-25)
# ---------------------------------------------------------------------------
"""Rewrite archived lane probes' home-directory path assignments to derive from ``Path.home()``, reversibly.

The 2026-10-10 review of the Linux host's local Phase 12 archived its lanes' probes as
``util/ad-hoc/2026-10-10_phase12_r[0-9]*_*.py``. Phase 16 of
``notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`` lands them. Since then the turing bring-up's
gate G5 (decision D12, ``util/home_path_literal_check.py``, in pre-commit and in CI since 2026-10-20) refuses a new
line holding the Linux home directory under ``util/``. Seventy of those probes hold one or two such lines, and
every one is a plain assignment of a path constant. This script rewrites exactly those, and nothing else:

    NAME = "<home>/REST"          ->  NAME = str(Path.home()) + "/REST"
    NAME = Path("<home>/REST")    ->  NAME = Path.home() / "REST"

``<home>`` is the needle ``util/home_path_literal_check.py`` holds. On the host the probes ran on, ``Path.home()``
is that directory, so every rewritten string has its original value exactly, a trailing ``/`` included, and every
rewritten ``Path`` compares equal to its original. (The first version wrote ``str(Path.home() / "REST")``, which
drops a trailing ``/``; round 2 of Phase 16's review, Lane 16P-R2A, found two constants changed that way, and all 70
probes were restored and rewritten again.) A file that needs ``Path`` and does not import it gains
``from pathlib import Path`` after its last top-level import, found by ``ast`` since round 12 of Phase 16's review
(Lane 16P-R12A): the first version's line regex also took an import line inside a string for one, and put round 11's
``p06``'s import inside its ``CHILD`` string, so that probe raised ``NameError``. Every rewritten file gains one marker line saying
so, as its first line or, after a shebang, its second. The marker carries this script's date, 2026-10-24; the
second version's rewrite ran on 2026-10-25. A line holding the needle in any other form is refused, and the run
stops before writing anything. Since round 13 (Lane 16P-R13A) three more shapes are refused, each of which compiled
and round-tripped but raised ``NameError`` when run: a needle line inside a multi-line string, ``Path`` imported
only under another name, and a mention of the name ``Path`` anywhere in a top-level statement that starts by the
module's last top-level import, after which the added import would go. Since round 14 (Lane 16P-R14A) a fourth is: a
mention of the name ``Path`` anywhere in a top-level statement that starts before the module's own first
``from pathlib import Path``. The checks are wider than the failures they guard, so a few shapes that run are refused
too; a refusal writes nothing.

- **``--check``** lists what would change and exits 1 if anything would.
- **``--apply``** rewrites in place.
- **``--reverse``** prints a rewritten file's text as archived on 2026-10-10 on stdout: it undoes both forms and drops
  the marker and import lines this script added. For 17 of the 70 probes that text carries that day's CodeQL edits,
  recorded in ``util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py``. The archived text is also in the 2026-10-10
  freezes on the Linux host (branch ``provenance/canopy-e2e-phase12-local-2026-10-10``).
- **``--self-test``** checks both forms, a trailing ``/``, the import and marker insertions, an f-string refusal,
  the round trip, and an import line inside a string, which is not taken for the module's (round 12); since round
  13, the first three refusals above, three modules with no top-level import (a docstring only, no import, imports
  only inside ``try``), and the import placed after a ``from __future__`` import and before a ``try``; and, since
  round 14, the fourth refusal (18 checks).

    python3 util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py (--check|--apply) FILE [FILE ...]
    python3 util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py --reverse FILE
    python3 util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py --self-test
"""
import argparse
import ast
import re
import sys
from pathlib import Path

NEEDLE = "/home/" + "pcalnon"
ADDED = "from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py\n"
MARKER = (
    "# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py:"
    " its home-directory path constants derive from Path.home(); --reverse restores the archived text.\n"
)
STR_FORM = re.compile(r'^(?P<lead>\s*[A-Za-z_][A-Za-z0-9_]*\s*=\s*)"' + re.escape(NEEDLE) + r'/(?P<rest>[^"\\]*)"(?P<tail>\s*(?:#.*)?)$')
PATH_FORM = re.compile(r'^(?P<lead>\s*[A-Za-z_][A-Za-z0-9_]*\s*=\s*)Path\("' + re.escape(NEEDLE) + r'/(?P<rest>[^"\\]*)"\)(?P<tail>\s*(?:#.*)?)$')
REV_STR = re.compile(r'^(?P<lead>\s*[A-Za-z_][A-Za-z0-9_]*\s*=\s*)str\(Path\.home\(\)\) \+ "/(?P<rest>[^"\\]*)"(?P<tail>\s*(?:#.*)?)$')
REV_PATH = re.compile(r'^(?P<lead>\s*[A-Za-z_][A-Za-z0-9_]*\s*=\s*)Path\.home\(\) / "(?P<rest>[^"\\]*)"(?P<tail>\s*(?:#.*)?)$')


def rewrite(text):
    """Return (new_text, changes) or raise ValueError on a needle in an unhandled form."""
    lines = text.splitlines(keepends=True)
    out, changes, needs_path = [], [], False
    # Multi-line string literals, by ``ast``: a needle line inside one belongs to the program the string holds, which
    # the import this script adds cannot reach (round 13, Lane 16P-R13A).
    spans = [(n.lineno, n.end_lineno) for n in ast.walk(ast.parse(text)) if isinstance(n, (ast.Constant, ast.JoinedStr)) and n.end_lineno > n.lineno]
    for i, line in enumerate(lines, 1):
        body = line.rstrip("\n")
        nl = line[len(body):]
        if NEEDLE not in body:
            out.append(line)
            continue
        inside = next(((lo, hi) for lo, hi in spans if lo < i <= hi), None)
        if inside:
            raise ValueError(f"line {i}: the needle inside a string literal (lines {inside[0]}-{inside[1]}), which the added import may not reach")
        m = STR_FORM.match(body)
        if m:
            new = f'{m["lead"]}str(Path.home()) + "/{m["rest"]}"{m["tail"]}'
        else:
            m = PATH_FORM.match(body)
            if not m:
                raise ValueError(f"line {i}: the needle in an unhandled form: {body.strip()[:80]}")
            new = f'{m["lead"]}Path.home() / "{m["rest"]}"{m["tail"]}'
        out.append(new + nl)
        changes.append((i, body.strip(), new.strip()))
        needs_path = True
    new_text = "".join(out)
    # The module's own top-level statements, by ``ast``, so an import line inside a string is not one (round 12, Lane
    # 16P-R12A: the line regex placed round 11's ``p06``'s import inside its ``CHILD`` string).
    body_nodes = ast.parse(new_text).body
    # ``Path`` must be bound under that name: ``from pathlib import Path as P`` binds only ``P`` (round 13, Lane
    # 16P-R13A).
    path_names = [a for n in body_nodes if isinstance(n, ast.ImportFrom) and n.module == "pathlib" for a in n.names if a.name == "Path"]
    has_path = any(a.asname in (None, "Path") for a in path_names)
    if needs_path and has_path:
        # A module-level use of ``Path`` before the module's own ``from pathlib import Path`` runs before that import
        # binds it (round 14, Lane 16P-R14A).
        bind = next(n for n in body_nodes if isinstance(n, ast.ImportFrom) and n.module == "pathlib" and any(a.name == "Path" and a.asname in (None, "Path") for a in n.names))
        early = [n.lineno for n in body_nodes if n.lineno < bind.lineno and any(isinstance(x, ast.Name) and x.id == "Path" for x in ast.walk(n))]
        if early:
            raise ValueError(f"line {early[0]}: Path used before the module's own 'from pathlib import Path'")
    if needs_path and not has_path:
        if path_names:
            raise ValueError("'from pathlib import Path as ...' present: the rewritten lines need the name Path itself")
        if any(isinstance(n, ast.Import) and any(a.name == "pathlib" for a in n.names) for n in body_nodes):
            raise ValueError("'import pathlib' present: adding 'from pathlib import Path' would import it both ways")
        imports = [n for n in body_nodes if isinstance(n, (ast.Import, ast.ImportFrom))]
        if not imports:
            raise ValueError("no top-level import to place 'from pathlib import Path' after")
        # A module-level statement up to the module's last top-level import runs before the import added after it, so
        # one that uses ``Path`` there would raise ``NameError`` (round 13, Lane 16P-R13A).
        early = [n.lineno for n in body_nodes if n.lineno <= imports[-1].end_lineno and any(isinstance(x, ast.Name) and x.id == "Path" for x in ast.walk(n))]
        if early:
            raise ValueError(f"line {early[0]}: Path used before the module's last top-level import, after which the added import would go")
        top = new_text.splitlines(keepends=True)
        top.insert(imports[-1].end_lineno, ADDED)
        new_text = "".join(top)
        changes.append((imports[-1].end_lineno + 1, "", ADDED.strip()))
    if needs_path:
        top = new_text.splitlines(keepends=True)
        top.insert(1 if top and top[0].startswith("#!") else 0, MARKER)
        new_text = "".join(top)
        changes.append((1, "", MARKER.strip()))
    return new_text, changes


def reverse(text):
    out = []
    for line in text.splitlines(keepends=True):
        if line in (ADDED, MARKER):
            continue
        body = line.rstrip("\n")
        nl = line[len(body):]
        m = REV_STR.match(body)
        if m:
            out.append(f'{m["lead"]}"{NEEDLE}/{m["rest"]}"{m["tail"]}' + nl)
            continue
        m = REV_PATH.match(body)
        if m:
            out.append(f'{m["lead"]}Path("{NEEDLE}/{m["rest"]}"){m["tail"]}' + nl)
            continue
        out.append(line)
    return "".join(out)


def self_test():
    bad = []
    a = '#!/usr/bin/env python\nimport json\nimport sys\n\nWT = "' + NEEDLE + '/Dev/x"  # the worktree\nprint(WT)\n'
    b = "from pathlib import Path\nC = Path(\"" + NEEDLE + "/Dev/canopy\")\n"
    c = 'import os\nT = f"' + NEEDLE + '/{x}"\n'
    d = 'import os\nS = "' + NEEDLE + '/x/subagents/"\n'
    na, _changes = rewrite(a)
    if 'WT = str(Path.home()) + "/Dev/x"  # the worktree' not in na or ADDED not in na or na.splitlines(keepends=True)[1] != MARKER:
        bad.append(("str form + import + marker after the shebang", na))
    if reverse(na) != a:
        bad.append(("round trip a", reverse(na)))
    nb, _ = rewrite(b)
    if 'C = Path.home() / "Dev/canopy"' not in nb or ADDED in nb:
        bad.append(("Path form, no import added", nb))
    if reverse(nb) != b:
        bad.append(("round trip b", reverse(nb)))
    refused = False
    try:
        rewrite(c)
    except ValueError:
        refused = True
    if not refused:
        bad.append(("f-string not refused", c))
    nd, _changes = rewrite(d)
    if 'S = str(Path.home()) + "/x/subagents/"' not in nd or reverse(nd) != d:
        bad.append(("a trailing / kept, round trip d", nd))
    # Round 12 (Lane 16P-R12A): import lines inside a string are not the module's, round 11's p06's shape.
    e = 'import sys\nB = "' + NEEDLE + '/x"\nCHILD = r"""\nimport os\nfrom pathlib import Path\n"""\nX = (B, CHILD, sys)\n'
    ne, _changes = rewrite(e)
    lines_e = ne.splitlines(keepends=True)
    if lines_e[1:3] != ["import sys\n", ADDED] or ne.count(ADDED) != 1:
        bad.append(("the import placed after the module's last import, outside the string", ne))
    if reverse(ne) != e:
        bad.append(("round trip e", reverse(ne)))
    kinds = [type(n).__name__ for n in ast.parse(ne).body]
    if kinds[:3] != ["Import", "ImportFrom", "Assign"]:
        bad.append(("Path imported at module level before its first use", kinds))
    # Round 13 (Lane 16P-R13A): three shapes that would leave the module, or the program a string holds, raising
    # NameError are refused, as are three with no top-level import to place one after; two other shapes work. Round 14
    # (Lane 16P-R14A) refuses a fourth such shape.
    for label, src in [
        ("a use of Path before the module's last import", 'import sys\nB = "' + NEEDLE + '/x"\nimport os\n'),
        ("a use of Path before the module's own Path import", 'import sys\nB = "' + NEEDLE + '/x"\nfrom pathlib import Path\n'),
        ("a needle line inside a string", 'import sys\nCHILD = """\nB = "' + NEEDLE + '/x"\n"""\n'),
        ("Path imported under another name", 'from pathlib import Path as P\nB = "' + NEEDLE + '/x"\n'),
        ("a module with only a docstring", '"""doc"""\nB = "' + NEEDLE + '/x"\n'),
        ("a module with no import", 'B = "' + NEEDLE + '/x"\n'),
        ("imports only inside try", 'try:\n    import json\nexcept ImportError:\n    json = None\nB = "' + NEEDLE + '/x"\n'),
    ]:
        try:
            rewrite(src)
        except ValueError:
            continue
        bad.append((label + " not refused", src))
    for label, src, first in [
        ("after a from __future__ import", 'from __future__ import annotations\nB = "' + NEEDLE + '/x"\n', "from __future__ import annotations\n"),
        ("after an import, before a try", 'import sys\ntry:\n    import json\nexcept ImportError:\n    json = None\nB = "' + NEEDLE + '/x"\n', "import sys\n"),
    ]:
        new, _changes = rewrite(src)
        if new.splitlines(keepends=True)[1:3] != [first, ADDED] or reverse(new) != src:
            bad.append(("the import placed " + label + ", round trip", new))
    total = 18
    for b_ in bad:
        print("FAIL", b_)
    print("self-test:", f"PASS ({total} of {total})" if not bad else f"FAIL ({total - len(bad)} of {total})")
    return 0 if not bad else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true")
    g.add_argument("--apply", action="store_true")
    g.add_argument("--reverse", action="store_true")
    g.add_argument("--self-test", action="store_true")
    ap.add_argument("files", nargs="*")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if args.reverse:
        if len(args.files) != 1:
            ap.error("--reverse takes one file")
        sys.stdout.write(reverse(Path(args.files[0]).read_text(encoding="utf-8")))
        return 0
    planned, errors = [], []
    for f in args.files:
        p = Path(f)
        text = p.read_text(encoding="utf-8")
        try:
            new, changes = rewrite(text)
        except ValueError as e:
            errors.append(f"{f}: {e}")
            continue
        if changes:
            if reverse(new) != text:
                errors.append(f"{f}: the rewrite does not reverse to the original")
                continue
            planned.append((p, new, changes))
    for e in errors:
        print("REFUSED", e)
    for p, _new, changes in planned:
        print(f"{p}: {len(changes)} change(s)")
    print(f"TOTAL files={len(planned)} refused={len(errors)}")
    if errors:
        return 2
    if args.check:
        return 1 if planned else 0
    for p, new, _changes in planned:
        p.write_text(new, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())

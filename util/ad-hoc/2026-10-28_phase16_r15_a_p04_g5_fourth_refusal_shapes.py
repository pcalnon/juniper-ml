#!/usr/bin/env python
# Archived 2026-10-28: Phase 16 review, round 15, Lane 16P-R15A (replay and re-derivation of round 14's pass, records, probes, the G5 tool's fourth refusal and the lane-o re-archive) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p04_g5_fourth_refusal_shapes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R15A probe p04: does the G5 tool's fourth refusal (round 14) fire on its shape, a module-level use of
``Path`` before the module's own ``from pathlib import Path``, and only on it?

For each shape: run the tool's ``rewrite`` (g5/g5_tool_216.py, ``git show 216b4985:`` of the tool) and record REFUSED
or PASSED; then build the text the tool writes, or would write had it not refused (the needle assignment rewritten to
``str(Path.home()) + "/x"``, the import added after the last top-level import when the module binds no ``Path``), and
execute it in a fresh namespace, recording RUNS or the exception's type. A refused shape that runs is wider than the
failure; a passed shape that raises is a miss. The needle is built by concatenation. Writes nothing.
"""

import importlib.util
import sys
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = "/home/" + "pcalnon"


def load_tool():
    spec = importlib.util.spec_from_file_location("g5_tool_216", HERE / "g5" / "g5_tool_216.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["g5_tool_216"] = mod
    spec.loader.exec_module(mod)
    return mod


def would_write(src):
    """The tool's text without its refusals: needle assignments rewritten; the import added only if Path is unbound."""
    import ast

    out = src.replace('"' + N + '/x"', 'str(Path.home()) + "/x"')
    body = ast.parse(out).body
    has = any(isinstance(n, ast.ImportFrom) and n.module == "pathlib" and any(a.name == "Path" and a.asname in (None, "Path") for a in n.names) for n in body)
    if not has:
        imps = [n for n in body if isinstance(n, (ast.Import, ast.ImportFrom))]
        lines = out.splitlines(keepends=True)
        lines.insert(imps[-1].end_lineno if imps else 0, "from pathlib import Path\n")
        out = "".join(lines)
    return out


def runs(text):
    g = {"__name__": "p04_shape"}
    try:
        exec(compile(text, "<shape>", "exec"), g)  # noqa: S102 -- the probe's own fixed shapes, no input
        return "RUNS"
    except Exception as e:  # noqa: BLE001
        return type(e).__name__


SHAPES = [
    # (label, source, what the shape is)
    ("S1 the shape: use, then the module's own import", 'import sys\nB = "' + N + '/x"\nfrom pathlib import Path\n'),
    ("S2 use after the import", 'import sys\nfrom pathlib import Path\nB = "' + N + '/x"\n'),
    ("S3 use in a function body before the import, called after it", 'import sys\ndef f():\n    B = "' + N + '/x"\n    return B\nfrom pathlib import Path\nX = f()\n'),
    ("S4 use in a function body before the import, called before it", 'import sys\ndef f():\n    B = "' + N + '/x"\n    return B\nX = f()\nfrom pathlib import Path\n'),
    ("S5 use in a function body before the import, never called", 'import sys\ndef f():\n    B = "' + N + '/x"\n    return B\nfrom pathlib import Path\n'),
    ("S6 the needle under if TYPE_CHECKING before the import", 'from typing import TYPE_CHECKING\nif TYPE_CHECKING:\n    B = "' + N + '/x"\nfrom pathlib import Path\n'),
    ("S7 an annotation under if TYPE_CHECKING before the import, the needle after it", 'from typing import TYPE_CHECKING\nif TYPE_CHECKING:\n    Q: Path\nfrom pathlib import Path\nB = "' + N + '/x"\n'),
    ("S8 Path imported only under if TYPE_CHECKING, the needle after it", 'from typing import TYPE_CHECKING\nif TYPE_CHECKING:\n    from pathlib import Path\nB = "' + N + '/x"\n'),
    ("S9 a second import later, the needle between the two", 'from pathlib import Path\nB = "' + N + '/x"\nfrom pathlib import Path\n'),
    ("S10 an aliased import first, the needle, then the plain import", 'from pathlib import Path as P\nB = "' + N + '/x"\nfrom pathlib import Path\n'),
    ("S11 the needle in a class body before the import", 'import sys\nclass C:\n    B = "' + N + '/x"\nfrom pathlib import Path\n'),
    ("S12 pathlib.Path (an attribute) before the import, the needle after", 'import pathlib\nP0 = pathlib.Path("x")\nfrom pathlib import Path\nB = "' + N + '/x"\n'),
    ("S13 a conditional import binding Path first, the needle, then the top-level import", 'import sys\nif sys.version_info >= (3,):\n    from pathlib import Path\nB = "' + N + '/x"\nfrom pathlib import Path\n'),
    ("S14 del Path after the import, then the needle", 'from pathlib import Path\ndel Path\nB = "' + N + '/x"\n'),
    ("S15 the needle in a function that later binds Path locally", 'from pathlib import Path\ndef f():\n    B = "' + N + '/x"\n    Path = None\n    return B, Path\nX = f()\n'),
    ("S16 a multi-line import binding Path, the needle before it", 'import sys\nB = "' + N + '/x"\nfrom pathlib import (\n    PurePath,\n    Path,\n)\n'),
]


def main():
    tool = load_tool()
    rows = []
    for label, src in SHAPES:
        try:
            tool.rewrite(src)
            verdict = "PASSED"
            reason = ""
        except ValueError as e:
            verdict = "REFUSED"
            reason = str(e)
        except Exception:  # noqa: BLE001
            verdict = "CRASHED"
            reason = traceback.format_exc(limit=1).strip().splitlines()[-1]
        run = runs(would_write(src))
        if verdict == "REFUSED" and run == "RUNS":
            cls = "wider (refuses a shape that runs)"
        elif verdict == "PASSED" and run != "RUNS":
            cls = "MISS (passes a shape that raises)"
        else:
            cls = "right"
        rows.append((label, verdict, run, cls, reason))
    for label, verdict, run, cls, reason in rows:
        print(f"{verdict:8} {run:20} {cls:36} {label}" + (f"  [{reason[:90]}]" if reason else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())

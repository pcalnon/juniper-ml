#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 14, Lane 16P-R14A (replay and re-derivation of round 13's pass, records, probes, the G5 tool's three new refusals and the archive of round 12's rebuild check) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p04_g5_shapes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R14A p04: the G5 tool's three round-13 refusals, on their shapes and on near-misses in both directions.

For each synthetic module text below, run ``rewrite()`` of the G5 tool at cc2bd0ba (before round 13) and at
c5bb0300 (the freeze), both from this lane's extractions. Where a tool rewrites, execute the rewritten module in a
fresh namespace (and, for a string that holds a program, that program in a fresh namespace too, as a child process
would) and report ``ok`` or the exception's name; and apply p03's static check to the rewritten text, to show that
check can flag what it is meant to. The texts import only ``sys``, ``os`` and ``pathlib`` and assign strings, so
executing them is safe. Expectation per shape is in its label: REFUSE-OK (a NameError shape, refused), PASS-OK (a
shape that runs, rewritten), and the two failure kinds this probe looks for: a shape that runs but is refused
(over-refusal) and a shape that raises NameError but passes (under-refusal).
"""

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = {
    "cc2bd0ba": HERE / "ext" / "cc2bd0ba" / "util" / "ad-hoc" / "2026-10-24_phase16_home_path_literal_rewrite.py",
    "c5bb0300": HERE / "ext" / "c5bb0300" / "util" / "ad-hoc" / "2026-10-24_phase16_home_path_literal_rewrite.py",
}


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


tools = {k: load(f"g5_{k}", p) for k, p in TOOLS.items()}
p03 = load("p03", HERE / "p03_marker_census.py")
N = tools["c5bb0300"].NEEDLE
Q = '"""'

SHAPES = [
    # Refusal 1: a needle line inside a multi-line string.
    ("r1-shape: program in a string, run as a child", "import sys\nCHILD = " + Q + "\nB = \"" + N + "/x\"\nprint(B)\n" + Q + "\nX = (CHILD, sys)\n", "child"),
    ("r1-near-miss: program in a string, exec'd in the module's globals", "import sys\nCHILD = " + Q + "\nB = \"" + N + "/x\"\n" + Q + "\nexec(CHILD)\nX = (B, sys)\n", None),
    ("r1-near-miss: an example line in the module docstring", Q + "Usage:\n    WT = \"" + N + "/Dev/x\"\n" + Q + "\nimport sys\nX = sys\n", None),
    ("r1-edge: two form feeds before the string shift the line count", "import sys\n\x0c\n\x0c\nCHILD = " + Q + "\nB = \"" + N + "/x\"\n" + Q + "\nX = (CHILD, sys)\n", "child"),
    # Refusal 2: Path imported only under another name.
    ("r2-shape: only 'from pathlib import Path as P'", "from pathlib import Path as P\nB = \"" + N + "/x\"\nX = (B, P)\n", None),
    ("r2-near-miss: aliased and plain imports both", "from pathlib import Path as P\nfrom pathlib import Path\nB = \"" + N + "/x\"\nX = (B, P, Path)\n", None),
    ("r2-near-miss: aliased import, then 'Path = P'", "from pathlib import Path as P\nPath = P\nB = \"" + N + "/x\"\nX = (B, Path)\n", None),
    ("r2-edge: 'from pathlib import PurePath as Path'", "from pathlib import PurePath as Path\nimport sys\nB = \"" + N + "/x\"\nX = (B, Path, sys)\n", None),
    # Refusal 3: a module-level use of Path before the module's last top-level import.
    ("r3-shape: the needle before the last import (import added)", "import sys\nB = \"" + N + "/x\"\nimport os\nX = (B, sys, os)\n", None),
    ("r3-near-miss: the needle in a function defined before the last import, called after", "import sys\ndef where():\n    B = \"" + N + "/x\"\n    return B\nimport os\nX = (where(), sys, os)\n", None),
    ("r3-near-miss: a try that binds Path, before the last import", "import sys\ntry:\n    from pathlib import Path\nexcept ImportError:\n    Path = None\nimport os\nB = \"" + N + "/x\"\nX = (B, sys, os)\n", None),
    ("r3-gap: the needle before an existing 'from pathlib import Path' (no import added)", "import sys\nB = \"" + N + "/x\"\nfrom pathlib import Path\nX = (B, sys, Path)\n", None),
    ("r3-control: the needle after an existing 'from pathlib import Path'", "import sys\nfrom pathlib import Path\nB = \"" + N + "/x\"\nX = (B, sys, Path)\n", None),
    ("r3-control: the needle after the last import (import added)", "import sys\nimport os\nB = \"" + N + "/x\"\nX = (B, sys, os)\n", None),
    ("r3-control: 'Path' in a string before the last import", "import sys\nNOTE = \"Path\"\nimport os\nB = \"" + N + "/x\"\nX = (B, NOTE, sys, os)\n", None),
    ("other-gap: the needle in a function that assigns Path later", "from pathlib import Path\ndef f():\n    B = \"" + N + "/x\"\n    Path = None\n    return B, Path\nX = (f(), Path)\n", None),
]


def run(src):
    try:
        exec(compile(src, "<shape>", "exec"), {"__name__": "shape"})  # nosec B102 - this probe's own fixed texts
    except Exception as e:  # noqa: BLE001 - reported by name
        return type(e).__name__
    return "ok"


def child_of(text):
    start = text.index(Q + "\n") + 4
    return text[start:text.index(Q, start)]


def main():
    print("original texts: " + ", ".join(f"{i}={run(src)}" for i, (_l, src, _c) in enumerate(SHAPES, 1)))
    for i, (label, src, child) in enumerate(SHAPES, 1):
        print(f"[{i}] {label}")
        for k, tool in tools.items():
            try:
                new, _changes = tool.rewrite(src)
            except ValueError as e:
                print(f"    {k}: REFUSED ({str(e)[:110]})")
                continue
            extra = f", child={run(child_of(new))}" if child else ""
            flags = p03.static_check(new)
            print(f"    {k}: rewritten, module={run(new)}{extra}, round_trip={tool.reverse(new) == src}, p03-static={flags if flags else 'clean'}")


if __name__ == "__main__":
    main()

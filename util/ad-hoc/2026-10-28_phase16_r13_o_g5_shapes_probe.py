# Archived 2026-10-28: Phase 16 review, round 13, The orchestrator of round 13 (its reads: which of main's commits touch #2360's files, the stack's line moves at #2360's head, and the G5 tool on the shapes of Lane 16P-R13A's MINOR 7) (lane 'o').
# Its own probe, copied from the lane's scratch path 'g5_shapes_probe.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run the G5 rewrite tool on the shapes Lane 16P-R13A's MINOR 7 names, and report what each yields (read-only).

Usage: python3 -B g5_shapes_probe.py <path to the tool>
"""

import importlib.util
import sys

spec = importlib.util.spec_from_file_location("g5tool", sys.argv[1])
tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tool)
N = tool.NEEDLE

SHAPES = {
    "f_import_after_use": "import sys\nB = \"" + N + "/x\"\nimport os\nprint(B, sys, os)\n",
    "g_needle_inside_string": "import sys\nCHILD = \"\"\"\nB = \"" + N + "/x\"\n\"\"\"\nprint(CHILD, sys)\n",
    "h_aliased_import": "from pathlib import Path as P\nB = \"" + N + "/x\"\nprint(B, P)\n",
    "i_docstring_only": "\"\"\"doc\"\"\"\nB = \"" + N + "/x\"\n",
    "j_future_only": "from __future__ import annotations\nB = \"" + N + "/x\"\nprint(B)\n",
    "k_no_import": "B = \"" + N + "/x\"\n",
    "l_imports_in_try": "try:\n    import json\nexcept ImportError:\n    json = None\nB = \"" + N + "/x\"\n",
    "m_import_then_try": "import sys\ntry:\n    import json\nexcept ImportError:\n    json = None\nB = \"" + N + "/x\"\nprint(B, sys, json)\n",
}


def runs(src):
    """Compile and execute the module text in a fresh namespace; return 'ok' or the exception's name."""
    try:
        exec(compile(src, "<shape>", "exec"), {"__name__": "shape"})  # nosec B102 - the probe's own fixed texts
    except Exception as e:  # noqa: BLE001 - the probe reports any failure by name
        return type(e).__name__
    return "ok"


for name, src in SHAPES.items():
    try:
        new, _changes = tool.rewrite(src)
    except ValueError as e:
        print(f"{name}: REFUSED ({e})")
        continue
    child = ""
    if name.startswith("g_"):
        start = new.index('"""\n') + 4
        child = " child=" + runs(new[start:new.index('"""', start)])
    print(f"{name}: rewritten, module={runs(new)}{child}, round_trip={tool.reverse(new) == src}")

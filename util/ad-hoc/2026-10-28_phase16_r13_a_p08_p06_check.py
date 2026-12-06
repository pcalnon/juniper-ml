#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 13, Lane 16P-R13A (replay and re-derivation of round 12's pass, records, probes, the G5 tool's ast change and p06's fix) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p08_p06_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R13A probe 8: round 11's p06 at cc2bd0ba (p06_cc2.py) against 4dcd0cd7 (p06_4d.py).

Compiles both, imports each as a module (its ``main()`` is guarded by ``__name__ == "__main__"``, so no socket is
bound and no directory is made), and runs the G5 tool's ``--reverse`` (tools/g5_cc2.py and tools/g5_4d.py) on both.
"""

import importlib.util
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for name in ("p06_4d.py", "p06_cc2.py"):
    src = (HERE / name).read_text()
    try:
        compile(src, name, "exec")
        comp = "compiles"
    except SyntaxError as e:
        comp = f"SyntaxError {e}"
    spec = importlib.util.spec_from_file_location("p06_" + name[4:-3], HERE / name)
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
        imp = f"imports; BASE has {len(mod.BASE)} chars, ends {mod.BASE[-28:]!r}; CHILD has 'pathlib': {'pathlib' in mod.CHILD}"
    except NameError as e:
        imp = f"NameError: {e}"
    print(f"{name}: {comp}; {imp}")
revs = {}
for tool in ("g5_4d.py", "g5_cc2.py"):
    for name in ("p06_4d.py", "p06_cc2.py"):
        r = subprocess.run([sys.executable, "-B", str(HERE / "tools" / tool), "--reverse", str(HERE / name)], capture_output=True, text=True)
        revs[(tool, name)] = r.stdout
        print(f"--reverse by {tool} of {name}: rc {r.returncode}, {len(r.stdout.splitlines())} lines")
vals = set(revs.values())
print("all four reverses identical:", len(vals) == 1)
rev = next(iter(vals))
print("reverse holds the home literal on BASE:", any(ln.startswith('BASE = "/home/') for ln in rev.splitlines()))
print("reverse holds no marker/import line added by the tool:", "added by 2026-10-24" not in rev and "Rewritten 2026-10-24" not in rev)
# the CHILD string in the reverse is the lane's own text (no pathlib import inside it)
child = rev.split('CHILD = r"""', 1)[1].split('"""', 1)[0]
print("CHILD in reverse mentions pathlib:", "pathlib" in child)

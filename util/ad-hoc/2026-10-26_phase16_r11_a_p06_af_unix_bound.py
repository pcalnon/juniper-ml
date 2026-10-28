#!/usr/bin/env python3
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-10-26: Phase 16 review, round 11, Lane 16P-R11A (replay and re-derivation of round 10's pass, records, probes and docstring change) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p06_af_unix_bound.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R11A probe 06: the AF_UNIX bind limit, and the forkserver's socket path length, in JuniperCascor1.

Run with /opt/miniforge3/envs/JuniperCascor1/bin/python. Every socket and directory goes under BASE, which must be at
most 75 characters and outside the system temp directories (the common brief's measurement rule): from 80 characters
Python's multiprocessing would create its directory under the system one. The probe refuses any other base, tests no
TMPDIR longer than 75, counts the system temp directory's ``pymp-*`` entries before and after (a read), and removes
everything it made.
"""

import glob
import os
import shutil
import socket
import subprocess
import sys
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

BASE = str(Path.home()) + "/Development/python/Juniper/juniper-ml/tmp/r11a"
SYS_TMP = "/" + "tmp"


def bind_at(n):
    path = BASE + "/" + "x" * (n - len(BASE) - 1)
    assert len(path.encode()) == n
    s = socket.socket(socket.AF_UNIX)
    try:
        s.bind(path)
        ok = "binds"
    except OSError as exc:
        ok = f"fails: {type(exc).__name__}: {exc}"
    finally:
        s.close()
        if os.path.lexists(path):
            os.unlink(path)
    return ok


CHILD = r"""
import multiprocessing as mp, os, sys
def f():
    return None
if __name__ == "__main__":
    ctx = mp.get_context("forkserver")
    p = ctx.Process(target=f)
    p.start(); p.join()
    import multiprocessing.forkserver as fsm
    addr = fsm._forkserver._forkserver_address
    td = os.environ["TMPDIR"]
    print(len(td), len(addr), addr.startswith(td + "/pymp-"), os.path.basename(os.path.dirname(addr))[:5], os.path.basename(addr)[:5], len(os.path.basename(addr)) - 5, p.exitcode)
"""


def main():
    if len(BASE) > 75 or BASE.startswith((SYS_TMP + "/", "/var/tmp/")):
        raise SystemExit("refusing base")
    before = len(glob.glob(SYS_TMP + "/pymp-*"))
    os.makedirs(BASE, exist_ok=True)
    print(f"python {sys.version.split()[0]}; base {len(BASE)} chars")
    for n in (106, 107, 108):
        print(f"AF_UNIX path of {n} bytes: {bind_at(n)}")
    child = os.path.join(BASE, "child.py")
    with open(child, "w", encoding="utf-8") as fh:
        fh.write(CHILD)
    for length in (len(BASE), 70, 75):
        td = BASE if length == len(BASE) else BASE + "/" + "y" * (length - len(BASE) - 1)
        assert len(td) == length <= 75
        os.makedirs(td, exist_ok=True)
        env = {"PATH": "/usr/bin:/bin", "TMPDIR": td, "HOME": os.environ.get("HOME", "")}
        r = subprocess.run([sys.executable, "-I", child], env=env, cwd=BASE, capture_output=True, text=True, timeout=60)
        left = [d for d in os.listdir(td) if d.startswith("pymp-")]
        print(f"TMPDIR {length}: out={r.stdout.strip()!r} rc={r.returncode} err={r.stderr.strip()[-160:]!r} pymp-left={left}")
    after = len(glob.glob(SYS_TMP + "/pymp-*"))
    shutil.rmtree(BASE)
    print(f"system temp pymp-* entries before {before}, after {after}; base removed: {not os.path.exists(BASE)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

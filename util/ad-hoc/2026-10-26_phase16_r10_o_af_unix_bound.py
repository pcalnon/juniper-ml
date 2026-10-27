# Archived 2026-10-26: Phase 16 review, round 10, The orchestrator of round 10 (its re-derivations: the G-TMP exposure and pass split, the whole scope against #2360's baseline, and the AF_UNIX bound) (lane 'o').
# Its own probe, copied from the lane's scratch path 'af_unix_bound.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# Edited 2026-10-26 by hand for CodeQL's unused-import, in a form util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py refuses: line 36 dropped `util` from its import; nothing else changed. The docstring's "76 characters or more" should read 80: the code refuses len(base) + 28 >= 108 (round 11, Lane 16P-R11A).
"""Measure the AF_UNIX bind bound and the forkserver's socket-path length under a short base (binds in scratch only).

Run with JuniperCascor1's python: python -I af_unix_bound.py <base dir>. It REFUSES a base of 76 characters or more
for the arbitrary_address() part only when that base would make multiprocessing fall back to the system temp dir
(len + 28 >= 108), so nothing is ever created outside <base>. Round 10 (orchestrator): a first version run with a
128-character base made multiprocessing create, then remove at exit, a pymp-* directory under the system temp dir.
"""

import os
import socket
import sys

base = os.path.abspath(sys.argv[1])
if len(base) + 28 >= 108:
    raise SystemExit(f"refusing: a base of {len(base)} characters would make multiprocessing fall back to the system temp dir")
os.makedirs(base, exist_ok=True)
for n in (106, 107, 108, 109):
    need = n - len(base) - 1
    path = os.path.join(base, "s" * need)
    s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    try:
        s.bind(path)
        print(f"path len {len(path)}: binds")
        os.unlink(path)
    except OSError as e:
        print(f"path len {len(path)}: {e}")
    finally:
        s.close()

os.environ["TMPDIR"] = base
import tempfile  # noqa: E402  (after TMPDIR is set, so gettempdir() reads it)
from multiprocessing import connection  # noqa: E402

tempfile.tempdir = None
addr = connection.arbitrary_address("AF_UNIX")
inside = addr.startswith(base + os.sep)
print(f"TMPDIR len {len(base)} -> forkserver address len {len(addr)} (TMPDIR + {len(addr) - len(base)}), under TMPDIR: {inside}")
s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
try:
    s.bind(addr)
    print("  that address binds")
    os.unlink(addr)
except OSError as e:
    print(f"  that address does not bind: {e}")
finally:
    s.close()

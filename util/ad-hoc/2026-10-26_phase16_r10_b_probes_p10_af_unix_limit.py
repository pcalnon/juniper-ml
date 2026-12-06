# Archived 2026-10-26: Phase 16 review, round 10, Lane 16P-R10B (adversarial on round 9's changes: the leg restart, what ends the /tmp writes, the reaper check, the G-TMP landing step and O13) (lane 'b').
# Its own probe, copied from the lane's scratch path 'probes/p10_af_unix_limit.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""The longest AF_UNIX path this interpreter and kernel bind, and the temp-dir length at which multiprocessing's
forkserver socket stops fitting (Lane 16P-R10B, round 10 of Phase 16's review).

Usage: python3 -I p10_af_unix_limit.py <empty scratch subdirectory>
Binds relative names of 105 to 110 characters inside the given directory (the length limit applies to the address
string, so a relative name measures it without a short absolute path), then removes each socket file. Reads
multiprocessing's util.py and connection.py constants from the running interpreter.
"""

import inspect
import os
import re
import socket
import sys
from multiprocessing import connection, util


def main():
    os.chdir(sys.argv[1])
    longest = None
    for n in range(105, 111):
        name = "s" * n
        sock = socket.socket(socket.AF_UNIX)
        try:
            sock.bind(name)
            longest = n
            print(f"bind {n:3d} chars: OK")
        except OSError as exc:
            print(f"bind {n:3d} chars: {exc.__class__.__name__}: {exc}")
        finally:
            sock.close()
            if os.path.lexists(name):
                os.unlink(name)
    src = inspect.getsource(connection.arbitrary_address)
    m = re.search(r"urandom\((\d+)\)\.hex\(\)", src)
    hex_len = 2 * int(m.group(1)) if m else None
    sock_part = len("/sock-") + (hex_len or 8)
    pymp_part = len("/pymp-") + 8
    print(f"interpreter {sys.version.split()[0]}; util._SUN_PATH_MAX={util._SUN_PATH_MAX}; util's own budget: len(base) + 14 + 14 < {util._SUN_PATH_MAX}")
    print(f"arbitrary_address socket name: 'sock-' + {hex_len} hex characters -> the socket path is len(base) + {pymp_part} + {sock_part} = len(base) + {pymp_part + sock_part}")
    print(f"util falls back to /tmp when len(base) >= {util._SUN_PATH_MAX - 28}")
    if longest is not None:
        print(f"the longest path bound here is {longest}, so the forkserver socket fits only while len(base) <= {longest - pymp_part - sock_part}")
        print(f"so a base of {longest - pymp_part - sock_part + 1} to {util._SUN_PATH_MAX - 29} characters neither falls back nor binds")


if __name__ == "__main__":
    main()

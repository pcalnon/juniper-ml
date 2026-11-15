#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF/lsfiles_stub.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Fork F (Lane 16P-R34A): a stand-in for `git -C <root> ls-files -z -- <dirs>` on an extracted, non-git scratch tree.

main's G-TMP checker takes its git program from the `GIT` environment variable and asks it only for
`ls-files -z -- <scope dirs>`. This prints the NUL-separated path list named by the environment variable
`F_LSFILES_LIST` (prepared from `git ls-tree -r <tree>` by f_baseline_dryrun.py), filtered to the directories asked
for, and nothing else. It runs no git and writes nothing.
"""
import os
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


args = sys.argv[1:]
if "ls-files" not in args or "--" not in args:
    sys.stderr.write("lsfiles_stub: only `ls-files -z -- <dirs>` is emulated\n")
    sys.exit(2)
dirs = set(args[args.index("--") + 1 :])
data = _p16_read(os.environ["F_LSFILES_LIST"], "rb").split(b"\0")
out = [p for p in data if p and p.split(b"/", 1)[0].decode() in dirs]
sys.stdout.buffer.write(b"\0".join(out) + (b"\0" if out else b""))

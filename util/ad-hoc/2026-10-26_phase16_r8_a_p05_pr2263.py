#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 8, Lane 16P-R8A (replay and re-derivation of round 7's pass, records, probes and gate helpers) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p05_pr2263.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R8A probe 05: #2263's head and commits from saved `gh api` GETs. Prints refs, shas, dates and
subjects only (never author or committer identities).

usage: p05_pr2263.py <pulls/2263 json> <pulls/2263/commits json>
"""

import json
import sys


def main():
    with open(sys.argv[1], encoding="utf-8") as fh:
        pr = json.load(fh)
    with open(sys.argv[2], encoding="utf-8") as fh:
        commits = json.load(fh)
    print(f"state={pr.get('state')} merged_at={pr.get('merged_at')} merge_commit_sha={pr.get('merge_commit_sha')}")
    print(f"head.ref={pr['head'].get('ref')} head.sha={pr['head'].get('sha')} base.ref={pr['base'].get('ref')} base.sha={pr['base'].get('sha')}")
    print(f"commits={pr.get('commits')} changed_files={pr.get('changed_files')}")
    for c in commits:
        msg = c["commit"]["message"].splitlines()[0]
        print(f"  {c['sha'][:12]} parents={[p['sha'][:8] for p in c.get('parents', [])]} committed={c['commit']['committer'].get('date')} subject={msg[:110]!r}")
    targets = ("c626e847", "190c896c")
    print(f"any commit is a Phase 12 freeze: {any(c['sha'].startswith(t) for c in commits for t in targets)}")


if __name__ == "__main__":
    sys.exit(main())

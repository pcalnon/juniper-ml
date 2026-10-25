# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-B (adversarial: what the port adds, and how it fits main) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'probe_relocation_tally.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed, 0 unused import(s), 0 unread global(s) renamed.
"""Lane 16P-B probe: tally the Phase 16 relocator's JSONL by status and file, and list any row whose status
or fields suggest a changed hunk (anything other than MOVED / UNCHANGED / SKIPPED)."""
import collections
import json
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


rows = [json.loads(ln) for ln in _p16_lines(sys.argv[1]) if ln.strip()]
print("rows:", len(rows))
print("keys of a row:", sorted(rows[0].keys()))
st = collections.Counter(r.get("status") for r in rows)
print("status:", dict(st))
by_file = collections.defaultdict(collections.Counter)
for r in rows:
    by_file[r.get("file") or r.get("path") or "?"][r.get("status")] += 1
for f, c in sorted(by_file.items()):
    print(f"  {f}: {dict(c)}")
odd = [r for r in rows if r.get("status") not in ("MOVED", "UNCHANGED", "SKIPPED")]
print("other statuses:", len(odd))
for r in odd[:10]:
    print("  ", r)
skipped = [r for r in rows if r.get("status") == "SKIPPED"]
print("SKIPPED reasons:", collections.Counter(str(r.get("reason") or r.get("note") or "")[:60] for r in skipped))

# Archived 2026-10-29: Phase 16 review, round 19, Lane 16P-R19A (replay and re-derivation of round 18's generated pass, its template's assembly, records, probes and its two hand edits) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p10_precommit_db.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 19, lane A, probe 10: map pre-commit's cached repo directories to their repository and revision, read-only.

Opens ~/.cache/pre-commit/db.db with SQLite in read-only URI mode and prints every row whose repo names
pre-commit-hooks, with its cache directory and whether that directory holds pre_commit_hooks/detect_private_key.py.

Usage: python3 p10_precommit_db.py
"""

import sqlite3
from pathlib import Path

db = Path.home() / ".cache" / "pre-commit" / "db.db"
con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
rows = con.execute("SELECT repo, ref, path FROM repos").fetchall()
con.close()
print(f"rows: {len(rows)}")
for repo, ref, path in rows:
    if "pre-commit-hooks" in repo:
        dpk = Path(path) / "pre_commit_hooks" / "detect_private_key.py"
        print(f"{repo} {ref} -> {path} (detect_private_key.py: {dpk.is_file()})")

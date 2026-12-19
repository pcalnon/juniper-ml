#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 7, Lane 16P-R7B (adversarial on round 6's changes: the reaper rule, the trio, the holders and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p05_doclinks_run.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R7B probe p05: run the repo's own doc-link validator (juniper-doc-tools from the base tree's source)
over an extracted frozen tree, with CI's exact arguments (ci.yml "Validate Documentation Links").

Usage: p05_doclinks_run.py <doc-tools-src-dir> <tree-root>"""
import sys

src, tree = sys.argv[1], sys.argv[2]
sys.path.insert(0, src)
from juniper_doc_tools.cli import main  # noqa: E402

args = ["--repo-root", tree]
for d in ("templates", "history", "legacy", "pull_requests", "releases", "analysis", "fixes", "development", "CHANGELOG.md"):
    args += ["--exclude", d]
args += ["--cross-repo", "skip"]
sys.exit(main(args))

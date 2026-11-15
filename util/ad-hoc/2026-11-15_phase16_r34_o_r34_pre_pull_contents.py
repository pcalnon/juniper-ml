# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_pre_pull_contents.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 34, pre-launch pass (the orchestrator's fork): say what each pull of a primary brought, without touching the
primaries: for each row of a rows file, ``repo old new when``, ask GitHub's compare API for ``old...new`` (a ``gh api``
GET) and print the row, the commits' count and the PR numbers in their subjects, the files' count, the count under each
top-level directory, and the files that are source rather than tests, CI, documentation or locks: for juniper-canopy
and juniper-cascor those under ``src/`` outside ``src/tests/``, for juniper-data those under ``juniper_data/`` outside
``juniper_data/tests/``, and for the others those ending in ``.py`` outside a ``tests`` directory. The compare API
lists at most 300 files; a row that reaches it is marked. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/o/r34_pre_pull_contents.py <rows file>
Blank lines and lines opening with ``#`` are skipped. It writes nothing.
"""

import json
import re
import subprocess  # nosec B404 - runs gh with fixed argv
import sys
from collections import Counter
from pathlib import Path


def source(repo, path):
    if repo in ("juniper-canopy", "juniper-cascor"):
        return path.startswith("src/") and not path.startswith("src/tests/")
    if repo == "juniper-data":
        return path.startswith("juniper_data/") and not path.startswith("juniper_data/tests/")
    return path.endswith(".py") and "/tests/" not in f"/{path}" and not path.startswith("tests/")


def main():
    rows = [ln.split() for ln in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.startswith("#")]
    for repo, old, new, when in rows:
        r = subprocess.run(["gh", "api", f"repos/pcalnon/{repo}/compare/{old}...{new}"], capture_output=True, text=True, check=False)  # nosec B603 B607 - fixed argv
        if r.returncode != 0:
            print(f"{when} {repo} {old} -> {new}: compare failed: {r.stderr.strip()[:160]}")
            continue
        d = json.loads(r.stdout)
        subjects = [c["commit"]["message"].split("\n")[0] for c in d.get("commits", [])]
        prs = sorted({int(n) for s in subjects for n in re.findall(r"\(#(\d+)\)\s*$", s)})
        files = [f["filename"] for f in d.get("files", [])]
        tops = Counter(p.split("/")[0] if "/" in p else "(root)" for p in files)
        src = [p for p in files if source(repo, p)]
        mark = " (the API's 300-file limit reached)" if len(files) >= 300 else ""
        print(f"{when} {repo} {old} -> {new}: status {d.get('status')}, {d.get('total_commits')} commit(s), PRs {prs}, {len(files)} file(s){mark}, by top level {dict(sorted(tops.items()))}")
        print(f"    source files {len(src)}: {src[:12]}{' ...' if len(src) > 12 else ''}")


if __name__ == "__main__":
    main()

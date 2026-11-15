# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_rd_trio_spans.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 34's fork: GitHub's compare of each trio primary's span since O13's close (the pulls of 2026-11-13 09:49:59Z
to 09:50:09Z): commits, files, and the files outside tests under each package's source root. Read-only ``gh api``
GETs; writes nothing. Usage:
    python3 -B tmp/phase16-round34/orch/fork_rd/rd_trio_spans.py
"""

import json
import subprocess  # nosec B404 - fixed gh read commands

SPANS = (
    ("juniper-canopy", "ee265fde", "55ac2168", "src/", "src/tests/"),
    ("juniper-cascor", "b9167bdc", "66b39a5c", "src/", "src/tests/"),
    ("juniper-data", "c68e6b4c", "3cf8867c", "juniper_data/", "juniper_data/tests/"),
    ("juniper-data-client", "3cd855d1", "b45aafbb", "juniper_data_client/", "tests/"),
)


def main():
    for repo, a, b, root, tests in SPANS:
        r = subprocess.run(["gh", "api", f"repos/pcalnon/{repo}/compare/{a}...{b}", "--jq", "{n: (.commits|length), msgs: [.commits[].commit.message|split(\"\\n\")[0]], files: [.files[].filename]}"], capture_output=True, text=True, check=False)  # nosec B603 B607
        d = json.loads(r.stdout or "{}")
        files = d.get("files", [])
        code = [f for f in files if f.startswith(root) and not f.startswith(tests)]
        print(f"{repo} {a}...{b}: {d.get('n')} commits, {len(files)} files; under {root} outside tests: {code}")
        for m in d.get("msgs", []):
            print(f"    {m[:110]}")


if __name__ == "__main__":
    main()

# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_pre_main_cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 35's pre-launch pass (orchestrator, session 71f42d9f): read, for each juniper-ml commit given, the blob ids of
the files the branch cites from ``main`` (gate G-TMP's checker and baseline, ``ci.yml``, ``AGENTS.md``,
``docs/REFERENCE.md``) and ``AGENTS.md``'s suite count; then, with ``--needles``, print every line of the branch's
living documents at the freeze that names one of the needles, with its file and line number, so that each cite of a
moved fact can be judged bounded or false. Reads only; writes nothing. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round36/o/r36_pre_main_cites.py <commit> [<commit> ...] [--needles n1,n2,...] [--rev 57ab577a]
"""

import re
import subprocess  # nosec B404 - runs git with fixed argv
import sys

FILES = (
    "util/tmp_path_literal_check.py",
    "conf/tmp_path_literal_baseline.json",
    ".github/workflows/ci.yml",
    "AGENTS.md",
    "docs/REFERENCE.md",
)
LIVING = (
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md",
)


def git(*argv):
    r = subprocess.run(["git", *argv], capture_output=True, text=True, check=False)  # nosec B603 B607 - fixed argv
    return r.stdout


def main():
    args = sys.argv[1:]
    needles = []
    rev = "57ab577a"
    if "--needles" in args:
        i = args.index("--needles")
        needles = [n for n in args[i + 1].split(",") if n]
        del args[i : i + 2]
    if "--rev" in args:
        i = args.index("--rev")
        rev = args[i + 1]
        del args[i : i + 2]
    for c in args:
        print(f"== {c} ({git('log', '-1', '--format=%cI %s', c).strip()[:100]})")
        for f in FILES:
            print(f"  {f}: {git('rev-parse', '--short=8', f'{c}:{f}').strip()}")
        m = re.search(r"full ordered list of ([0-9]+)", git("show", f"{c}:AGENTS.md"))
        print(f"  AGENTS.md suite count: {m.group(1) if m else '-'}")
    if needles:
        pat = re.compile("|".join(re.escape(n) for n in needles))
        for f in LIVING:
            text = git("show", f"{rev}:{f}")
            for n, line in enumerate(text.split("\n"), 1):
                if pat.search(line):
                    hits = sorted(set(pat.findall(line)))
                    print(f"{f.rsplit('/', 1)[-1][:60]}:{n} [{','.join(hits)}] {line.strip()[:220]}")


if __name__ == "__main__":
    main()

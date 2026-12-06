# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_pre_sweep_paras.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 34, pre-launch pass (the orchestrator's fork): digest ``r34_pre_sweep.py``'s outputs. For each class named, and
for one of the two lists (``living``, the default, or ``handoffs``), print each distinct paragraph that matched, as
``path:first-last xN | <the paragraph's first line, cut to 120 characters>``, the ledger's paragraphs inside its
Consensus record's entries for rounds 1 to 32 (lines 14330 to 17384 at ``4963cb52``) left out unless ``--all`` is
given, so that every place a phrase class stands is read once, by where it starts. Reads the sweep outputs in
``tmp/phase16-round34/orch/fork_pre/`` and the swept files; writes nothing. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/o/r34_pre_sweep_paras.py [--handoffs] [--all] <class> [...]
"""

import re
import sys
from collections import Counter
from pathlib import Path

PRE = Path("tmp/phase16-round34/orch/fork_pre")
LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
OLD = (14330, 17384)
SHORT = {
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md": "h1025",
    LEDGER: "ledger",
    "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md": "prdraft",
    "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md": "archive",
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md": "parent",
}


def main():
    args = sys.argv[1:]
    which = "handoffs" if "--handoffs" in args else "living"
    every = "--all" in args
    cache = {}
    for name in [a for a in args if not a.startswith("--")]:
        text = (PRE / f"sweep_{name}.txt").read_text(encoding="utf-8")
        section = ""
        for chunk in text.split("== "):
            if chunk.startswith(which + " "):
                section = chunk
        seen = Counter()
        order = []
        for ln in section.splitlines():
            m = re.match(r"(\S+?):(\d+)-(\d+): ", ln)
            if not m:
                continue
            path, a, b = m.group(1), int(m.group(2)), int(m.group(3))
            if not every and path == LEDGER and OLD[0] <= a <= OLD[1]:
                continue
            key = (path, a, b)
            if key not in seen:
                order.append(key)
            seen[key] += 1
        print(f"### {name} ({which}): {len(order)} paragraph(s), {sum(seen.values())} match(es)")
        for path, a, b in order:
            if path not in cache:
                cache[path] = Path(path).read_text(encoding="utf-8").split("\n")
            first = cache[path][a - 1].strip()
            short = SHORT.get(path, path.rsplit("/", 1)[-1].replace("HANDOFF_", "").replace("_canopy-phase16-", " ")[:44])
            print(f"{short}:{a}-{b} x{seen[(path, a, b)]} | {first[:120]}")


if __name__ == "__main__":
    main()

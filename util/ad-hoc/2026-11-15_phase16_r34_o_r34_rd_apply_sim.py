# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_rd_apply_sim.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 34's fork: apply a built spec's EXACT blocks, in order, to in-memory copies of the eight files (each old text
once in the original and once at its turn, as the generated pass requires), a ``{{+ NAME}}`` tail standing in as a
marker line, and report per file the substitutions, the added lines over 118 that are not one code span alone, the
added lines with an odd number of backticks, and any placeholder left. Reads files only; writes nothing. Usage, from
the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/orch/fork_rd/rd_apply_sim.py <spec>
"""

import re
import sys
from pathlib import Path

ORCH = Path("tmp/phase16-round34/orch")


def blocks(spec):
    out, cur, mode = [], None, None
    for ln in Path(spec).read_text(encoding="utf-8").split("\n"):
        if ln.startswith("@@ EXACT "):
            cur = {"const": ln.split()[2], "old": [], "new": []}
            out.append(cur)
            mode = None
        elif cur is not None and ln == "<<<":
            mode = "old"
        elif cur is not None and ln == ">>>":
            mode = "new"
        elif cur is not None and mode:
            cur[mode].append(ln)
    for b in out:
        while b["new"] and b["new"][-1] == "":
            b["new"].pop()
    return out


def main():
    consts = dict(re.findall(r'^([A-Z_0-9]+) = "([^"]+)"', (ORCH / "template_mid_consts.txt").read_text(encoding="utf-8"), re.M))
    texts = {c: Path(p).read_text(encoding="utf-8") for c, p in consts.items()}
    orig = dict(texts)
    per = {}
    for k, b in enumerate(blocks(sys.argv[1])):
        old = "\n".join(b["old"])
        new = "\n".join(ln if not ln.startswith("{{+ ") else f"<<CONST {ln[4:-2]}>>" for ln in b["new"])
        c = b["const"]
        if orig[c].count(old) != 1 or texts[c].count(old) != 1:
            print(f"block {k} {c}: old occurs {orig[c].count(old)} in the original, {texts[c].count(old)} at its turn")
            continue
        texts[c] = texts[c].replace(old, new, 1)
        per[c] = per.get(c, 0) + 1
        added = [ln for ln in b["new"] if ln not in b["old"] and not ln.startswith("{{+ ")]
        for ln in added:
            body = ln.strip().lstrip(">").strip()
            single_span = body.startswith("`") and body.count("`") == 2
            if len(ln) > 118 and not single_span and c != "PR_DRAFT":
                print(f"block {k} {c}: added line {len(ln)} wide: {ln[:90]!r}")
            if ln.count("`") % 2:
                print(f"block {k} {c}: odd backticks: {ln[:90]!r}")
            if re.search(r"@@[A-Z][A-Z0-9_]*@@", ln):
                print(f"block {k} {c}: placeholder {re.findall(r'@@[A-Z][A-Z0-9_]*@@', ln)}")
    print("substitutions per file:", per, "total", sum(per.values()))


if __name__ == "__main__":
    main()

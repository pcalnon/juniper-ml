# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'fc_sweep_cmp.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by hand in round 34 with the header of util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py, after round 34's lane-o archive had run.
"""Check fork of session 65eabfc3: compare, class by class, the fork's sweep before the pass (``orch/fork_rd/sweep_<class>.txt``,
on ``1e5ac104``) with ``r34_sweep_classes.py``'s on the applied tree (``orch/r34_para_sweep_<class>_<suffix>.txt``), by
each hit's file and snippet (paragraph line ranges move with the pass), and print every hit the pass left unchanged,
so that each can be judged: a living statement still stale, a dated record left as its round's, or one round 34's
record names. Reads only; writes nothing. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/orch/fork_check/fc_sweep_cmp.py <suffix>
"""

import ast
import re
import sys
from pathlib import Path

ORCH = Path("tmp/phase16-round34/orch")
HIT = re.compile(r"^(\S+?):(\d+)-(\d+): (.*)$")


def hits(path):
    out = []
    for ln in path.read_text(encoding="utf-8").splitlines():
        m = HIT.match(ln)
        if m:
            out.append((m.group(1), int(m.group(2)), int(m.group(3)), m.group(4).strip()))
    return out


def main():
    sfx = sys.argv[1]
    tree = ast.parse((ORCH / "fork_rd/rd_sweep.py").read_text(encoding="utf-8"))
    classes = [n for n in tree.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "CLASSES"][0]
    names = list(ast.literal_eval(classes.value))
    total_unchanged = 0
    for name in names:
        pre = hits(ORCH / f"fork_rd/sweep_{name}.txt")
        post = hits(ORCH / f"r34_para_sweep_{name}_{sfx}.txt")
        pre_keys = {(f, s) for f, _a, _b, s in pre}
        unchanged = [(f, a, b, s) for f, a, b, s in post if (f, s) in pre_keys]
        new = len(post) - len(unchanged)
        gone = len(pre) - len(unchanged)
        total_unchanged += len(unchanged)
        print(f"== {name}: before {len(pre)}, after {len(post)} (new or changed {new}, unchanged {len(unchanged)}, gone or changed {gone})")
        for f, a, b, s in unchanged:
            print(f"   UNCHANGED {f.rsplit('/', 1)[-1][:60]}:{a}-{b}: {s[:170]}")
    print(f"unchanged hits in all: {total_unchanged}")


if __name__ == "__main__":
    main()

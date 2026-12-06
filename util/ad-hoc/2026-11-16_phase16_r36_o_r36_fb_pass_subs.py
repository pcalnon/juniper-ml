# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_fb_pass_subs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 35's brief fork: list round 34's pass's substitutions by file, from its ``SUBS`` list (each a tuple whose
first element names a file constant), with the comment line above each tuple, so that the briefs give each file's
count. Reads the pass at ``57ab577a`` by ``git show``; parses with ``ast``; runs nothing of it. Usage, from the
worktree root:
    python3 -B tmp/phase16-round35/orch/fork_briefs/fb_pass_subs.py
"""

import ast
import collections
import subprocess  # nosec B404 - runs git show with fixed argv

PASS = "util/ad-hoc/2026-11-15_phase16_ledger_round34_corrections.py"
src = subprocess.run(["git", "show", f"57ab577a:{PASS}"], capture_output=True, text=True, check=True).stdout  # nosec B603 B607
tree = ast.parse(src)
lines = src.split("\n")
subs = None
for node in tree.body:
    if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "SUBS" for t in node.targets):
        subs = node.value
counts = collections.Counter()
for i, elt in enumerate(subs.elts, 1):
    first = elt.elts[0]
    name = first.id if isinstance(first, ast.Name) else ast.unparse(first)
    counts[name] += 1
    above = lines[elt.lineno - 2].strip()
    print(f"{i:2d} {name:12s} :{elt.lineno} {above[:150]}")
print(dict(counts), sum(counts.values()))

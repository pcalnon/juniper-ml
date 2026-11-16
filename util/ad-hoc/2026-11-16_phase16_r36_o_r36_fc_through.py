# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'fc_through.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by hand in round 36 with the header of util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py, after round 36's lane-o archive had run.
"""Round 36's check fork (session 5c37c94e): sort round 36's 116 lane-o scripts (``tmp/phase16-round36/o/*.py`` and
``*.bash``) into: ran by name (the given tools-run output's RAN lines); ran only through another (named in the CODE,
not the docstring, of a tool that ran, or of a fork's probe that ran under its own name outside ``o/``, iteratively;
each with its callers); ran under the name it was written with, outside ``o/`` (the ``o/`` copies of the forks' probes,
``r36_fbpre_*``, ``r36_ft_*``, ``r36_rd_*``, whose originals in ``orch/fork_briefs/``, ``orch/fork_tools/`` and
``orch/fork_rd/`` a Bash command of the given transcripts ran, with the first time); and never ran. A docstring is a
module's first string; a tool named only in docstrings is reported as such. Read-only. Usage, from the juniper-ml
worktree root:
    python3 -B tmp/phase16-round36/orch/fork_check/fc_through.py <tools-run output> <transcript.jsonl> [...]
"""

import ast
import json
import re
import sys
from pathlib import Path

O = Path("tmp/phase16-round36/o")
ORCH = Path("tmp/phase16-round36/orch")
NAME = re.compile(r"r36_[a-z0-9_]+\.(?:py|bash)")
FORK_DIRS = {"fbpre": ("fork_briefs", "fb"), "ft": ("fork_tools", "ft"), "rd": ("fork_rd", "rd")}
# Tools that name other tools in their code only to edit, copy, scan or skip them, never to run or load them: their
# references are not calls (the move tool's old and new texts, the repoint's SKIP and EXTRA sets, the copy tools').
NOT_CALLERS = {"r36_move_tools.py", "r36_repoint_paths.py", "r36_was_now.py", "r36_dead_paths.py", "r36_copy_tools.py",
               "r36_copy_fork_scripts.py", "r36_tools_run.py"}


def code_text(path):
    text = path.read_text(encoding="utf-8")
    if path.suffix != ".py":
        return text, ""
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return text, ""
    if tree.body and isinstance(tree.body[0], ast.Expr) and isinstance(getattr(tree.body[0], "value", None), ast.Constant):
        lines = text.split("\n")
        a, b = tree.body[0].lineno, tree.body[0].end_lineno
        return "\n".join(lines[:a - 1] + lines[b:]), "\n".join(lines[a - 1:b])
    return text, ""


def bash_runs(transcripts):
    """Every Bash command in the transcripts: (session label, line, time, command)."""
    out = []
    for t in transcripts:
        label = Path(t).stem[:14]
        with open(t, encoding="utf-8", errors="replace") as fh:
            for n, raw in enumerate(fh, 1):
                try:
                    rec = json.loads(raw)
                except json.JSONDecodeError:
                    continue
                msg = rec.get("message") if isinstance(rec, dict) else None
                if not isinstance(msg, dict) or msg.get("role") != "assistant" or not isinstance(msg.get("content"), list):
                    continue
                for b in msg["content"]:
                    if isinstance(b, dict) and b.get("type") == "tool_use" and b.get("name") == "Bash":
                        out.append((label, n, rec.get("timestamp"), str(b.get("input", {}).get("command", ""))))
    return out


def main():
    ran = set()
    for line in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
        if line.startswith("RAN"):
            ran.add(line.split()[1])
    runs = bash_runs(sys.argv[2:])
    tools = sorted([p.name for p in O.glob("*.py")] + [p.name for p in O.glob("*.bash")])
    refs, docrefs = {}, {}
    for name in tools:
        code, doc = code_text(O / name)
        refs[name] = set(NAME.findall(code)) - {name}
        docrefs[name] = set(NAME.findall(doc)) - {name}
    # The forks' probes that ran under their own names outside o/.
    own = {}
    for name in tools:
        for infix, (sub, prefix) in FORK_DIRS.items():
            if name.startswith(f"r36_{infix}_"):
                orig = f"tmp/phase16-round36/orch/{sub}/{prefix}_{name[len('r36_' + infix + '_'):]}"
                invoke = re.compile(r"(?:^|[\s;&|(])(?:python3?|bash)\s+(?:-\S+\s+)*" + re.escape(orig) + r"(?:\s|$)")
                hits = sorted((ts or "", lab, n) for lab, n, ts, cmd in runs if invoke.search(cmd))
                if hits:
                    ts, lab, n = hits[0]
                    own[name] = (lab, n, ts)
    # Callers: tools that ran by name, and the originals of the forks' probes that ran (their code read from o/'s copy).
    active = set(ran) | set(own)
    through = {}
    changed = True
    while changed:
        changed = False
        for caller in sorted(active - NOT_CALLERS):
            for callee in refs.get(caller, ()):
                if callee in tools and callee not in ran and callee not in own:
                    if callee not in through:
                        through[callee] = set()
                        changed = True
                    if caller not in through[callee]:
                        through[callee].add(caller)
                        changed = True
        active = set(ran) | set(own) | set(through)
    never = [t for t in tools if t not in ran and t not in own and t not in through]
    print(f"ran by name: {len(ran)}")
    print(f"ran under their own names outside o/: {len(own)}")
    for name, (lab, n, ts) in sorted(own.items()):
        print(f"    {name}: first {lab} line {n} {ts}")
    print(f"ran only through another: {len(through)}")
    for name, callers in sorted(through.items()):
        print(f"    {name}: through {', '.join(sorted(callers))}")
    print(f"never ran: {len(never)}")
    for name in never:
        named_by = sorted(c for c in tools if name in refs.get(c, ()))
        doc_by = sorted(c for c in tools if name in docrefs.get(c, ()))
        extra = (f"; named in the code of {', '.join(named_by)}" if named_by else "") + (f"; in docstrings of {', '.join(doc_by)}" if doc_by else "")
        print(f"    {name}{extra}")
    print(f"TOTAL {len(ran)} + {len(own)} + {len(through)} + {len(never)} = {len(ran) + len(own) + len(through) + len(never)} of {len(tools)}")


if __name__ == "__main__":
    main()

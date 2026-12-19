# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_writer_version.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 32 (orchestrator): recover a handoff's writer's version from the transcript of the session that wrote it,
since round 31 kept no pre-banner copy of the two handoffs it bannered (r30f and r31rp; round 30 had kept
``r29f_before_banner.md`` and ``r30rp_before_banner.md``). Lists each Write, Edit or MultiEdit tool call in the
transcript (subagents' transcripts are not read) whose ``file_path`` ends with the given file name, as ``line timestamp
tool length``, printing none of its text; with ``--out``, replays them in order (a Write sets the text, an Edit
replaces its ``old_string`` once, or every time under ``replace_all``) and writes the result there, refusing an edit
whose old string is absent. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/o/r34_writer_version.py <transcript.jsonl> <file name> [--out <path>]
"""

import json
import sys
from pathlib import Path


def calls(path, name):
    """Each tool call once, by its ``id``: a call can stand in more than one record (a timestamped ``assistant`` record
    and an untimed copy, as r31rp's Edit does at lines 1390 and 1392 of session ``80aca1e5``'s transcript)."""
    found, seen = [], set()
    with path.open(encoding="utf-8", errors="replace") as fh:
        for n, line in enumerate(fh, 1):
            if name not in line:
                continue
            try:
                j = json.loads(line)
            except ValueError:
                continue
            content = (j.get("message") or {}).get("content")
            if not isinstance(content, list):
                continue
            for part in content:
                if not isinstance(part, dict) or part.get("type") != "tool_use":
                    continue
                inp = part.get("input") or {}
                if part.get("name") in ("Write", "Edit", "MultiEdit") and str(inp.get("file_path", "")).endswith("/" + name):
                    if part.get("id") in seen:
                        continue
                    seen.add(part.get("id"))
                    found.append((n, j.get("timestamp", ""), part.get("name"), inp))
    return found


def main():
    args = sys.argv[1:]
    out = None
    if "--out" in args:
        k = args.index("--out")
        out = Path(args[k + 1])
        del args[k : k + 2]
    path, name = Path(args[0]), args[1]
    text = None
    for n, ts, tool, inp in calls(path, name):
        size = len(inp.get("content", "")) if tool == "Write" else len(inp.get("new_string", ""))
        print(n, ts, tool, size)
        if tool == "Write":
            text = inp.get("content", "")
        elif tool == "Edit":
            if text is None or inp.get("old_string", "") not in text:
                sys.exit(f"line {n}: the edit's old string is absent from the replayed text")
            text = text.replace(inp["old_string"], inp.get("new_string", ""), -1 if inp.get("replace_all") else 1)
        else:
            sys.exit(f"line {n}: MultiEdit is not replayed")
    if out is not None:
        if text is None:
            sys.exit("no Write found")
        if out.exists():
            sys.exit(f"refusing to overwrite {out}")
        out.write_text(text, encoding="utf-8")
        print("wrote", out, len(text.splitlines()), "lines")


if __name__ == "__main__":
    main()

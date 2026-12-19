# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_rl_record_kind.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 34's relaunch (fork of session 07e7105d, phase 3): say what kind a plain-string ``user`` record is without
printing any of its text. For one transcript and each line number given, prints the record's ``type``, ``timestamp``,
the length of its content, the last component of its ``cwd`` and its ``gitBranch`` (where the session stood), the
values of the boolean or short enumerated keys that mark a record's origin (``isMeta``, ``isCompactSummary``,
``isSidechain``, ``userType``, ``origin``'s ``kind`` if a dict), and which of a fixed list of marker strings its
content begins with or holds. No other part of the record is printed.
Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/orch/fork_relaunch/rl_record_kind.py <transcript.jsonl> <line> [<line> ...]
"""

import json
import sys

MARKERS = [
    "<system-reminder>",
    "<task-notification>",
    "<local-command-stdout>",
    "<local-command-caveat>",
    "<command-name>",
    "<command-message>",
    "[Request interrupted",
    "API Error",
    "<bash-input>",
    "<bash-stdout>",
    "Caveat:",
    "Stop hook",
    "<user-prompt-submit-hook>",
    "<teammate-message",
    "<cross-session-message",
    "<agent-message",
    "<fork-boilerplate>",
]


def main():
    path = sys.argv[1]
    wanted = {int(a) for a in sys.argv[2:]}
    with open(path, encoding="utf-8", errors="replace") as fh:
        for n, line in enumerate(fh, 1):
            if n not in wanted:
                continue
            rec = json.loads(line)
            msg = rec.get("message") if isinstance(rec.get("message"), dict) else {}
            content = msg.get("content")
            text = content if isinstance(content, str) else ""
            origin = rec.get("origin")
            flags = {k: rec.get(k) for k in ("isMeta", "isCompactSummary", "isSidechain", "userType") if k in rec}
            if isinstance(origin, dict):
                flags["origin.kind"] = origin.get("kind")
            begins = [m for m in MARKERS if text.lstrip().startswith(m)]
            holds = [m for m in MARKERS if m in text and m not in begins]
            first = text.lstrip()[:1]
            cwd = str(rec.get("cwd", "")).rsplit("/", 1)[-1]
            print(f"{n} type={rec.get('type')} ts={rec.get('timestamp')} len={len(text)} cwd_last={cwd} branch={rec.get('gitBranch')} flags={flags} begins={begins} holds={holds} first_char_is_angle={first == '<'}")


if __name__ == "__main__":
    main()

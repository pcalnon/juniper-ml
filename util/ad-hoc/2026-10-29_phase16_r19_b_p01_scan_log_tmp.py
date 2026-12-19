#!/usr/bin/env python3
# Archived 2026-10-29: Phase 16 review, round 19, Lane 16P-R19B (adversarial on round 18's changes: the f039 relaunch's bar, the apply bar's reach, the canopy log's readers, f008 in a step list, the email-free reads of #2360's request, the menu, the G5 totals and the PR body draft's exception) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p01_scan_log_tmp.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R19B probe 1: scan the 64 undated util/ad-hoc/e2e_* files at c5350c98 (extracted under c535/) for
(a) readers of a canopy log (the trio's stdout log, canopy's internal logs, w3's log helpers) and
(b) anything that creates a temporary file or directory, follows TMPDIR, or defaults a path under the system temp dir.

Prints file:line and the matched line (truncated), grouped by category. Reads only the extracted copies.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "c535" / "util" / "ad-hoc"

SLASH_TMP = "/" + "tmp"
CATS = {
    "log_env": re.compile(r"JUNIPER_E2E_CANOPY_LOG|CANOPY_LOG\b"),
    "log_names": re.compile(r"juniper-canopy[^\"' ]*\.log|system\.log|canopy-\d*\.?log|canopy-<port>\.log|\.log[\"']"),
    "w3_helpers": re.compile(r"log_size|log_since|e2e_w3_params_driver|import w3|w3\."),
    "log_arg": re.compile(r"--log\b|add_argument\(\s*[\"']--log"),
    "tempfile": re.compile(r"tempfile|mkdtemp|mkstemp|TemporaryDirectory|NamedTemporaryFile|gettempdir|mktemp"),
    "tmpdir_env": re.compile(r"TMPDIR|\bTEMP\b|\bTMP\b"),
    "slash_tmp": re.compile(re.escape(SLASH_TMP) + r"(/|\b)"),
    "playwright_profile": re.compile(r"launch_persistent_context|user_data_dir|downloads_path|record_video|record_har|traces_dir|tracing\.start|\.screenshot\(|download\.save_as|save_as\("),
    "subprocess_env": re.compile(r"subprocess\.|Popen\(|os\.system\(|env=|os\.environ\.copy"),
}


def main():
    files = sorted(ROOT.glob("e2e_*"))
    print(f"files: {len(files)}")
    hits = {k: [] for k in CATS}
    for f in files:
        try:
            lines = f.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError as exc:
            print(f"cannot read {f.name}: {exc}")
            continue
        for i, ln in enumerate(lines, 1):
            for cat, rx in CATS.items():
                if rx.search(ln):
                    hits[cat].append(f"{f.name}:{i}: {ln.strip()[:170]}")
    which = sys.argv[1:] or list(CATS)
    for cat in which:
        print(f"\n===== {cat} ({len(hits[cat])})")
        for h in hits[cat]:
            print(h)
    return 0


if __name__ == "__main__":
    sys.exit(main())

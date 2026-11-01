#!/usr/bin/env python3
# Archived 2026-11-01: Phase 16 review, round 22, Lane 16P-R22B (adversarial on round 21's changes: the trio-stop copies' retention, the bar on the drivers' defaults and the menu, the reply and the stop, diff -q -Z, items 25 and 28 and the legs' backends, the texts once written for a live trio, O13 and its pulls' sweeps, the demo legs' copy, the records, the banners and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p07_diff_z_controls.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R22B p07: known-answer controls for `diff -q -Z` (and `-b`) on this host.

Writes control pairs under this lane's ctl/ directory (never /tmp) and prints each pair's exit status both ways
round. A pair differs ONLY by trailing whitespace or a final newline, so a fit "trailing whitespace aside"
comparison must exit 0 on every row.
"""
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
CTL = os.path.join(HERE, "ctl")

BASE = ["line one", "line two", "line three"]


def text(lines, final_nl=True):
    return "\n".join(lines) + ("\n" if final_nl else "")


def variant(line_idx, suffix):
    out = list(BASE)
    out[line_idx] = out[line_idx] + suffix
    return out


CASES = [
    ("final newline missing", text(BASE, False)),
    ("1 trailing space, line 1", text(variant(0, " "))),
    ("2 trailing spaces, line 1", text(variant(0, "  "))),
    ("3 trailing spaces, line 1", text(variant(0, "   "))),
    ("4 trailing spaces, line 1", text(variant(0, "    "))),
    ("1 trailing space, line 2", text(variant(1, " "))),
    ("2 trailing spaces, line 2", text(variant(1, "  "))),
    ("1 trailing space, last line", text(variant(2, " "))),
    ("2 trailing spaces, last line", text(variant(2, "  "))),
    ("1 trailing tab, line 1", text(variant(0, "\t"))),
    ("2 trailing tabs, line 1", text(variant(0, "\t\t"))),
    ("2 trailing spaces, last line, no final newline", text(variant(2, "  "), False)),
]


def run(flag, a, b):
    return subprocess.run(["diff", "-q", flag, a, b], capture_output=True, text=True).returncode


def main():
    os.makedirs(CTL, exist_ok=True)
    ref = os.path.join(CTL, "ref.txt")
    with open(ref, "w", encoding="ascii") as fh:
        fh.write(text(BASE))
    ver = subprocess.run(["diff", "--version"], capture_output=True, text=True).stdout.splitlines()[0]
    print(ver)
    print(f"{'case':48s} -Z(var,ref) -Z(ref,var) -b(var,ref) -b(ref,var)")
    for i, (name, body) in enumerate(CASES):
        var = os.path.join(CTL, f"var{i:02d}.txt")
        with open(var, "w", encoding="ascii") as fh:
            fh.write(body)
        print(f"{name:48s} {run('-Z', var, ref):11d} {run('-Z', ref, var):11d} {run('-b', var, ref):11d} "
              f"{run('-b', ref, var):11d}")


if __name__ == "__main__":
    main()

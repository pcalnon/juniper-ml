#!/usr/bin/env python3
# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF1/ctl_refusals.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# Edited 2026-11-15 by hand for gate G5 (decision D12): line 30's TMPDIR value (its number counts this line) derives from Path.home() (the rewrite tool refuses the needle as a value in a dict display); as archived, at line 29, it read "TMPDIR": "<home>/Development/python/Juniper/juniper-ml/tmp".
"""Lane 16P-R35A fork F1: one-line controls for the refusals of round 34's fill and build tools (item 10).

Each control copies the pristine scratch root ``root10_base`` (1e5ac104's eight files, round 34's inputs and tools)
to ``ctl_<name>/`` beside it, makes one change, runs the tools there, and prints the exit code and the last line of
stderr/stdout. Controls:
  a  the fill given one key that occurs in no template (ZZNOKEY=1 added)    -> expect "keys in no template"
  b  the fill given the final values less FINALT (a template's name left)   -> expect "unfilled: ['FINALT']"
  c  a name left in the joined spec source (one line appended to the filled r34_src_rest.txt) -> expect refusal
  d  as c, but the name after an odd number of other doubled at signs on its line -> expect refusal
  e  as d, run against round 33's split-based test (the moved-from form), to show the case it missed
Also counts the doubled at signs already in the joined spec source. Prints no file content beyond those lines.
Usage: python3 -B ctl_refusals.py   (from anywhere; paths are absolute)
"""
import json
import re
import shutil
import subprocess  # nosec B404 - runs the copied round-34 tools with fixed argv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE / "root10_base"
O = "tmp/phase16-round34/o"
ORCH = "tmp/phase16-round34/orch"
ENV = {"PATH": "/usr/bin:/bin", "PYTHONDONTWRITEBYTECODE": "1", "TMPDIR": str(Path.home() / "Development/python/Juniper/juniper-ml/tmp")}


def fresh(name):
    d = HERE / f"ctl_{name}"
    if d.exists():
        shutil.rmtree(d)
    shutil.copytree(BASE, d)
    # As r34_fill_json.py does before it runs the fill: the record's template is its two parts joined.
    parts = [(d / ORCH / f"r34_record_part{n}.txt").read_text(encoding="utf-8") for n in (1, 2)]
    (d / ORCH / "r34_record_src_tmpl.txt").write_text("".join(parts), encoding="utf-8")
    return d


def run(root, *argv):
    r = subprocess.run([sys.executable, "-B", *argv], cwd=root, capture_output=True, text=True, env=ENV, check=False)  # nosec B603
    tail = (r.stderr.strip().splitlines() or r.stdout.strip().splitlines() or [""])[-1]
    return r.returncode, tail[:200]


def kv(values):
    return [f"{k}={v}" for k, v in values.items()]


def main():
    final = json.loads((BASE / ORCH / "r34_fill_values_final.json").read_text(encoding="utf-8"))

    d = fresh("a")
    print("a:", run(d, f"{O}/r34_fill_facts.py", *kv(final), "ZZNOKEY=1"))

    d = fresh("b")
    less = {k: v for k, v in final.items() if k != "FINALT"}
    print("b:", run(d, f"{O}/r34_fill_facts.py", *kv(less)))

    for name, line in (("c", "a name left: @@LEFTNAME@@\n"), ("d", "one stray @@ then @@LEFTNAME@@ on the same line\n")):
        d = fresh(name)
        rc, tail = run(d, f"{O}/r34_fill_facts.py", *kv(final))
        assert rc == 0, tail
        src = d / ORCH / "r34_src_rest.txt"
        src.write_text(src.read_text(encoding="utf-8") + line, encoding="utf-8")
        joined = "".join((d / ORCH / s).read_text(encoding="utf-8") for s in ("r34_src_h1025.txt", "r34_src_ledger.txt", "r34_src_rest.txt"))
        before = joined[: joined.rfind("@@LEFTNAME@@")]
        print(f"{name}: doubled at signs before the name in the joined source: {before.count('@@')} ({'odd' if before.count('@@') % 2 else 'even'})")
        print(f"{name}:", run(d, f"{O}/r34_build_pass.py", "2,498", "1,787", "91", "0"))
        if name == "d":
            # e: round 33's test, as the move found it (split at "@@", odd pieces only), on the same joined text.
            pat = re.compile(r"@@([A-Z][A-Z0-9_]*)@@")
            old = sorted(set(tok for tok in joined.split("@@")[1::2] if tok and tok.isupper() and f"@@{tok}@@" in joined))
            print(f"e: round 33's split test finds LEFTNAME: {'LEFTNAME' in old}; the pattern finds it: {'LEFTNAME' in pat.findall(joined)}")


if __name__ == "__main__":
    main()

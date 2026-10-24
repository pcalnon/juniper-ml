#!/usr/bin/env python
# ---------------------------------------------------------------------------
# Project     : Juniper
# Sub-Project : juniper-ml (ad-hoc)
# Application : canopy E2E validation arc
# Author      : Paul Calnon
# License     : MIT License
# Created     : 2026-10-10
# Status      : ad-hoc — CodeQL fixes to one review's archived probes; RETAINED as provenance (owner policy 2026-08-25)
# ---------------------------------------------------------------------------
"""Fix the CodeQL alerts predicted on the archived Phase 12 lane probes before their PR is opened.

An unresolved CodeQL review thread blocks a merge while every check reads green (memory
``reference_codeql_unused_global_cascor``: fix the code, never suppress). ``util/ad-hoc/2026-10-05_codeql_python_prescreen.py``
predicts 39 alerts on round 1's ``util/ad-hoc/2026-10-10_phase12_r1_*.py`` and none on any other Python file the
Phase 12 PR adds or changes. Each edit below moves an ``open()`` into a ``with`` block, drops a binding or an import
that nothing reads, renames an unread tuple name with a leading underscore (as CodeQL reads it), or gives an empty
handler a comment saying why it is empty; what each probe computes and prints is unchanged. This is
``2026-10-05_phase11_probes_codeql_fixes.py``'s procedure, for Phase 12.

The probes were archived verbatim by ``util/ad-hoc/2026-10-10_archive_phase12_lane_probes.py``, and their header
says so, so each touched header is amended to say what changed and why. Every ``old`` must occur exactly once in
its file, and no file with an ``open()`` edit may already use the name ``fh``, or nothing is written. After the
edits every touched file must compile, pyflakes must find no undefined name in it, and the prescreen must report
nothing on it.

Round 2's probes (``util/ad-hoc/2026-10-10_phase12_r2_*.py``) were archived after this pass first ran, so they carry
their own 6 predicted alerts and are fixed by a second run, ``--round r2``. Round 3's (``…_r3_*.py``) carry 10 and are
fixed by a third, ``--round r3``. Round 4's (``…_r4_*.py``) carry 4 and are fixed by a fourth, ``--round r4``. Round 5's (``…_r5_*.py``) carry 3 and are
fixed by a fifth, ``--round r5``. Round 6's (``…_r6_*.py``) carry 6 and are fixed by a sixth, ``--round r6``.
Round 7's (``…_r7_*.py``) carry 13 and are fixed by a seventh, ``--round r7``; one of them already uses the name ``fh``,
so its ``open()`` is closed under another name (kind ``open-named``, exempt from the ``fh`` check). Round 8's
(``…_r8_*.py``) carry 7 and are fixed by an eighth, ``--round r8``; two of them already use ``fh``, and take
``open-named`` too. Round 9's (``…_r9_*.py``) carry 6 and are fixed by a ninth, ``--round r9``. Round 10's
(``…_r10_*.py``) carry 1 and are fixed by a tenth, ``--round r10``.

Usage:
    python3 util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py [--round r1|r2|r3|r4|r5|r6|r7|r8|r9|r10] [--check]
"""

import argparse
import importlib.util
import io
import re
import sys
import tempfile
from pathlib import Path

from pyflakes.api import check as pyflakes_check
from pyflakes.reporter import Reporter

ADHOC = Path(__file__).resolve().parent
PREFIX = "2026-10-10_phase12_"
VERBATIM = "# Everything below this block is the lane's file, unmodified."
AMENDED = (
    "# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL ({what}),\n"
    "# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.\n"
    "# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py."
)
WHAT = {
    "open": "py/file-not-always-closed: it closes the files it opens",
    "import": "py/unused-import: an import nothing reads is gone",
    "local": "py/unused-local-variable: a binding nothing reads is gone or marked unread",
    "except": "py/empty-except: an empty handler now says why it is empty",
    "global": "py/unused-global-variable: a module-level binding nothing reads is gone",
    "open-named": "py/file-not-always-closed: it closes the files it opens",
}


def W(old: str) -> tuple[str, str, str]:
    """Rewrite one single-line statement holding one ``open(...)`` call as a ``with`` block around it."""
    indent = old[: len(old) - len(old.lstrip())]
    body = old.strip()
    starts = [m.start() for m in re.finditer(r"(?<![\w.])open\(", body)]
    if len(starts) != 1:
        raise SystemExit(f"W(): expected one open( in {old!r}")
    i = starts[0]
    j, depth = i + len("open("), 1
    while depth:
        depth += {"(": 1, ")": -1}.get(body[j], 0)
        j += 1
    call = body[i:j]
    return (old, f"{indent}with {call} as fh:\n{indent}    {body[:i]}fh{body[j:]}\n", "open")


def D(old: str, kind: str, new: str = "") -> tuple[str, str, str]:
    """Drop, narrow or rename an import or a binding nothing reads, or comment an empty handler."""
    return (old, new, kind)


#: probe suffix -> list of (old, new, kind); each old must occur exactly once.
EDITS: dict[str, list[tuple[str, str, str]]] = {
    "r1_a1_pacer_hash.py": [W('src = open(sys.argv[1], encoding="utf-8").read()\n')],
    "r1_a2_allow_reader.py": [W("d = json.load(open(sys.argv[1]))\n")],
    "r1_a2_cadence_reader.py": [W("d = json.load(open(sys.argv[1]))\n")],
    "r1_a2_census_reader.py": [
        D("    late_lo = lo + (hi - lo) / 2\n", "local"),
        W("        d = json.load(open(path))\n"),
        D('        recs, order, kinds, anomalies = fold(raw["req"])\n', "local", '        recs, _order, kinds, anomalies = fold(raw["req"])\n'),
    ],
    "r1_a2_census_totals_mine.py": [W("    d = json.load(open(p))\n")],
    "r1_a2_deps_diff.py": [W("a = json.load(open(sys.argv[1]))\n"), W("b = json.load(open(sys.argv[2]))\n")],
    "r1_a2_dump_range.py": [W("d = json.load(open(path))\n")],
    "r1_a2_inj_early.py": [W("d = json.load(open(sys.argv[1]))\n")],
    "r1_a2_inj_reader.py": [W("    d = json.load(open(path))\n")],
    "r1_a2_release_gap.py": [W("d = json.load(open(sys.argv[1]))\n")],
    "r1_a3_aa_dump.py": [D("import json, statistics, sys\n", "import", "import json, sys\n"), W("d = json.load(open(sys.argv[1]))\n")],
    "r1_a3_at_check.py": [W("    deps = json.load(open(p))\n")],
    "r1_a3_classify_all.py": [W("    deps = json.load(open(cap))\n")],
    "r1_a3_cs_from_tree.py": [W('cap = {str(e["output"]): (e.get("clientside_function") or {}).get("function_name") for e in json.load(open(capture))}\n')],
    # A loop header: its body cannot move under a with block line by line, so the list is read first, then looped.
    "r1_a3_cs_names.py": [
        (
            "    for e in json.load(open(path)):\n",
            "    with open(path) as fh:\n        entries = json.load(fh)\n    for e in entries:\n",
            "open",
        )
    ],
    "r1_a3_deps_feeders.py": [W("    deps = json.load(open(f))\n")],
    "r1_a3_fi_dump.py": [W("d = json.load(open(sys.argv[1]))\n")],
    "r1_a3_fi_gaps.py": [W("d = json.load(open(sys.argv[1]))\n")],
    "r1_a3_fi_live_check.py": [W("d = json.load(open(sys.argv[1]))\n")],
    "r1_a3_fi_live_timeline.py": [W("d = json.load(open(sys.argv[1]))\n")],
    "r1_a3_fm_dump.py": [W("d = json.load(open(sys.argv[1]))\n")],
    "r1_a3_full_diff.py": [W("a = norm(json.load(open(sys.argv[1])))\n"), W("b = norm(json.load(open(sys.argv[2])))\n")],
    "r1_a3_gate_check.py": [W("d = json.load(open(cadence_json))\n")],
    "r1_a3_lane_dump.py": [W("d = json.load(open(sys.argv[1]))\n")],
    "r1_a3_latency_probe.py": [D("        t_nav = time.time()\n", "local"), W('json.dump(res, open(out, "w"), indent=1)\n')],
    "r1_a3_linerefs.py": [
        W('dm = open(root + "/src/frontend/dashboard_manager.py").read().split("\\n")\n'),
        W('cc = open(root + "/src/canopy_constants.py").read().split("\\n")\n'),
        W('cl = open(root + "/CHANGELOG.md").read().split("\\n")\n'),
        W('        tg = open(root + cand).read().split("\\n")\n'),
        D(
            "    except FileNotFoundError:\n        pass\n",
            "except",
            "    except FileNotFoundError:\n        pass  # this candidate path is absent at this pin; the next one is tried\n",
        ),
    ],
    "r1_b1_status_limits.py": [W('lines = open(sys.argv[1], encoding="utf-8").read().split("\\n")\n')],
    "r1_b2_push_walk.py": [W("    d = json.load(open(path))\n")],
    "r1_b2_scan_mentions.py": [W('L = open(path, encoding="utf-8").read().split("\\n")\n')],
    # Round 2's probes (``util/ad-hoc/2026-10-10_phase12_r2_*.py``), archived after round 1's run; ``--round r2``.
    "r2_a_clamp_and_110.py": [W('    d = json.load(open(f"{base}/{f}"))\n'), W('d = json.load(open(f"{base}/f058-census-demo-training-parent-4f69524b.json"))\n')],
    "r2_a_gate_check.py": [W("    d = json.load(open(path))\n")],
    "r2_a_inj_reader.py": [W("    d = json.load(open(path))\n")],
    "r2_a_my_census_reader.py": [W("    d = json.load(open(path))\n")],
    "r2_b_fires_scan.py": [W("            d = json.load(open(p))\n")],
    # Round 3's probes (``util/ad-hoc/2026-10-10_phase12_r3_*.py``); ``--round r3``.
    "r3_a_cadence_periods.py": [W("    d = json.load(open(f))\n")],
    "r3_a_census_peek.py": [W("d = json.load(open(sys.argv[1]))\n")],
    "r3_a_handler_gate.py": [W("    d = json.load(open(f))\n")],
    "r3_a_inflight.py": [W("d = json.load(open(sys.argv[1]))\n")],
    "r3_a_inj_dump.py": [W("d = json.load(open(sys.argv[1]))\n")],
    "r3_a_inj_summary.py": [W("    d = json.load(open(f))\n")],
    "r3_a_req_window.py": [W("d = json.load(open(sys.argv[1]))\n")],
    "r3_a_shape.py": [W("data = json.load(open(sys.argv[1]))\n")],
    "r3_b_inj.py": [W("    d = json.load(open(path))\n")],
    "r3_b_periods.py": [W("    d = json.load(open(path))\n")],
    # Round 4's probes (``util/ad-hoc/2026-10-10_phase12_r4_*.py``); ``--round r4``.
    "r4_a_peek_json.py": [W("d = json.load(open(path))\n")],
    "r4_a_report_chars.py": [W('text = open(sys.argv[1], encoding="utf-8").read()\n')],
    "r4_a_show.py": [W('    lines = open(path, encoding="utf-8", errors="replace").read().split("\\n")\n')],
    "r4_b_replay3.py": [W('tree = ast.parse(open(os.path.join(S, "pass3.py"), encoding="utf-8").read())\n')],
    # Round 5's probes (``util/ad-hoc/2026-10-10_phase12_r5_*.py``); ``--round r5``.
    "r5_a_cadence.py": [W("    d = json.load(open(path))\n")],
    "r5_b_extract.py": [D("import sys\n", "import")],
    "r5_b_peek_census.py": [D("from collections import Counter\n", "import")],
    # Round 6's probes (``util/ad-hoc/2026-10-10_phase12_r6_*.py``); ``--round r6``.
    "r6_a_lane_file_census.py": [D("import sys\n", "import")],
    "r6_b_census_props.py": [
        W("    d = json.load(open(os.path.join(D, f)))\n"),
        D('    with_props = sorted((r for r in ans if r["props"]), key=lambda r: r["tW"] if r["tW"] is not None else -1)\n', "global"),
    ],
    "r6_b_cgrep.py": [W('        open(out, "wb").write(r.stdout)\n')],
    "r6_b_replay.py": [
        W('    a = open(os.path.join(root, p), "rb").read()\n'),
        W('    b = open(os.path.join(S, "r5", p.replace("/", "__")), "rb").read()\n'),
    ],
    # Round 7's probes (``util/ad-hoc/2026-10-10_phase12_r7_*.py``); ``--round r7``.
    "r7_a_cmp_transcripts.py": [
        D('text = open(REP, encoding="utf-8").read()\n', "open-named", 'with open(REP, encoding="utf-8") as rep_fh:\n    text = rep_fh.read()\n'),
    ],
    "r7_a_extract.py": [D("import subprocess, sys, os\n", "import", "import subprocess, os\n"), W('        open(out, "wb").write(r.stdout)\n')],
    "r7_a_headers.py": [W('text = open(sys.argv[1], encoding="utf-8").read()\n')],
    "r7_a_lane_census.py": [W('            data = open(p, "rb").read()\n')],
    "r7_a_lines.py": [W('lines = open(path, encoding="utf-8").read().split("\\n")\n')],
    "r7_a_own_counts.py": [W('text = open(sys.argv[1], encoding="utf-8").read()\n')],
    "r7_a_pair_runs.py": [D("import filecmp\n", "import")],
    "r7_a_report_lengths.py": [W('text = open(sys.argv[1], encoding="utf-8").read()\n')],
    "r7_b_canopy_extract.py": [D("import sys\n", "import")],
    "r7_b_census_probe.py": [D("from collections import Counter\n", "import")],
    "r7_b_extract.py": [D("import sys\n", "import")],
    "r7_b_mentions.py": [D("import sys\n", "import")],
    # Round 8's probes (``util/ad-hoc/2026-10-10_phase12_r8_*.py``); ``--round r8``.
    "r8_a_census_props.py": [W('        d = json.load(open(f, encoding="utf-8"))\n')],
    "r8_a_cmp_reports.py": [
        D('        text = open(rep, encoding="utf-8").read()\n', "open-named", '        with open(rep, encoding="utf-8") as rep_fh:\n            text = rep_fh.read()\n'),
    ],
    "r8_a_inj_reader.py": [W('        d = json.load(open(f, encoding="utf-8"))\n')],
    "r8_a_lane_census.py": [W('                    files.append((lane, os.path.relpath(p, root), open(p, "rb").read()))\n')],
    "r8_a_own_counts.py": [W('    text = open(sys.argv[1], encoding="utf-8").read()\n')],
    "r8_a_pair_r7.py": [
        D('            text = open(os.path.join(src, probe), encoding="utf-8").read()\n', "open-named", '            with open(os.path.join(src, probe), encoding="utf-8") as src_fh:\n                text = src_fh.read()\n'),
    ],
    "r8_b_extract.py": [D("import sys\n", "import")],
    # Round 9's probes (``util/ad-hoc/2026-10-10_phase12_r9_*.py``); ``--round r9``.
    "r9_a_census_inflight.py": [W("    d = json.load(open(path))\n")],
    "r9_a_own_counts.py": [W('text = open(sys.argv[1], encoding="utf-8").read()\n')],
    "r9_b_latency_epochs.py": [W('d = json.load(open(os.path.join(S, "latency_drive.json")))\n')],
    "r9_b_latency_json.py": [D("import sys\n", "import"), W('open(os.path.join(S, "latency_drive.json"), "wb").write(raw)\n')],
    "r9_b_phase9.py": [W('open(os.path.join(S, "phase9_drive.json"), "wb").write(raw)\n')],
    # Round 10's probes (``util/ad-hoc/2026-10-10_phase12_r10_*.py``); ``--round r10``.
    "r10_a_lane_census.py": [
        D(
            "                except OSError:\n                    pass\n",
            "except",
            "                except OSError:\n                    pass  # an unreadable file keeps its suffix verdict\n",
        ),
    ],
}


def _prescreen():
    spec = importlib.util.spec_from_file_location("prescreen", ADHOC / "2026-10-05_codeql_python_prescreen.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="apply in memory only; write nothing")
    ap.add_argument("--round", choices=("r1", "r2", "r3", "r4", "r5", "r6", "r7", "r8", "r9", "r10"), help="only that round's probes (default: all; a probe already fixed no longer carries the verbatim header, so name only rounds not yet fixed)")
    args = ap.parse_args()
    pre = _prescreen()
    out, n_edits = {}, 0
    for suffix, edits in EDITS.items():
        if args.round and not suffix.startswith(args.round + "_"):
            continue
        path = ADHOC / f"{PREFIX}{suffix}"
        text = path.read_text(encoding="utf-8")
        if text.count(VERBATIM) != 1:
            raise SystemExit(f"{path.name}: the verbatim header line is not there exactly once; nothing written")
        if any(kind == "open" for _o, _n, kind in edits) and re.search(r"\bfh\b", text):
            raise SystemExit(f"{path.name}: already uses the name fh; nothing written")
        for old, new, _kind in edits:
            n = text.count(old)
            if n != 1:
                raise SystemExit(f"{path.name}: anchor found {n} times; nothing written: {old[:80]!r}")
            text = text.replace(old, new)
        what = "; ".join(WHAT[k] for k in dict.fromkeys(kind for _o, _n, kind in edits))
        text = text.replace(VERBATIM, AMENDED.format(what=what))
        compile(text, path.name, "exec")
        # A dropped or renamed binding must not leave a name undefined: compile() cannot see that, pyflakes can.
        warn = io.StringIO()
        pyflakes_check(text, path.name, Reporter(warn, warn))
        undefined = [ln for ln in warn.getvalue().splitlines() if "undefined name" in ln]
        if undefined:
            raise SystemExit(f"{path.name}: the edit leaves an undefined name {undefined}; nothing written")
        with tempfile.TemporaryDirectory() as td:
            probe = Path(td) / path.name
            probe.write_text(text, encoding="utf-8")
            left = pre._scan(probe)
        if left:
            raise SystemExit(f"{path.name}: the prescreen still reports {left}; nothing written")
        out[path] = text
        n_edits += len(edits)
        print(f"{path.name}: {len(edits)} edit(s)")
    print(f"{n_edits} edits in {len(out)} files; every file compiles, has no undefined name, and the prescreen reports nothing on it")
    if not args.check:
        for path, text in out.items():
            path.write_text(text, encoding="utf-8")
        print(f"written: {len(out)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())

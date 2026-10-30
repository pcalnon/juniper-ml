# Archived 2026-10-30: Phase 16 review, round 20, Lane 16P-R20A (replay and re-derivation of round 19's generated pass, its template's assembly, its wrapped texts, records, probes and its archive redo) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p05_wrap_repro.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R20A probe p05: re-run round 19's archived wrap tools (copied under their scratch names into
``wraptools/``) on copies of their inputs (``wrapin/``), and compare each result with round 19's output and with the
spec's EXACT blocks, byte for byte.

- r19_wrap_spans.py: the state read's head (118, 5, 5), the auto_merge command (118, 5, 5), and the round-18 handoff's
  banner (at widths 100..120, indent 2, the leading two spaces then made "> ").
- r19_exact_grow.py: the state read (h1025 at 7b300397, 118..127) and the re-arm (165..L for each L, phrase pairs).
- The three pass banners (H_R12F, H_R12P, H_R13F): their new text joined, wrapped by the rule at widths 100..120 with
  "> " (as the round-18 banner), compared with the spec's EXACT new lines.
- r19_wrap_items.py: the record and the archive section at 118.

Usage: python3 p05_wrap_repro.py <wraptools dir> <wrapin dir> <out dir> <h1025 at 7b300397>
"""

import subprocess  # nosec B404 - runs python3 on fixed archived scripts
import sys
from pathlib import Path

tools, win, out, h1025 = (Path(a) for a in sys.argv[1:5])
PY = sys.executable


def run(args):
    r = subprocess.run([PY, "-I"] + [str(a) for a in args], capture_output=True, text=True)  # nosec B603
    return r.returncode, r.stdout, r.stderr


def same(a, b):
    return Path(a).read_bytes() == Path(b).read_bytes()


# 1. wrap_spans: the state read's head and the auto_merge command
for name, ref in (("exact_state_read.txt", "exact_state_read_wrapped.txt"), ("exact_auto_merge.txt", "exact_auto_merge_new.txt")):
    rc, so, se = run([tools / "r19_wrap_spans.py", win / name, 118, 5, 5])
    (out / ("ws_" + name)).write_text(so, encoding="utf-8")
    print(f"wrap_spans {name} 118 5 5: rc={rc} {se.strip()} ; equals {ref}: {so == (win / ref).read_text(encoding='utf-8')}")

# 2. exact_grow: the state read, 118..127
rc, so, se = run([tools / "r19_exact_grow.py", h1025, 118, 127, win / "exact_state_read.txt", 118, 5, out / "eg_sr_old.txt", out / "eg_sr_new.txt"])
print(f"exact_grow state read 118-127: rc={rc} {so.strip()} {se.strip()}; old equal: {same(out / 'eg_sr_old.txt', win / 'exact_state_read_old.txt')}, new equal: {same(out / 'eg_sr_new.txt', win / 'exact_state_read_new.txt')}")
# the re-arm, 165..L
for last in range(165, 179):
    rc, so, se = run([tools / "r19_exact_grow.py", h1025, 165, last, win / "pairs_rearm.txt", 118, 5, out / f"eg_ra_old_{last}.txt", out / f"eg_ra_new_{last}.txt"])
    if rc == 0 or "phrase" not in se + so:
        oe = (out / f"eg_ra_old_{last}.txt").exists() and same(out / f"eg_ra_old_{last}.txt", win / "exact_rearm_old.txt")
        ne = (out / f"eg_ra_new_{last}.txt").exists() and same(out / f"eg_ra_new_{last}.txt", win / "exact_rearm_new.txt")
        print(f"exact_grow re-arm 165-{last}: rc={rc} {so.strip()} {se.strip()[:120]}; old equal: {oe}, new equal: {ne}")
    else:
        print(f"exact_grow re-arm 165-{last}: rc={rc} {(so + se).strip()[:120]}")

# 3. the spec's EXACT blocks vs exact_grow's outputs
spec = (win / "r19_spec.txt").read_text(encoding="utf-8").split("\n")
blocks, cur = [], None
for ln in spec:
    if ln.startswith("@@ "):
        cur = {"head": ln, "body": []}
        blocks.append(cur)
    elif cur is not None:
        cur["body"].append(ln)


def exact_parts(blk):
    body = list(blk["body"])
    while body and not body[-1].strip():
        body.pop()
    i, j = body.index("<<<"), body.index(">>>")
    new = body[j + 1:]
    if new and new[-1].startswith("{{+ "):
        new = new[:-1]
    return "\n".join(body[i + 1:j]), "\n".join(new)


ex = [b for b in blocks if b["head"].startswith("@@ EXACT")]
for b in ex:
    o, n = exact_parts(b)
    tag = b["head"][3:60]
    if "state read" in b["head"]:
        print(f"spec {tag}: old == eg_sr_old: {o + chr(10) == (out / 'eg_sr_old.txt').read_text(encoding='utf-8')}; new == eg_sr_new: {n + chr(10) == (out / 'eg_sr_new.txt').read_text(encoding='utf-8')}")
    if "re-arm" in b["head"]:
        print(f"spec {tag}: old == exact_rearm_old: {o + chr(10) == (win / 'exact_rearm_old.txt').read_text(encoding='utf-8')}; new == exact_rearm_new: {n + chr(10) == (win / 'exact_rearm_new.txt').read_text(encoding='utf-8')}")
    if "auto_merge check" in b["head"]:
        print(f"spec {tag}: new == exact_auto_merge_new: {n + chr(10) == (win / 'exact_auto_merge_new.txt').read_text(encoding='utf-8')}")

# 4. banners: wrap by the rule at widths with "> "
sys.path.insert(0, str(tools))
import importlib.util  # noqa: E402

sp = importlib.util.spec_from_file_location("ws", tools / "r19_wrap_spans.py")
ws = importlib.util.module_from_spec(sp)
sp.loader.exec_module(ws)


def wrapq(text, width):
    lines, cur = [], "  "
    for tok in ws.tokens(text):
        if cur.strip() and len(cur) + 1 + len(tok) > width:
            lines.append(cur)
            cur = "  " + tok
        else:
            cur = (cur + " " + tok) if cur.strip() else ("  " + tok)
    lines.append(cur)
    return ["> " + ln[2:] for ln in lines]


import re  # noqa: E402

bt = re.sub(r"\s+", " ", (win / "banner_r18_handoff.txt").read_text(encoding="utf-8")).strip()
ref = (win / "banner_r18_handoff_wrapped.txt").read_text(encoding="utf-8").rstrip("\n").split("\n")
hits = [w for w in range(100, 121) if wrapq(bt, w) == ref]
print(f"round-18 handoff banner: widths reproducing banner_r18_handoff_wrapped.txt: {hits}")
for b in ex:
    if "banner" not in b["head"]:
        continue
    o, n = exact_parts(b)
    text = " ".join(ln[2:].strip() for ln in n.split("\n"))
    want = n.split("\n")
    hits = [w for w in range(100, 121) if wrapq(text, w) == want]
    print(f"{b['head'][3:40]}: widths reproducing the spec's new lines: {hits}; at 117 the rule gives:")
    for ln in wrapq(text, 117):
        print(f"      ({len(ln)}) {ln}")

# 5. wrap_items: the record and the archive section at 118
for src, ref in (("r19_record_src.txt", "r19_record_wrapped.txt"), ("r19_archive_src.txt", "r19_archive_wrapped.txt")):
    rc, so, se = run([tools / "r19_wrap_items.py", win / src, 118, out / ("wi_" + ref)])
    print(f"wrap_items {src} 118: rc={rc} {so.strip()} {se.strip()}; equals {ref}: {same(out / ('wi_' + ref), win / ref)}")

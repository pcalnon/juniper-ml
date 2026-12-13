#!/usr/bin/env python3
"""Session 8: shift a session-7 landing helper from v1.3 to v1.4 (v1.3 -> v1.4 first through a placeholder, then
v1.2 -> v1.3), the sha256 constants, plan v0.9 -> v0.10 (v0.8 -> v0.9), and session 7's scratch paths to session 8's
except the reusable tools named KEEP. Usage: python3 -B tmp/reeval/s8/shift_version.py SRC DEST"""
import re, sys
from pathlib import Path
V12 = "0058f7707d827d9c2897017e100d0f00a71f18707eb19877bc15fc1926800fb7"
V13 = "05304d7e9b6e471806c21810c4016af0f034219266483d5d8620d4faf69c859b"
KEEP = ("implicit_concat_check.py", "ff_after_merge.py")
src, dest = Path(sys.argv[1]), Path(sys.argv[2])
t = src.read_text(encoding="utf-8")
pairs = [("v1.3", "\0A"), ("v1_3", "\0B"), ("V13", "\0C"), ("v13", "\0D"), ("05304d7e", "\0E"),
         ("v1.2", "v1.3"), ("v1_2", "v1_3"), ("V12", "V13"), ("v12", "v13"), (V12, V13), ("0058f770", "05304d7e"),
         ("\0A", "v1.4"), ("\0B", "v1_4"), ("\0C", "V14"), ("\0D", "v14"), ("\0E", "\0E"),
         ("v0.9", "\0F"), ("v0_9", "\0G"), ("v0.8", "v0.9"), ("v0_8", "v0_9"), ("\0F", "v0.10"), ("\0G", "v0_10"),
         ("Session 7", "Session 8"), ("session 7", "session 8")]
for a, b in pairs:
    t = t.replace(a, b)
if "\0E" in t:
    sys.exit(f"{src}: it names v1.3's sha256 prefix outside the full constant: shift it by hand")
t = re.sub(r"tmp/reeval/s7/(?!(" + "|".join(map(re.escape, KEEP)) + r"))", "tmp/reeval/s8/", t)
dest.write_text(t, encoding="utf-8")
print(f"{src} -> {dest}")

# Archived 2026-10-29: Phase 16 review, round 17, Lane 16P-R17A (replay and re-derivation of round 16's generated pass, its template's assembly, records, probes and the CodeQL fixer's docstring) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p13_fixer_layouts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R17A probe 13: the CodeQL fixer's empty-except rule (a2c5572e) on each layout its docstring names, and on
layouts it does not name, by calling its comment_lone_pass() on the except line (index 0), as fix_file() does.

Prints FIXED or REFUSED per layout, with what the docstring says. Usage: python3 p13_fixer_layouts.py <fixer copy>
"""

import importlib.util
import sys

spec = importlib.util.spec_from_file_location("fixer", sys.argv[1])
fixer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixer)

CASES = [
    ("named fixed: pass on its own line after a one-line clause", ["    except OSError:", "        pass"], "FIXED"),
    ("named fixed: pass on the except line itself", ["    except OSError: pass"], "FIXED"),
    ("named refused: a blank line before the pass", ["    except OSError:", "", "        pass"], "REFUSED"),
    ("named refused: a clause over several lines", ["    except (KeyError,", "            ValueError):", "        pass"], "REFUSED"),
    ("named refused: a clause continued with a backslash", ["    except \\", "            OSError:", "        pass"], "REFUSED"),
    ("named refused: pass; on its own line", ["    except OSError:", "        pass;"], "REFUSED"),
    ("named refused: pass; on the except line", ["    except OSError: pass;"], "REFUSED"),
    ("unnamed: except* clause", ["    except* OSError:", "        pass"], "?"),
    ("unnamed: tab indentation", ["\texcept OSError:", "\t\tpass"], "?"),
    ("unnamed: no space after the colon", ["    except OSError:pass"], "?"),
    ("unnamed: trailing spaces on both lines", ["    except OSError:   ", "        pass   "], "?"),
    ("unnamed: CRLF pass line", ["    except OSError:\r", "        pass\r"], "?"),
    ("unnamed: multi-line clause ending ': pass'", ["    except (KeyError,", "            ValueError): pass"], "?"),
    ("unnamed: except line with a comment, pass next (never flagged)", ["    except OSError:  # why", "        pass"], "?"),
    ("unnamed: pass continued from the except line", ["    except OSError: \\", "        pass"], "?"),
    ("unnamed: pass at the end of the file after the clause", ["    except OSError:"], "?"),
]
for name, src, want in CASES:
    got = list(src)
    try:
        fixer.comment_lone_pass(got, 0)
        res = "FIXED"
    except ValueError:
        res = "REFUSED"
    flag = "" if want in ("?", res) else "   <-- differs from the docstring"
    detail = f" -> {got!r}" if res == "FIXED" else ""
    print(f"{res:7s} {name}{flag}{detail}")

# juniper-logging v0.2.1 – :lock: SECURITY PATCH RELEASE

**Release Date:** 2026-12-30
**Release Type:** Security Patch
**Priority:** Low: take it with the next lock refresh of every service that writes 12-factor text logs
**Package Affected:** juniper-logging

---

This is a security-bearing release of `juniper-logging` v0.2.1. `TextFormatter(one_line=True)`, the text format of 12-factor mode, now escapes every character a reader can break a line at; every earlier release (0.1.1 to 0.2.0 on PyPI) escaped the line feed alone. Before it, a message that carried a carriage return, U+2028 or one of seven other line breaks could show as a second record in a terminal or a log viewer that breaks lines there, and a service that logs a request string let its caller choose that record's text. The effect is a split or forged log line: nothing is executed and nothing is disclosed, the line feed was already escaped, and JSON already escaped all ten, so the release is rated Low. Custom mode is unchanged: it writes a message as it is, by design (LR-03). There is no public API change.

The fix reaches a service whose text records are formatted by `juniper_logging.configure` in 12-factor mode, or by `TextFormatter(one_line=True)` directly. Every published consumer requires `juniper-logging>=0.1.1,<0.3.0` (checked on PyPI, 2026-12-30), so a fresh install resolves 0.2.1 and `pip install -U juniper-logging` moves an existing environment. `pip install -U <consumer>` keeps the installed version, and an image built from a lock gets 0.2.1 with that lock's next refresh.

---

## Security Impact (Low)

| Attribute | Value |
| --------- | ----- |
| **Package** | `juniper-logging` |
| **Fixed in** | 0.2.1 |
| **Vulnerability class** | Improper output neutralization for logs ([CWE-117](https://cwe.mitre.org/data/definitions/117.html)) |
| **Advisory** | None. Internal finding: SEC-F35 of the security audit of 2026-12-30; there is no CVE or Dependabot alert |

---

## Changes in v0.2.1

### Security

- **A one-line record stays one line whatever line break its message carries** (security audit finding SEC-F35).
  `TextFormatter(one_line=True)`, the text format of 12-factor mode, escaped a line feed and wrote every other line
  break raw: a carriage return, U+2028 and U+2029, a vertical tab, a form feed, U+001C to U+001E and U+0085. A
  terminal or a log viewer that breaks a line at one of them showed a second record, and a service that logs a
  request string with `%s` let its caller choose that record's text. All ten are now escaped (`\r`, `\u2028`, ...),
  the set `str.splitlines` ends a line at. Custom mode is unchanged: it writes a message as it is, so a multi-line
  message and a traceback keep their lines (LR-03). JSON already escaped all of them.

---

## References

- [CHANGELOG.md](https://github.com/pcalnon/juniper-ml/blob/juniper-logging-v0.2.1/juniper-logging/CHANGELOG.md)
- Archive target: `notes/releases/RELEASE_NOTES_juniper-logging_v0.2.1.md`

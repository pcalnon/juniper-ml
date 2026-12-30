# juniper-cascor v0.17.2 – :lock: SECURITY PATCH RELEASE

**Release Date:** 2026-12-30
**Release Type:** Security Patch
**Priority:** Low: take it with the next upgrade of every deployment whose `/v1/health/live` or container log others can reach
**Package Affected:** juniper-cascor

---

This is a security-bearing release of `juniper-cascor` v0.17.2. It carries the two juniper-cascor fixes for finding SEC-F35 of the security audit of 2026-12-30, and nothing else. `GET /v1/health/live`, which answers without authentication, no longer returns an exception's text. In 12-factor text mode the service's console writes one line per record, whatever line break the record carries: before, a worker that holds the API key could send a task id or client name that read as a second log record. Nothing is executed in either case, so the release is rated Low. There is no API, dependency or lock change.

`pip install -U juniper-cascor` or the `0.17.2` image carries both fixes.

---

## Security Impact (Low)

| Attribute | Value |
| --------- | ----- |
| **Package** | `juniper-cascor` |
| **Fixed in** | 0.17.2 |
| **Vulnerability class** | Information exposure through an error message ([CWE-209](https://cwe.mitre.org/data/definitions/209.html)); improper output neutralization for logs ([CWE-117](https://cwe.mitre.org/data/definitions/117.html)) |
| **Advisory** | None. Internal finding: SEC-F35 of the security audit of 2026-12-30; there is no CVE or Dependabot alert |

---

## Changes in v0.17.2

### Security

- **`GET /v1/health/live` no longer returns an exception's text** (security audit finding SEC-F35; CodeQL
  `py/stack-trace-exposure`). The route answers without authentication, and its 503 body carried `str(exc)` of
  whatever the liveness tick raised. The tick now returns its two reasons (`lifecycle manager not bound on app.state`,
  `lifecycle heartbeat stale (> Ns)`), which the body carries as before; when the tick raises, the body says
  `liveness tick raised an exception; see the service log` and the exception goes to the log. Status codes and the
  body's keys are unchanged.
- **In 12-factor mode the service's text console writes one line per record, whatever line break the record carries**
  (security audit finding SEC-F35; CodeQL `py/log-injection`). The service's root logger, which carries the API's
  records and the worker pool's, wrote a text record as formatted: a line feed, a carriage return, U+2028 or one of
  seven other line breaks in a logged string started a new line on stdout. The worker pool logs a worker's task id
  and client name with `%s`, so a worker that holds the API key could write what reads as a second record. Under
  `JUNIPER_CASCOR_LOG_MODE=12factor` (the default in a container, under Kubernetes and under systemd) with the text
  format, `configure_logging` now escapes all ten (`\n`, `\r`, `\u2028`, ...), the set `str.splitlines` ends a line
  at and the one juniper-logging 0.2.1 escapes. A traceback logged through the root logger is one escaped line there
  too. Unchanged: custom mode, which writes a record as it is (LR-03), on the console and in the log file; the JSON
  format, which already escaped every line break; and the engine's own `+[...]` lines and the `juniper` logger, which
  `log_config` writes and juniper-cascor-model shares.

---

## Upgrade Notes

- A reader that relied on a traceback spanning several lines on the service's 12-factor text console now gets it as one escaped line. Custom mode and the JSON format are unchanged.
- A monitor that parsed the exception's text out of `/v1/health/live`'s 503 body must read the service log instead.
- Rollback: `pip install juniper-cascor==0.17.1`, or pin the `0.17.1` image.

## Known Issues

- The engine's own `+[...]` lines and the `juniper` logger, which `log_config` writes and juniper-cascor-model shares, are written as they are: the escaping covers the service's root logger.
- The image runs juniper-logging 0.1.2 (both locks pin it). That does not affect this fix, which is the service's own.

---

## References

- [CHANGELOG.md](https://github.com/pcalnon/juniper-cascor/blob/v0.17.2/CHANGELOG.md)
- [GitHub Release](https://github.com/pcalnon/juniper-cascor/releases/tag/v0.17.2)
- [PyPI](https://pypi.org/project/juniper-cascor/0.17.2/)
- Archive target: `notes/releases/RELEASE_NOTES_juniper-cascor_v0.17.2.md`

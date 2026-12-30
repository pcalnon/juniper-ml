# juniper-data v0.19.1 – :lock: SECURITY PATCH RELEASE

**Release Date:** 2026-12-30
**Release Type:** Security Patch
**Priority:** Low: take it with the next upgrade of every deployment whose `/v1/health/live` or container log others can reach
**Package Affected:** juniper-data

---

This is a security-bearing release of `juniper-data` v0.19.1. It closes both halves of finding SEC-F35 of the security audit of 2026-12-30 for this service, and carries nothing else. `GET /v1/health/live`, which answers without authentication, no longer returns an exception's text or the configured storage path. `juniper-data[api]` requires juniper-logging 0.2.1, and the image runs it, so a line break in a logged string can no longer start a second record on the 12-factor text console. Nothing is executed in either case, so the release is rated Low. There is no change to the REST API or the NPZ contract, and no `generator_version` moves, so every `dataset_id` is unchanged.

`pip install -U 'juniper-data[api]'` or the `0.19.1` image carries both fixes.

---

## Security Impact (Low)

| Attribute | Value |
| --------- | ----- |
| **Package** | `juniper-data` |
| **Fixed in** | 0.19.1 |
| **Vulnerability class** | Information exposure through an error message ([CWE-209](https://cwe.mitre.org/data/definitions/209.html)); improper output neutralization for logs ([CWE-117](https://cwe.mitre.org/data/definitions/117.html)) |
| **Advisory** | None. Internal finding: SEC-F35 of the security audit of 2026-12-30; there is no CVE or Dependabot alert |

---

## Changes in v0.19.1

### Security

- **`GET /v1/health/live` no longer returns an exception's text** (security audit finding SEC-F35; CodeQL
  `py/stack-trace-exposure`). The route answers without authentication, and its 503 body carried `str(exc)`: for a
  missing storage directory, the configured path. The body now says `storage path is not a directory`, or, when the
  tick raises, `liveness tick raised an exception; see the service log`. The path and the exception go to the log.
  Status codes and the body's keys are unchanged.
- **`juniper-data[api]` floors `juniper-logging>=0.2.1`** (was `>=0.1.1`; security audit finding SEC-F35, CodeQL
  `py/log-injection`), and the image runs it. In 12-factor mode, the default in a container, the service's text console
  wrote a carriage return, U+2028 or one of seven other line breaks in a logged string as it was, so a caller could
  write what reads as a second record; only a line feed was escaped. juniper-logging 0.2.1 escapes all ten.
  - The floor brings juniper-logging 0.2.0's one change too: an unset mode is `12factor` under systemd only when
    `JOURNAL_STREAM` names the process's own stdout or stderr. `scripts/juniper-data.service` logs to the journal, so it
    stays `12factor`, as containers do. A process that only inherited `INVOCATION_ID` (an IDE terminal, an agent
    session, a `nohup` launch) is now `custom` and also writes `data.<pid>.log`; `JUNIPER_DATA_LOG_MODE=12factor` keeps
    it to stdout.
  - pip moves `juniper-observability` to 0.5.1 with it, and `juniper-service-core` 0.9.0 to 0.9.1: the versions before
    them cap `juniper-logging<0.2.0`.
  - `requirements.lock` moves those three pins and no other: `juniper-logging` 0.1.2 -> 0.2.1,
    `juniper-observability` 0.5.0 -> 0.5.1 and `juniper-service-core` 0.9.0 -> 0.9.1.

---

## Upgrade Notes

- **A host process that only inherited systemd's variables now also writes a log file.** The floor brings juniper-logging 0.2's default mode: an IDE terminal, an agent session or a `nohup` launch is `custom`, and writes `data.<pid>.log` under `$XDG_STATE_HOME/juniper/data/logs`. `JUNIPER_DATA_LOG_MODE=12factor` keeps it to stdout. Containers and journal-connected units are unchanged.
- A monitor that parsed the exception's text out of `/v1/health/live`'s 503 body must read the service log instead.
- Rollback: `pip install 'juniper-data[api]==0.19.0'`, or pin the `0.19.0` image.

## Known Issues

None known at time of release.

---

## References

- [CHANGELOG.md](https://github.com/pcalnon/juniper-data/blob/v0.19.1/CHANGELOG.md)
- [GitHub Release](https://github.com/pcalnon/juniper-data/releases/tag/v0.19.1)
- [PyPI](https://pypi.org/project/juniper-data/0.19.1/)
- Archive target: `notes/releases/RELEASE_NOTES_juniper-data_v0.19.1.md`

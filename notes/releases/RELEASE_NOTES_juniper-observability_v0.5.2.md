# juniper-observability v0.5.2 – :lock: SECURITY PATCH RELEASE

**Release Date:** 2026-12-31
**Release Type:** Security Patch
**Priority:** Low: take it with the next lock refresh of every service that calls `probe_dependency`
**Package Affected:** juniper-observability

---

This is a security-bearing release of `juniper-observability` v0.5.2. `probe_dependency` now returns a fixed message in the status it builds; every earlier release returned the dependency's URL, and on a failure the exception's type and text too. A readiness route that returns that status answers without authentication, so anyone who could reach it could read an internal address. No credential is involved unless a deployment puts one in the URL, and nothing can be changed or executed, so the release is rated Low. The URL and the exception now go to the service log at WARNING. No signature changes, and `name`, `status` and `latency_ms` are unchanged, but a consumer that parses `message` must read the log instead.

Of the Juniper services, only juniper-cascor calls this function (checked in each repository's `main`, 2026-12-31); juniper-canopy and juniper-data build their own readiness messages. Every published consumer's requirement admits 0.5.2 (checked on PyPI, 2026-12-31), so a fresh install resolves it and `pip install -U juniper-observability` moves an existing environment. `pip install -U <consumer>` keeps the installed version, and an image built from a lock gets 0.5.2 with that lock's next refresh.

---

## Security Impact (Low)

| Attribute | Value |
| --------- | ----- |
| **Package** | `juniper-observability` |
| **Fixed in** | 0.5.2 |
| **Vulnerability class** | Generation of error message containing sensitive information ([CWE-209](https://cwe.mitre.org/data/definitions/209.html)) |
| **Advisory** | None. Internal finding: SEC-F35 of the security audit of 2026-12-30; there is no CVE or Dependabot alert |

---

## Changes in v0.5.2

### Security

- **`probe_dependency` no longer puts the dependency's URL or an exception's text in the status it returns** (security
  audit finding SEC-F35). The readiness routes that return it answer without authentication. `message` is now
  `reachable` or `probe failed; see the service log`; a failure logs the name, the URL and the exception at WARNING.
  `name`, `status` and `latency_ms` are unchanged. A consumer that parses `message` for the URL or the exception's
  name must read the log instead.

---

## References

- [CHANGELOG.md](https://github.com/pcalnon/juniper-ml/blob/juniper-observability-v0.5.2/juniper-observability/CHANGELOG.md)
- Archive target: `notes/releases/RELEASE_NOTES_juniper-observability_v0.5.2.md`

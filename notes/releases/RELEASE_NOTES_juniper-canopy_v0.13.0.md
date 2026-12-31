# juniper-canopy v0.13.0 – :lock: SECURITY RELEASE

**Release Date:** 2026-12-31
**Release Type:** Minor, security
**Priority:** High for a canopy that anyone but its operator can reach: upgrade it now
**Package Affected:** juniper-canopy

---

`juniper-canopy` v0.13.0 makes the API key protect the dashboard. In 0.12.0 and earlier the REST API asked for the key, but the dashboard did not, and its controls act with the server's key: anyone who could reach the port could use them. The release also stops canopy from sending its key to an address taken from a request, and makes it check the name it is addressed by.

**Two of these changes can break a deployment**: the sign-in, when an API key is configured, and the name check, behind a proxy that forwards a public name. Read the upgrade notes first.

---

## Security Impact (High)

| Finding | Severity | Affected | Vulnerability class |
| ------- | -------- | -------- | ------------------- |
| SEC-F38, SEC-F22: the dashboard and the training controls worked without the API key | High | 0.12.0 and earlier, with an API key configured | Missing authentication for a critical function ([CWE-306](https://cwe.mitre.org/data/definitions/306.html)) |
| SEC-F37: the dataset selector sent the server's key to an address taken from the request's `Host` header | High | 0.5.0 to 0.12.0, with an API key configured | Server-side request forgery ([CWE-918](https://cwe.mitre.org/data/definitions/918.html)) |
| SEC-F35: `GET /v1/health/ready` returned dependency URLs and exception text without authentication | Low | 0.5.0 to 0.12.0 | Error message containing sensitive information ([CWE-209](https://cwe.mitre.org/data/definitions/209.html)) |

All are fixed in 0.13.0. They are internal findings of the security audit of 2026-12-30; there is no CVE or Dependabot alert. A canopy that listens on loopback only, the default, exposes the first two to its own host rather than to the network.

---

## Changes in v0.13.0

### Security

- **BREAKING with an API key configured: the dashboard asks for a sign-in** (juniper-canopy#897). `/dashboard/` sends a browser to the new `/login`, which takes the API key and sets a session cookie. Without a session or an `X-API-Key` header:
  - everything under `/dashboard/`, and `/api/csrf`, answers `401`;
  - `/api/train/*` answers `401` to an allowed `Origin` with a CSRF token, which used to be enough;
  - `/ws/training`, `/ws/control` and `/ws` close with `4001`.
- **The dataset selector's request to canopy's own API always goes to `127.0.0.1`** (juniper-canopy#896).
- **BREAKING behind a proxy that forwards a public name: canopy answers `400` to a `Host` that is a domain name it is not served under**, over HTTP and WebSocket (juniper-canopy#896). It accepts IP addresses, names without a dot (`localhost`, a compose service name), the hosts of `JUNIPER_CANOPY_WEBSOCKET__ALLOWED_ORIGINS`, and those in the new `JUNIPER_CANOPY_ALLOWED_HOSTS`.
- **`GET /v1/health/ready` no longer returns a dependency's URL or an exception's text** (juniper-canopy#893). Each dependency's `message` is `reachable` or `probe failed; see the service log`; the log has the detail, at WARNING. The names, statuses, latencies and status codes are unchanged.

### Added

- **`scripts/juniper-canopy@.service`, a systemd system unit** (juniper-canopy#894). It appends stdout and stderr to `/var/log/juniper/juniper-canopy.log`. Create `/var/log/juniper` first, as its header shows.

### Changed

- **`scripts/juniper-canopy.service` names its log mode, `JUNIPER_CANOPY_LOG_MODE=12factor`** (juniper-canopy#894), so its records go to the journal. Copy the unit again to get this.

---

## Upgrade Notes

1. `pip install -U juniper-canopy`, or pin the `0.13.0` image.
2. **Behind an ingress or reverse proxy that forwards its public name**, set `JUNIPER_CANOPY_ALLOWED_HOSTS` to a JSON list of those names, for example `["canopy.example.com"]`, unless the WebSocket origin list already has them. juniper-deploy's Helm chart sets it from `canopy.ingress.hosts` (juniper-deploy#319). Compose needs no change.
3. **With an API key configured**, open the dashboard and sign in with the value of `CANOPY_API_KEY`. A script that uses the dashboard, `/api/csrf`, `/api/train/*` or a WebSocket without the key must now send it. With no key configured there is no sign-in, and the dashboard stays open.
4. **Rotate `CANOPY_API_KEY` if canopy 0.5.0 to 0.12.0 was reachable from outside its own host.**

### Rollback Instructions

`pip install juniper-canopy==0.12.0`, or pin the `0.12.0` image. That reopens every finding above, so keep such a canopy on loopback.

---

## Known Issues

- The sign-in sends the API key to canopy, unencrypted unless something in front of it adds TLS. Put TLS in front of a canopy that is reachable off its own host.
- There is no sign-out button. A session ends when canopy restarts, or after `JUNIPER_CANOPY_CSRF_TOKEN_TTL_SECONDS` (one hour by default) with no open dashboard.
- Behind an authenticating proxy, users sign in twice.

---

## References

- [CHANGELOG.md](https://github.com/pcalnon/juniper-canopy/blob/v0.13.0/CHANGELOG.md)
- [GitHub Release](https://github.com/pcalnon/juniper-canopy/releases/tag/v0.13.0)
- [PyPI](https://pypi.org/project/juniper-canopy/0.13.0/)
- Archive target: `notes/releases/RELEASE_NOTES_juniper-canopy_v0.13.0.md`

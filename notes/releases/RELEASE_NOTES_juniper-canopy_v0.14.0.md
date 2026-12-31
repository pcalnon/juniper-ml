# juniper-canopy v0.14.0 Release Notes

**Release Date:** 2026-12-31
**Release Type:** Minor
**Priority:** High for a dashboard installed with pip; otherwise upgrade when you want Redis over TLS or sign-ins that outlive a restart
**Package Affected:** juniper-canopy

---

`juniper-canopy` v0.14.0 ships the dashboard's CSS and JavaScript in the wheel and sdist, which no earlier release did. It also connects to Redis over TLS with a password, keeps dashboard sign-ins there across a restart, and adds a "Sign out" button.

**On a pip install, Redis needs two more variables than the documentation says.** See Known Issues.

---

## Changes in v0.14.0

### Fixed

- **The wheel and the sdist carry `frontend/assets`** (juniper-canopy#900). A dashboard installed with pip had no dark mode or button styles, no live WebSocket updates, no context menus or walkthrough, and did not return to `/login` when its session ended. The container image always had these files. The publish workflow now fails when the built wheel lacks one.
- **`rediss://` connects over TLS** (juniper-canopy#899). canopy dropped the scheme and the user name, so it spoke plain text to a server configured for TLS.
- The Redis tab's keyspace tile reads `--`, not "0 keys", while the server is down (juniper-canopy#899).
- The three documents in `docs/redis/` describe the client that exists (juniper-canopy#899).

### Added

- **Sign-ins and CSRF tokens outlive a canopy restart when Redis is configured** (juniper-canopy#901), so an open dashboard and its training buttons keep working. Redis holds hashes, never a token. A rotated API key still ends every sign-in. While Redis is down canopy works from memory.
- **`JUNIPER_CANOPY_SESSION_SECRET_KEY_FILE`**, a file holding the key that signs the session cookie (juniper-canopy#901). Sign-ins outlive a restart only with a fixed key.
- **A "Sign out" button and `POST /logout`** (juniper-canopy#901), shown when an API key is configured. Signing out ends the session for every copy of its cookie and closes its WebSockets.
- **`REDIS_PASSWORD_FILE` (or `REDIS_PASSWORD`) and `REDIS_CA_FILE`** (juniper-canopy#899), for a server with a password or a private CA.

### Changed

- **`redis>=8.2,<9` is a required dependency** (juniper-canopy#899). The container image lacked it, so its Redis tab always read `DISABLED`. With no server at `REDIS_URL` (default `redis://localhost:6379/0`) the image's tab now reads `DOWN` and the log has one warning.
- **BREAKING for a client of `GET /api/v1/redis/status`: `details.latency_ms` replaces `details.last_ping_ms`** (juniper-canopy#899). It is how long the ping took, where the old field was the time since the last ping.
- An unreachable Redis reads `DOWN` within about a second. The connect and reply limits are 0.5 s, were 5 s (juniper-canopy#899).

### Security

- **Certificate checks cannot be turned off** (juniper-canopy#899). A `REDIS_URL` that tries is refused, as is any scheme but `redis://` and `rediss://`. A refusal never quotes the URL, which can hold the password.
- The Redis routes return the type of an exception, not its text (juniper-canopy#899).

---

## Upgrade Notes

1. `pip install -U juniper-canopy`, or pin the `0.14.0` image. From 0.12.0 or earlier, read the [v0.13.0 notes](https://github.com/pcalnon/juniper-canopy/releases/tag/v0.13.0) first: that release added the sign-in and the host name check.
2. **To keep sign-ins across a restart**, run a Redis server, set `REDIS_URL`, and set `JUNIPER_CANOPY_SESSION_SECRET_KEY_FILE` to a file with a fixed random value. `docs/redis/REDIS_INTEGRATION_MANUAL.md` has the commands. On a pip install, also set the two variables under Known Issues.
3. **To run without Redis**, set `CASCOR_BACKEND_CACHE_ENABLED=false`. The tab then reads `DISABLED`, and sign-ins are kept in memory only.
4. A script that reads `last_ping_ms` must read `latency_ms`.

### Rollback Instructions

`pip install juniper-canopy==0.13.0`, or pin the `0.13.0` image. Everyone signs in again after each restart, and a pip install loses the dashboard's CSS and JavaScript.

---

## Known Issues

- **On a pip install, `REDIS_URL` alone does not turn Redis on.** The wheel does not carry `conf/app_config.yaml`, which turns it on in the image and in a checkout, so the tab reads `DISABLED` and sign-ins end at a restart. Also set `CASCOR_BACKEND_CACHE_ENABLED=true` and `CASCOR_BACKEND_CACHE_TYPE=redis`.
- If canopy restarts while Redis is unreachable, a sign-out it had not yet sent is lost, and a copy of that session's cookie works again until its entry expires (one hour by default).
- The sign-in sends the API key to canopy, unencrypted unless something in front of it adds TLS. Put TLS in front of a canopy that is reachable off its own host.

---

## References

- [CHANGELOG.md](https://github.com/pcalnon/juniper-canopy/blob/v0.14.0/CHANGELOG.md)
- [GitHub Release](https://github.com/pcalnon/juniper-canopy/releases/tag/v0.14.0)
- [PyPI](https://pypi.org/project/juniper-canopy/0.14.0/)
- Archive target: `notes/releases/RELEASE_NOTES_juniper-canopy_v0.14.0.md`

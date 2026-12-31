# Connecting juniper-canopy to Redis: design

- **Project**: Juniper
- **Repositories**: juniper-canopy (the client), juniper-deploy (the server, compose and Helm)
- **Author**: Paul Calnon (drafted by Amp)
- **Date**: 2026-12-31
- **Status**: ACCEPTED. The Overtoad took all three recommendations on 2026-12-31 (§7). All three steps are built: step 1
  is juniper-canopy#899, step 2 is juniper-deploy#322 and #323, and step 3 is juniper-canopy#901 and juniper-deploy#324. A
  canopy release later than 0.13.0 has to carry them, and juniper-deploy has to pin it, before a stack uses Redis.

juniper-canopy has never used the Redis that both stacks run for it. This design connects it in three steps: a client that
speaks `redis://` and `rediss://` (Redis over TLS) correctly, a server it can safely trust, and then one real use, which is
to keep dashboard sign-ins and CSRF tokens across a canopy restart.

The Overtoad ruled on 2026-12-31 that Redis stays on in the Helm chart and that canopy should be brought to use it. He
wrote "rediss", so TLS is part of the design rather than an extra.

## 1. Before step 1, Redis ran and nothing used it

Read from juniper-canopy `main` and juniper-deploy `main` (`be92e49a`) on 2026-12-31.

- **canopy cannot connect.** `src/backend/redis_client.py` needs the `redis` package, which `pyproject.toml` declares in no
  dependency or extra and the 0.12.0 image does not hold. The Redis tab reports `DISABLED`.
- **canopy would store nothing if it could.** That client only pings the server and reads `INFO` for the tab. The caching,
  sessions and publish/subscribe in `docs/redis/REDIS_INTEGRATION_REFERENCE.md` were planned in 2025 and never built.
- **`rediss://` would lose its TLS.** `_get_redis_config` keeps the host, port, database and password of the URL, and drops
  the scheme, the username and the query. Given `rediss://canopy:pw@cache.example:6380/2?ssl_ca_certs=/ca.pem`, it builds a
  plain connection. A server that also accepts plain connections would receive the password unencrypted.
- **It reports success after a failure.** `_create_connection_pool` logs "Redis connection established" whatever the ping
  returned, and the status and metrics routes return raw exception text.
- **The chart's Redis is open to the cluster.** The Redis subchart's NetworkPolicy admits every pod on port 6379, so only
  the password protects it. That password has a placeholder default and reaches canopy as plain text in `REDIS_URL`.
- **The chart's image is frozen.** `bitnamilegacy/redis` gets no security fixes. Compose runs the official
  `redis:7.4-alpine`, with no password, on an internal network.

None of this does harm while Redis holds nothing. All of it matters once Redis holds sign-ins.

## 2. What Redis should hold: sign-ins and CSRF tokens

canopy runs one process and one replica, so Redis earns its place only for state that a restart loses and nobody else
keeps.

| State in canopy | Lost on restart? | In Redis? |
| --- | --- | --- |
| CSRF tokens (`src/csrf.py`) | Yes. The browser fetches one per page load, so an open dashboard's training buttons get `403` until it is reloaded (read from the code, not reproduced) | **Yes** |
| Sign-ins (juniper-canopy#897, first released in 0.13.0) | Yes, everyone signs in again | **Yes** |
| Metrics history, topology, status | No. canopy reads them back from juniper-cascor (`src/backend/state_sync.py`) | No: a second copy could disagree with cascor |
| Rate-limit counters | Yes, but they last a minute | No, until canopy runs several replicas |
| Demo snapshots | Yes, and they are simulated | No |

**Redis is not strictly required for this.** A fixed `JUNIPER_CANOPY_SESSION_SECRET_KEY` and tokens signed with it would
also survive a restart, with no server to run. Redis adds two things: canopy can end one sign-in (a sign-out button, which
#897 lacks), and a second replica could share them. If neither matters, the honest alternative is step 1 alone, or no Redis.

## 3. Step 1: a client that connects correctly (juniper-canopy)

- Add `redis>=8.2,<9` to the required dependencies. It is 7.7 MB installed and needs nothing else on Python 3.12 and later.
- Build the client with `redis.Redis.from_url`, which reads the scheme, username, database and query itself. Delete
  `_get_redis_config`'s own URL parsing. Refuse any scheme but `redis` and `rediss`.
- Keep `REDIS_URL`, and add two variables so that no secret sits in it:
  - `REDIS_PASSWORD_FILE`, a mounted file, used when the URL carries no password;
  - `REDIS_CA_FILE`, the CA certificate that signed the server's, passed only for `rediss://`.
- Never offer a switch that turns certificate checks off.
- Log "connected" only after a ping succeeds. Return the exception's class from the two routes, and keep the detail for the
  log.
- Limit connecting and each reply to 0.5 seconds, not 5. The tab gives up after 2 seconds, so with the old limit it
  reported its own timeout for a server that did not answer.
- Use Redis for nothing yet. The Redis tab then tells the truth, which is the acceptance test for this step.

A probe confirmed the client half on 2026-12-31, with redis 8.2.1 on Python 3.14.7 against `redis:7.4-alpine` serving TLS
only, as a non-root user on a read-only root:

| Connection | Result |
| --- | --- |
| `rediss://`, the right CA file, the password passed separately | connects |
| no CA file, or another CA | refused: certificate verify failed |
| a host name that the certificate does not list | refused: certificate verify failed |
| a wrong password | refused: `AuthenticationError` |
| `redis://` to the TLS port | refused: connection closed by server |
| `redis://` with a CA file | `TypeError`, so canopy must pass the CA for `rediss://` only |

**One trap.** Python 3.13 and later refuse a CA certificate that has no key-usage field, and `openssl req -x509` makes one
without it by default. Helm's `genCA` and `genSignedCert` set the field, and the probe connected with their certificates.

## 4. Step 2: a server worth trusting (juniper-deploy)

**Helm: TLS on.** Replace the Bitnami subchart with one small Deployment in this chart:

- The official `redis:7.4-alpine`, pinned by digest, as compose runs. The subchart's start-up scripts need the Bitnami
  image, so moving off the frozen image means moving off the subchart.
- TLS only (`--port 0 --tls-port 6379`). `genSignedCert` makes the certificate, and `lookup` keeps it across upgrades. An
  `existingSecret` value takes certificates from elsewhere, such as cert-manager. Tools that render without a cluster, such
  as Argo CD, cannot use `lookup`: they need `existingSecret`.
- The password in the chart's Secret, mounted as a file in both pods. The render fails while it is empty, as for the API
  keys, and the placeholder goes.
- A NetworkPolicy that admits canopy alone.
- No persistence, `maxmemory` below the pod's limit, and `volatile-ttl` eviction, which drops what expires soonest.

This breaks upgrades that set `redis.*` subchart values, so it is a major chart version.

**Compose: a password, no TLS.** Redis stays on the internal `backend` network and publishes no port. Reading that traffic
takes root on the host, and root can read the secrets anyway. The password still matters, because every container on
`backend` can reach Redis. It joins the other files in `secrets/`. Setting `REDIS_URL=rediss://…` for an outside server works
after step 1.

Either order is safe: the released canopy ignores Redis, and step 1's client connects to today's server.

## 5. Step 3: sign-ins and CSRF tokens in Redis (juniper-canopy)

- **Keys**: `canopy:csrf:<sha256 of the token>` and `canopy:session:<sha256 of the session id>`, each with the current
  one-hour expiry. A copy of Redis then yields no usable token.
- **Validation** is one `GETEX`, which reads the entry and renews its expiry together.
- **A rotated API key must still end every sign-in**, as #897 promises. Each session stores a scrypt hash of the key it
  was made with, salted with the cookie's signing key, and is refused when the current key's differs. The restart used to do
  this.
- **The cookie's signing key must stay the same**, so the stacks set `JUNIPER_CANOPY_SESSION_SECRET_KEY_FILE`. Nothing else
  needs the key, so each stack makes its own and keeps it: `scripts/prepare_secrets.bash` for compose, the chart for Helm.
  Without it canopy makes a random one at each start.
- **Sign-out** deletes the session's entry and closes its WebSockets, which check the sign-in only when they connect.

**When Redis is down, canopy behaves as it does today.** It also keeps every token in its own memory, and a token is good
if either store knows it. Two cases follow:

- A Redis outage changes nothing until canopy restarts, and then people sign in again.
- A sign-out during an outage could be undone when Redis returns. canopy therefore keeps the deletion and repeats it. If
  canopy also restarts before that, the deletion is lost, and a copy of the cookie works until its entry expires.

Calls time out after 0.5 seconds, as in step 1, and a failure pauses Redis calls for 5 seconds. They use `redis.asyncio`,
because the CSRF check runs on the event loop. canopy's readiness does not depend on Redis; the tab and one log line per
change report its state.

## 6. Checks

| Step | Check |
| --- | --- |
| 1 | CI starts `redis:7.4-alpine` twice, plain and TLS, and runs `test_redis_real_instance.py` against both, with the refusals in §3 |
| 2 | `scripts/test_k8s.sh`: Redis serves TLS only, a pod outside the release cannot reach it, and canopy's tab reads `UP` |
| 3 | Restart canopy under an open dashboard: training buttons still work. Stop Redis: they still work. Rotate the key: the sign-in ends |

Each step also corrects the documents it makes true or false: `REDIS_INTEGRATION_QUICK_START.md`,
`REDIS_INTEGRATION_MANUAL.md` and `REDIS_INTEGRATION_REFERENCE.md` in juniper-canopy's `docs/redis/`, and the Redis row of
its `docs/DEVELOPER_CHEATSHEET.md`.

## 7. What the Overtoad decided on 2026-12-31

1. **Redis holds CSRF tokens and sign-ins first** (steps 1 to 3). The alternative was to stop after step 2, with a Redis
   tab that works and no stored state.
2. **TLS is on in Helm, not in compose** (§4). TLS in compose would need a script that makes and renews certificates on
   each host.
3. **The Helm chart drops the Bitnami subchart.** Keeping it would mean keeping an image that gets no security fixes.

The order is step 1, step 2, step 3. The check that the tab reads `UP` in step 2 needs a canopy release with step 1.

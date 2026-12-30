# Juniper Ecosystem Security Audit

**Project**: Juniper (ecosystem-wide)
**Repository**: pcalnon/juniper-ml
**Author**: Paul Calnon (audit performed via Amp)
**License**: MIT License
**Date**: 2026-12-30
**Status**: Findings report. Nothing in the audited repos was changed. This document is the basis for the hardening work in section 8.
**Diff base**: [`JUNIPER_2026-07-02_JUNIPER-ECOSYSTEM_STACK-SECURITY-AUDIT-PLAN.md`](JUNIPER_2026-07-02_JUNIPER-ECOSYSTEM_STACK-SECURITY-AUDIT-PLAN.md) (findings SEC-F01 to SEC-F22)

---

## 1. Summary

Juniper's code and its CI are in better shape than its configuration and its credentials. The service code has no command-injection, unsafe-deserialization or TLS-bypass sinks, every GitHub Action is pinned to a commit SHA, and all 14 repos enforce signed commits and required checks. The serious gaps sit around that core: a Helm chart that deploys every service unauthenticated by default, one service lockfile with a critical and two high advisories, agent sessions that run without permission prompts beside broad credentials, and GitHub security features that are switched off on most public repos.

This audit re-verified the 22 findings of the July audit plan against current code and widened the scope to what that plan left out: CI/CD and the supply chain, GitHub settings, Kubernetes, the repos added since July, and the agent tooling on the development host. Of the 22 July findings, 4 are fixed, 5 are partly fixed, 10 are still open, 2 were strengths and still are, and 1 was not re-verified. This audit adds 14 findings (SEC-F23 to SEC-F36): 3 High, 7 Medium, 3 Low and 1 informational.

The five things to do first:

1. **Make the Helm chart fail closed** (SEC-F23). A default `helm install` creates empty API keys and sets no `*_REQUIRE_AUTH` flag, so every protected route answers without a key.
2. **Refresh juniper-recurrence's lockfile** (SEC-F24). It pins `certifi` 2026.7.22 and `urllib3` 2.7.0; the other three service lockfiles already carry the fixed versions.
3. **Tighten the agent posture on the development host** (SEC-F25, SEC-F26). A tracked setting removes permission prompts for every agent session, and a bearer token sits in a file that other local users can read.
4. **Turn on the GitHub security features that are off** (SEC-F27). Dependabot alerts are disabled on 7 of 10 public repos, and juniper-deploy has no secret scanning.
5. **Finish the July control-surface work** (SEC-F22, still open). Canopy's training controls still accept an allow-listed `Origin` header and an anonymously minted CSRF token; the loopback bind is their only real guard.

No offensive, proof-of-concept or exploit code was written, and no step was handed to another model. Section 2.4 says what that means for the evidence.

## 2. Scope, method and limits

### 2.1 Scope

Fourteen repositories, each audited at the head of `origin/main` on 2026-12-30:

| Repository | Visibility | Commit | Role |
| --- | --- | --- | --- |
| juniper-cascor | public | `64cecfaa` | CasCor training service |
| juniper-data | public | `c170385a` | Dataset service |
| juniper-data-client | public | `ddd06df4` | Client library |
| juniper-cascor-client | public | `d37fe2bb` | Client library |
| juniper-cascor-worker | public | `503528b7` | Training worker |
| juniper-ml | public | `efe9e4b3` | Meta-package, seven shared packages, tooling |
| juniper-canopy | public | `77c3e3c1` | Dashboard |
| juniper-deploy | public | `6d543d8a` | Compose stack and Helm chart |
| juniper-recurrence | public | `a6fecbe3` | LMU service, model and client |
| juniper-orchestrator | public | `ca8e928d` | Local-LLM orchestrator and MCP server |
| juniper-harcot | private | `2fc515ea` | Equities study tooling |
| juniper-cambium | private | `638b1a97` | Hybrid-network sub-project |
| juniper-k8s | private | `5c7b752f` | Cluster bring-up scripts |
| juniper-slacker | private | `840f2a9a` | Slack bridge (not running) |

`juniper-legacy/` is an archive, not a git repository, and is out of scope. The audit also covers each repo's GitHub settings and the Juniper-specific configuration of the development host (agent settings, credential files, listening ports). It does not cover the host's operating system, third-party container images beyond their pins, or the contents of published wheels and images.

### 2.2 Method

Every claim rests on one of four kinds of evidence, and section 9 says which backs which:

- **Static measurement against `origin/main`.** The local checkouts were 1 to 30 commits behind their remotes. Rather than pull a primary checkout, the audit exported each remote head to a read-only tree and measured that. `util/ad-hoc/2026-12-30_security_audit_static_checks.py` prints one observed value per check (93 lines); appendix A maps checks to findings.
- **GitHub API reads** with `gh api`: repository security settings, rulesets, environments, secret names, deploy keys, and open Dependabot, code-scanning and secret-scanning alerts.
- **Scanner runs**: bandit at medium severity and above over shipped code, osv-scanner over the five service lockfiles, and `util/ad-hoc/2026-12-30_secret_shape_history_scan.py` over each repo's tracked tree and full git history.
- **Read-only host observation**: file modes, listening sockets, running processes.

### 2.3 Severity scale

Critical, High, Medium, Low and Info, as in the July plan, with the same exposure modifier: a weakness behind a loopback bind or an internal network rates lower than the same weakness on a routable interface. Severities describe the project as it is run today, by one developer on hosts he controls. A finding that would rate higher after a change in exposure says so.

### 2.4 Limits

- **Nothing was exercised.** The audit did not send a request to a running service, start a stack or attempt any bypass. Findings that describe what a caller could do are read from code and configuration. The July plan's live confirmations (its section 5.2) are the only dynamic evidence, and they predate the fixes recorded in section 5.
- **No hand-off occurred.** The owner authorized sending a prohibited step to another model. No step needed it.
- **Published artifacts were not inspected.** Where a finding concerns a lockfile or Dockerfile, the claim is about the file on `main`, not about the image or wheel built from an earlier commit.
- **Two account facts are unknown.** The API token cannot read whether the GitHub account has two-factor authentication, and the audit did not verify the internal permission check of `anthropics/claude-code-action` at its pinned commit.
- **Two July findings were not re-verified**: SEC-F20 (single-worker starvation), and the deny-list half of SEC-F21.
- **Secret values were never printed.** The scans report rule names, counts and file locations. One script read `juniper-ml/.mcp.json` to classify its header values by shape; no value reached a log or this document.

## 3. Strengths

These were verified, and the hardening work should keep them.

### 3.1 Code

- No `shell=True`, `os.system`, `eval`, `exec`, `pickle.load`, `verify=False` or `allow_pickle=True` anywhere in shipped code across the 14 repos. The one `yaml.load` (juniper-harcot) passes a `SafeLoader` subclass. Every `torch.load` sets `weights_only=True`.
- Snapshot unpickling in juniper-cascor goes through two allow-list unpicklers that fail closed.
- API keys and CSRF tokens are compared with `hmac.compare_digest`, on bytes, across the whole key list.
- bandit reports nothing at medium severity or above in juniper-cascor, juniper-data, juniper-recurrence, juniper-harcot, juniper-cambium, the three client and worker packages, juniper-service-core or juniper-observability.
- The Sentry integration scrubs credential headers and cookies from events and transactions and never captures frame-local variables.

### 3.2 Services

- Since July, all four services take a `require_auth` flag, and the compose stack sets it to `true` for each. A missing or undecryptable secret now stops the stack instead of opening it.
- juniper-cascor and juniper-canopy check their bind posture at startup. cascor refuses a non-loopback bind unless the operator attests that the port is published on loopback only or that an authenticating proxy fronts it.
- The compose stack publishes ports on `127.0.0.1` by default, keeps the `backend` and `data` networks internal, and pins static subnets.
- Canopy's dataset-import route is off by default, rejects loopback, private, link-local and reserved targets, and does not follow redirects. All seven snapshot routes sanitize the id before building a path.
- CORS is same-origin by default, and none of the three services that configure it combines credentials with a wildcard origin.

### 3.3 CI/CD and governance

- All 814 action references across the 12 repos with workflows are pinned to a 40-character commit SHA.
- No workflow uses `pull_request_target` or `workflow_run`. The default `GITHUB_TOKEN` is read-only in every repo.
- All 14 repos have two active rulesets on the default branch. One requires signed commits, required status checks (4 to 25 per repo) and a pull request, and blocks force pushes and branch deletion. The other requires a pull request and has no bypass actor at all.
- PyPI publishing uses trusted publishing (OIDC, no stored token), behind an environment with a required reviewer, a wait timer and a tag policy. The publish step uploads with `attestations: true`.
- Ten repos run CodeQL and nine run a `security-scan` workflow with pip-audit. No repo with secret scanning enabled has an open secret-scanning alert.

### 3.4 Secrets

- No live credential is present in the tracked files or the git history of any of the 14 repos (section 9.3). The only pattern match is the AWS documentation example key.
- Secrets at rest are SOPS-encrypted with age. The age key file and every file under `juniper-deploy/secrets/` are mode 600.
- In juniper-ml a pre-commit hook blocks an unencrypted `.env`, and the tracked `.env.*` files in juniper-deploy and juniper-canopy hold configuration only.

### 3.5 Containers

- The five first-party Dockerfiles use multi-stage builds, run as a non-root user, define a health check and install from a lockfile.
- The long-running first-party services and redis drop all capabilities and set `no-new-privileges`. First-party images are pinned by version, no longer `:latest`.
- The Helm chart sets `runAsNonRoot`, a read-only root filesystem and `drop: ALL`, and ships a default-deny NetworkPolicy with one policy per service.

### 3.6 Agent tooling

- The orchestrator runs model-written commands under bubblewrap with private PID, network, IPC and user namespaces, a cleared environment, a read-only `.git` and a disabled push URL.

## 4. New findings

Finding IDs continue the July register. Each finding gives the evidence, the risk and the remediation.

| ID | Severity | Area | Finding |
| --- | --- | --- | --- |
| SEC-F23 | High | Kubernetes | The Helm chart deploys every service unauthenticated by default |
| SEC-F24 | High | Dependencies | juniper-recurrence's lockfile pins `certifi` and `urllib3` versions with critical and high advisories, and nothing refreshes it |
| SEC-F25 | High | Agent tooling | Agent sessions run without permission prompts, on unpinned MCP servers, beside broad credentials |
| SEC-F26 | Medium | Secrets | A bearer token is stored in plaintext in a file that other local users can read |
| SEC-F27 | Medium | GitHub | Dependabot alerts, secret scanning and vulnerability reporting are off on most repos |
| SEC-F28 | Medium | Services | juniper-recurrence binds every interface by default, with authentication off and no bind check |
| SEC-F29 | Medium | Credentials | Credentials are broader, more numerous and longer-lived than their use requires |
| SEC-F30 | Medium | Supply chain | Dependencies and images are pinned by name and version, not by content |
| SEC-F31 | Medium | Tooling | Security tooling covers the older repos and skips the newer ones |
| SEC-F32 | Medium | Agent tooling | The Slack bridge accepts commands from any sender |
| SEC-F33 | Low | CI/CD | Two workflow patterns rely on someone else's check |
| SEC-F34 | Low | Agent tooling | The orchestrator sandbox can read every file the user can |
| SEC-F35 | Low | Services | Error text reaches callers and logs, and the code-scanning backlog is untriaged |
| SEC-F36 | Info | Mixed | Items to know about, with no action required today |

### SEC-F23 (High): the Helm chart deploys every service unauthenticated by default

**Evidence.** `juniper-deploy/k8s/helm/juniper/values.yaml` sets `secrets.create: true` with every key empty (`juniper_data_api_keys: ""`, `juniper_cascor_api_keys: ""`, `canopy_api_key: ""`). The chart contains no reference to any `*_REQUIRE_AUTH` variable (check AUTH-04: 0). Each service defaults `require_auth` to `False` (AUTH-01) and treats an empty key list as "authentication disabled".

**Risk.** This is the July plan's SEC-F01 fail-open chain, fixed for compose and still present for Kubernetes. A default `helm install` serves training control, dataset and snapshot routes to any pod or ingress client without a key. The chart's NetworkPolicies limit which pods can connect, and canopy's ingress is enabled by default, so the dashboard's proxied routes are the exposed path.

**Remediation.** Set `JUNIPER_<SVC>_REQUIRE_AUTH=true` in each deployment template, as `docker-compose.yml` does. Make the chart fail at render time when `secrets.create` is true and a key is empty (`required` or a `fail` guard). Add the same placeholder check for the redis and Grafana passwords in `values.yaml`. Longer term, flip the service default itself to `True` so that every launch path is closed unless an operator opens it.

### SEC-F24 (High): juniper-recurrence's lockfile pins vulnerable `certifi` and `urllib3`

**Evidence.** `juniper-recurrence/juniper-recurrence/requirements.lock` pins `certifi==2026.7.22` and `urllib3==2.7.0` (check CONT-04). osv-scanner, run on 2026-12-30, reports:

| Package | Advisory | Severity | Fixed in | Summary (as published) |
| --- | --- | --- | --- | --- |
| certifi 2026.7.22 | GHSA-6q48-6c7w-9gw2 | Critical | 2026.10.18 | Bundles root CAs whose intermediate CA keys were compromised |
| urllib3 2.7.0 | GHSA-8988-9cw3-xx77 | High | 2.8.0 | HTTPS proxy TLS configuration may be ignored or overridden |
| urllib3 2.7.0 | GHSA-vxq7-64xx-v4gw | High | 2.8.0 | Chunked reads buffer an unbounded chunk-size line into memory |
| urllib3 2.7.0 | GHSA-gh4c-6fx4-qh6g | Moderate | 2.8.0 | Chunked deflate streaming can enter an infinite loop |

The lockfiles of juniper-cascor, juniper-data and juniper-canopy pin `certifi==2026.11.20` and `urllib3==2.8.1`. The recurrence lockfile was last touched on 2026-12-07 by a feature PR that did not refresh these pins. The recurrence Dockerfile installs from this lockfile.

**Why nothing caught it.** juniper-recurrence has no `lockfile-update.yml` (check CI-05), has Dependabot alerts disabled (SEC-F27), and its `security-scan` workflow audits the three packages' declared dependencies, not this lockfile's pins.

**Risk.** The service makes outbound HTTPS calls to juniper-data through these libraries. The certifi advisory weakens the trust store those calls rely on; the urllib3 advisories allow a malicious or compromised upstream to exhaust memory or hang a worker. Inside the compose stack the upstream is a sibling container, which lowers the practical exposure, so this rates High and not Critical.

**Remediation.** Regenerate the lockfile, cut a patch release and repin the image in juniper-deploy. Add the `lockfile-update.yml` workflow that seven sibling repos already run. Add an osv-scanner or `pip-audit -r requirements.lock` step so a lockfile is audited as what it is. One unfixed advisory remains elsewhere and needs no action yet: `pillow==13.0.0` in the cascor and data lockfiles (GHSA-rr9w-vmjp-9cg9, Moderate, no fixed version published).

### SEC-F25 (High): agent sessions run without permission prompts, beside broad credentials

**Evidence.**

- The tracked `juniper-ml/.amp/settings.json` sets `"amp.dangerouslyAllowAll": true` (check CODE-04). Every Amp session in a juniper-ml checkout runs every tool call without asking. This audit session ran under that setting.
- The tracked `juniper-ml/settings.local.json` sets `enableAllProjectMcpServers: true` and allows `WebFetch` and `Bash(sudo apt:*)` without a prompt.
- `juniper-ml/.mcp.json` starts three MCP servers from unpinned sources on every session: Serena from the head of a GitHub repository (`uvx --from git+https://github.com/oraios/serena`), `npx -y @upstash/context7-mcp`, and `npx @playwright/mcp@latest`. `conf/hosts/<host>/mcp.json` already pins Serena for one host; this file does not use that pin.
- `scripts/claude_interactive.bash` and the orchestrator's cloud dispatch can pass `--dangerously-skip-permissions`.
- In reach of any such session: the `gh` token (scopes `repo`, `workflow`, `delete_repo`, `admin:public_key`), the SOPS age private key, the decrypted files under `juniper-deploy/secrets/`, write-enabled deploy keys, and the commit-signing key when it is unlocked.

**Risk.** Agent sessions read untrusted text all day: web pages, MCP server responses, dependency source, issue comments. With prompts removed, one successful prompt injection, or one compromised release of an unpinned MCP server, runs commands as the user with the credentials above. That is the largest blast radius found in this audit, because it reaches every repo, every secret and the publish path at once. It rates High and not Critical because it needs an attacker-controlled input to reach a session.

**Remediation.**

1. Remove `amp.dangerouslyAllowAll` from the tracked settings file. Keep an explicit allow-list of the commands sessions need, and keep prompts for network fetches, `git push`, `gh` writes, `sudo` and anything touching `secrets/` or `~/.config/sops`.
2. Pin every MCP server to a version or commit, as `conf/hosts/` already does for Serena, and review the pin when it moves.
3. Reissue the `gh` token without `delete_repo` and `admin:public_key` (SEC-F29).
4. Treat `--dangerously-skip-permissions` as acceptable only inside a sandbox such as the orchestrator's (SEC-F34 notes how to tighten it).

### SEC-F26 (Medium): a bearer token in plaintext, readable by other local users

**Evidence.** In `juniper-ml/.mcp.json` the `hf-mcp-server` entry carries a literal `Authorization` header value 44 characters long. The file's mode is 664. The `kaggle` entry in the same file uses an environment reference instead. The file is gitignored and has never been committed (`git log --all -- .mcp.json` is empty), and no token of that shape appears in the tracked tree or history.

**Risk.** Any local account, any process running as the user and any MCP server started from the same file can read the token. It has not leaked through git.

**Remediation.** Replace the literal with an environment reference, as the Kaggle entry does, and load the value from the SOPS-encrypted `.env`. Set the file to mode 600. Rotate the token: it is cheap, and the file has been readable for an unknown time.

### SEC-F27 (Medium): GitHub security features are off on most repos

**Evidence (GitHub API, 2026-12-30).**

| Feature | On | Off |
| --- | --- | --- |
| Dependabot alerts (public repos) | juniper-ml, juniper-canopy, juniper-orchestrator | juniper-cascor, juniper-data, juniper-data-client, juniper-cascor-client, juniper-cascor-worker, juniper-deploy, juniper-recurrence |
| Secret scanning and push protection (public repos) | nine repos | juniper-deploy |
| Private vulnerability reporting (public repos) | juniper-ml, juniper-canopy, juniper-orchestrator | the other seven |
| `SECURITY.md` | none | all 14 (check CI-08) |
| Code scanning and secret scanning (private repos) | none | juniper-harcot, juniper-cambium, juniper-k8s, juniper-slacker |

Each of the seven repos with alerts off does carry a `dependabot.yml`, so version-update PRs still arrive; what is missing is the alert when a pinned dependency gains an advisory. SEC-F24 is the direct cost.

**Risk.** A vulnerable dependency raises nothing in seven repos. A secret pushed to juniper-deploy, the repo that holds the stack's encrypted secrets and example secret files, is not blocked. A researcher who finds a flaw has no private channel in seven repos and no policy in any.

**Remediation.** Enable Dependabot alerts and security updates on the seven repos, and secret scanning with push protection on juniper-deploy; each is one settings change. Enable private vulnerability reporting on all public repos. Add a `SECURITY.md` (supported versions, how to report, expected response time) to each repo, or one in a `.github` repository that the user account's repos inherit.

### SEC-F28 (Medium): juniper-recurrence binds every interface by default

**Evidence.** `juniper_recurrence/settings.py` defaults `host` to `"0.0.0.0"` and `require_auth` to `False` (AUTH-01, AUTH-02). The service has no bind-posture check, and neither does juniper-service-core, which it is built on (AUTH-06: 0 files). juniper-cascor and juniper-canopy default to loopback and check the bind at startup. juniper-data defaults to loopback and has no check.

**Risk.** juniper-recurrence has no conda environment and is installed into whichever one is active, so running it outside a container is a normal path. There it listens on every interface with authentication off unless the operator sets two variables. The compose stack is not affected: it sets `REQUIRE_AUTH=true` and publishes on loopback.

**Remediation.** Default `host` to `127.0.0.1` and let the Dockerfile or compose file set `0.0.0.0`, as the other services do. Move cascor's bind-posture check into juniper-service-core so that recurrence and juniper-data inherit it.

### SEC-F29 (Medium): credentials are broader, more numerous and longer-lived than needed

**Evidence.**

- **Deploy keys.** Every repo checked (juniper-ml, juniper-cascor, juniper-data, juniper-canopy, juniper-deploy, juniper-recurrence) has two or three deploy keys, all write-enabled. Two of juniper-recurrence's three have never been used. Each repo's main ruleset lists `DeployKey` as an always-bypass actor.
- **`gh` token.** The CLI token on the development host carries `delete_repo` and `admin:public_key` beside `repo` and `workflow`.
- **`SOPS_AGE_KEY`.** Eight repos store the age private key as an Actions secret. No workflow in any repo references `secrets.SOPS_AGE_KEY`.
- **One age recipient.** All eight `.sops.yaml` files name the same single recipient (CODE-05). This is the July plan's SEC-F07, unchanged.
- **Tags are unprotected.** No repo has a tag ruleset. The PyPI environment accepts deployments from tags matching `v*`, `rc*`, `hf*` and their `juniper-*` forms.

**Risk.** The second ruleset (`juniper-no-direct-push`, no bypass actors) still forces a pull request, so a stolen deploy key cannot push to `main`. It can push branches and tags. The stored `SOPS_AGE_KEY` decrypts every secret in every repo and is readable by any workflow run that a write-access actor can start, while serving no workflow. A stolen `gh` token can delete repositories.

**Remediation.** Delete the two unused deploy keys, make the rest read-only where the host only pulls, and remove `DeployKey` from the bypass list. Delete `SOPS_AGE_KEY` from the eight repos, or keep it only in the one repo whose workflow decrypts, scoped to an environment. Reissue the `gh` token with `repo` and `workflow` only. Add a tag ruleset that restricts creation and blocks deletion and update of release tags. Split the age key by environment when SEC-F07 is taken up.

### SEC-F30 (Medium): dependencies and images are pinned by name, not by content

**Evidence.**

- None of the five service lockfiles carries hashes, and no Dockerfile passes `--require-hashes` (CONT-03, CONT-04).
- Every Dockerfile's base image is a tag (`python:3.14-slim`, `python:3.13-slim`, `python:3.12-slim`), not a digest. Each builder stage also runs `pip install --upgrade pip wheel setuptools` with no pin.
- No image in `docker-compose.yml` is pinned by digest (CONT-02: 0), including the four third-party images.
- No `dependabot.yml` covers the `docker` ecosystem (CI-07), so base and third-party images are never proposed for update.
- No workflow signs an image or publishes an SBOM, and only juniper-deploy scans images.

This extends the July plan's SEC-F16 and SEC-F18. Actions are the exception: they are pinned by SHA.

**Risk.** A re-tagged base image, or a package re-uploaded to an index mirror, changes what is built without changing any file in the repo. The four third-party images (`prometheus`, `alertmanager`, `grafana`, `redis`) are also the ones with the weakest container settings (SEC-F15).

**Remediation.** Generate lockfiles with hashes (`uv pip compile --generate-hashes`) and install with `--require-hashes`. Pin base and compose images as `tag@sha256:digest`, and add the `docker` ecosystem to `dependabot.yml` so the digests move by PR. Add an image scan and an SBOM to each `publish-image.yml`, and sign images with cosign once the first two are in place.

### SEC-F31 (Medium): security tooling skips the newer repos

**Evidence (checks CI-05, CI-06, CI-09, CI-10, CI-11).**

| Repository | CodeQL | pip-audit | gitleaks in CI | bandit hook | `dependabot.yml` | Lockfile refresh |
| --- | --- | --- | --- | --- | --- | --- |
| The eight original repos | yes | yes | yes | yes (not juniper-deploy) | yes | yes (not juniper-deploy) |
| juniper-recurrence | yes | yes | no | yes | yes | no |
| juniper-orchestrator | yes | no | no (pre-commit only) | no | no | no lockfile |
| juniper-harcot | no | no | no | yes | no | no lockfile |
| juniper-cambium | no | no | no | yes | no | no lockfile |
| juniper-k8s | no | no | no | no | no | no lockfile |
| juniper-slacker | no | no | no | no | no | no lockfile |

**Risk.** The repos added since July carry the new attack surface (a sandbox, an MCP server, cluster bootstrap scripts, a Slack bridge) and the least scanning. juniper-orchestrator is public and runs model-written code.

**Remediation.** Treat the eight original repos' workflow set as the baseline and roll it out: `security-scan.yml`, gitleaks, `dependabot.yml` and the bandit hook to juniper-orchestrator first, then to the private repos as their GitHub plan allows. For juniper-k8s and juniper-slacker, shellcheck and gitleaks in pre-commit cover most of what matters.

### SEC-F32 (Medium): the Slack bridge accepts commands from any sender

**Evidence.** `juniper-slacker/juniper_bridge.py` dispatches every `app_mention` event to a handler chosen by keyword (`!file`, `!bash`, `!claude`). It logs the sender and never checks it: the code holds no user or channel allow-list. `!file` is implemented and writes files under two allowed roots. `!bash` and `!claude` are stubs that return "not yet implemented". The bridge was not running on the audit host. The uncommitted `.env.enc` in the juniper-ml primary checkout adds Slack agent-control tokens, so this work is in progress.

**Risk.** Today any member of the workspace, in any channel the bot has joined, can write files on the host. When the `!bash` and `!claude` handlers land, the same members can run commands and start agent sessions. A Slack account takeover then becomes host access. This rates Medium while the handlers are stubs and High from the day they are not.

**Remediation.** Before the two stubs are implemented: check the sender against an allow-list of Slack user IDs and the channel against one channel ID, and drop everything else without a reply. Make `!bash` call named functions from `bash_functions/` only, never a free-form string. Run the bridge and anything it starts under the orchestrator's sandbox. Log every accepted command with its sender.

### SEC-F33 (Low): two workflow patterns rely on someone else's check

**Evidence.**

- `claude.yml` in eight repos (check CI-03) triggers on any issue, comment or review containing `@claude`, with `contents: write`, `pull-requests: write`, `issues: write` and `id-token: write`. Its `if` condition tests the text only, not who wrote it. Whether an outside commenter can drive it depends on the permission check inside `anthropics/claude-code-action`, which this audit did not verify at the pinned commit.
- Six `publish-image.yml` workflows (check CI-04) interpolate `${{ github.event.release.tag_name }}` directly into a shell script. A tag name is attacker-controlled text wherever tags can be created; here only the owner can create them.

**Remediation.** Add `contains(fromJSON('["OWNER","MEMBER","COLLABORATOR"]'), github.event.comment.author_association)` (and the matching field for issues and reviews) to the `claude.yml` condition, and drop `id-token: write` unless a step uses it. Pass the tag name through `env:` and reference the shell variable.

### SEC-F34 (Low): the orchestrator sandbox can read every file the user can

**Evidence.** `juniper-orchestrator/util/orchestrator/sandbox.py` builds its bubblewrap command with `--ro-bind / /` and no `--tmpfs` mask (check CODE-03). The sandbox has no network and a cleared environment, so nothing can be sent out directly. Model-written code can still read `~/.ssh`, `~/.config/sops/age/keys.txt`, `~/.claude.json` and `.mcp.json`, and copy what it reads into the sandbox's writable tree, whose results and diffs are later handed to cloud sessions. The two systemd user units carry no hardening directives.

**Remediation.** Mount empty tmpfs directories over `~/.ssh`, `~/.config`, `~/.gnupg`, `~/.claude*` and each repo's `secrets/` inside the sandbox, or bind only the paths a task needs. Add `NoNewPrivileges=yes`, `ProtectSystem=strict`, `ProtectHome=read-only` with the needed write paths, and `PrivateTmp=yes` to the worker and watchdog units.

### SEC-F35 (Low): error text reaches callers and logs; the code-scanning backlog is untriaged

**Evidence.**

- The unauthenticated liveness routes of juniper-data (`api/routes/health.py`) and juniper-cascor return `"error": str(exc)` in a 503 body. Canopy's two dataset-import handlers return `str(exc)` for a `ValueError` in a 400 body (four sites). CodeQL flags each as `py/stack-trace-exposure`.
- juniper-recurrence's routers log request-supplied dataset names with `%s` (17 CodeQL `py/log-injection` alerts across `training.py`, `crossval.py` and `predict.py`), so a caller can forge log lines.
- CodeQL's two `py/path-injection` alerts on canopy `src/main.py` are false positives: all seven snapshot routes call `_sanitize_snapshot_name` first (check AUTH-11: 7 of 7). They remain open on GitHub.
- GitHub held 824 open code-scanning alerts across nine repos on 2026-12-30: 632 notes, 121 warnings, 25 errors, 36 medium and 10 high. All ten high alerts are in test files, in `juniper-cascor/src/cascade_correlation/backups/` (two `py/clear-text-logging-sensitive-data` alerts in superseded scripts that still ship under `src/`), or are the two false positives above. juniper-ml also has 13 medium Dependabot alerts, all for `pip` pins inside archived `conf/requirements_ci_*.txt` snapshots.

**Risk.** Each item is small. Together they bury a real alert when one arrives, and a ruleset's `code_scanning` rule is only as useful as the backlog is short.

**Remediation.** Return a fixed message and an error id from the health and import handlers, and log the exception server-side, as the 500 paths already do. Strip control characters from request strings before logging, or log them with `%r`. Dismiss the false positives with a written reason. Delete or move the superseded scripts under cascor's `backups/`. Exclude `util/ad-hoc/` and tests from the quality queries, and move the archived requirements snapshots out of Dependabot's view (delete them or rename them so they are not parsed as manifests).

### SEC-F36 (Info): items to know about

- **juniper-k8s holds network topology.** The private repo tracks host inventories, cluster IP lists and port-scan output. No credential is in it. If the repo is ever made public, that data must be removed from history first.
- **Canopy makes HTTP calls without timeouts.** bandit reports 13 HTTP client calls without a timeout in `juniper-canopy/src` (rule B113); a hung backend then holds a worker thread.
- **CSRF tokens can be evicted.** `/api/csrf` mints anonymously into a store capped at 10,000 tokens that drops the oldest first, so a caller who can reach it can push out a browser's valid token. The loopback bind limits who can reach it.
- **The development host runs other listeners.** No Juniper service was listening on a non-loopback address. Several processes unrelated to Juniper listen on all interfaces. They are outside this audit's scope; the owner has the list from the audit session.

## 5. Status of the July findings

Each row re-measures a finding of `JUNIPER_2026-07-02_JUNIPER-ECOSYSTEM_STACK-SECURITY-AUDIT-PLAN.md` against `origin/main` on 2026-12-30. Severities are the July plan's.

| ID | July severity | Status | What was measured |
| --- | --- | --- | --- |
| SEC-F01 fail-open authentication | High | **Partly fixed** | All four services take `require_auth`; compose defaults it to `true` for each (AUTH-03). Each service still defaults it to `False` (AUTH-01), and the Helm chart never sets it (SEC-F23). |
| SEC-F02 Grafana and Alertmanager placeholder credentials | Medium | **Open** | Compose still defaults `grafana_admin_password` to `./secrets.example/grafana_admin_password.txt` (AUTH-05). The Helm `values.yaml` carries placeholder defaults for the redis and Grafana passwords. |
| SEC-F03 rate limiting off or inconsistent | Medium | **Open** | Off by default in canopy and cascor, on in data and recurrence (AUTH-02). cascor's worker connection limiter still defaults to off. |
| SEC-F04 recurrence API docs reachable under auth | Low | **Fixed** | juniper-service-core mounts `/docs` and `/redoc` only when explorers are enabled; `/openapi.json` stays mounted behind the key middleware (AUTH-14). |
| SEC-F05 constant-time key comparison | Strength | **Holds** | `hmac.compare_digest` on bytes in service-core and in canopy's CSRF store. |
| SEC-F06 `cascor_sentry_dsn` never provisioned | Medium | **Open** | `prepare_secrets.bash` has no Sentry mapping. Benign: Sentry stays off. |
| SEC-F07 one shared SOPS age key | High (carried) | **Open** | Eight `.sops.yaml` files, one recipient (CODE-05). See SEC-F29. |
| SEC-F08 SSRF in canopy's import-url route | Medium (latent) | **Fixed** | The off-switch is a real setting that defaults to `False`; targets are resolved and refused when loopback, private, link-local, reserved, multicast or unspecified; redirects are not followed (AUTH-09). Residual, Low: the address is checked at resolution and the HTTP client resolves again, so a name whose answer changes between the two is not covered. |
| SEC-F09 deserialization | Strength | **Holds** | No unsafe sink (CODE-01). Residual, Low: five `np.load` calls in juniper-data and juniper-data-client rely on numpy's default instead of passing `allow_pickle=False`. |
| SEC-F10 parameter bounds | Low | **Fixed** | `TrainingParamUpdateRequest` now carries upper bounds on the fields the July plan named, and the WebSocket `set_params` path validates through the same model (AUTH-12, AUTH-13). `max_iterations` and the two convergence thresholds still have a floor and no ceiling. |
| SEC-F11 dataset-id guard not uniform across stores | Low | **Open** | `_validate_dataset_id` is called in `local_fs.py` only (AUTH-15). The Postgres store still builds an artifact path from the id unchecked. |
| SEC-F12 no in-stack TLS | Low | **Open, by design** | Unchanged. The Helm ingress template supports TLS. |
| SEC-F13 session cookie without `Secure`; per-process secret | Low | **Open** | `https_only=False`; `session_secret_key` defaults to empty and is generated per process (AUTH-07). |
| SEC-F14 CSP allows inline scripts | Low | **Open, accepted** | Dash requires it (AUTH-10). |
| SEC-F15 container hardening | Medium | **Partly fixed** | redis now runs as a non-root user with capabilities dropped and `no-new-privileges`. prometheus, alertmanager, grafana, `demo-seed` and `test-runner` set neither. No service has a read-only root filesystem or a PID limit, and `Dockerfile.test` has no `USER` (CONT-01, CONT-03). |
| SEC-F16 no image digest pinning | Low | **Partly fixed** | First-party images are version-pinned. Nothing is digest-pinned (CONT-02). See SEC-F30. |
| SEC-F17 torch security floor | Medium | **Fixed** | Every package that declares torch floors it at 2.10.0 (CODE-02). |
| SEC-F18 pip-audit, lockfile and CodeQL gaps | Medium | **Partly fixed** | juniper-recurrence now has CodeQL, a lockfile and pip-audit. Still missing: a lockfile refresh for recurrence, and the `docker` ecosystem in every `dependabot.yml`. Flag parity between repos' pip-audit steps was not re-measured. |
| SEC-F19 address-keyed controls behind Docker NAT | Medium | **Open** | No service trusts proxy headers (AUTH-06). Compose now pins static subnets, which removes the half of the finding about a dynamic subnet falling outside the metrics allow-list. |
| SEC-F20 single-worker starvation | Medium | **Not re-verified** | Outside this audit's static checks. |
| SEC-F21 async deny-list; required checks | Low | **Partly fixed** | Required status checks are now enforced by ruleset in all 14 repos. The deny-list half was not re-verified. |
| SEC-F22 browser control surface | Medium | **Open** | `require_browser_control_auth` still accepts an allow-listed `Origin` and a CSRF token, and `/api/csrf` still mints to a caller with no `Origin` header. The token store binds nothing to a session (AUTH-08: 0 references). The loopback bind remains the only control against a non-browser client on the same network. |

SEC-F22 is the most important open item in this table. The July plan confirmed it live, its fix was designed in `JUNIPER_2026-07-03_JUNIPER-CANOPY_CONTROL-SURFACE-AUTH-AND-NAT-DESIGN.md`, and the code path has not changed since.

## 6. Best practices: followed and violated

| Practice | Verdict | Evidence |
| --- | --- | --- |
| Pin CI actions to a commit SHA | Followed | 814 of 814 (CI-01) |
| Least-privilege CI token; no privileged PR triggers | Followed | Read-only default; no `pull_request_target` (CI-02) |
| Protected default branch, signed commits, required checks | Followed | Two rulesets on each of 14 repos |
| Publish with short-lived credentials behind an approval | Followed | OIDC trusted publishing; reviewer-gated `pypi` environment |
| No secrets in source or history | Followed | Section 9.3 |
| Encrypt secrets at rest; restrict file modes | Followed | SOPS with age; mode 600 |
| Safe deserialization; no shell or dynamic evaluation on input | Followed | CODE-01 |
| Constant-time secret comparison | Followed | SEC-F05 |
| Non-root containers, dropped capabilities, loopback publish | Followed for first-party services | CONT-01 |
| Opaque 500 errors with an error id | Followed | Canopy's import handlers; the July plan's section 4.3 for the other services, not re-measured |
| Scrub telemetry of credentials | Followed | juniper-observability Sentry hooks |
| Sandbox untrusted or model-written code | Followed in the orchestrator | CODE-03; tighten per SEC-F34 |
| Secure by default (fail closed) | **Violated** | `require_auth` defaults to `False` in four services; Helm (SEC-F23); recurrence bind (SEC-F28) |
| Patch known-vulnerable dependencies promptly | **Violated** | SEC-F24 |
| Alert on vulnerable dependencies | **Violated** | Dependabot alerts off on 7 public repos (SEC-F27) |
| Least privilege for credentials; remove unused ones | **Violated** | SEC-F29 |
| Human confirmation for consequential agent actions | **Violated** | SEC-F25 |
| No plaintext secrets in configuration files | **Violated** | SEC-F26 |
| Pin by content (hashes, digests) | **Violated** | SEC-F30 |
| Uniform security tooling across repos | **Violated** | SEC-F31 |
| Authenticate and authorize every command channel | **Violated** | SEC-F22, SEC-F32 |
| Publish a security policy and a private reporting channel | **Violated** | SEC-F27 |
| Separate keys by environment; rotate | **Violated** | SEC-F07 |
| Read-only root filesystem and resource limits for containers | **Violated** in compose, followed in Helm | SEC-F15 |
| Sign and inventory release artifacts (images) | **Violated** | SEC-F30 |
| Keep the scanner backlog triaged | **Violated** | SEC-F35 |

## 7. Guardrails

### 7.1 In place

These controls stop a class of mistake without relying on anyone remembering to check.

- **Rulesets**: signed commits, required checks, no force push, and a pull-request rule with no bypass actor.
- **The `Guard PR base branch` check**, which fails a PR that targets a branch other than the default.
- **Sequence-safety screens** that refuse a silently deleted test or symbol.
- **Auth-posture check at startup**: with `require_auth=true`, a service with no key refuses to start.
- **Bind-posture check** in cascor and canopy.
- **Pre-commit and repo gates**: a bandit hook in ten repos, the unencrypted-`.env` block, and the `/tmp` literal gate (G-TMP).
- **CI**: gitleaks in eight repos, pip-audit in nine and CodeQL in ten. cascor, data and canopy each carry an image-content check script (`util/check_image_no_secrets.py`).
- **GitHub push protection** on nine public repos.
- **The orchestrator sandbox** and its disabled push URL.
- **The reviewer-gated PyPI environment** with a tag policy and a wait timer.

### 7.2 To add

Each closes a gap that a finding in this report exposed, so that the same gap cannot reopen unnoticed.

| Guardrail | Closes | Form |
| --- | --- | --- |
| Lockfile vulnerability gate | SEC-F24 | A CI step that audits each `requirements.lock` as pinned and fails on a fixable High or Critical |
| Helm render test | SEC-F23 | A test that renders the chart with default values and fails unless `REQUIRE_AUTH` is true and no key is empty |
| Repo-settings parity check | SEC-F27, SEC-F29 | A scheduled script that reads each repo's security settings, deploy keys and secret names through the API and fails on drift from a declared baseline. `util/ad-hoc/2026-12-30_security_audit_static_checks.py` and the commands in appendix B are the starting point; a ruleset-parity effort is already under way for rulesets |
| Workflow lint for security patterns | SEC-F33 | zizmor or an equivalent rule in pre-commit: no event string inside `run:`, an author gate on comment-triggered jobs |
| Agent-settings gate | SEC-F25, SEC-F26 | A pre-commit check that refuses `dangerouslyAllowAll`, an unpinned MCP server, or a literal credential in any tracked or local agent settings file |
| Shared bind-posture check | SEC-F28 | Move the check into juniper-service-core so every service inherits it |
| Tag ruleset | SEC-F29 | Restrict creation, update and deletion of release tags |
| Baseline workflow set for new repos | SEC-F31 | A template or checklist applied when a repo is created, verified by the parity check above |

## 8. Hardening plan

Ordered by risk removed per unit of effort. Wave 0 is settings changes that only the owner can make and that need no code.

| Wave | Item | Finding | Repo or location | Effort |
| --- | --- | --- | --- | --- |
| 0 | Rotate the Hugging Face token; replace the literal with an environment reference; `chmod 600` | SEC-F26 | `juniper-ml/.mcp.json` | Minutes |
| 0 | Enable Dependabot alerts and security updates | SEC-F27 | 7 public repos | Minutes |
| 0 | Enable secret scanning and push protection | SEC-F27 | juniper-deploy | Minutes |
| 0 | Enable private vulnerability reporting | SEC-F27 | 7 public repos | Minutes |
| 0 | Delete unused deploy keys; delete unreferenced `SOPS_AGE_KEY` secrets; reissue the `gh` token with `repo` and `workflow` only | SEC-F29 | GitHub settings, development hosts | Under an hour |
| 1 | Regenerate the recurrence lockfile, release, repin the image; add `lockfile-update.yml` and a lockfile audit step | SEC-F24 | juniper-recurrence, juniper-deploy | Small PRs |
| 1 | Set `REQUIRE_AUTH=true` in the chart; fail the render on an empty key | SEC-F23 | juniper-deploy | Small PR |
| 1 | Default recurrence's `host` to loopback; move the bind-posture check into service-core | SEC-F28 | juniper-recurrence, juniper-ml | Two PRs and a release |
| 1 | Remove `dangerouslyAllowAll`; write an explicit allow-list; pin the MCP servers | SEC-F25 | juniper-ml | Small PR, then a week of tuning the list |
| 1 | Add a tag ruleset; remove `DeployKey` from the bypass list | SEC-F29 | 14 repos | Scripted |
| 1 | Add `SECURITY.md` | SEC-F27 | 14 repos, or one `.github` repository | One document |
| 1 | Gate `claude.yml` on author association; pass the tag name through `env` | SEC-F33 | 8 and 6 repos | Scripted PRs |
| 1 | Point Grafana's default at a file `prepare_secrets` writes, or refuse the placeholder | SEC-F02 | juniper-deploy | Small PR |
| 2 | Add a sender and channel allow-list before implementing `!bash` and `!claude` | SEC-F32 | juniper-slacker | Small PR; a precondition, not a follow-up |
| 2 | Mask credential directories in the sandbox; harden the systemd units | SEC-F34 | juniper-orchestrator | Small PR |
| 2 | Roll the baseline workflow set out to the newer repos | SEC-F31 | 5 repos | One PR each |
| 2 | Fix the error-text and log-forging sites; dismiss false positives; clear the backlog | SEC-F35 | cascor, data, canopy, recurrence | Several small PRs |
| 3 | Hash-pinned lockfiles; digest-pinned images; `docker` in Dependabot; image scan, SBOM and signing | SEC-F30 | 6 repos | Medium |
| 3 | Read-only root filesystem, PID limits and dropped capabilities for every compose service | SEC-F15 | juniper-deploy | Medium; needs a stack run |
| 3 | Guard dataset ids at the Postgres store; pass `allow_pickle=False` at five sites | SEC-F11, SEC-F09 | juniper-data, juniper-data-client | Small PRs |
| 4 | Bind the control surface to a real per-session credential | SEC-F22 | juniper-canopy | Design exists; medium |
| 4 | Trust proxy headers behind a declared proxy, or move address-keyed limits to the proxy | SEC-F19 | cascor, canopy, service-core | Design decision |
| 4 | Split the SOPS key by environment and rotate | SEC-F07 | 8 repos | Medium; owner-gated |
| 4 | Flip `require_auth` to default `True` in all four services | SEC-F01 | 4 repos | Breaking change; needs a release note |

Decisions that are the owner's and that this plan does not make: whether `require_auth` becomes default-true (a breaking change for local development), how strict the agent allow-list should be, and whether the private repos move to a GitHub plan that includes code and secret scanning.

## 9. Validation record

### 9.1 What was validated, and how

| Claim class | Validation |
| --- | --- |
| Every static claim in sections 3 to 6 | Re-measured against `origin/main` by `util/ad-hoc/2026-12-30_security_audit_static_checks.py`; check IDs are cited beside the claims and mapped in appendix A |
| GitHub settings, rulesets, keys, secrets, environments, alerts | Read from the GitHub API on 2026-12-30 (appendix B) |
| Dependency advisories | osv-scanner against the five lockfiles; advisory IDs, severities and fixed versions are quoted from its output |
| Secrets in tree and history | `util/ad-hoc/2026-12-30_secret_shape_history_scan.py` (section 9.3) |
| CodeQL alerts cited as real or false | Each was read against the source line it names |
| File modes, listening ports, running processes | Observed on the audit host |

### 9.2 Corrections made during the audit

- The first pass read the local checkouts, which were 1 to 30 commits behind. Two facts changed when re-measured against `origin/main`: the action-reference count (730 became 814) and the pinned image versions in compose. No finding changed.
- A first count of open code-scanning alerts read only the first page of results. The paginated count is 824.
- CodeQL's path-injection alerts on canopy were treated as findings until the sanitizer call was confirmed on all seven routes.

### 9.3 Secret-shape scan

The scan matched 14 credential patterns (GitHub, Anthropic, OpenAI-style, AWS, Slack, PyPI, Hugging Face, Kaggle, Sentry DSN, age and private-key blocks) against each repo's tracked tree and against every diff in its history (`git log --all -p`). It reports counts only.

| Repository | Commits scanned | Tracked tree | History |
| --- | --- | --- | --- |
| juniper-cascor | 1672 | clean | clean |
| juniper-data | 1463 | clean | clean |
| juniper-data-client | 456 | clean | clean |
| juniper-cascor-client | 342 | clean | clean |
| juniper-cascor-worker | 442 | clean | clean |
| juniper-ml | 6032 | placeholder only | placeholder only |
| juniper-canopy | 2730 | clean | clean |
| juniper-deploy | 475 | clean | placeholder only |
| juniper-recurrence | 403 | clean | clean |
| juniper-harcot | 88 | clean | clean |
| juniper-cambium | 71 | clean | clean |
| juniper-orchestrator | 12 | clean | clean |
| juniper-k8s | 41 | clean | clean |
| juniper-slacker | 6 | clean | clean |

"Placeholder only" is the AWS documentation example key ID, which appears in two notes and one test. The scan read the local clones, whose histories include `origin/main`. A pattern scan cannot find a secret with no recognizable shape, such as a random API key in a `.env` file; GitHub's secret scanning and the CI gitleaks runs cover more rules than this scan does.

### 9.4 Not verified

- Whether the published juniper-recurrence image contains the pinned `certifi` and `urllib3` versions. The Dockerfile installs from the lockfile that pins them.
- The permission check inside `anthropics/claude-code-action` at the pinned commit (SEC-F33).
- Two-factor authentication on the GitHub account, and the scope of `CROSS_REPO_DISPATCH_TOKEN`.
- Any runtime behavior. Section 2.4 applies to every finding.
- SEC-F20 and the deny-list half of SEC-F21.

## Appendix A: checks behind each finding

Run `python3 util/ad-hoc/2026-12-30_security_audit_static_checks.py --root <dir of origin/main trees>` to reproduce. It prints one line per check.

| Check | Measures | Backs |
| --- | --- | --- |
| CI-01, CI-02 | Action pinning; privileged triggers | Section 3 |
| CI-03, CI-04 | `claude.yml` author gate; event strings in `run:` | SEC-F33 |
| CI-05, CI-06, CI-09, CI-10, CI-11 | Which repos lack which workflow, hook or config | SEC-F31, SEC-F24 |
| CI-07 | `docker` ecosystem in `dependabot.yml` | SEC-F30, SEC-F18 |
| CI-08 | `SECURITY.md` | SEC-F27 |
| AUTH-01, AUTH-03, AUTH-04 | `require_auth` defaults; compose and Helm | SEC-F01, SEC-F23 |
| AUTH-02, AUTH-06 | Rate-limit and host defaults; bind-posture and proxy-header code | SEC-F03, SEC-F19, SEC-F28 |
| AUTH-05 | Grafana secret default | SEC-F02 |
| AUTH-07, AUTH-08, AUTH-10 | Canopy cookie, CSRF store, CSP | SEC-F13, SEC-F22, SEC-F14 |
| AUTH-09, AUTH-11 | Import-url guard; snapshot-id sanitizing | SEC-F08, SEC-F35 |
| AUTH-12, AUTH-13 | cascor parameter bounds | SEC-F10 |
| AUTH-14, AUTH-15 | service-core docs routes; dataset-id guard | SEC-F04, SEC-F11 |
| CODE-01, CODE-02 | Dangerous sinks; torch floors | Section 3, SEC-F09, SEC-F17 |
| CODE-03, CODE-04 | Sandbox mounts; agent permission setting | SEC-F34, SEC-F25 |
| CODE-05 | SOPS recipients | SEC-F07, SEC-F29 |
| CONT-01, CONT-02, CONT-03, CONT-04 | Compose hardening; digests; Dockerfiles; lockfile pins and hashes | SEC-F15, SEC-F16, SEC-F30, SEC-F24 |

## Appendix B: GitHub API reads

Each is a read. `<repo>` stands for each of the 14 repositories.

```bash
gh api repos/pcalnon/<repo> --jq '.visibility, .security_and_analysis'
gh api "repos/pcalnon/<repo>/dependabot/alerts?state=open&per_page=100" --paginate
gh api "repos/pcalnon/<repo>/code-scanning/alerts?state=open&per_page=100" --paginate
gh api "repos/pcalnon/<repo>/secret-scanning/alerts?state=open"
gh api repos/pcalnon/<repo>/private-vulnerability-reporting
gh api repos/pcalnon/<repo>/rulesets            # then /rulesets/<id> for rules and bypass actors
gh api repos/pcalnon/<repo>/actions/permissions
gh api repos/pcalnon/<repo>/actions/permissions/workflow
gh api repos/pcalnon/<repo>/actions/secrets     # names only; the API never returns values
gh api repos/pcalnon/<repo>/environments
gh api repos/pcalnon/<repo>/keys
```

## Appendix C: files this audit added

- `notes/JUNIPER_2026-12-30_JUNIPER-ECOSYSTEM_SECURITY-AUDIT.md` (this document)
- `util/ad-hoc/2026-12-30_security_audit_static_checks.py`
- `util/ad-hoc/2026-12-30_secret_shape_history_scan.py`

No other file in any repository was changed.

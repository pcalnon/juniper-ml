# Terraform Primer: Linux Servers, State, Policy and Pipelines, On-Prem and Cloud

**Project**: Juniper · **Scope**: ecosystem (a reference primer; its worked example targets any Linux KVM host, plus AWS) · **Author**: Paul Calnon (drafted with Claude Code) · **Date**: 2026-12-05
**Status**: reference primer. The on-prem worked example was **executed end to end** on 2026-12-05 (§9.14, Appendix A); the AWS environment was validated and tested against mocks, **not applied** (§9.9). **Version facts verified**: 2026-12-05 (§0.3). Anything this primer did not verify is marked **VERIFY**.

This primer covers Terraform on Linux: creating and configuring servers, keeping them in their declared state, policy as code, reusable modules, task automation, CI/CD, and what changes between on-prem and cloud. Part II builds one non-trivial system from an empty directory and runs it.

Sections use up to three layers, as in the Kubernetes primer (§3.3, §3.4, most of §4, and §8 are reference prose and tables without them):

- **Architecture**: what the parts are and where they sit.
- **Analysis**: why this choice, the alternatives, best practice, and the ways it fails.
- **Commands**: what to type. Run commands on the workstation unless a step says otherwise.

Conventions:

- Placeholders are in angle brackets (`<image-dir>`, `<state-bucket>`). Never commit real addresses, keys or tokens, and keep secrets out of Git (§3.1, §7).
- A code block preceded by an invisible `example-file` marker is a file of the worked example. Those blocks are extracted **from this document** and executed by [`util/ad-hoc/2026-12-05_run_terraform_primer_example.py`](../util/ad-hoc/2026-12-05_run_terraform_primer_example.py) (Appendix A). Every other block is an **illustrative snippet**: correct, but not run on its own.
- **Observed** means this primer ran it on the host described in §0.3 and saw the result. **Documented** means a primary source says it (Appendix C). The two are kept apart.

---

## 0. Before you start

### 0.1 How to read this primer

| Part | Sections | Question it answers |
| --- | --- | --- |
| I. Foundations | §1-§8 | How does Terraform work, and what does good practice look like for servers, state, policy, modules, automation, pipelines, and on-prem versus cloud? |
| II. Worked example | §9 | How do you build, run, drift-check, refactor and tear down a hardened Linux fleet, on-prem and in the cloud, from scratch? |
| Reference | §10, Appendices A-C | What was not verified, how to rerun everything, and what each claim rests on. |

Read §1 first. After that, each section stands alone, and each points into §9 for the code that demonstrates it.

### 0.2 How the claims were verified

Terraform writing goes stale fast: eight minor releases shipped between 1.10 and 1.17. The previous primers' countermeasures were applied.

1. **Primary sources on disk, not recall.** The Terraform release notes for v1.10-v1.17.3, provider version lists, the libvirt provider's docs at its pinned tag, HashiCorp's documentation pages and the GitHub Actions manifests at their pinned commits were downloaded and grepped.
   [`util/ad-hoc/2026-12-05_fetch_terraform_primer_sources.bash`](../util/ad-hoc/2026-12-05_fetch_terraform_primer_sources.bash) rebuilds the cache. Two of this primer's first-draft beliefs did not survive it: HashiCorp's provisioner page no longer calls provisioners "a last resort" (§0.5.2), and nothing in the `apply` reference documents stale saved plans (an experiment did, §6).
2. **Provider schemas, not provider prose.** The libvirt provider's own documentation contradicts itself (one page sets a volume's `format = "raw"`, another uses `target = { format = { type = "qcow2" } }`). Every attribute in §9 was checked against `terraform providers schema -json` with [`util/ad-hoc/2026-12-05_terraform_schema_summary.py`](../util/ad-hoc/2026-12-05_terraform_schema_summary.py), and then by `terraform validate`.
3. **Execution.** The worked example was applied to real VMs, verified over SSH, drifted, planned for a refactor and a key rotation (neither applied), and destroyed, through the harness. The harness extracts the code from this file, so the code shown is the code that ran. The run found three host-specific failures that no amount of reading would have (§9.7).
4. **Independent adversarial review**, recorded in Appendix B.

### 0.3 Versions verified on 2026-12-05

| Component | Version used | Evidence |
| --- | --- | --- |
| Terraform CLI | **1.17.3** (2026-12-02) | `api.releases.hashicorp.com`; binary checked against HashiCorp's signed `SHA256SUMS` (§9.3). The host's snap (1.17.2, publisher `snapcrafters`, not HashiCorp) was not used. |
| `dmacvicar/libvirt` provider | **0.9.9** (GitHub release 2026-08-30) | registry.terraform.io version list. A 0.x provider whose schema has broken in a patch release: 0.9.0 redesigned it and 0.9.1 changed it again (its release notes carry a "Migration Guide: 0.9.0 → v0.9.1"). The modules state the tested floor (`>= 0.9.9`); the root module pins `0.9.9` exactly, and its committed lock file pins the hashes (§5). |
| `hashicorp/aws` provider | **6.75.0** | registry.terraform.io version list. |
| Terraform policy CLI and plugin | `tfpolicy` and `tfpolicy-plugin` **0.5.0** (2026-10-15) | `api.releases.hashicorp.com`; HashiCorp-signed. Terraform policy is GA in Terraform 1.17.0. |
| Conftest | **0.71.1** | GitHub release; checksum-verified. It embeds OPA; the policies use Rego v1 syntax. |
| TFLint | **0.66.0** | GitHub release; checksum-verified (its cosign signature was not checked). |
| actionlint | **1.7.12** | GitHub release; checksum-verified. |
| OpenTofu | 1.13.11 (2026-11-30) | GitHub release. Compared in §0.5.1, not used. |
| KVM host (the workstation) | Ubuntu 26.04.1 LTS, libvirt 12.0.0, QEMU 10.2.1, Docker 29.7.2 (`docker-ce`), ansible-core 2.20.1 with community.general 12.1.0, GNU Make 4.4.1 | Measured with `dpkg-query`, `virsh --version` and each tool's `--version`. |
| Guest image | Ubuntu 26.04 server cloud image, amd64, 845,607,424 bytes, SHA-256 `28e6cfe70a195c262710462f8047639f7948b48adcb4a3f1417fe1a53850ab6d` (from the `SHA256SUMS` signed 2026-12-04) | `SHA256SUMS` signed by the UEC Image Automatic Signing Key, fingerprint `D2EB 4462 6FDD C30B 513D 5BB7 1A5D 6C4C 7DB8 7C81`, verified against the host's `ubuntu-cloudimage-keyring.gpg`. The guest booted kernel 7.0.0-44 and cloud-init 26.2. |
| State database | PostgreSQL 18.7, `postgres@sha256:64c8b0d3…eefa9328` | Docker Hub tag list and the pulled image's digest. |
| GitHub Actions | `actions/checkout` v7.0.1, `hashicorp/setup-terraform` v4.0.1, `aws-actions/configure-aws-credentials` v6.3.2, `actions/upload-artifact` v7.0.2, `actions/download-artifact` v8.0.2 | Each pinned by full commit SHA; input names checked against each `action.yml` at that commit. |

Unpinned tools named but not used here (Checkov 3.4.14, Trivy 0.77.0, pre-commit-terraform 1.109.6, Terragrunt 1.2.4, Atlantis 0.50.0) are current releases as of the same date, not endorsements.

### 0.4 Architecture at a glance

```text
 workstation = KVM host (Ubuntu 26.04)                          AWS (same modules, not applied)
 ┌───────────────────────────────────────────────────────┐       ┌──────────────────────────────┐
 │ terraform 1.17.3 ── envs/onprem ──┐                   │       │ terraform ── envs/aws        │
 │   │                               │ libvirt provider  │       │   │ S3 backend (use_lockfile)│
 │   │ pg backend (state + lock)     ▼  qemu:///system   │       │   ▼                          │
 │   ▼                        ┌────────────────────┐     │       │ VPC + subnet + IGW           │
 │ postgres 18.7 :55432       │ jf-pool  jf-net    │     │       │ EC2 per server, IMDSv2,      │
 │ (container, loopback)      │ jf-data-01  .11    │     │       │ encrypted gp3, SG per server │
 │                            │ jf-compute-01 .21  │     │       └──────────────────────────────┘
 │ conftest (policy gate)     └────────────────────┘     │
 │ ansible (in-guest state) ──ssh──► 10.217.74.0/24 (NAT)│   shared: modules/cloud-init renders
 └───────────────────────────────────────────────────────┘   the same cloud-config for both
```

Terraform owns everything outside the guest: network, storage, VMs, cloud resources. cloud-init applies the guest configuration once, at first boot. Ansible, when someone runs it, restores the parts of the guest's state its playbook covers: the firewall and automatic upgrades (§9.11). Conftest gates every plan that `make apply` applies; only the deliberate teardown, `make destroy`, bypasses it.

### 0.5 Key decisions and the alternatives rejected

| Area | Chosen | Alternatives | Why |
| --- | --- | --- | --- |
| IaC engine | **Terraform** (BSL 1.1) | OpenTofu (MPL-2.0), Pulumi, Ansible alone, Crossplane | The request was Terraform. OpenTofu is the closest alternative (§0.5.1). |
| Guest configuration | **cloud-init** at first boot, then **Ansible** for drift | provisioners, Packer golden images, Ansible only | cloud-init is the one bootstrap contract that both libvirt (NoCloud) and EC2 (user data) speak (§2). |
| On-prem provider | **libvirt** (`dmacvicar/libvirt`) | Proxmox, vSphere, OpenStack, Incus/LXD | KVM on plain Ubuntu needs no extra control plane. The price is a community provider at 0.x (§8). |
| On-prem state backend | **`pg`** (PostgreSQL) | `s3` against S3-compatible storage, `consul`, `kubernetes`, HCP Terraform | One container, native advisory locks, no cloud dependency (§3.1). S3-compatible storage would add versioning, but its lock is only as good as the store's conditional writes (HashiCorp: "best effort"). Costs of `pg`: no `force-unlock`, a lock error that does not name the holder (§9.15), no state history (back it up with `pg_dump`), and no encryption unless the disk has it. |
| Cloud state backend | **`s3` with `use_lockfile`** | `s3` + DynamoDB (deprecated), HCP Terraform | S3-native locking has been GA since 1.11; DynamoDB locking is deprecated. |
| Plan-time policy | **Conftest (OPA/Rego)** in CI | Terraform policy (`-policies`), Sentinel, OPA in HCP Terraform | Conftest enforces on any backend. `-policies` failed open here without HCP Terraform (§4.3). |
| Task runner | **GNU Make** | Terragrunt, Atlantis, Taskfile, HCP Terraform runs | Zero dependencies, and the same targets run locally and in CI (§6). |
| Environment separation | **One directory per environment** | CLI workspaces | HashiCorp: workspaces "are not appropriate for system decomposition or deployments requiring separate credentials and access controls" (§3.4). |

#### 0.5.1 Terraform versus OpenTofu

- **Licenses (documented).** Terraform 1.6.0 and later are under the Business Source License 1.1, licensor IBM. Its Additional Use Grant permits production use unless you offer Terraform to third parties "on a hosted or embedded basis in order to compete with IBM Corp.'s paid version(s)". Each version converts to MPL 2.0 four years after publication. OpenTofu is MPL-2.0.
- **Language and providers.** OpenTofu began from Terraform's last MPL-licensed code (the BSL covers 1.6.0 and later) and keeps HCL and the provider protocol, so most configurations run on either. The newer features partly differ. Terraform policy and the HCP Terraform integration are Terraform's own (§1).
  OpenTofu also has test mocks (`mock_provider` and `override_data` in `tofu test`), and ephemeral resources and write-only attributes from OpenTofu 1.11 (opentofu.org); whether it has list resources and actions was not checked.
  OpenTofu "supports encrypting state and plan files at rest, both for local storage and when using a backend" (opentofu.org), which Terraform does not. This primer did not check how many of Terraform's 1.10-1.17 features OpenTofu 1.13 matches: **VERIFY** feature by feature before relying on parity.
- **Choose OpenTofu** if the license matters to your use case, or if you need client-side state encryption. **Choose Terraform** if you use HCP Terraform, Terraform policy, or a provider that targets Terraform first.

#### 0.5.2 How a server gets configured

- **cloud-init at first boot (chosen)** runs inside the guest from a seed: an ISO on libvirt, user data on EC2. It needs no inbound access and no SSH from Terraform. Its limit: it runs once per instance, so a later change does nothing until the server is rebuilt (§2).
- **Provisioners** (`remote-exec`, `file`) make Terraform SSH into the server mid-apply. HashiCorp's provisioner page warns that Terraform "is primarily designed for immutable infrastructure operations, so we strongly recommend using purpose-built solutions" for post-apply work. Provisioners also tie the apply to network reachability from wherever Terraform runs.
- **Packer golden images** move configuration into the image. Boots are faster and identical, but image builds become a release pipeline of their own. They pair well with cloud-init for per-host values.
- **Ansible alone** works, but then nothing declares the infrastructure. Here it is the day-2 tool for in-guest state Terraform cannot see (§3.2).

---

## Part I. Foundations

## 1. Terraform's model

**Architecture.** A Terraform configuration is a directory of `.tf` files written in HCL. It declares **resources** (things to create), **data sources** (things to read), **variables**, **outputs**, **locals** and **module** calls. **Providers** are plugins, downloaded at `terraform init` from a registry, that translate resources into API calls (libvirt, AWS).
Terraform builds a dependency **graph** from the references between blocks, compares the configuration with the recorded **state** and the real world, and produces a **plan**. `apply` executes a plan. State is how Terraform knows which real object belongs to which block (§3).

**Analysis.**

- **Declarative and convergent.** You declare the end state; Terraform computes the steps. Running the same configuration twice yields "No changes". That idempotence is what makes drift detection possible (§3.2).
- **Terraform stops at the API boundary.** It knows that a VM exists and how big it is. It does not know whether the firewall inside it is on. Observed in §9.15: resetting `ufw` in a guest (every rule deleted, the firewall off) left `terraform plan` clean.
- **Unknown values.** Some attributes are known only after apply (an instance ID, a computed path). The plan shows them as `(known after apply)`, and anything derived from them is unknown too. That is why policies must treat a missing value as a failure (§4.2).
- **Secrets end up in state.** HashiCorp: "Terraform stores those secrets in its state and plan files." Terraform 1.10 added **ephemeral** variables, outputs and resources, which are never written to plan or state. Terraform 1.11 added **write-only attributes**, which accept ephemeral values and are not persisted. Use them for passwords and tokens where the provider supports them. The example has no secret attribute: its only credential, the state database password, lives outside Terraform (§9.8).
- **Recent releases (documented in the release notes).**

| Release | What it added that this primer uses or names |
| --- | --- |
| 1.10 | Ephemeral values and resources; S3-native locking (alongside DynamoDB) |
| 1.11 | Write-only attributes; `use_lockfile` GA, DynamoDB locking deprecated; `terraform test -junit-xml` GA |
| 1.12 | The `oci` backend (OCI Object Storage) |
| 1.13 | `terraform stacks` CLI (HCP Terraform stacks) |
| 1.14 | List resources in `*.tfquery.hcl` and `terraform query`; top-level `action` blocks |
| 1.15 | `deprecated` on variables and outputs; `validate` checks the `backend` block; variables and locals in module `source` and `version` |
| 1.16 | `import` blocks inside modules; `terraform_data` `store` block |
| 1.17 | Variables and locals in provider requirements; `-minimal-refresh`; **Terraform policy GA** (`plan`/`apply`/`query -policies`) |

**Commands.**

```bash
terraform init                      # install providers and modules, configure the backend
terraform fmt -check -recursive     # formatting is part of review, not taste
terraform validate                  # syntax, types, references; no API calls for resources
terraform plan -out=tfplan          # save the exact plan that will be reviewed
terraform show -json tfplan > tfplan.json   # the machine-readable plan policies read
terraform apply tfplan              # apply exactly what was reviewed, nothing re-planned
```

## 2. Creating and configuring Linux servers

**Architecture.** A server is an image, a boot disk derived from it, a configuration seed and a machine. On libvirt (§9.7) these are a base volume, a copy-on-write overlay volume, a NoCloud ISO labeled `cidata` holding `user-data`, `meta-data` and `network-config`, and a domain. On EC2 (§9.9) they are an AMI, an EBS root volume, a user-data string and an instance. cloud-init in the guest reads whichever seed exists, so **one cloud-config serves both** (`modules/cloud-init`, §9.6).

**Analysis and best practice.**

- **Render cloud-config with `yamlencode`, not a text template.** Building YAML from a Terraform object cannot produce an indentation or quoting error, and tests can `yamldecode` the result back (§9.6). Long strings come out folded across lines; a YAML parser joins them again.
- **Treat a configuration change as a rebuild.** cloud-init applies per-instance configuration once. The example hashes the cloud-init input. On libvirt, `replace_triggered_by` rebuilds the disk, seed and domain when the hash changes. On EC2, `user_data_replace_on_change = true` does the same. Observed (§9.15): adding one SSH key planned a rebuild of every server.
  Each server's cloud-init disk (its own content forces replacement), seed ISO volume, root disk and domain is replaced; the only in-place changes are the hash records that trigger the rebuild. **A rebuild wipes the root disk**, and in this example the root disk is the only disk, so rotating an admin key would erase whatever the `data` host stores.
  Keep service data on a separate volume that no configuration hash replaces (with `prevent_destroy`), or move routine changes such as key rotation to Ansible (§3.2).
- **Baseline in the seed.** It creates a named admin user with SSH keys only (`lock_passwd`, `ssh_pwauth: false`, `disable_root`), an `sshd_config.d` drop-in, sysctl hardening, unattended upgrades, and a default-deny `ufw` that opens only SSH and the role's port.
  `ufw` does not cover containers: Docker's documentation says "Docker and ufw use firewall rules in ways that make them incompatible with each other", because a published container port is routed before `ufw`'s rules.
  Any port a container publishes with `-p` is reachable whatever `ufw` says, so publish container ports on `127.0.0.1` or filter them with Docker's own rules, and on AWS treat the security groups as the perimeter. Restrict keys to ed25519 or ECDSA in validation (§9.6).
  The `NOPASSWD` sudo rule is a convenience for automation, and here a necessity: `ops` has no password (`lock_passwd`), and Ansible's `become` supplies none. To require a password for people, give them their own accounts with passwords, add them to the drop-in's `AllowUsers` (it admits only `ops`), and keep `NOPASSWD` on the automation account only.
- **Headless servers still need a console.** With no serial device, a guest that hangs at boot gives no signal: in §9.7 the only evidence was a byte counter. The module keeps an opt-in serial console for exactly that case.
- **Failure modes observed (§9.7):** a disk attached by storage-pool reference could not open its backing file; the q35 machine type hid the virtio disk from the guest; a failed boot was invisible without a console; a sysctl file was partly ineffective and partly overridden by `ufw`; Terraform's own state depended on a temp file, and a long `TMPDIR` broke every provider.

**Commands.** The module call is all a root module needs (illustrative; §9.8 has the real one):

```hcl
module "cloud_init" {
  source              = "../../modules/cloud-init"
  hostname            = "jf-data-01"
  role                = "data"
  ssh_authorized_keys = [file("~/.ssh/<admin-key>.pub")]
}
```

## 3. Maintaining system state

"State" means two things here. **Terraform state** is Terraform's record of what it manages (§3.1). **System state** is what is actually true of the servers (§3.2). Both drift, in different ways.

### 3.1 Terraform state and backends

**Architecture.** State maps each resource address (`module.server["data-01"].libvirt_domain.this`) to a real object ID plus its last-known attributes. A **backend** stores it and, ideally, **locks** it so two runs cannot interleave.

| Backend | Lock | Notes |
| --- | --- | --- |
| `local` | file lock on the machine | One operator only. Never for a team. |
| `pg` (on-prem, chosen) | PostgreSQL advisory locks | `PG_CONN_STR` supplies credentials; `schema_name` separates environments. Per HashiCorp, `force-unlock` is not supported because the locks release when the session ends. The lock error's "Lock Info" describes the **blocked** request, not the holder (§9.15). |
| `s3` (cloud, chosen) | `use_lockfile = true` (S3 conditional writes) | DynamoDB locking is deprecated. Turn on bucket versioning (old states become restorable) and encryption. |
| `kubernetes`, `consul`, `http`, `oci`, HCP Terraform | various | `oci` (Object Storage) arrived in 1.12. HCP Terraform adds runs, policies and UI on top. |

**Analysis and best practice.**

- **State is sensitive.** HashiCorp: locally, "Terraform stores your state in a plaintext file, which includes any secret values". Keep it out of Git, encrypt it at rest, restrict who can read the backend, and prefer ephemeral values and write-only attributes (§1).
- **Never edit state by hand.** Use the configuration-driven blocks (§3.3) rather than `terraform state mv` and `state rm`, so the change is reviewed in a pull request like any other.
- **Partial backend configuration** keeps the backend block generic. Supply bucket, key and region at `init` (`-backend-config=backend.hcl`), or the connection string from the environment, so one configuration serves every account and no credential is committed.
- **Back up the backend.** A lost state file does not delete infrastructure, but Terraform then believes nothing exists, and the next apply tries to create duplicates. On S3, versioning gives you that history. For `pg`, back up the database (`pg_dump`).
- **Observed trap:** in a directory already initialized against the `pg` backend, `terraform validate` tried to connect to PostgreSQL, and failed against an unrelated server on the default port. In a fresh `init -backend=false` directory it did not. Run static checks on a clean checkout: `make check` (§9.12) runs `init -backend=false` first, but that does not undo an earlier backend initialization (observed in run `20261205T104029Z`).

### 3.2 Drift: what Terraform sees, and what it cannot

**Architecture.** `terraform plan` refreshes every resource from its API before comparing, so a change made outside Terraform shows up as a diff. With `-detailed-exitcode` the plan's exit code says what it found: **0** no changes, **1** error, **2** changes present (documented).
`-refresh-only` plans only to update state to match reality, which is how you **accept** an out-of-band change to a computed attribute instead of reverting it. For a configured attribute, change the configuration too, or the next plan reverts it.

**Analysis and best practice.**

- **Schedule drift detection** (§7) and treat exit code 2 as an alert, not a failure of the check. The example schedules `plan -detailed-exitcode` for both environments (`drift-aws`, `drift-onprem`); it does not schedule Ansible's check mode, the drift check for inside the guest.
- **Decide per drift: revert or accept.** Revert by applying the configuration. Accept by changing the configuration to match, or by running `apply -refresh-only` for computed attributes.
- **Terraform is blind inside the guest, with these providers.** It sees only what its providers read, and the libvirt provider reads libvirt objects.
  A `check` block (an `http` probe, say) can surface guest-facing symptoms as warnings, but not in a root module you drift-check: a data source nested in a `check` block is planned as a read during apply on every run, so `plan -detailed-exitcode` exits 2 even when the check passes (observed with 1.17.3), and `make drift` would report drift every time.
  A check over a top-level data source keeps exit code 0, but an error reading that data source fails the plan. Observed (§9.15): after `sudo ufw --force reset` on `jf-data-01`, `make drift` (`terraform plan -detailed-exitcode`) exited 0.
  A configuration-management tool closes that gap. The example's Ansible playbook found the change in check mode, fixed it, and changed nothing on a second run (§9.15).
- **Immutable or mutable.** For configuration cloud-init owns, rebuild (§2). For state that drifts at runtime (a firewall toggled during an incident, a stopped service), converge with Ansible. Do not let both tools own the same setting with different content, or each will "fix" the other's.

### 3.3 Changing structure without rebuilding

- `moved { from = ... to = ... }` records a rename of a resource or module address. Observed (§9.15): renaming `module "server"` to `module "servers"` planned **10 destroys and 10 creates** without a `moved` block, and **no changes** with one.
- `removed { from = ... lifecycle { destroy = false } }` forgets a resource without destroying it.
- `import { to = ..., id = ... }` adopts an existing object. `plan -generate-config-out=<file>`, still marked Experimental in the `plan` reference, drafts its configuration. Since 1.16 `import` blocks also work inside modules.
- All three are reviewed in pull requests and run by the normal plan/apply, unlike `terraform state mv`, `state rm` and the `import` command.

### 3.4 Separating environments

Use **one root module (directory) per environment**: `envs/onprem` and `envs/aws` here, with their own backend, credentials and variables, calling the same modules. HashiCorp's state documentation (`language/state/workspaces`) says workspaces "are not appropriate for system decomposition or deployments requiring separate credentials and access controls". Workspaces suit short-lived copies of one environment, such as a feature branch's test stack.

## 4. Policy as code

### 4.1 The layers

| Layer | Tool (in the example) | Runs | Enforces | Fails how |
| --- | --- | --- | --- | --- |
| In-language | `validation` blocks on variables; `precondition` in `lifecycle` (the example has no `postcondition` or `check` block, which work at the same layer) | `plan`/`apply` | Input contracts, invariants between resources | `validation` and pre/postconditions stop the run. A `check` assertion "reports a warning and continues" (documented). |
| Lint | TFLint, `recommended` preset | CI, pre-commit | Style and correctness of HCL | Non-zero exit |
| Plan-time policy | **Conftest** (OPA/Rego) on `terraform show -json` | CI, between plan and apply | Organization rules on planned values | Non-zero exit; the apply job never starts |
| Platform | HCP Terraform: Sentinel, OPA, Terraform policy | HCP Terraform runs | The same rules, with enforcement levels and overrides | Run halts or warns, by enforcement level |

**Analysis.** Put each rule at the cheapest layer that can see it. "SSH keys must be ed25519" is a variable `validation` (§9.6). "The instance type must support the AMI's architecture" is a `precondition` reading a data source (§9.9). "No instance without IMDSv2" is a plan policy, because it binds every module and every team (§9.10).

### 4.2 Rego that fails closed

A plan-JSON policy reads `resource_changes[].change.after`. Values unknown until apply are absent from `after`. A rule written as "deny if `http_tokens == "optional"`" therefore **passes** when the attribute is missing or unknown. Write each check as a positive helper and deny with `not`:

<!-- markdownlint-disable MD010 -->
```rego
imdsv2_required(rc) if rc.change.after.metadata_options[0].http_tokens == "required"

deny contains msg if {
	some rc in planned
	rc.type == "aws_instance"
	not imdsv2_required(rc)
	msg := sprintf("%s: IMDSv2 must be required", [rc.address])
}
```
<!-- markdownlint-enable MD010 -->

§9.10 has the full policy and its unit tests. One of the tests feeds an instance with no `metadata_options` at all and requires a denial.

### 4.3 Terraform policy (native, GA in 1.17)

Terraform policy is HashiCorp's HCL policy language. A `.policy.hcl` file holds a `policy { required_providers { ... } }` block and `resource_policy`, `provider_policy` and `module_policy` blocks, each with `enforce { condition, error_message }` and an optional `filter`. Expressions read `attrs.`, `prior_attrs.` and `meta.`.
Functions such as `core::getresources()` and `core::getdatasource()` query related objects. Tests live in `.policytest.hcl` files with mock `resource` and `data` blocks and `expect_failure`. The `tfpolicy` CLI validates and tests policies locally; the documented production path is enforcement in HCP Terraform. All of this is documented; §9.10 runs it.

Observed with Terraform 1.17.3 and `tfpolicy` 0.5.0:

1. `tfpolicy test` downloads the declared providers' schemas and checks test values against **both ends** of each version range. With `libvirt >= 0.9.0` it rejected a test because `devices.graphics` was an object in 0.9.0 and is a list in 0.9.9: "Raise libvirt's minimum version above v0.9.0". Floor the range at the version you tested.
2. **`terraform plan -policies=<dir>` failed open.** With `tfpolicy-plugin` on `PATH`, against the `pg` backend and again against the default `local` backend, the plugin refused with "entitlement check failed: client did not supply entitlement information". Terraform printed `Error: Failed to setup Terraform Policy connection`, evaluated no policy, and **exited 0** (reproduced, against a `local` backend, in the evidence run, Appendix A).
   That included a policy set the running fleet violates, and runs with `-detailed-exitcode`. Both were plans with no changes, so they show that the engine never connected, not how it treats a violating change. With the plugin absent it printed `Failed to connect to policy engine` and again exited 0. The plugin presumably expects HCP Terraform credentials: 1.16's notes say Terraform "resolves policy plugin credentials from the configured cloud or remote backend".
   This primer did not test an HCP backend (**VERIFY**).

**Consequence:** without a `cloud` or `remote` backend (HCP Terraform; Terraform Enterprise is **VERIFY**), do not use `-policies` as a CI gate. Its exit code does not reflect policy results. Use `tfpolicy test` to keep HCL policies correct for a later HCP rollout, and gate on Conftest.

### 4.4 Testing the code and the policies

- `terraform test` runs `*.tftest.hcl` files. A `run` block plans or applies, then asserts. `expect_failures` asserts that a validation or condition rejects bad input. **Mocks** (Terraform 1.7.0+): `mock_provider` fabricates computed values without credentials, and `override_data` pins a data source's result.
  Each child module in §9 has tests, and so does the `aws` root module; `envs/onprem` is tested by the live run instead. The AWS module's tests prove IMDSv2, encryption, the SSH source limit (an admin network of /16 or narrower), and the architecture precondition, without an AWS account.
- `conftest verify` runs Rego unit tests (`test_` rules). `tfpolicy test` runs `.policytest.hcl` files.
- A mock proves logic, not reality. Mocks did not catch any of the six numbered failures in §9.7; real runs did: item 6 in `make check`, the rest on live VMs.

## 5. Reusable modules

**Architecture.** A **root module** is a directory you run Terraform in (`envs/onprem`). A **child module** is one it calls (`modules/server-libvirt`). The example has three child modules with deliberately different shapes:

- `cloud-init`: **pure**. It has no providers or resources and only computes outputs, so both platforms reuse it unchanged.
- `server-libvirt` and `server-aws`: **platform adapters** behind a deliberately similar interface (name, size, user data in; IDs out).

HashiCorp's style guide files: `terraform.tf` (`required_version`, `required_providers`), `providers.tf`, `backend.tf`, `main.tf`, `variables.tf` and `outputs.tf` (the blocks of the last two in alphabetical order), and `locals.tf`.

**Analysis and best practice.**

- **No provider blocks in reusable modules.** HashiCorp: "A module intended to be called by one or more other modules must not contain any provider blocks." Such a module cannot be used with `for_each`, `count` or `depends_on`. The root configures providers; modules declare only `required_providers`.
- **Version constraints:** HashiCorp's advice for a shared module is to "constrain only the minimum required provider version using a >= constraint", so callers can choose newer releases. The example's modules do that (`>= 1.17.0`, `>= 0.9.9`, `>= 6.75.0`).
  Its root modules pin Terraform to `~> 1.17.0` and each provider exactly (`0.9.9`, `6.75.0`), and commit `.terraform.lock.hcl`, which records the provider versions and their hashes; `make init` installs exactly that (`-lockfile=readonly`).
  For a 0.x provider a cap below the next minor is not enough: libvirt's schema broke in 0.9.0 and again in the patch release 0.9.1 (`devices.graphics` became a list; `source.file`, `interfaces.model` and `backing_store.format` became objects). Floor the range at the version you tested, let the lock file pin the exact version, and upgrade deliberately (`init -upgrade`, then the tests).
  Run `terraform providers lock -platform=linux_amd64 -platform=darwin_arm64` so the lock file serves every platform your team and CI use.
- **Typed interfaces:** `object({...})` with `optional(type, default)`, plus `validation` on every input that can be wrong in a way the provider would accept. A `description` on every variable and output.
- **Sources and releases:** a registry source with a `version` constraint, or Git with a pinned tag (`git::https://<host>/<org>/<repo>.git//modules/server-libvirt?ref=v1.4.0`). Treat module releases as SemVer: removing or retyping an input is a major version.
- **Do not wrap a single resource** in a module only to rename its arguments. A module should encode a decision (hardening, naming, composition) that you want every caller to get.

**Commands.**

```bash
terraform -chdir=modules/server-aws init -backend=false
terraform -chdir=modules/server-aws test          # mocks: no credentials needed
terraform -chdir=envs/onprem init -backend=false  # providers lock needs the local modules installed
terraform -chdir=envs/onprem providers lock -platform=linux_amd64 -platform=darwin_arm64
```

## 6. Task automation

**Architecture.** One task runner holds every command a person or a pipeline runs: `make check` (no credentials), then `make init/plan/policy/apply`, plus `drift`, `inventory`, `converge` and `destroy` (§9.12). CI calls the same targets for the checks, plans, policy gate and applies (§9.13).
It calls Terraform directly in two places only: the AWS `init`, which passes backend settings, and the AWS drift check, which needs `plan`'s exit code (below); the on-prem drift check runs `make drift` and looks for its `DRIFT:` line.

**Analysis and best practice.**

- **Non-interactive by construction.** `TF_INPUT=0` makes a missing variable an error instead of a prompt. `TF_IN_AUTOMATION=1` makes Terraform "avoid suggesting specific commands to run next" (documented).
- **Apply only saved plans.** `plan -out=tfplan` then `apply tfplan`. Observed: applying a saved plan after the state changed fails with `Error: Saved plan is stale ... the state was changed by another operation after the plan was created`. A plan made before another run changed the state therefore cannot be applied by accident.
  The check is on the state, not on the real infrastructure: a change made outside Terraform between plan and apply does not make a plan stale, and the apply goes ahead (reproducible with `hashicorp/local`: an out-of-band edit to a managed file is overwritten without a warning).
- **`-chdir` changes relative paths.** Pass var files as absolute paths (the Makefile's `abspath`).
- **Make flattens exit codes.** GNU Make exits 2 whenever a recipe fails, so `make` cannot pass through `plan -detailed-exitcode`'s "2 = changes". The `drift` target prints `DRIFT:` and exits 3; CI calls Terraform directly for AWS drift and looks for the `DRIFT:` line on-prem (§9.13).
- **Destroy needs explicit intent.** `make destroy` refuses without `CONFIRM=yes`. Observed in the teardown.
- **Provider cache.** `TF_PLUGIN_CACHE_DIR` shares downloads between directories. Terraform only trusts a cached package that the dependency lock file already records, unless `plugin_cache_may_break_dependency_lock_file` is set (documented). Without a lock file that records the provider, `init` downloads it again despite the cache; with one, it uses the cache (both observed in the evidence run, Appendix A).
  The cache "is not guaranteed to be concurrency safe" (documented): do not share one between runs that may `init` at the same time. In review, an `init` without a lock file failed with `text file busy` while rewriting a cached provider that another run was executing.
- **Wrappers.** Terragrunt (DRY backends and dependencies across many root modules) and Atlantis (plan/apply from pull-request comments) earn their place at larger scale. pre-commit-terraform runs `fmt`, `validate` and `tflint` before commit. The example uses none of them.

## 7. CI/CD pipelines

**Architecture.** The example's workflow (§9.13) has these jobs:

| Job | Trigger | Credentials | Does |
| --- | --- | --- | --- |
| `check` | every run: PR, push, schedule, manual | none | `make check` |
| `plan-aws` | PR, push, manual with `replace` | OIDC → plan role | init, plan (with `-replace` on a manual run), Conftest gate, on a manual run a check that the plan replaces that address; except on a PR, upload the plan |
| `apply-aws` | push to `main`, manual with `replace` on `main` | OIDC → apply role, `aws-production` environment (required reviewers) | apply exactly the uploaded plan |
| `drift-aws` | daily schedule, manual without `replace` | OIDC → plan role | `plan -detailed-exitcode`; 2 fails the job |
| `plan-onprem`, `apply-onprem` | push to `main` | self-hosted runner on the KVM host; `PG_CONN_STR` secret | same as AWS, behind `onprem-production` |
| `drift-onprem` | daily schedule, manual without `replace` | self-hosted runner; `PG_CONN_STR` secret | `make drift`; a `DRIFT:` line fails the job |

**Analysis and best practice.**

- **No long-lived cloud keys.** GitHub's OIDC token is exchanged for short-lived AWS credentials (`role-to-assume`). Use separate plan and apply roles. A `plan` runs the pull request's own configuration, and data sources run at plan time (an `external` one runs any program), so anyone who can open a pull request runs code as the plan role: give it read access plus only the lock-file writes below.
  Restrict each role's trust policy to this repository and to the GitHub environment that may assume it. The plan role cannot be read-only: with `use_lockfile` every `plan` takes the state lock, which needs `s3:GetObject`, `s3:PutObject` and `s3:DeleteObject` on `<key>.tflock` (HashiCorp's S3 backend documentation).
- **Review the plan you apply.** The apply job downloads the plan artifact produced on the same commit. Stale plans are refused (§6). **Plan files contain secrets** (§1), so keep artifact retention short and the repository private.
- **Serialize applies** per environment with `concurrency` and `cancel-in-progress: false`. A canceled apply leaves a half-changed environment.
- **Pin actions by commit SHA** and download tools by checksum. A tag can be moved; a SHA cannot.
- **Self-hosted runners and pull requests.** GitHub: "self-hosted runners should almost never be used for public repositories on GitHub, because any user can open pull requests against the repository and compromise the environment." The on-prem jobs are written never to run for pull requests (plan and apply on `push` to `main`, drift on the schedule or by hand), but that `if:` lives in the workflow file, which a pull request or a pushed branch can change, so it is not a security boundary.
  The same page continues: "be cautious when using self-hosted runners on private or internal repositories, as anyone who can fork the repository and open a pull request (generally those with read access to the repository) are able to compromise the self-hosted runner environment, including gaining access to secrets".
  Here the runner would be the KVM host, whose user is in the root-equivalent `docker` group (§9.2). A dedicated runner account still needs the `libvirt` group (§9.13), and Ubuntu's libvirt README (`/usr/share/doc/libvirt-daemon-system/README.Debian.gz`, which calls it by its old name, `libvirtd`) says that membership "effectively grants them root access".
  GitHub's environments page warns: "Workflows that run on self-hosted runners are not run in an isolated container, even if they use environments." Use a dedicated runner that is not a workstation and keeps `SEED_DIR` from job to job (§9.7 item 5); an ephemeral runner does not, since GitHub says to give each one "a clean environment", and every plan from a clean environment replaces every seed and restarts every server.
  Keep fork pull-request workflows off, limit who can push branches, and make `PG_CONN_STR` an environment secret of the `onprem-*` environments (on GitHub Free, environment secrets exist only in public repositories).
- **Do not gate on `-policies`** outside HCP Terraform: it failed open (§4.3). Gate on Conftest.
- **Status of this workflow:** linted with actionlint 1.7.12; **not executed on GitHub** (**VERIFY**). Its static job runs exactly the `make check` the harness ran.

## 8. On-prem and cloud: similarities and differences

| Aspect | On-prem (libvirt/KVM, §9.7-§9.8) | Cloud (AWS, §9.9) | Same in both |
| --- | --- | --- | --- |
| Provider | `dmacvicar/libvirt` 0.9.9: community, 0.x, schema mirrors libvirt XML. A cold `init` reports it "self-signed" (evidence run, Appendix A). | `hashicorp/aws` 6.75.0: a cold `init` reports "signed by HashiCorp". | `required_providers`, lock file, `init` |
| Network | A NAT network the configuration creates. Addresses are static, written into cloud-init's `network-config`. | A VPC, subnet and route table the configuration creates. Addresses come from VPC DHCP. | One module call per server, `for_each` over a `servers` map with the same keys and roles (the per-platform attributes differ) |
| Firewall | `ufw` inside the guest (cloud-init); Docker-published ports bypass it (§2) | Security groups outside the guest, **plus** `ufw` inside it | The role's ports come from one catalog (`modules/cloud-init`) |
| Image | A verified local file uploaded into a pool, then a copy-on-write overlay per server | Canonical's AMI, looked up in SSM; each instance keeps the AMI it was built from (`ignore_changes`), and a new image rolls out with `-replace` (§9.9) | cloud-init configures both |
| Seed | NoCloud ISO (`cidata`) | EC2 user data | The same `user_data` string |
| Rebuild on change | `replace_triggered_by` a config hash | `user_data_replace_on_change` | Immutable servers |
| State | `pg` in a container the team runs | `s3` with `use_lockfile` | Locking, remote state, no secrets in Git |
| Credentials | Unix group `libvirt` (or `qemu+ssh`) and a DB password | OIDC to IAM roles | Nothing long-lived in the repository |
| CI runner | Self-hosted on the KVM host | GitHub-hosted | The same `make` targets for checks, plans, policy and applies; `terraform` directly for the AWS `init` and the AWS drift check |
| Capacity | Fixed by the host's RAM and disk; a VM does not scale out | Elastic, metered | Sizes are module inputs |
| Failure modes seen | Host-specific: `Permission denied` on the backing file of pool-referenced disks (cause not found: AppArmor or file ownership), machine type, no console (§9.7) | API-level: quotas, region availability, IMDS; **not exercised here** | Plan/apply semantics, drift detection |

The pattern that makes the two coexist is in §9: put the platform-neutral decisions (roles, ports, hardening, users) in a **pure module**, keep thin **platform adapters** behind similar interfaces, and give each platform its own root module, backend and credentials.

---

## Part II. Worked example

## 9. A hardened Linux server fleet, from scratch

### 9.1 The use case

Provision the hosts for Juniper's services: a `data` host for juniper-data (port 8100), a `compute` host for juniper-cascor (8201), and optionally a `monitor` host for juniper-canopy (8050), the host ports the parent `Juniper/CLAUDE.md` lists. Deploying the services is out of scope; juniper-deploy does that. The fleet must meet these requirements:

| # | Requirement | Where it is met | How it was verified |
| --- | --- | --- | --- |
| R1 | Created from an empty directory on an Ubuntu 26.04 KVM host | §9.2-§9.8 | Executed from an empty directory on the author's workstation: a 24.10 install upgraded to 26.04, with Docker CE from Docker's repository. The §9.2 host preparation was not run on a fresh install (**VERIFY**, §10 G10) |
| R2 | Hardened at first boot: SSH keys only, no root login, default-deny firewall plus SSH and the role's port, kernel sysctls, automatic upgrades | `modules/cloud-init` | Verified over SSH on both servers (§9.14); after a reboot, `jf-data-01`'s kernel sysctls and active `ufw` were checked again (§9.15) |
| R3 | One configuration language for on-prem and cloud | `modules/cloud-init` reused by both environments | Validated; AWS tested with mocks |
| R4 | Remote, locked state; no credential in Git | `pg` backend + `PG_CONN_STR`; `s3` + `use_lockfile` | Lock demonstrated (§9.15) |
| R5 | Every applied plan passes policy first (teardown excepted) | `make apply` depends on `make policy`; CI applies through `make apply` | Executed: the harness asserts that `make apply` ran Conftest before applying; `make destroy` bypasses it by design |
| R6 | Drift is detected inside and outside the guest | `make drift`, Ansible check mode | Demonstrated (§9.15) |
| R7 | Refactors do not rebuild servers; config changes do | `moved`; `replace_triggered_by` | Planned (§9.15); neither plan was applied |
| R8 | Repeatable clean-room, and teardown leaves nothing | §9.2-§9.4, §9.16, the harness | The harness's runs and teardown executed; the §9.2 host preparation and the by-hand path were not (**VERIFY**, §10 G10) |

### 9.2 Prepare the host (clean room)

The KVM host here is the workstation (16 threads, 92 GiB RAM). The fleet uses 3 vCPUs, 3 GiB of RAM and about 3 GiB of disk. On a clean Ubuntu 26.04 server or desktop:

```bash
sudo apt-get update
sudo apt-get install -y qemu-system-x86 qemu-utils libvirt-daemon-system libvirt-clients \
    docker.io ansible make jq unzip gnupg openssh-client netcat-openbsd curl git
sudo usermod -aG libvirt,kvm,docker "$USER"     # then log out and back in
virsh -c qemu:///system list --all              # must work without sudo
docker info --format '{{.ServerVersion}}'
ansible-galaxy collection list | grep -E 'community.general'   # the playbook uses community.general.ufw
```

- `qemu-kvm` has no installation candidate on 26.04; `qemu-system-x86` is the package (observed).
- `curl`, which §9.3 and §9.4 use, is in the list because Ubuntu Desktop does not install it: it is `Priority: optional` and no dependency of `ubuntu-desktop` or `ubuntu-desktop-minimal` (`apt-cache`). The same holds for `git`, which fetches the juniper-ml repository: §9.3's bootstrap script and §9.14's `extract` run from a clone of it, because it holds this primer and its `util/ad-hoc/` scripts.
  Clone it (`git clone https://github.com/pcalnon/juniper-ml.git`) and run §9.3 onward from the clone's root, which the relative paths there (`tmp/terraform-primer/`, `util/ad-hoc/`) assume. §9.3's `curl -O` downloads land in that directory too, where `git status` lists them: delete them once the tools are verified. §9.4 says where to put the image.
- This host ran Docker from Docker's own repository (`docker-ce` 29.7.2). Ubuntu's `docker.io` should work the same for one PostgreSQL container (not run here). On a host that already runs `docker-ce`, leave `docker.io` out of the install line: `apt-get -y` removes `docker-ce`, `docker-ce-cli` and `containerd.io` to install it (simulated with `apt-get -s` on this host).
  Membership in `docker` is root-equivalent (Docker: "The docker group grants root-level privileges to the user"); on a shared host, use a dedicated operator account.
- The Ubuntu `ansible` package (13.1.0) bundles `community.general`; with a bare `ansible-core`, run `ansible-galaxy collection install community.general`.
- `ubuntu-cloudimage-keyring.gpg`, used in §9.4, ships in `/usr/share/keyrings/` on Ubuntu.

Pick a /24 that no route on the host covers more specifically (`ip -4 route`) and that is not in use on your LAN: the example uses `10.217.74.0/24`. The harness refuses to start if any libvirt object named `jf-*` already exists.

### 9.3 Install the tools, verified

Install Terraform from HashiCorp, not from a third-party snap. Verify the signature, then the checksum:

```bash
export GNUPGHOME="$PWD/tmp/terraform-primer/gnupg"; mkdir -p -m 700 "$GNUPGHOME"   # a private keyring
curl -fsSLO https://www.hashicorp.com/.well-known/pgp-key.txt
gpg --import pgp-key.txt
gpg --fingerprint security@hashicorp.com   # must show C874 011F 0AB4 0511 0D02  1055 3436 5D94 72D7 468F
V=1.17.3; B=https://releases.hashicorp.com/terraform/$V
curl -fsSLO $B/terraform_${V}_linux_amd64.zip -O $B/terraform_${V}_SHA256SUMS -O $B/terraform_${V}_SHA256SUMS.sig
gpg --verify terraform_${V}_SHA256SUMS.sig terraform_${V}_SHA256SUMS
grep linux_amd64.zip terraform_${V}_SHA256SUMS | sha256sum -c -
```

[`util/ad-hoc/2026-12-05_bootstrap_terraform_primer_tools.bash`](../util/ad-hoc/2026-12-05_bootstrap_terraform_primer_tools.bash) does this for Terraform, `tfpolicy` and `tfpolicy-plugin`. It pins the HashiCorp key by full fingerprint, and checks Conftest, TFLint and actionlint against their published checksums. Everything goes into `tmp/terraform-primer/bin`; nothing is installed system-wide.
Cross-check the fingerprint against HashiCorp's security page in a browser. That page is rendered by script, so this primer's fetch could not read it (**VERIFY**).

### 9.4 Download and verify the base image

```bash
mkdir -p tmp/terraform-primer/images && cd tmp/terraform-primer/images   # gitignored, unlike the clone's root
B=https://cloud-images.ubuntu.com/releases/resolute/release
curl -fsSLO $B/SHA256SUMS -O $B/SHA256SUMS.gpg -O $B/ubuntu-26.04-server-cloudimg-amd64.img
gpgv --keyring /usr/share/keyrings/ubuntu-cloudimage-keyring.gpg SHA256SUMS.gpg SHA256SUMS
grep ' \*ubuntu-26.04-server-cloudimg-amd64.img$' SHA256SUMS | sed 's/ \*/  /' | sha256sum -c -
qemu-img info ubuntu-26.04-server-cloudimg-amd64.img   # qcow2, virtual size 3.5 GiB
cd ../../..                                            # back to the clone's root for §9.5 onward
```

Terraform does not download the image. Letting a provider fetch a URL at apply time skips verification. Instead the base volume uploads the verified file, and a `precondition` re-checks the local file's SHA-256 on every plan (§9.8). It guards the upload, not the copy already in the pool, and it fails every plan if the file moves.
Run these commands where git ignores the 846 MB image, not at the clone's root: the run used the primary checkout's gitignored `tmp/terraform-primer/images/` (the block's first line; its last returns to the clone's root). `release/` points at Canonical's newest build, so a later download is a different image, possibly with a different guest kernel (§9.7). To repeat this run, fetch the build whose SHA-256 §0.3 gives, from its dated directory beside `release/`: `release-20261129/` holds this SHA-256.

### 9.5 Repository layout

```text
juniper-fleet/
├── Makefile, .tflint.hcl, .gitignore
├── .github/workflows/terraform.yml, .github/actionlint.yaml
├── modules/
│   ├── cloud-init/       pure: role catalog + hardened cloud-config      (+ tests/)
│   ├── server-libvirt/   adapter: overlay disk, seed ISO, domain          (+ tests/, mocked)
│   └── server-aws/       adapter: security group, instance               (+ tests/, mocked)
├── envs/
│   ├── onprem/           root: pool, network, base image, the fleet; pg backend
│   └── aws/              root: VPC, subnet, the fleet; s3 backend        (+ tests/, mocked)
├── policy/
│   ├── conftest/         Rego over the plan JSON                         (+ unit tests)
│   └── tfpolicy/         Terraform policy (HCL)                          (+ policy tests)
└── ansible/site.yaml     day-2 in-guest baseline
```

### 9.6 Module `cloud-init`

The role catalog is the single source of each role's ports and packages. Both platforms' firewalls derive from it: `ufw` rules on libvirt, security-group rules on AWS (`tcp_ports` output). `static_ipv4` renders netplan v2 for networks without DHCP.

<!-- example-file: juniper-fleet/modules/cloud-init/terraform.tf -->
```hcl
terraform {
  # A pure module: no providers, so it renders the same cloud-config for every platform.
  required_version = ">= 1.17.0"
}
```

<!-- example-file: juniper-fleet/modules/cloud-init/variables.tf -->
```hcl
variable "admin_user" {
  description = "Login created for administration. Root login and password authentication stay disabled."
  type        = string
  default     = "ops"
}

variable "hostname" {
  description = "Short hostname of the server (an RFC 1123 label)."
  type        = string

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{0,61}[a-z0-9]$", var.hostname))
    error_message = "The hostname must be a lowercase RFC 1123 label: 2-63 letters, digits or hyphens, starting with a letter and not ending in a hyphen."
  }
}

variable "role" {
  description = "Server role. It selects the packages and the inbound TCP ports (local.roles)."
  type        = string

  validation {
    condition     = contains(["data", "compute", "monitor"], var.role)
    error_message = "The role must be one of: data, compute, monitor."
  }
}

variable "ssh_authorized_keys" {
  description = "Public keys for admin_user: at least one, ssh-ed25519 or ecdsa-sha2-nistp* only."
  type        = list(string)

  validation {
    condition     = length(var.ssh_authorized_keys) > 0 && alltrue([for key in var.ssh_authorized_keys : can(regex("^(ssh-ed25519|ecdsa-sha2-nistp(256|384|521)) ", key))])
    error_message = "Provide at least one ssh-ed25519 or ecdsa-sha2-nistp* public key."
  }
}

variable "static_ipv4" {
  description = "Static IPv4 addressing, for networks without DHCP (on-prem). Leave null where the platform assigns addresses (cloud)."
  type = object({
    address     = string
    gateway     = string
    nameservers = list(string)
  })
  default = null

  validation {
    condition     = var.static_ipv4 == null || can(cidrhost(var.static_ipv4.address, 0))
    error_message = "static_ipv4.address must be in CIDR form, for example 10.217.74.11/24."
  }
}
```

<!-- example-file: juniper-fleet/modules/cloud-init/main.tf -->
```hcl
locals {
  # The role catalog. The ports are the host ports the Juniper services publish.
  roles = {
    data    = { tcp_ports = [8100], packages = ["docker.io"] }
    compute = { tcp_ports = [8201], packages = ["docker.io"] }
    monitor = { tcp_ports = [8050], packages = ["docker.io"] }
  }
  role = local.roles[var.role]

  sshd_hardening = <<-EOT
    # Written by cloud-init from modules/cloud-init (Terraform).
    PasswordAuthentication no
    KbdInteractiveAuthentication no
    PermitRootLogin no
    MaxAuthTries 3
    X11Forwarding no
    AllowUsers ${var.admin_user}
  EOT

  # Kernel keys only. Network keys under net.ipv4.conf.all combine with each interface's own
  # value (the maximum for rp_filter, either-one-true for send_redirects and log_martians), and
  # ufw applies /etc/ufw/sysctl.conf whenever it starts, so setting them here proved ineffective
  # or overridden on the primer's guests (primer section 9.7).
  sysctl_hardening = <<-EOT
    kernel.kptr_restrict = 2
    kernel.dmesg_restrict = 1
  EOT

  cloud_config = {
    hostname          = var.hostname
    preserve_hostname = false
    users = [{
      name                = var.admin_user
      groups              = ["sudo"]
      shell               = "/bin/bash"
      sudo                = "ALL=(ALL) NOPASSWD:ALL"
      lock_passwd         = true
      ssh_authorized_keys = var.ssh_authorized_keys
    }]
    disable_root    = true
    ssh_pwauth      = false
    package_update  = true
    package_upgrade = true
    packages        = concat(["ufw", "unattended-upgrades"], local.role.packages)
    write_files = [
      { path = "/etc/ssh/sshd_config.d/10-hardening.conf", permissions = "0644", content = local.sshd_hardening },
      { path = "/etc/sysctl.d/60-hardening.conf", permissions = "0644", content = local.sysctl_hardening },
      { path = "/etc/apt/apt.conf.d/20auto-upgrades", permissions = "0644", content = "APT::Periodic::Update-Package-Lists \"1\";\nAPT::Periodic::Unattended-Upgrade \"1\";\n" },
    ]
    runcmd = concat(
      [
        ["sysctl", "--system"],
        ["ufw", "default", "deny", "incoming"],
        ["ufw", "default", "allow", "outgoing"],
        ["ufw", "allow", "22/tcp"],
      ],
      [for port in local.role.tcp_ports : ["ufw", "allow", "${port}/tcp"]],
      [
        ["ufw", "--force", "enable"],
        ["systemctl", "try-restart", "ssh"],
      ],
    )
  }

  # NoCloud network-config, version 2 (netplan syntax). Only rendered for static addressing.
  network_config = var.static_ipv4 == null ? null : yamlencode({
    version = 2
    ethernets = {
      primary = {
        match       = { name = "en*" }
        addresses   = [var.static_ipv4.address]
        routes      = [{ to = "default", via = var.static_ipv4.gateway }]
        nameservers = { addresses = var.static_ipv4.nameservers }
      }
    }
  })
}
```

<!-- example-file: juniper-fleet/modules/cloud-init/outputs.tf -->
```hcl
output "network_config" {
  description = "NoCloud network-config (netplan v2), or null when the platform assigns addresses."
  value       = local.network_config
}

output "tcp_ports" {
  description = "Inbound TCP ports the role serves, besides SSH. Cloud firewalls reuse this list."
  value       = local.role.tcp_ports
}

output "user_data" {
  description = "Cloud-config user-data, ready for any cloud-init datasource (NoCloud ISO, EC2 user data)."
  value       = "#cloud-config\n${yamlencode(local.cloud_config)}"
}
```

The tests run with no provider: they plan, decode the YAML, and assert on it. They also check that bad input is rejected (an RSA key, an unknown role).

<!-- example-file: juniper-fleet/modules/cloud-init/tests/cloud_init.tftest.hcl -->
```hcl
variables {
  hostname            = "jf-data-01"
  role                = "data"
  ssh_authorized_keys = ["ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIPlanOnlyTestKeyNotARealKey00000000000000000 test"]
}

run "renders_a_hardened_cloud_config" {
  command = plan

  assert {
    condition     = startswith(output.user_data, "#cloud-config\n")
    error_message = "user_data must start with the #cloud-config header."
  }
  assert {
    condition     = yamldecode(output.user_data).ssh_pwauth == false && yamldecode(output.user_data).disable_root == true
    error_message = "Password SSH and root login must be disabled."
  }
  assert {
    condition     = output.tcp_ports == [8100] && output.network_config == null
    error_message = "The data role serves 8100 and, without static_ipv4, renders no network-config."
  }
}

run "static_addressing_renders_netplan_v2" {
  command = plan

  variables {
    static_ipv4 = { address = "10.217.74.11/24", gateway = "10.217.74.1", nameservers = ["10.217.74.1"] }
  }

  assert {
    condition     = yamldecode(output.network_config).ethernets.primary.addresses == ["10.217.74.11/24"]
    error_message = "The static address must reach the network-config."
  }
}

run "rejects_rsa_keys" {
  command = plan

  variables {
    ssh_authorized_keys = ["ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAABAQ test"]
  }

  expect_failures = [var.ssh_authorized_keys]
}

run "rejects_an_unknown_role" {
  command = plan

  variables {
    role = "gpu"
  }

  expect_failures = [var.role]
}
```

### 9.7 Module `server-libvirt`, and what the host taught it

<!-- example-file: juniper-fleet/modules/server-libvirt/terraform.tf -->
```hcl
terraform {
  required_version = ">= 1.17.0"

  required_providers {
    libvirt = {
      source = "dmacvicar/libvirt"
      # A module states the oldest version it works with; the root module pins the exact one.
      # 0.9.1, a patch release, changed this schema, so a cap below 0.10.0 would not protect it.
      version = ">= 0.9.9"
    }
  }
}
```

<!-- example-file: juniper-fleet/modules/server-libvirt/variables.tf -->
```hcl
variable "autostart" {
  description = "Start the server when the host boots."
  type        = bool
  default     = true
}

variable "base_volume_path" {
  description = "Path of the base image volume. The root disk is a copy-on-write overlay on it."
  type        = string
}

variable "disk_gib" {
  description = "Root disk size in GiB. It must be at least the base image's virtual size (3.5 GiB for the Ubuntu 26.04 image)."
  type        = number
  default     = 10

  validation {
    condition     = var.disk_gib >= 4 && var.disk_gib <= 200
    error_message = "disk_gib must be between 4 and 200."
  }
}

variable "machine_type" {
  description = "QEMU machine type: \"q35\" (modern, needed for UEFI Secure Boot) or \"pc\" (i440fx). A host-specific workaround belongs in the caller."
  type        = string
  default     = "q35"
}

variable "memory_mib" {
  description = "Memory in MiB."
  type        = number
  default     = 1024

  validation {
    condition     = var.memory_mib >= 1024 && var.memory_mib <= 16384
    error_message = "memory_mib must be between 1024 and 16384."
  }
}

variable "name" {
  description = "Domain name and hostname of the server."
  type        = string
}

variable "network_config" {
  description = "NoCloud network-config, or null for DHCP."
  type        = string
  default     = null
}

variable "network_name" {
  description = "Name of the libvirt network the server attaches to."
  type        = string
}

variable "pool" {
  description = "Name of the libvirt storage pool that holds the server's volumes."
  type        = string
}

variable "serial_console_tcp_port" {
  description = "Break-glass console: serve the serial console as telnet on 127.0.0.1:<port>. Plaintext and open to every local user, so leave it null except while debugging a boot."
  type        = number
  default     = null

  validation {
    condition     = var.serial_console_tcp_port == null || try(var.serial_console_tcp_port >= 1024 && var.serial_console_tcp_port <= 65535, false)
    error_message = "serial_console_tcp_port must be null or 1024-65535."
  }
}

variable "user_data" {
  description = "Cloud-config user-data (from modules/cloud-init)."
  type        = string
}

variable "vcpu" {
  description = "Virtual CPUs."
  type        = number
  default     = 1

  validation {
    condition     = var.vcpu >= 1 && var.vcpu <= 8
    error_message = "vcpu must be between 1 and 8."
  }
}
```

<!-- example-file: juniper-fleet/modules/server-libvirt/main.tf -->
```hcl
locals {
  # cloud-init applies its configuration once per instance, so a changed configuration only
  # takes effect on a new server. Hashing it lets every resource below rebuild on a change.
  # Not coalesce(var.network_config, ""): coalesce skips empty strings too, so it fails on null.
  config_sha256 = sha256(join("\n---\n", [var.user_data, var.network_config == null ? "" : var.network_config]))
}

resource "terraform_data" "config" {
  input = local.config_sha256
}

resource "libvirt_cloudinit_disk" "this" {
  name      = "${var.name}-cidata"
  user_data = var.user_data
  meta_data = yamlencode({
    instance-id    = "${var.name}-${substr(local.config_sha256, 0, 12)}"
    local-hostname = var.name
  })
  network_config = var.network_config
}

resource "libvirt_volume" "cidata" {
  name = "${var.name}-cidata.iso"
  pool = var.pool

  create = {
    content = {
      url = libvirt_cloudinit_disk.this.path
    }
  }

  lifecycle {
    replace_triggered_by = [terraform_data.config]
  }
}

resource "libvirt_volume" "root" {
  name     = "${var.name}-root.qcow2"
  pool     = var.pool
  capacity = var.disk_gib * 1024 * 1024 * 1024

  target = {
    format = { type = "qcow2" }
  }

  backing_store = {
    path   = var.base_volume_path
    format = { type = "qcow2" }
  }

  lifecycle {
    replace_triggered_by = [terraform_data.config]
  }
}

resource "libvirt_domain" "this" {
  name        = var.name
  type        = "kvm"
  vcpu        = var.vcpu
  memory      = var.memory_mib
  memory_unit = "MiB"
  autostart   = var.autostart
  running     = true

  os = {
    type         = "hvm"
    type_arch    = "x86_64"
    type_machine = var.machine_type
  }

  cpu = {
    mode = "host-passthrough"
  }

  devices = {
    disks = [
      {
        source = { file = { file = libvirt_volume.root.path } }
        target = { bus = "virtio", dev = "vda" }
        driver = { type = "qcow2" }
      },
      {
        device = "cdrom"
        source = { file = { file = libvirt_volume.cidata.path } }
        target = { bus = "sata", dev = "sda" }
      },
    ]
    interfaces = [
      {
        model  = { type = "virtio" }
        source = { network = { network = var.network_name } }
      },
    ]
    serials = var.serial_console_tcp_port == null ? null : [
      {
        source   = { tcp = { mode = "bind", host = "127.0.0.1", service = tostring(var.serial_console_tcp_port), tls = "no" } }
        protocol = { type = "telnet" }
        target   = { type = "isa-serial", port = 0, model = { name = "isa-serial" } }
      },
    ]
  }

  lifecycle {
    replace_triggered_by = [terraform_data.config]
  }
}
```

<!-- example-file: juniper-fleet/modules/server-libvirt/outputs.tf -->
```hcl
output "config_sha256" {
  description = "Hash of the cloud-init input the running server was built from."
  value       = local.config_sha256
}

output "name" {
  description = "Domain name."
  value       = libvirt_domain.this.name
}

output "uuid" {
  description = "Domain UUID assigned by libvirt."
  value       = libvirt_domain.this.uuid
}
```

<!-- example-file: juniper-fleet/modules/server-libvirt/tests/server_libvirt.tftest.hcl -->
```hcl
mock_provider "libvirt" {}

variables {
  name             = "jf-test-01"
  pool             = "jf-pool"
  base_volume_path = "/var/lib/libvirt/images/juniper-fleet/base.qcow2"
  network_name     = "jf-net"
  user_data        = "#cloud-config\n{}\n"
}

run "defaults_build_a_small_headless_autostarting_server" {
  command = apply

  assert {
    condition     = libvirt_domain.this.memory == 1024 && libvirt_domain.this.memory_unit == "MiB" && libvirt_domain.this.vcpu == 1
    error_message = "The default size is 1 vCPU and 1024 MiB."
  }
  assert {
    condition     = libvirt_domain.this.autostart && libvirt_domain.this.running
    error_message = "Servers must autostart with the host and be running."
  }
  assert {
    condition     = libvirt_domain.this.devices.graphics == null && libvirt_domain.this.devices.serials == null
    error_message = "Servers expose no graphical console, and no serial console unless asked to."
  }
  assert {
    condition     = libvirt_domain.this.os.type_machine == "q35"
    error_message = "The module's default machine type is q35; the on-prem environment overrides it."
  }
  assert {
    condition     = libvirt_volume.root.capacity == 10 * 1024 * 1024 * 1024 && libvirt_volume.root.backing_store.path == var.base_volume_path
    error_message = "The root disk is a 10 GiB overlay on the base image."
  }
}

run "rejects_undersized_memory" {
  command = plan

  variables {
    memory_mib = 512
  }

  expect_failures = [var.memory_mib]
}
```

Design notes:

- **The schema is libvirt's XML.** The 0.9 provider maps elements to nested attributes, and a device's type is implied by which `source` branch is set (`source = { file = ... }`, `source = { network = ... }`). Its own mapping guide says to set only one branch.
- **`terraform_data.config` + `replace_triggered_by`** rebuild the seed, the disk and the domain whenever the cloud-init input changes. The instance-id in `meta-data` carries the same hash, so cloud-init also treats the result as a new instance.
- **`coalesce(null, "")` is an error**: `coalesce` skips empty strings as well as nulls, so with nothing else left it fails. The module's mocked test caught this before any VM existed; the conditional is the fix.

What the first live applies found. These are observed on this host (QEMU 10.2.1, libvirt 12.0.0, AppArmor enabled, Ubuntu 26.04 guest kernel 7.0.0-44). They may not reproduce elsewhere:

1. **Disks attached by pool reference failed to start; by path they start.** With `source = { volume = { pool, volume } }`, both domains were defined but failed to start: qemu reported `Could not open '…/jf-ubuntu-26.04-base.qcow2': Permission denied` for the overlay's backing file. With `source = { file = { file = <path> } }` they started.
   The cause was not found (**VERIFY**): AppArmor and the base volume's ownership and mode (DAC) both remain suspects. `dmesg` is restricted to root on this host, but the kernel journal is readable to the `adm` group (`journalctl -k`).
   At the failed start (10:19:32Z) it shows libvirt loading both domains' AppArmor profiles and no denial, but it is incomplete. With no `auditd`, audit records reach the kernel log through the printk rate limit (10 per 5 s), and libvirt's 10 profile records used it up.
   The journal then reports `kauditd_printk_skb: 18 callbacks suppressed`, and the 18 records it dropped (serials 193311-193328) span qemu's failure at 10:19:33Z, so it can neither show nor rule out a denial. The failed domains were not left in state; the next plan simply created them.
2. **q35 hid the disk.** On the `q35` machine type, the guest logged `virtio-pci …: Unable to change power state from D3cold to D0, device inaccessible` for every virtio device. Its initramfs (dracut) then waited forever for `/dev/disk/by-label/cloudimg-rootfs`. The failure was the same on `pc-q35-10.2` and `pc-q35-10.1`, and with `host-passthrough` and `host-model` CPUs.
   The i440fx `pc` machine type booted. The module keeps `q35` as its default, and the on-prem environment sets `pc` (its `machine_type` variable), so the workaround stays with the host that needs it. The root cause (QEMU, guest kernel, or their combination) was not isolated (**VERIFY** on your host; try `q35` first where it works, since UEFI Secure Boot needs it).
3. **No console, no evidence.** Without a serial device, the only signal was `virsh domstats`, whose block counters stopped moving after the first reads (watched interactively; the figures are not in `runs/manual-1`). Attaching the provider's tested serial form (TCP, telnet protocol, bound to `127.0.0.1`) and reading it with `nc 127.0.0.1 <port>` showed the messages above within a minute.
   It remains an opt-in, break-glass variable, because telnet on loopback is plaintext and open to every local user, and it is an interactive console (the capture shows a login prompt). The provider's tests also cover a file-backed `consoles` source, which records boot output without a listener.
4. **The sysctl baseline was not what it claimed.** The first runs set four `net.ipv4.conf.all.*` keys and checked one kernel key. Checking every key showed `log_martians` at 0 although the file set 1: `ufw` applies `/etc/ufw/sysctl.conf` (`IPT_SYSCTL` in `/etc/default/ufw`) whenever it starts, that file sets `log_martians=0`, and `ufw enable` ran after cloud-init's `sysctl --system`.
   Two other keys never had an effect: the kernel uses "the max value from conf/{all,interface}/rp_filter", and Ubuntu sets each interface's to 2; and `send_redirects` stays on "if at least one of conf/{all,interface}/send_redirects is set to TRUE" (the kernel's `ip-sysctl` documentation). The module now sets only `kernel.kptr_restrict` and `kernel.dmesg_restrict`, and leaves network keys to Ubuntu and `ufw`. Give each setting one owner, and verify effective values rather than files.
5. **The seed ISO is a temp file that Terraform's state depends on.** `libvirt_cloudinit_disk` (`internal/provider/cloudinit_disk_resource.go`) writes the ISO under `os.TempDir()`, and its `Read` removes the resource from state when the file is gone.
   Observed (§9.15): with the seed directory moved aside, `make drift` planned every server's seed again, which would replace the seed volumes and restart every domain.
   The Makefile therefore runs Terraform with `TMPDIR` set to `SEED_DIR` (default `~/.local/state/juniper-fleet/<env>`), and every plan must reach the ISO paths recorded in state: plan and apply on that host, as the account that owns `SEED_DIR`. `Read` stats the stored path, so another account's plan fails with `Failed to Stat ISO` when it cannot enter that account's home (Ubuntu's default home mode is 0750), and a runner that starts each job on a fresh filesystem plans every seed again.
6. **`TMPDIR` must be short.** With a `TMPDIR` of about 140 characters, every provider failed its handshake ("Failed to read any lines from plugin's stdout"): Terraform's plugins create Unix sockets in `TMPDIR`, and on Linux a socket path is limited to 108 bytes (`unix(7)`). Observed in run `20261205T114710Z`, in `make check`; keep `TMPDIR` (which `check`, `policy` and `inventory` use) and `SEED_DIR` (which `init`, `plan`, `apply`, `drift` and `destroy` use instead) well under 90 characters.

Two more observations. Changing a running domain's machine type was planned as an **update in place**, and the live XML changed with it, so the guest restarted. Correcting its `autostart` flag, a setting outside the guest, was also an in-place update; it took 32 s and moved the guest's boot time (§9.15).
The provider's source agrees: unless only `running` changes, `Update` stops the domain, undefines it, defines the new XML and starts it, and the stop is an ACPI shutdown forced off after 30 s (`domainUpdateOptionsFromUpdate`: `ShutdownTimeout` 30 s, `ForceOnTimeout`).
Every observed update took 32-33 s, which matches that timeout, so the restart was probably a hard power-off (**VERIFY** in the guest's journal). With this provider version, plan for every `libvirt_domain` update to reboot the server, possibly uncleanly; `update = { shutdown = { timeout = <seconds> } }` lengthens the wait. "In-place" does not mean "no downtime".

### 9.8 Environment `onprem`

<!-- example-file: juniper-fleet/envs/onprem/backend.tf -->
```hcl
terraform {
  # State lives in PostgreSQL, one schema per environment. The connection string is read
  # from PG_CONN_STR by every command that opens the backend (init, plan, apply, state), so
  # no credential is written here or to Git.
  backend "pg" {
    schema_name = "juniper_fleet_onprem"
  }
}
```

<!-- example-file: juniper-fleet/envs/onprem/terraform.tf -->
```hcl
terraform {
  required_version = "~> 1.17.0"

  required_providers {
    libvirt = {
      source = "dmacvicar/libvirt"
      # Exact: the version this environment was tested with. The committed lock file pins its hashes.
      version = "0.9.9"
    }
  }
}
```

<!-- example-file: juniper-fleet/envs/onprem/providers.tf -->
```hcl
provider "libvirt" {
  uri = var.libvirt_uri
}
```

<!-- example-file: juniper-fleet/envs/onprem/variables.tf -->
```hcl
variable "base_image_path" {
  description = "Local path of the Ubuntu 26.04 cloud image, downloaded and verified beforehand."
  type        = string
}

variable "base_image_sha256" {
  description = "SHA-256 of the verified image, from Ubuntu's signed SHA256SUMS. A plan fails if the file does not match."
  type        = string

  validation {
    condition     = can(regex("^[0-9a-f]{64}$", var.base_image_sha256))
    error_message = "base_image_sha256 must be 64 lowercase hexadecimal characters."
  }
}

variable "lab_cidr" {
  description = "IPv4 /24 of the fleet's libvirt NAT network. No host route or other network may use it."
  type        = string
  default     = "10.217.74.0/24"

  validation {
    condition     = can(cidrnetmask(var.lab_cidr)) && endswith(var.lab_cidr, "/24")
    error_message = "lab_cidr must be an IPv4 /24 in CIDR form."
  }
}

variable "libvirt_uri" {
  description = "libvirt connection URI: qemu:///system for this host's system daemon, qemu+ssh://<user>@<host>/system for a remote KVM host."
  type        = string
  default     = "qemu:///system"
}

variable "machine_type" {
  description = "QEMU machine type for every server. \"pc\" (i440fx) because on the primer's host q35 guests could not reach their virtio disks (primer section 9.7); try \"q35\" on yours."
  type        = string
  default     = "pc"
}

variable "name_prefix" {
  description = "Prefix of every libvirt object and hostname, so the fleet never collides with other VMs, pools or networks."
  type        = string
  default     = "jf"

  validation {
    condition     = can(regex("^[a-z][a-z0-9]{1,7}$", var.name_prefix))
    error_message = "name_prefix must be 2-8 lowercase letters or digits, starting with a letter."
  }
}

variable "pool_path" {
  description = "Directory of the fleet's own storage pool. libvirt creates it on apply and deletes it on destroy."
  type        = string
  default     = "/var/lib/libvirt/images/juniper-fleet"
}

variable "servers" {
  description = "The fleet: server key => role, address and size. The hostname is <name_prefix>-<key>."
  type = map(object({
    role       = string
    host_index = number
    vcpu       = optional(number, 1)
    memory_mib = optional(number, 1024)
    disk_gib   = optional(number, 10)
  }))

  validation {
    condition     = length(distinct([for server in values(var.servers) : server.host_index])) == length(var.servers)
    error_message = "Every server needs a distinct host_index."
  }

  validation {
    condition     = alltrue([for server in values(var.servers) : server.host_index >= 10 && server.host_index <= 250])
    error_message = "host_index must be 10-250: .1 is the gateway and .2-.9 stay free."
  }
}

variable "ssh_authorized_keys" {
  description = "Public keys installed for the admin user on every server."
  type        = list(string)
}
```

<!-- example-file: juniper-fleet/envs/onprem/locals.tf -->
```hcl
locals {
  admin_user    = "ops"
  gateway       = cidrhost(var.lab_cidr, 1)
  prefix_length = tonumber(split("/", var.lab_cidr)[1])

  servers = {
    for key, server in var.servers : key => merge(server, {
      hostname = "${var.name_prefix}-${key}"
      address  = cidrhost(var.lab_cidr, server.host_index)
    })
  }
}
```

<!-- example-file: juniper-fleet/envs/onprem/main.tf -->
```hcl
resource "libvirt_pool" "fleet" {
  name   = "${var.name_prefix}-pool"
  type   = "dir"
  target = { path = var.pool_path }

  create  = { build = true, start = true, autostart = true }
  destroy = { delete = true }
}

resource "libvirt_network" "fleet" {
  name      = "${var.name_prefix}-net"
  autostart = true
  forward   = { mode = "nat" }
  ips       = [{ address = local.gateway, prefix = local.prefix_length }]
  dns       = { enable = "yes" }
}

resource "libvirt_volume" "base" {
  name   = "${var.name_prefix}-ubuntu-26.04-base.qcow2"
  pool   = libvirt_pool.fleet.name
  target = { format = { type = "qcow2" } }
  create = { content = { url = var.base_image_path } }

  lifecycle {
    precondition {
      condition     = filesha256(var.base_image_path) == var.base_image_sha256
      error_message = "The file at base_image_path does not match base_image_sha256. Download and verify the image again."
    }
  }
}

module "cloud_init" {
  source   = "../../modules/cloud-init"
  for_each = local.servers

  admin_user          = local.admin_user
  hostname            = each.value.hostname
  role                = each.value.role
  ssh_authorized_keys = var.ssh_authorized_keys
  static_ipv4 = {
    address     = "${each.value.address}/${local.prefix_length}"
    gateway     = local.gateway
    nameservers = [local.gateway]
  }
}

module "server" {
  source   = "../../modules/server-libvirt"
  for_each = local.servers

  base_volume_path = libvirt_volume.base.path
  disk_gib         = each.value.disk_gib
  machine_type     = var.machine_type
  memory_mib       = each.value.memory_mib
  name             = each.value.hostname
  network_config   = module.cloud_init[each.key].network_config
  network_name     = libvirt_network.fleet.name
  pool             = libvirt_pool.fleet.name
  user_data        = module.cloud_init[each.key].user_data
  vcpu             = each.value.vcpu
}
```

<!-- example-file: juniper-fleet/envs/onprem/outputs.tf -->
```hcl
output "ansible_inventory" {
  description = "Ansible YAML inventory of the fleet: terraform output -raw ansible_inventory > inventory.yaml"
  value = yamlencode({
    all = {
      vars = { ansible_user = local.admin_user }
      children = {
        for role in sort(distinct([for server in values(local.servers) : server.role])) : role => {
          hosts = {
            for key, server in local.servers : server.hostname => {
              ansible_host = server.address
              tcp_ports    = module.cloud_init[key].tcp_ports
            } if server.role == role
          }
        }
      }
    }
  })
}

output "servers" {
  description = "Hostname, address and role of every server, keyed like var.servers."
  value       = { for key, server in local.servers : key => { hostname = server.hostname, address = server.address, role = server.role } }
}
```

<!-- example-file: juniper-fleet/envs/onprem/lab.tfvars.example -->
```hcl
# Copy to lab.tfvars (gitignored), fill in the placeholders, and pass it with -var-file=lab.tfvars.
base_image_path     = "<absolute path>/ubuntu-26.04-server-cloudimg-amd64.img" # absolute: -chdir moves relative paths
base_image_sha256   = "<the 64 hexadecimal characters that start the image's line in the signed SHA256SUMS>"
ssh_authorized_keys = ["<contents of the admin key's .pub file>"]

servers = {
  data-01    = { role = "data", host_index = 11 }
  compute-01 = { role = "compute", host_index = 21, vcpu = 2, memory_mib = 2048 }
}
```

The committed lock file pins the provider's version and hashes for Linux and macOS (`terraform providers lock -platform=linux_amd64 -platform=darwin_arm64`); `make init` refuses to change it (`-lockfile=readonly`).

<!-- example-file: juniper-fleet/envs/onprem/.terraform.lock.hcl -->
```hcl
# This file is maintained automatically by "terraform init".
# Manual edits may be lost in future updates.

provider "registry.terraform.io/dmacvicar/libvirt" {
  version     = "0.9.9"
  constraints = ">= 0.9.9, 0.9.9"
  hashes = [
    "h1:7OnusfYRvY44/PJoAiCuu4t3KzFRESaetRvUGYBlT30=",
    "h1:ljmMoTuHWXJGf28PY5E0fX9BDQWNZfs8zX+xY80YBok=",
    "zh:130c9df49bf2f69deb2af1ebbd25deb09b4ebda1022fcda980c197ffda800c1d",
    "zh:38216229290a3450d53a8a2799175fd8de5c26581913e20c8848b75890343ea3",
    "zh:45ad900f9c1866e24643b03ec4b0b716e012bd25d0c92bb4d0d47ca7531abec8",
    "zh:6e77ca4b5fad91c30b7123fd1b40024dabf188e33509ed219904f7ff84c8fb1b",
    "zh:70a9d5af99a60179c7d38032662f443c3d2ad8bddab11d535c545c5c44273b2d",
    "zh:7de6b5272a89710f2490d3e7fdf7c495f7acaddfb127df8ebd86ef9a70508e3a",
    "zh:8932f2eb1013b84f01008d59bb8a16b982ac9ac72f7de41a0f88b7fe41c352df",
    "zh:8b6044884696c671610dfe752bec5507131f21757e848872d8624cfba7e9f6d6",
    "zh:d891ec2c1a0ae55d44b158c7e629316caf02ab8a5c4018523865fdc2ae3299a3",
    "zh:dd9bc604e2ac389da3bae463a3da2a1e06915b7952892c274ea0b54f2eb41300",
    "zh:e18ca294c7ca2d35aa866d37c64d01f62bda2b2c261d8280dba0ab272517e47f",
    "zh:ef96bb292d6df57c4975f9d94c09a2efd7d6aed470a0f23f1c56b69dc1ec0b14",
    "zh:f7337de4d59dc06d578ab3393506fedfdc962b01cc24c78a3ff46b1311e5fdb7",
  ]
}
```

Design notes:

- The pool's `create`/`destroy` blocks are provider lifecycle controls, not XML. They create the directory and delete it again on destroy; the provider's mapping guide calls them experimental.
- The `filesha256` precondition reads the 846 MB image on every plan; plans took 2.5-16.0 s in the definitive run, most of them under 6 s (§9.14). It stops a swapped or corrupted image before it becomes every server's disk.
- `ansible_inventory` is an output, not a `local_file` resource: a file on the planning machine is not infrastructure, and in CI it would not exist on the apply runner.
- Run the state database with its password in a file mounted as `POSTGRES_PASSWORD_FILE`, never an `-e` variable, so it never shows in `docker inspect`. Bind it to `127.0.0.1`. Use `sslmode=verify-full` for any database reached over a network.

### 9.9 Module `server-aws` and environment `aws`

Same roles, same cloud-config, a different adapter. Validated with `terraform validate` and tested with mocks; **never applied** (no AWS account was used). The SSM path follows Canonical's documented template `/aws/service/canonical/ubuntu/{product}/{release}/stable/{serial}/{arch}/hvm/{vol}/ami-id`, which lists `26.04` and `ebs-gp3` as values. That this exact parameter exists was not checked against AWS (**VERIFY** with `aws ssm get-parameters --names <path>`).

<!-- example-file: juniper-fleet/modules/server-aws/terraform.tf -->
```hcl
terraform {
  required_version = ">= 1.17.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = ">= 6.75.0"
    }
  }
}
```

<!-- example-file: juniper-fleet/modules/server-aws/variables.tf -->
```hcl
variable "admin_cidr" {
  description = "IPv4 CIDR allowed to reach SSH (port 22): an admin network, /16 or narrower."
  type        = string

  validation {
    condition     = can(cidrnetmask(var.admin_cidr)) && !strcontains(var.admin_cidr, ":") && try(tonumber(split("/", var.admin_cidr)[1]) >= 16, false)
    error_message = "admin_cidr must be an IPv4 CIDR of /16 or narrower (never 0.0.0.0/0)."
  }
}

variable "ami_id" {
  description = "AMI to boot (an x86_64 Ubuntu image)."
  type        = string
}

variable "disk_gib" {
  description = "Root volume size in GiB (gp3, encrypted)."
  type        = number
  default     = 20
}

variable "instance_type" {
  description = "EC2 instance type. It must support x86_64, the AMI's architecture."
  type        = string
  default     = "t3.small"
}

variable "name" {
  description = "Server name: the Name tag and the security group's name prefix."
  type        = string
}

variable "service_cidr" {
  description = "IPv4 CIDR allowed to reach the role's service ports (normally the VPC)."
  type        = string
}

variable "subnet_id" {
  description = "Subnet to launch into."
  type        = string
}

variable "tcp_ports" {
  description = "Service ports to open to service_cidr (from modules/cloud-init)."
  type        = list(number)
}

variable "user_data" {
  description = "Cloud-config user-data (from modules/cloud-init)."
  type        = string
}

variable "vpc_id" {
  description = "VPC of the subnet."
  type        = string
}
```

<!-- example-file: juniper-fleet/modules/server-aws/main.tf -->
```hcl
data "aws_ec2_instance_type" "this" {
  instance_type = var.instance_type
}

resource "aws_security_group" "this" {
  name_prefix = "${var.name}-"
  description = "Juniper fleet server ${var.name}"
  vpc_id      = var.vpc_id

  lifecycle {
    create_before_destroy = true
  }
}

resource "aws_vpc_security_group_ingress_rule" "ssh" {
  security_group_id = aws_security_group.this.id
  description       = "SSH from the admin network"
  cidr_ipv4         = var.admin_cidr
  ip_protocol       = "tcp"
  from_port         = 22
  to_port           = 22
}

resource "aws_vpc_security_group_ingress_rule" "service" {
  for_each = toset([for port in var.tcp_ports : tostring(port)])

  security_group_id = aws_security_group.this.id
  description       = "Juniper service port ${each.value}"
  cidr_ipv4         = var.service_cidr
  ip_protocol       = "tcp"
  from_port         = tonumber(each.value)
  to_port           = tonumber(each.value)
}

resource "aws_vpc_security_group_egress_rule" "all" {
  security_group_id = aws_security_group.this.id
  description       = "All outbound (package mirrors, container registries)"
  cidr_ipv4         = "0.0.0.0/0"
  ip_protocol       = "-1"
}

resource "aws_instance" "this" {
  ami                    = var.ami_id
  instance_type          = var.instance_type
  subnet_id              = var.subnet_id
  vpc_security_group_ids = [aws_security_group.this.id]

  # cloud-init applies user data once per instance: a change must build a new instance.
  user_data                   = var.user_data
  user_data_replace_on_change = true

  metadata_options {
    http_endpoint               = "enabled"
    http_tokens                 = "required"
    http_put_response_hop_limit = 1
  }

  root_block_device {
    volume_type = "gp3"
    volume_size = var.disk_gib
    encrypted   = true
  }

  tags = {
    Name = var.name
  }

  lifecycle {
    # The caller may pass a "latest" AMI. Pin the one each instance was built from, and roll a
    # new image out deliberately, through the policy gate: make plan with
    # REPLACE='module.server["<key>"].aws_instance.this', then make apply (primer section 9.9).
    ignore_changes = [ami]

    precondition {
      condition     = contains(data.aws_ec2_instance_type.this.supported_architectures, "x86_64")
      error_message = "Instance type ${var.instance_type} does not support x86_64, the architecture of the Ubuntu amd64 AMI."
    }
  }
}
```

<!-- example-file: juniper-fleet/modules/server-aws/outputs.tf -->
```hcl
output "instance_id" {
  description = "EC2 instance ID."
  value       = aws_instance.this.id
}

output "private_ip" {
  description = "Private IPv4 address."
  value       = aws_instance.this.private_ip
}

output "public_ip" {
  description = "Public IPv4 address, if the subnet assigns one."
  value       = aws_instance.this.public_ip
}
```

<!-- example-file: juniper-fleet/modules/server-aws/tests/server_aws.tftest.hcl -->
```hcl
mock_provider "aws" {
  mock_data "aws_ec2_instance_type" {
    defaults = {
      supported_architectures = ["x86_64", "i386"]
    }
  }
}

variables {
  admin_cidr   = "198.51.100.0/24"
  ami_id       = "ami-0123456789abcdef0"
  name         = "jf-data-01"
  service_cidr = "10.60.0.0/16"
  subnet_id    = "subnet-0123456789abcdef0"
  tcp_ports    = [8100]
  user_data    = "#cloud-config\n{}\n"
  vpc_id       = "vpc-0123456789abcdef0"
}

run "instance_is_hardened" {
  command = apply

  assert {
    condition     = aws_instance.this.metadata_options[0].http_tokens == "required"
    error_message = "IMDSv2 must be required."
  }
  assert {
    condition     = aws_instance.this.root_block_device[0].encrypted && aws_instance.this.root_block_device[0].volume_type == "gp3"
    error_message = "The root volume must be encrypted gp3."
  }
  assert {
    condition     = aws_instance.this.user_data_replace_on_change
    error_message = "A user-data change must replace the instance."
  }
  assert {
    condition     = aws_vpc_security_group_ingress_rule.ssh.cidr_ipv4 == "198.51.100.0/24" && length(aws_vpc_security_group_ingress_rule.service) == 1
    error_message = "SSH comes only from admin_cidr, and the data role opens one service port."
  }
}

run "rejects_ssh_from_the_internet" {
  command = plan

  variables {
    admin_cidr = "0.0.0.0/0"
  }

  expect_failures = [var.admin_cidr]
}

run "rejects_a_too_wide_admin_network" {
  command = plan

  variables {
    admin_cidr = "10.60.0.0/15"
  }

  expect_failures = [var.admin_cidr]
}

run "accepts_a_slash_16_admin_network" {
  command = plan

  variables {
    admin_cidr = "10.60.0.0/16"
  }
}

run "rejects_an_ipv6_admin_network" {
  command = plan

  variables {
    admin_cidr = "::ffff:0.0.0.0/96"
  }

  expect_failures = [var.admin_cidr]
}

run "rejects_an_arm_only_instance_type" {
  command = plan

  override_data {
    target = data.aws_ec2_instance_type.this
    values = {
      supported_architectures = ["arm64"]
    }
  }

  variables {
    instance_type = "t4g.small"
  }

  expect_failures = [aws_instance.this]
}
```

<!-- example-file: juniper-fleet/envs/aws/backend.tf -->
```hcl
terraform {
  # A partial configuration: bucket, key and region come from `terraform init -backend-config=backend.hcl`,
  # so one configuration serves every account. S3-native locking (use_lockfile) needs no DynamoDB table.
  backend "s3" {
    use_lockfile = true
    encrypt      = true
  }
}
```

<!-- example-file: juniper-fleet/envs/aws/terraform.tf -->
```hcl
terraform {
  required_version = "~> 1.17.0"

  required_providers {
    aws = {
      source = "hashicorp/aws"
      # Exact: the version this environment was tested with. The committed lock file pins its hashes.
      version = "6.75.0"
    }
  }
}
```

<!-- example-file: juniper-fleet/envs/aws/providers.tf -->
```hcl
provider "aws" {
  region = var.region

  default_tags {
    tags = {
      Project     = "juniper"
      Environment = var.environment
      ManagedBy   = "terraform"
    }
  }
}
```

<!-- example-file: juniper-fleet/envs/aws/variables.tf -->
```hcl
variable "admin_cidr" {
  description = "IPv4 CIDR allowed to reach SSH on every server."
  type        = string
}

variable "environment" {
  description = "Environment name, used in tags and names."
  type        = string
  default     = "lab"
}

variable "name_prefix" {
  description = "Prefix of every hostname. The hostname is <name_prefix>-<key>."
  type        = string
  default     = "jf"
}

variable "region" {
  description = "AWS region."
  type        = string
}

variable "servers" {
  description = "The fleet: server key => role and size. Same keys and roles as the on-prem environment."
  type = map(object({
    role          = string
    instance_type = optional(string, "t3.small")
    disk_gib      = optional(number, 20)
  }))
}

variable "ssh_authorized_keys" {
  description = "Public keys installed for the admin user on every server."
  type        = list(string)
}

variable "ubuntu_release" {
  description = "Ubuntu release whose current Canonical AMI is looked up in SSM."
  type        = string
  default     = "26.04"
}

variable "vpc_cidr" {
  description = "IPv4 CIDR of the fleet's VPC."
  type        = string
  default     = "10.60.0.0/16"
}
```

<!-- example-file: juniper-fleet/envs/aws/main.tf -->
```hcl
data "aws_availability_zones" "available" {
  state = "available"
}

# Canonical publishes the current AMI ID of each release in public SSM parameters.
data "aws_ssm_parameter" "ubuntu_ami" {
  name = "/aws/service/canonical/ubuntu/server/${var.ubuntu_release}/stable/current/amd64/hvm/ebs-gp3/ami-id"
}

resource "aws_vpc" "fleet" {
  cidr_block           = var.vpc_cidr
  enable_dns_support   = true
  enable_dns_hostnames = true

  tags = { Name = "${var.name_prefix}-${var.environment}" }
}

resource "aws_internet_gateway" "fleet" {
  vpc_id = aws_vpc.fleet.id
}

resource "aws_subnet" "public" {
  vpc_id                  = aws_vpc.fleet.id
  cidr_block              = cidrsubnet(var.vpc_cidr, 8, 1)
  availability_zone       = data.aws_availability_zones.available.names[0]
  map_public_ip_on_launch = true

  tags = { Name = "${var.name_prefix}-${var.environment}-public" }
}

resource "aws_route_table" "public" {
  vpc_id = aws_vpc.fleet.id

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.fleet.id
  }
}

resource "aws_route_table_association" "public" {
  subnet_id      = aws_subnet.public.id
  route_table_id = aws_route_table.public.id
}

module "cloud_init" {
  source   = "../../modules/cloud-init"
  for_each = var.servers

  hostname            = "${var.name_prefix}-${each.key}"
  role                = each.value.role
  ssh_authorized_keys = var.ssh_authorized_keys
}

module "server" {
  source   = "../../modules/server-aws"
  for_each = var.servers

  admin_cidr    = var.admin_cidr
  ami_id        = data.aws_ssm_parameter.ubuntu_ami.insecure_value
  disk_gib      = each.value.disk_gib
  instance_type = each.value.instance_type
  name          = "${var.name_prefix}-${each.key}"
  service_cidr  = var.vpc_cidr
  subnet_id     = aws_subnet.public.id
  tcp_ports     = module.cloud_init[each.key].tcp_ports
  user_data     = module.cloud_init[each.key].user_data
  vpc_id        = aws_vpc.fleet.id
}
```

<!-- example-file: juniper-fleet/envs/aws/outputs.tf -->
```hcl
output "servers" {
  description = "Instance ID, addresses and role of every server, keyed like var.servers."
  value = {
    for key, server in module.server : key => {
      instance_id = server.instance_id
      private_ip  = server.private_ip
      public_ip   = server.public_ip
      role        = var.servers[key].role
    }
  }
}
```

<!-- example-file: juniper-fleet/envs/aws/tests/aws_env.tftest.hcl -->
```hcl
mock_provider "aws" {
  mock_data "aws_availability_zones" {
    defaults = {
      names = ["eu-west-1a", "eu-west-1b", "eu-west-1c"]
    }
  }
  mock_data "aws_ssm_parameter" {
    defaults = {
      insecure_value = "ami-0123456789abcdef0"
    }
  }
  mock_data "aws_ec2_instance_type" {
    defaults = {
      supported_architectures = ["x86_64"]
    }
  }
}

variables {
  admin_cidr          = "198.51.100.0/24"
  region              = "eu-west-1"
  ssh_authorized_keys = ["ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIPlanOnlyTestKeyNotARealKey00000000000000000 test"]
  servers = {
    data-01    = { role = "data" }
    compute-01 = { role = "compute", instance_type = "t3.medium" }
  }
}

run "fleet_plans_from_the_shared_modules" {
  command = apply

  assert {
    condition     = length(output.servers) == 2 && output.servers["compute-01"].role == "compute"
    error_message = "One server per entry in var.servers."
  }
  assert {
    condition     = aws_subnet.public.cidr_block == "10.60.1.0/24"
    error_message = "The public subnet is the VPC's second /24."
  }
}
```

<!-- example-file: juniper-fleet/envs/aws/backend.hcl.example -->
```hcl
# Copy to backend.hcl (gitignored): terraform init -backend-config=backend.hcl
bucket = "<state-bucket>"
key    = "juniper-fleet/aws/terraform.tfstate"
region = "<region>"
```

<!-- example-file: juniper-fleet/envs/aws/.terraform.lock.hcl -->
```hcl
# This file is maintained automatically by "terraform init".
# Manual edits may be lost in future updates.

provider "registry.terraform.io/hashicorp/aws" {
  version     = "6.75.0"
  constraints = ">= 6.75.0, 6.75.0"
  hashes = [
    "h1:/FPftqWq3R9DtdAAJ4i5E9xT6H8i1VIrvueU4alm0EY=",
    "h1:Pe5Gi5kqiPJT+iyswyufgK/KgH6GMYw4avtaEwERMwU=",
    "zh:116da9e475b3ea531f3bece1554acd8cd0ef3818df67101306be80873d835d7e",
    "zh:1225d42b18586a681f8d87f0c2e5ec20c3af2c2baf6be0460ad8a01dab333563",
    "zh:197b01e9da2f81f324edbd646af4dbeae870979922c5c17cd3fc97df49874992",
    "zh:23fccde16dbcb673c73e71cae690772e81b7a34ec89a2e427366538ec6393ccf",
    "zh:293b633822e6340a9b2678d9961f403cd3600351632c9fe6f39d19bc81fc38a2",
    "zh:2f54b992518910b8962500bcd4196b6a9f256783d91d195502ce70b9ae6ced0f",
    "zh:482a3f31e881b31b4190b767a21b06e8293c8fe2708b282fff85cf2f33e14d50",
    "zh:6b59582cebdf72fbd59bb5d857c2e6c9e1621d3e6aac0ebd74ec86616de80c6a",
    "zh:7100089740b0a539a15965ebc8d842015f8b0f6de07ed189c4ca3b072e2704c7",
    "zh:750df1446e107e98e55800122664e3a717f6201acd37412dc1277d5740c14e3b",
    "zh:7d7ba6023139038127d26b8d3b89073875680574f27c1d7fac8420d2fc852838",
    "zh:8e221634ea257cef779d7d940f53dc1b28f48f1c9acda50e3e239221be4c723c",
    "zh:928abd221fddebbe04b4a0f7ac65649b67cd56c4a4a49f941aa79103612f53a1",
    "zh:9b12af85486a96aedd8d7984b0ff811a4b42e3d88dad1a3fb4c0b580d04fa425",
    "zh:cadfef0807b9c6aa9705ce3c1a6a9bd1e65ec914b6fca0caab2e9d938ce85378",
    "zh:fc6a2e8046c8a9abdd215f34be3cb6269d9d6d0996d9783fd6b9ac185303a96b",
  ]
}
```

Design notes:

- `insecure_value`, not `value`: the SSM parameter's `value` is marked sensitive in the provider schema, which would hide the AMI ID in every plan. An AMI ID is not a secret.
- **The AMI floats.** `stable/current` changes whenever Canonical publishes an image, and a changed `ami` forces replacement of an `aws_instance` (`ForceNew` in the provider's source). Without a guard, the first plan after each new image would replace every server, and `drift-aws` would report drift that is really a new input.
  The module therefore ignores later changes to `ami` (`lifecycle.ignore_changes`), and a new image is rolled out deliberately, one server at a time, through the policy gate: `make plan ENV=aws REPLACE='module.server["<key>"].aws_instance.this'`, then `make apply ENV=aws`. A bare `terraform apply -replace` would skip Conftest, which R5 says every applied plan passes.
  In CI, run the workflow (§9.13) on `main` with its `replace` input set to that address: `plan-aws` plans it through the policy gate, and `apply-aws` applies that plan behind any `aws-production` reviewers (§9.13), who read the plan in `plan-aws`'s log first. From a workstation, with credentials that can apply, read the plan before `make apply`: a local value that differs from the repository's (one more SSH key) changes every server's user data, which replaces every server, and the gate passes that too.
  Pinning the AMI ID in a variable and bumping it in a reviewed pull request is the stricter alternative, but only without `ignore_changes = [ami]` in the module: with it, a bumped ID plans no change at all, and every server keeps its old image.
- `aws_vpc_security_group_ingress_rule` (one resource per rule) instead of inline `ingress` blocks: each rule has its own address, so adding a port never rewrites the others. The policy gate (§9.10) refuses inline `ingress` and `aws_security_group_rule`, which its SSH rule does not check.
- This is a minimal public-subnet design. For production, use private subnets with NAT or VPC endpoints, no public IPs, and SSM Session Manager instead of SSH. That changes the adapter's interface: `admin_cidr` is required and the SSH rule unconditional today, and Session Manager needs instance permissions (an instance profile, which the adapter cannot attach yet, or AWS's account-level Default Host Management Configuration).
- `terraform validate` (1.17.3) accepted the partial `s3` block after `init -backend=false` (observed).

### 9.10 Policies

<!-- markdownlint-disable MD010 -->
<!-- example-file: juniper-fleet/policy/conftest/plan.rego -->
```rego
# Policies over `terraform show -json <planfile>` output (Rego v1 syntax, OPA 1.x / Conftest).
package main

# Resource changes that create or update something: their planned values are in change.after.
planned contains rc if {
	some rc in input.resource_changes
	some action in rc.change.actions
	action in {"create", "update"}
}

# The IMDSv2 and encryption checks are positive helpers denied with `not`, so a missing or
# unknown attribute counts as a violation instead of silently passing. The SSH rule denies an
# unknown source, port or protocol explicitly, for the same reason.
imdsv2_required(rc) if rc.change.after.metadata_options[0].http_tokens == "required"

root_volume_encrypted(rc) if rc.change.after.root_block_device[0].encrypted == true

deny contains msg if {
	some rc in planned
	rc.type == "aws_instance"
	not imdsv2_required(rc)
	msg := sprintf("%s: IMDSv2 must be required (metadata_options.http_tokens = \"required\")", [rc.address])
}

deny contains msg if {
	some rc in planned
	rc.type == "aws_instance"
	not root_volume_encrypted(rc)
	msg := sprintf("%s: the root volume must be encrypted", [rc.address])
}

# A rule covers SSH when its port range includes 22, or it allows every protocol ("-1" or "all",
# no ports). A protocol or port unknown until apply counts as covering SSH: fail closed.
covers_ssh(rc) if lower(rc.change.after.ip_protocol) in {"-1", "all"}

covers_ssh(rc) if {
	rc.change.after.from_port <= 22
	rc.change.after.to_port >= 22
}

covers_ssh(rc) if {
	some attr in ["ip_protocol", "from_port", "to_port"]
	rc.change.after_unknown[attr] == true
}

# A source is too wide when it is broader than a /16 (IPv4) or a /48 (IPv6): 0.0.0.0/0, ::/0 and
# 0.0.0.0/1 all are.
too_wide(cidr) if {
	parts := split(cidr, "/")
	contains(parts[0], ".")
	to_number(parts[1]) < 16
}

too_wide(cidr) if {
	parts := split(cidr, "/")
	contains(parts[0], ":")
	to_number(parts[1]) < 48
}

# The provider accepts an IPv4-mapped prefix in cidr_ipv4 and reads it as Go does: ::ffff:0.0.0.0/96
# and ::ffff:0:0/96 are 0.0.0.0/0. net.cidr_merge returns that canonical form.
too_wide(cidr) if {
	contains(cidr, ":")
	some canonical in net.cidr_merge([cidr])
	parts := split(canonical, "/")
	not contains(parts[0], ":")
	to_number(parts[1]) < 16
}

# One answer per rule, checked in this order: OPA refuses a function that returns two values for
# one input (eval_conflict_error), as a known source beside one unknown until apply would.
ssh_source_problem(rc) := "is unknown until apply" if {
	some attr in ["cidr_ipv4", "cidr_ipv6", "prefix_list_id"]
	rc.change.after_unknown[attr] == true
} else := "is a prefix list, whose entries the plan does not show" if {
	rc.change.after.prefix_list_id != null
} else := "is wider than /16 (IPv4) or /48 (IPv6)" if {
	some attr in ["cidr_ipv4", "cidr_ipv6"]
	too_wide(rc.change.after[attr])
}

deny contains msg if {
	some rc in planned
	rc.type == "aws_vpc_security_group_ingress_rule"
	covers_ssh(rc)
	problem := ssh_source_problem(rc)
	msg := sprintf("%s: the source of an SSH rule %s", [rc.address, problem])
}

# Inline ingress blocks and aws_security_group_rule would escape the rule above, so require the
# per-rule resources. An inline list unknown until apply (a dynamic block) still passes, and so
# does an update that leaves the list as it was: the provider reads every rule of the group into
# `ingress`, the per-rule resources' own included.
deny contains msg if {
	some rc in planned
	rc.type == "aws_security_group_rule"
	msg := sprintf("%s: write rules as aws_vpc_security_group_ingress_rule or _egress_rule, which this policy checks", [rc.address])
}

deny contains msg if {
	some rc in planned
	rc.type in {"aws_security_group", "aws_default_security_group"}
	count(rc.change.after.ingress) > 0
	rc.change.after.ingress != object.get(rc.change, ["before", "ingress"], null)
	msg := sprintf("%s: write inline ingress as aws_vpc_security_group_ingress_rule, which this policy checks", [rc.address])
}

deny contains msg if {
	some rc in planned
	rc.type == "libvirt_domain"
	graphics := rc.change.after.devices.graphics
	is_array(graphics)
	count(graphics) > 0
	msg := sprintf("%s: servers must not expose a graphical console", [rc.address])
}

# The network, the storage pool and the VPC hold everything else: removing one is a teardown,
# which must be run deliberately and never ride along in a routine change.
protected_types := {"libvirt_pool", "libvirt_network", "aws_vpc"}

deny contains msg if {
	some rc in input.resource_changes
	rc.type in protected_types
	"delete" in rc.change.actions
	msg := sprintf("%s: this plan deletes a protected %s", [rc.address, rc.type])
}
```
<!-- markdownlint-enable MD010 -->

<!-- markdownlint-disable MD010 -->
<!-- example-file: juniper-fleet/policy/conftest/plan_test.rego -->
```rego
package main

instance(after) := {"resource_changes": [{
	"address": "aws_instance.x",
	"type": "aws_instance",
	"change": {"actions": ["create"], "after": after},
}]}

good_instance := {"metadata_options": [{"http_tokens": "required"}], "root_block_device": [{"encrypted": true}]}

ingress(after) := {"resource_changes": [{
	"address": "aws_vpc_security_group_ingress_rule.r",
	"type": "aws_vpc_security_group_ingress_rule",
	"change": {"actions": ["create"], "after": after, "after_unknown": {}},
}]}

test_hardened_instance_passes if {
	count(deny) == 0 with input as instance(good_instance)
}

test_imdsv1_is_denied if {
	some msg in deny with input as instance(object.union(good_instance, {"metadata_options": [{"http_tokens": "optional"}]}))
	contains(msg, "IMDSv2")
}

test_missing_metadata_options_is_denied if {
	some msg in deny with input as instance({"root_block_device": [{"encrypted": true}]})
	contains(msg, "IMDSv2")
}

test_unencrypted_root_is_denied if {
	some msg in deny with input as instance(object.union(good_instance, {"root_block_device": [{"encrypted": false}]}))
	contains(msg, "encrypted")
}

test_world_open_ssh_is_denied if {
	some msg in deny with input as ingress({"cidr_ipv4": "0.0.0.0/0", "ip_protocol": "tcp", "from_port": 22, "to_port": 22})
	contains(msg, "SSH")
}

test_all_protocols_from_anywhere_is_denied if {
	some msg in deny with input as ingress({"cidr_ipv4": "0.0.0.0/0", "ip_protocol": "-1", "from_port": null, "to_port": null})
	contains(msg, "SSH")
}

test_ipv6_anywhere_is_denied if {
	some msg in deny with input as ingress({"cidr_ipv6": "::/0", "ip_protocol": "tcp", "from_port": 22, "to_port": 22})
	contains(msg, "SSH")
}

test_half_the_internet_is_denied if {
	some msg in deny with input as ingress({"cidr_ipv4": "0.0.0.0/1", "ip_protocol": "tcp", "from_port": 22, "to_port": 22})
	contains(msg, "wider")
}

test_unknown_ssh_source_is_denied if {
	some msg in deny with input as {"resource_changes": [{
		"address": "aws_vpc_security_group_ingress_rule.r",
		"type": "aws_vpc_security_group_ingress_rule",
		"change": {"actions": ["create"], "after": {"ip_protocol": "tcp", "from_port": 22, "to_port": 22}, "after_unknown": {"cidr_ipv4": true}},
	}]}
	contains(msg, "unknown")
}

test_unknown_port_from_anywhere_is_denied if {
	some msg in deny with input as {"resource_changes": [{
		"address": "aws_vpc_security_group_ingress_rule.r",
		"type": "aws_vpc_security_group_ingress_rule",
		"change": {"actions": ["create"], "after": {"cidr_ipv4": "0.0.0.0/0", "ip_protocol": "tcp"}, "after_unknown": {"from_port": true, "to_port": true}},
	}]}
	contains(msg, "SSH")
}

test_ipv4_mapped_ssh_source_is_denied if {
	some msg in deny with input as ingress({"cidr_ipv4": "::ffff:0.0.0.0/96", "ip_protocol": "tcp", "from_port": 22, "to_port": 22})
	contains(msg, "wider")
	some msg2 in deny with input as ingress({"cidr_ipv4": "::ffff:0:0/96", "ip_protocol": "tcp", "from_port": 22, "to_port": 22})
	contains(msg2, "wider")
}

test_admin_and_service_rules_pass if {
	count(deny) == 0 with input as {"resource_changes": [
		{
			"address": "aws_vpc_security_group_ingress_rule.ssh",
			"type": "aws_vpc_security_group_ingress_rule",
			"change": {"actions": ["create"], "after": {"cidr_ipv4": "198.51.100.0/24", "ip_protocol": "tcp", "from_port": 22, "to_port": 22}, "after_unknown": {}},
		},
		{
			"address": "aws_vpc_security_group_ingress_rule.service[\"8100\"]",
			"type": "aws_vpc_security_group_ingress_rule",
			"change": {"actions": ["create"], "after": {"cidr_ipv4": "10.60.0.0/16", "ip_protocol": "tcp", "from_port": 8100, "to_port": 8100}, "after_unknown": {}},
		},
	]}
}

test_wide_source_beside_an_unknown_one_is_denied if {
	some msg in deny with input as {"resource_changes": [{
		"address": "aws_vpc_security_group_ingress_rule.r",
		"type": "aws_vpc_security_group_ingress_rule",
		"change": {"actions": ["create"], "after": {"cidr_ipv4": "0.0.0.0/0", "ip_protocol": "tcp", "from_port": 22, "to_port": 22}, "after_unknown": {"cidr_ipv6": true}},
	}]}
	contains(msg, "unknown")
}

test_prefix_list_ssh_source_is_denied if {
	some msg in deny with input as ingress({"prefix_list_id": "pl-0123456789abcdef0", "ip_protocol": "tcp", "from_port": 22, "to_port": 22})
	contains(msg, "prefix list")
}

test_inline_ingress_is_denied if {
	some msg in deny with input as {"resource_changes": [{
		"address": "aws_security_group.s",
		"type": "aws_security_group",
		"change": {"actions": ["create"], "after": {"ingress": [{"cidr_blocks": ["0.0.0.0/0"], "protocol": "tcp", "from_port": 22, "to_port": 22}]}, "after_unknown": {}},
	}]}
	contains(msg, "inline")
}

test_security_group_update_that_keeps_its_rules_passes if {
	rules := [{"cidr_blocks": ["198.51.100.0/24"], "protocol": "tcp", "from_port": 22, "to_port": 22}]
	count(deny) == 0 with input as {"resource_changes": [{
		"address": "aws_security_group.s",
		"type": "aws_security_group",
		"change": {"actions": ["update"], "before": {"ingress": rules}, "after": {"ingress": rules}, "after_unknown": {}},
	}]}
}

test_domain_with_vnc_is_denied if {
	some msg in deny with input as {"resource_changes": [{
		"address": "libvirt_domain.x",
		"type": "libvirt_domain",
		"change": {"actions": ["create"], "after": {"devices": {"graphics": [{"vnc": {"auto_port": true}}]}}},
	}]}
	contains(msg, "graphical")
}

test_headless_domain_passes if {
	count(deny) == 0 with input as {"resource_changes": [{
		"address": "libvirt_domain.x",
		"type": "libvirt_domain",
		"change": {"actions": ["create"], "after": {"devices": {"graphics": null}}},
	}]}
}

test_deleting_the_network_is_denied if {
	some msg in deny with input as {"resource_changes": [{
		"address": "libvirt_network.fleet",
		"type": "libvirt_network",
		"change": {"actions": ["delete"], "after": null},
	}]}
	contains(msg, "protected")
}
```
<!-- markdownlint-enable MD010 -->

Three of the seven rules (IMDSv2, root-volume encryption, no graphical console) in Terraform policy, kept tested for an HCP Terraform rollout (§4.3). The SSH, security-group-form and protected-deletion rules exist only in Conftest. The semantics differ too: HCP Terraform evaluates a policy whose attributes are unknown at plan time only after the apply, while the two Rego helpers above (IMDSv2, encryption) deny an unknown value before it; the Rego graphics rule does not, and passes an unknown `graphics`:

<!-- example-file: juniper-fleet/policy/tfpolicy/fleet.policy.hcl -->
```hcl
policy {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = ">= 6.75.0, < 7.0.0"
    }
    libvirt = {
      source  = "dmacvicar/libvirt"
      version = ">= 0.9.9, < 0.10.0"
    }
  }
}

resource_policy "aws_instance" "imdsv2_required" {
  enforce {
    condition     = attrs.metadata_options[0].http_tokens == "required"
    error_message = "IMDSv2 must be required (metadata_options.http_tokens = \"required\")."
  }
}

resource_policy "aws_instance" "root_volume_encrypted" {
  enforce {
    condition     = attrs.root_block_device[0].encrypted == true
    error_message = "The root volume must be encrypted."
  }
}

resource_policy "libvirt_domain" "headless" {
  enforce {
    condition     = attrs.devices.graphics == null
    error_message = "Servers must not expose a graphical console."
  }
}
```

<!-- example-file: juniper-fleet/policy/tfpolicy/fleet.policytest.hcl -->
```hcl
policytest {
  targets = ["./fleet.policy.hcl"]
}

resource "aws_instance" "hardened" {
  attrs = {
    metadata_options  = [{ http_tokens = "required" }]
    root_block_device = [{ encrypted = true }]
  }
}

resource "aws_instance" "imdsv1" {
  expect_failure = true
  attrs = {
    metadata_options  = [{ http_tokens = "optional" }]
    root_block_device = [{ encrypted = true }]
  }
}

resource "aws_instance" "unencrypted" {
  expect_failure = true
  attrs = {
    metadata_options  = [{ http_tokens = "required" }]
    root_block_device = [{ encrypted = false }]
  }
}

resource "libvirt_domain" "headless" {
  attrs = {
    devices = { graphics = null }
  }
}

resource "libvirt_domain" "with_vnc" {
  expect_failure = true
  attrs = {
    devices = { graphics = [{ vnc = { auto_port = true } }] }
  }
}
```

### 9.11 Ansible: the in-guest baseline

<!-- example-file: juniper-fleet/ansible/site.yaml -->
```yaml
---
# Keeps two pieces of the in-guest baseline that cloud-init laid down: the firewall and
# automatic upgrades. Terraform does not look inside the guest, so drift there is this
# playbook's job. Content matches cloud-init's exactly, so the two never fight.
- name: Juniper fleet baseline
  hosts: all
  become: true
  gather_facts: false
  tasks:
    # Open SSH and the role's ports first: enabling default-deny without them would lock us out.
    - name: SSH stays allowed
      community.general.ufw:
        rule: allow
        port: "22"
        proto: tcp

    - name: The role's service ports stay allowed
      community.general.ufw:
        rule: allow
        port: "{{ item }}"
        proto: tcp
      loop: "{{ tcp_ports | default([]) }}"

    - name: The firewall is enabled and denies inbound traffic by default
      community.general.ufw:
        state: enabled
        policy: deny
        direction: incoming

    - name: APT is configured to install updates automatically
      ansible.builtin.copy:
        dest: /etc/apt/apt.conf.d/20auto-upgrades
        content: |
          APT::Periodic::Update-Package-Lists "1";
          APT::Periodic::Unattended-Upgrade "1";
        owner: root
        group: root
        mode: "0644"

    - name: The timers that refresh the package lists and run unattended upgrades stay enabled
      ansible.builtin.systemd_service:
        name: "{{ item }}"
        enabled: true
        state: started
      loop: [apt-daily.timer, apt-daily-upgrade.timer]
```

Terraform hands over the inventory as an output (`make inventory`), including each host's service ports; Ansible connects as the admin user that cloud-init created. The playbook covers two parts of the baseline. The firewall: SSH and the role's ports are allowed first, then default-deny is enabled, so a converge after `ufw --force reset` cannot lock SSH out.
Automatic upgrades: the APT settings, `apt-daily.timer`, which refreshes the package lists, and `apt-daily-upgrade.timer`, which runs the upgrades (the `unattended-upgrades` service is only their shutdown helper). It does not manage the `sshd` drop-in, the sysctl file or the admin user. Its file content matches cloud-init's exactly, so the two never fight. Nothing runs it on a schedule: add a timer or a CI job before relying on it.

### 9.12 Automation

<!-- markdownlint-disable MD010 -->
<!-- example-file: juniper-fleet/Makefile -->
```makefile
# Task automation for the juniper-fleet example. Every target is non-interactive, so the
# same targets run on a laptop and in CI. `apply` only ever applies a saved plan file, and
# only after `policy` has passed it.
SHELL := /bin/bash
.SHELLFLAGS := -euo pipefail -c
.DEFAULT_GOAL := check

ENV ?= onprem
TF ?= terraform
DIR := envs/$(ENV)
# -chdir makes relative paths resolve inside $(DIR), so pass the var file as an absolute path.
VAR_FILE ?=
TF_VARS := $(if $(VAR_FILE),-var-file=$(abspath $(VAR_FILE)),)
BACKEND_CONFIG ?=
# A resource address to rebuild on purpose, such as an AMI rollout (primer section 9.9):
#   make plan ENV=aws REPLACE='module.server["<key>"].aws_instance.this', read the plan, then make apply ENV=aws
REPLACE ?=
# The libvirt provider writes each server's cloud-init ISO under $TMPDIR and drops the seed
# from state when that file is gone (primer section 9.7). Keep it in a durable directory.
SEED_DIR ?= $(HOME)/.local/state/juniper-fleet/$(ENV)
TFE = mkdir -p "$(SEED_DIR)" && TMPDIR="$(SEED_DIR)" $(TF) -chdir=$(DIR)

export TF_IN_AUTOMATION := 1
export TF_INPUT := 0

MODULE_DIRS := modules/cloud-init modules/server-libvirt modules/server-aws
TEST_DIRS := $(MODULE_DIRS) envs/aws
ALL_DIRS := $(MODULE_DIRS) envs/onprem envs/aws

.PHONY: check fmt fmt-check validate lint test policy-test init plan policy apply drift inventory converge destroy

check: fmt-check validate lint test policy-test

fmt:
	$(TF) fmt -recursive

fmt-check:
	$(TF) fmt -check -recursive

validate:
	for dir in $(ALL_DIRS); do $(TF) -chdir=$$dir init -backend=false >/dev/null; $(TF) -chdir=$$dir validate; done

lint:
	tflint --recursive --config="$(CURDIR)/.tflint.hcl"

test:
	for dir in $(TEST_DIRS); do $(TF) -chdir=$$dir test; done

policy-test:
	conftest verify --policy policy/conftest
	tfpolicy test --policies=policy/tfpolicy

# -lockfile=readonly: install exactly what the committed lock file records, or fail.
init:
	$(TFE) init -lockfile=readonly $(BACKEND_CONFIG)

plan:
	$(TFE) plan -lock-timeout=5m $(TF_VARS) $(if $(REPLACE),-replace='$(REPLACE)') -out=tfplan

policy:
	$(TF) -chdir=$(DIR) show -json tfplan > $(DIR)/tfplan.json
	conftest test --policy policy/conftest $(DIR)/tfplan.json

apply: policy
	$(TFE) apply -lock-timeout=5m tfplan

# make exits 2 for ANY failed recipe, so it cannot pass on plan's "2 = changes" code.
# This target prints DRIFT and exits 3 on drift; anything else non-zero is an error.
drift:
	rc=0; $(TFE) plan -detailed-exitcode -lock-timeout=5m $(TF_VARS) || rc=$$?; \
	if [ "$$rc" -eq 2 ]; then echo "DRIFT: the real infrastructure differs from the configuration"; exit 3; fi; \
	exit "$$rc"

inventory:
	$(TF) -chdir=$(DIR) output -raw ansible_inventory > ansible/inventory.$(ENV).yaml

converge:
	ansible-playbook -i ansible/inventory.$(ENV).yaml ansible/site.yaml $(ANSIBLE_ARGS)

# Teardown is never a side effect: it needs CONFIRM=yes on the command line. It is also the
# one change that does not pass the policy gate, whose protected-types rule would refuse it.
destroy:
	@if [ "$(CONFIRM)" != "yes" ]; then echo "Refusing to destroy $(ENV) without CONFIRM=yes"; exit 1; fi
	$(TFE) destroy -auto-approve -lock-timeout=5m $(TF_VARS)
```
<!-- markdownlint-enable MD010 -->

<!-- example-file: juniper-fleet/.tflint.hcl -->
```hcl
config {
  call_module_type = "local"
}

plugin "terraform" {
  enabled = true
  preset  = "recommended"
}
```

<!-- example-file: juniper-fleet/.gitignore -->
```text
# Working state: never committed.
.terraform/
tfplan
tfplan.json
*.tfstate
*.tfstate.*

# Per-site values: copy the *.example files and fill them in.
*.tfvars
*.tfvars.json
backend.hcl

# Generated by `make inventory`.
ansible/inventory.*.yaml

# Only root modules (envs/*) commit their dependency lock file.
modules/**/.terraform.lock.hcl
```

### 9.13 CI workflow

The workflow assumes these repository settings, none of them secret except `PG_CONN_STR`:

- **Variables:** `AWS_REGION`, `AWS_PLAN_ROLE_ARN`, `AWS_APPLY_ROLE_ARN`, `TF_STATE_BUCKET`, `ADMIN_CIDR`, `SSH_AUTHORIZED_KEYS` and `SERVERS` (HCL or JSON values for `TF_VAR_*`), and `ONPREM_VAR_FILE` (a tfvars path on the runner).
- **The self-hosted runner** (labels `self-hosted`, `linux`, `libvirt`): the on-prem jobs install Terraform and Conftest themselves.
  The runner needs membership in the `libvirt` group, the verified image at the path the var file names, the state database reachable through `PG_CONN_STR`, and a durable seed directory: the Makefile's `SEED_DIR`, `~/.local/state/juniper-fleet/onprem` by default (§9.7). It must outlive each job, and it belongs to one account: a fleet applied by hand under another account (§9.14) cannot be planned by the runner.
- **Environments:** `aws-plan`, `aws-production`, `onprem-plan`, `onprem-production`. Put required reviewers on the two production environments, and restrict `aws-production`, `onprem-plan` and `onprem-production` to `main` with deployment branch rules: an environment-scoped OIDC trust policy is only as strong as the environment's rules.
  Give `aws-plan` a rule for `refs/pull/*/merge` as well as `main`: GitHub matches the rule against `GITHUB_REF`, and `plan-aws` uses `aws-plan` on pull requests, so a `main`-only rule stops every pull request's plan and policy gate.
  GitHub: "If you are on a GitHub Free, GitHub Pro, or GitHub Team plan, required reviewers are only available for public repositories." The private repository §7 asks for therefore needs GitHub Enterprise for the approval gate; without it the apply jobs run unattended on every push to `main`, and `apply-aws` on every rollout dispatched there, which anyone with write access can start without a pull request.
- **An image rollout** (§9.9): run the workflow on `main` (`workflow_dispatch`) with `replace` set to `module.server["<key>"].aws_instance.this`. `plan-aws` plans with that address and passes the plan through the policy gate, and `apply-aws` applies the saved plan behind `aws-production`. With `replace` empty, a dispatch runs the drift checks instead. Turn on `aws-production`'s "prevent self-reviews" setting, or whoever dispatches a rollout can approve it.
  The input reaches the shell only as `$REPLACE`, and the Plan step refuses any other form: the Makefile splices `REPLACE` into a shell recipe, and a resource key may hold a quote. After the policy gate, a step fails the run unless the plan replaces that address: `-replace` with an address no resource has plans nothing and exits 0, so a typo'd key would otherwise report a rollout that replaced nothing.
  The rollout runs only on `main` because of the environments' branch rules, not the workflow's own checks: a dispatch runs the copy of this file on the branch it names, which can drop `apply-aws`'s `if:` and both checks, and `aws-plan` admits only `main` and pull requests.

<!-- example-file: juniper-fleet/.github/workflows/terraform.yml -->
```yaml
name: terraform

on:
  pull_request:
  push:
    branches: [main]
  schedule:
    - cron: "23 5 * * *" # daily drift check
  workflow_dispatch:
    inputs:
      replace:
        description: 'Image rollout: module.server["<key>"].aws_instance.this (empty = drift check)'
        type: string
        default: ""

permissions:
  contents: read

env:
  TF_IN_AUTOMATION: "1"
  TF_INPUT: "0"
  TERRAFORM_VERSION: "1.17.3"
  TFLINT_URL: https://github.com/terraform-linters/tflint/releases/download/v0.66.0/tflint_linux_amd64.zip
  TFLINT_SHA256: 22be11cadc25cd02401e94c0ccc91aa63467debb8485c2a755d98f4c0a9d1e2e
  CONFTEST_URL: https://github.com/open-policy-agent/conftest/releases/download/v0.71.1/conftest_0.71.1_Linux_x86_64.tar.gz
  CONFTEST_SHA256: c3f6b2a753bd56e377a1e51a95ae3e057f926f2e9139f7d5b5dfbbaf810f7985
  TFPOLICY_URL: https://releases.hashicorp.com/tfpolicy/0.5.0/tfpolicy_0.5.0_linux_amd64.zip
  TFPOLICY_SHA256: bee5d7e83e196c853bbb7eb46b39a0646d6b044eb1b6dc1fdfaf3a9c9eb6f6df

# Required reviewers need a public repository or GitHub Enterprise. Deployment branch rules and
# environment secrets also work in private repositories on GitHub Pro and Team; in a private
# repository on GitHub Free, the `environment:` lines below gate nothing.
jobs:
  check:
    name: Static checks (no credentials)
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false
      - uses: hashicorp/setup-terraform@dfe3c3f87815947d99a8997f908cb6525fc44e9e # v4.0.1
        with:
          terraform_version: ${{ env.TERRAFORM_VERSION }}
          terraform_wrapper: false
      - name: Install tflint, conftest and tfpolicy (checksum-pinned)
        run: |
          mkdir -p "$RUNNER_TEMP/bin"
          cd "$RUNNER_TEMP"
          curl -fsSLo tflint.zip "$TFLINT_URL" && echo "$TFLINT_SHA256  tflint.zip" | sha256sum -c -
          curl -fsSLo conftest.tgz "$CONFTEST_URL" && echo "$CONFTEST_SHA256  conftest.tgz" | sha256sum -c -
          curl -fsSLo tfpolicy.zip "$TFPOLICY_URL" && echo "$TFPOLICY_SHA256  tfpolicy.zip" | sha256sum -c -
          unzip -q tflint.zip tflint -d bin && tar -xzf conftest.tgz -C bin conftest && unzip -q tfpolicy.zip tfpolicy -d bin
          echo "$RUNNER_TEMP/bin" >> "$GITHUB_PATH"
      - run: make check

  plan-aws:
    name: Plan (aws)
    needs: check
    if: >-
      github.event_name == 'pull_request' || github.event_name == 'push' ||
      (github.event_name == 'workflow_dispatch' && inputs.replace != '')
    runs-on: ubuntu-24.04
    environment: aws-plan
    permissions:
      contents: read
      id-token: write
    concurrency:
      group: plan-aws-${{ github.event_name }}-${{ github.ref }}
      cancel-in-progress: true
    env:
      TF_VAR_region: ${{ vars.AWS_REGION }}
      TF_VAR_admin_cidr: ${{ vars.ADMIN_CIDR }}
      TF_VAR_ssh_authorized_keys: ${{ vars.SSH_AUTHORIZED_KEYS }}
      TF_VAR_servers: ${{ vars.SERVERS }}
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false
      - uses: hashicorp/setup-terraform@dfe3c3f87815947d99a8997f908cb6525fc44e9e # v4.0.1
        with:
          terraform_version: ${{ env.TERRAFORM_VERSION }}
          terraform_wrapper: false
      - name: Install conftest (checksum-pinned)
        run: |
          curl -fsSLo "$RUNNER_TEMP/conftest.tgz" "$CONFTEST_URL"
          echo "$CONFTEST_SHA256  $RUNNER_TEMP/conftest.tgz" | sha256sum -c -
          tar -xzf "$RUNNER_TEMP/conftest.tgz" -C "$RUNNER_TEMP" conftest && echo "$RUNNER_TEMP" >> "$GITHUB_PATH"
      - uses: aws-actions/configure-aws-credentials@dc15517bef6b1d2dbba9c6871a971c61ecfbc08e # v6.3.2
        with:
          role-to-assume: ${{ vars.AWS_PLAN_ROLE_ARN }}
          aws-region: ${{ vars.AWS_REGION }}
      - name: Init
        run: >-
          terraform -chdir=envs/aws init -lockfile=readonly
          -backend-config="bucket=${{ vars.TF_STATE_BUCKET }}"
          -backend-config="key=juniper-fleet/aws/terraform.tfstate"
          -backend-config="region=${{ vars.AWS_REGION }}"
      # The input reaches the shell only as $REPLACE, and only in the one address form the
      # rollout uses: the Makefile splices REPLACE into its recipe, and a key may hold a quote.
      - name: Plan
        env:
          REPLACE: ${{ inputs.replace }}
        run: |
          re='^module\.server\["[a-z0-9-]+"\]\.aws_instance\.this$'
          if [ -n "$REPLACE" ] && ! [[ "$REPLACE" =~ $re ]]; then
            echo "::error title=Rollout::replace must be module.server[\"<key>\"].aws_instance.this, key [a-z0-9-]+"
            exit 1
          fi
          make plan ENV=aws REPLACE="$REPLACE"
      - name: Policy gate
        run: make policy ENV=aws
      # -replace with an address no resource has plans nothing and exits 0: a typo'd key would
      # report a rollout that replaced no server.
      - name: Check the rollout replaces its server
        if: github.event_name == 'workflow_dispatch' && inputs.replace != ''
        env:
          REPLACE: ${{ inputs.replace }}
        run: |
          jq -e --arg a "$REPLACE" 'any(.resource_changes[]?; .address == $a and ((.change.actions | sort) == ["create", "delete"]))' envs/aws/tfplan.json > /dev/null ||
            { echo "::error title=Rollout::the plan does not replace $REPLACE"; exit 1; }
      - name: Keep the reviewed plan for the apply job
        if: github.event_name != 'pull_request'
        uses: actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9 # v7.0.2
        with:
          name: tfplan-aws-${{ github.sha }}
          path: envs/aws/tfplan
          retention-days: 5
          if-no-files-found: error

  apply-aws:
    name: Apply (aws)
    needs: plan-aws
    if: >-
      github.ref == 'refs/heads/main' && (github.event_name == 'push' ||
      (github.event_name == 'workflow_dispatch' && inputs.replace != ''))
    runs-on: ubuntu-24.04
    environment: aws-production # required reviewers, where the plan supports them
    permissions:
      contents: read
      id-token: write
    concurrency:
      group: apply-aws
      cancel-in-progress: false
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false
      - uses: hashicorp/setup-terraform@dfe3c3f87815947d99a8997f908cb6525fc44e9e # v4.0.1
        with:
          terraform_version: ${{ env.TERRAFORM_VERSION }}
          terraform_wrapper: false
      - name: Install conftest (checksum-pinned)
        run: |
          curl -fsSLo "$RUNNER_TEMP/conftest.tgz" "$CONFTEST_URL"
          echo "$CONFTEST_SHA256  $RUNNER_TEMP/conftest.tgz" | sha256sum -c -
          tar -xzf "$RUNNER_TEMP/conftest.tgz" -C "$RUNNER_TEMP" conftest && echo "$RUNNER_TEMP" >> "$GITHUB_PATH"
      - uses: aws-actions/configure-aws-credentials@dc15517bef6b1d2dbba9c6871a971c61ecfbc08e # v6.3.2
        with:
          role-to-assume: ${{ vars.AWS_APPLY_ROLE_ARN }}
          aws-region: ${{ vars.AWS_REGION }}
      - name: Init
        run: >-
          terraform -chdir=envs/aws init -lockfile=readonly
          -backend-config="bucket=${{ vars.TF_STATE_BUCKET }}"
          -backend-config="key=juniper-fleet/aws/terraform.tfstate"
          -backend-config="region=${{ vars.AWS_REGION }}"
      - uses: actions/download-artifact@9000827ccba6bdab643e8b6fd33ac0654aef8333 # v8.0.2
        with:
          name: tfplan-aws-${{ github.sha }}
          path: envs/aws
      - name: Gate and apply the reviewed plan (refused if the state changed since it was made)
        run: make apply ENV=aws

  drift-aws:
    name: Drift (aws)
    if: github.event_name == 'schedule' || (github.event_name == 'workflow_dispatch' && inputs.replace == '')
    runs-on: ubuntu-24.04
    environment: aws-plan
    permissions:
      contents: read
      id-token: write
    env:
      TF_VAR_region: ${{ vars.AWS_REGION }}
      TF_VAR_admin_cidr: ${{ vars.ADMIN_CIDR }}
      TF_VAR_ssh_authorized_keys: ${{ vars.SSH_AUTHORIZED_KEYS }}
      TF_VAR_servers: ${{ vars.SERVERS }}
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false
      - uses: hashicorp/setup-terraform@dfe3c3f87815947d99a8997f908cb6525fc44e9e # v4.0.1
        with:
          terraform_version: ${{ env.TERRAFORM_VERSION }}
          terraform_wrapper: false
      - uses: aws-actions/configure-aws-credentials@dc15517bef6b1d2dbba9c6871a971c61ecfbc08e # v6.3.2
        with:
          role-to-assume: ${{ vars.AWS_PLAN_ROLE_ARN }}
          aws-region: ${{ vars.AWS_REGION }}
      - name: Init
        run: >-
          terraform -chdir=envs/aws init -lockfile=readonly
          -backend-config="bucket=${{ vars.TF_STATE_BUCKET }}"
          -backend-config="key=juniper-fleet/aws/terraform.tfstate"
          -backend-config="region=${{ vars.AWS_REGION }}"
      - name: Detect drift (plan exit code 2 = changes)
        run: |
          rc=0
          terraform -chdir=envs/aws plan -detailed-exitcode -lock-timeout=10m -no-color > drift.txt || rc=$?
          cat drift.txt
          if [ "$rc" -eq 2 ]; then echo "::error title=Drift::The AWS fleet differs from main"; exit 1; fi
          exit "$rc"

  # On-prem: the libvirt host is reachable only from a self-hosted runner on it. The `if:`
  # conditions below are NOT a security boundary: a pull request runs its own copy of this file.
  # Protect the runner itself (primer section 7).
  plan-onprem:
    name: Plan (onprem)
    needs: check
    if: github.event_name == 'push' && github.ref == 'refs/heads/main'
    runs-on: [self-hosted, linux, libvirt]
    environment: onprem-plan
    concurrency:
      group: onprem
      cancel-in-progress: false
    env:
      PG_CONN_STR: ${{ secrets.PG_CONN_STR }}
      ONPREM_VAR_FILE: ${{ vars.ONPREM_VAR_FILE }}
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false
      - uses: hashicorp/setup-terraform@dfe3c3f87815947d99a8997f908cb6525fc44e9e # v4.0.1
        with:
          terraform_version: ${{ env.TERRAFORM_VERSION }}
          terraform_wrapper: false
      - name: Install conftest (checksum-pinned)
        run: |
          curl -fsSLo "$RUNNER_TEMP/conftest.tgz" "$CONFTEST_URL"
          echo "$CONFTEST_SHA256  $RUNNER_TEMP/conftest.tgz" | sha256sum -c -
          tar -xzf "$RUNNER_TEMP/conftest.tgz" -C "$RUNNER_TEMP" conftest && echo "$RUNNER_TEMP" >> "$GITHUB_PATH"
      - run: make init ENV=onprem
      - run: make plan ENV=onprem VAR_FILE="$ONPREM_VAR_FILE"
      - run: make policy ENV=onprem
      - uses: actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9 # v7.0.2
        with:
          name: tfplan-onprem-${{ github.sha }}
          path: envs/onprem/tfplan
          retention-days: 5
          if-no-files-found: error

  apply-onprem:
    name: Apply (onprem)
    needs: plan-onprem
    runs-on: [self-hosted, linux, libvirt]
    environment: onprem-production
    concurrency:
      group: onprem
      cancel-in-progress: false
    env:
      PG_CONN_STR: ${{ secrets.PG_CONN_STR }}
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false
      - uses: hashicorp/setup-terraform@dfe3c3f87815947d99a8997f908cb6525fc44e9e # v4.0.1
        with:
          terraform_version: ${{ env.TERRAFORM_VERSION }}
          terraform_wrapper: false
      - name: Install conftest (checksum-pinned)
        run: |
          curl -fsSLo "$RUNNER_TEMP/conftest.tgz" "$CONFTEST_URL"
          echo "$CONFTEST_SHA256  $RUNNER_TEMP/conftest.tgz" | sha256sum -c -
          tar -xzf "$RUNNER_TEMP/conftest.tgz" -C "$RUNNER_TEMP" conftest && echo "$RUNNER_TEMP" >> "$GITHUB_PATH"
      - run: make init ENV=onprem
      - uses: actions/download-artifact@9000827ccba6bdab643e8b6fd33ac0654aef8333 # v8.0.2
        with:
          name: tfplan-onprem-${{ github.sha }}
          path: envs/onprem
      - run: make apply ENV=onprem

  drift-onprem:
    name: Drift (onprem)
    if: github.event_name == 'schedule' || (github.event_name == 'workflow_dispatch' && inputs.replace == '')
    runs-on: [self-hosted, linux, libvirt]
    environment: onprem-plan
    concurrency:
      group: onprem
      cancel-in-progress: false
    env:
      PG_CONN_STR: ${{ secrets.PG_CONN_STR }}
      ONPREM_VAR_FILE: ${{ vars.ONPREM_VAR_FILE }}
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false
      - uses: hashicorp/setup-terraform@dfe3c3f87815947d99a8997f908cb6525fc44e9e # v4.0.1
        with:
          terraform_version: ${{ env.TERRAFORM_VERSION }}
          terraform_wrapper: false
      - run: make init ENV=onprem
      - name: Detect drift (make prints DRIFT on changes)
        run: |
          rc=0
          make drift ENV=onprem VAR_FILE="$ONPREM_VAR_FILE" > drift.txt 2>&1 || rc=$?
          cat drift.txt
          if grep -q '^DRIFT:' drift.txt; then echo "::error title=Drift::The on-prem fleet differs from main"; exit 1; fi
          exit "$rc"
```

actionlint finds `.github/actionlint.yaml` from the Git repository root; outside a repository, pass `-config-file` (observed).

<!-- example-file: juniper-fleet/.github/actionlint.yaml -->
```yaml
# Labels of this repository's self-hosted runners, so actionlint accepts them in runs-on.
self-hosted-runner:
  labels:
    - libvirt
```

### 9.14 Run it

The harness runs each step below and logs it (Appendix A). By hand: extract the tree (`python3 util/ad-hoc/2026-12-05_run_terraform_primer_example.py extract`, which writes `tmp/terraform-primer/extracted/juniper-fleet`), put the verified tools first on `PATH` (`export PATH="$PWD/tmp/terraform-primer/bin:$PATH"` in the juniper-ml checkout, after §9.3's bootstrap script), choose a private run directory for `<run>` (for example `$HOME/jf-run`), and work from `juniper-fleet/`:

```bash
# 1. Static checks: no credentials, no infrastructure
make check
actionlint -config-file .github/actionlint.yaml .github/workflows/terraform.yml

# 2. State database (loopback only; the container reads its password from a file, not a -e variable)
mkdir -p -m 700 <run>/secrets && openssl rand -hex 24 > <run>/secrets/pg_password && chmod 600 <run>/secrets/pg_password
docker run -d --name jf-tfstate-pg -e POSTGRES_USER=terraform -e POSTGRES_DB=terraform_state \
  -e POSTGRES_PASSWORD_FILE=/run/secrets/pg_password -v <run>/secrets/pg_password:/run/secrets/pg_password:ro \
  -v jf-tfstate-pg:/var/lib/postgresql -p 127.0.0.1:55432:5432 postgres@sha256:64c8b0d31e4ab6ea665e8426ea406a94bf52de3c05b3a4a8bf713704eefa9328
until docker exec jf-tfstate-pg pg_isready -q -h 127.0.0.1 -U terraform -d terraform_state; do sleep 1; done
export PG_CONN_STR="postgres://terraform:$(cat <run>/secrets/pg_password)@127.0.0.1:55432/terraform_state?sslmode=disable"

# 3. An admin key for this run, and the variables (copy lab.tfvars.example)
ssh-keygen -t ed25519 -N '' -f <run>/secrets/id_ed25519

# 4. Plan, gate, apply
make init ENV=onprem
make plan ENV=onprem VAR_FILE=<run>/lab.tfvars
make policy ENV=onprem
make apply ENV=onprem

# 5. Verify a server (SSH answers about 20 s after the apply; repeat until it does)
ssh -i <run>/secrets/id_ed25519 -o IdentitiesOnly=yes -o UserKnownHostsFile=<run>/known_hosts -o StrictHostKeyChecking=accept-new ops@10.217.74.11 'cloud-init status --wait; sudo ufw status verbose; sudo sshd -T | grep -E "^(passwordauthentication|permitrootlogin)"'
```

Mode 600 is enough with rootful Docker: the image's entrypoint reads `POSTGRES_PASSWORD_FILE` as root before it drops privileges (the runs used 600, and the database accepted the password). Rootless Docker or `--user` would need the file readable by the container's user. The `0700` directory around it keeps it private on the host.
For `make inventory` and `make converge`, give Ansible the same key and host-key file, as the harness does: `export ANSIBLE_PRIVATE_KEY_FILE=<run>/secrets/id_ed25519 ANSIBLE_SSH_ARGS="-o IdentitiesOnly=yes -o UserKnownHostsFile=<run>/known_hosts -o StrictHostKeyChecking=accept-new"`.
The database wait uses TCP (`-h 127.0.0.1`) because on its first start the container runs a socket-only setup server (`docker_temp_server_start` in the image's entrypoint), which a socket probe would accept. `IdentitiesOnly=yes` matters because `ssh` offers the agent's keys before a `-i` key the agent does not hold, and the guests allow three attempts (`MaxAuthTries 3`). In `lab.tfvars`, `base_image_sha256` takes only the 64-character hash from the image's `SHA256SUMS` line.

Observed in the definitive run, `20261205T133414Z`, whose code the harness extracted from this document before the workflow's G17 change (Appendix A). Its `summary.jsonl` holds 104 records, all passing: 72 commands, each with its expected exit code (7 are non-zero by design, such as drift's 2 and the refused lock's 1), and 32 assertions. The commands took 375 s in total, including the offline evidence of Appendix A.

| Step | Result |
| --- | --- |
| `make check` | 43.2 s: `fmt`, `validate` in all 5 directories, TFLint, `terraform test` (4 + 2 + 6 + 1 runs passed), `conftest verify` 19/19, `tfpolicy test` 5/5 |
| actionlint | clean |
| plan | `Plan: 13 to add, 0 to change, 0 to destroy.` in 2.5 s, including the image-checksum precondition |
| Conftest gate | no violations; `make apply` ran it again before applying (asserted) |
| apply | `Apply complete! Resources: 13 added, 0 changed, 0 destroyed.` in 7.3 s |
| first boot | SSH answered on `jf-data-01` 22.4 s after the apply. cloud-init reported done 55.9 s later: it updates and upgrades packages and installs Docker. `jf-compute-01` was ready by then. |
| verification, both servers | Hostname; static address; `ufw` active, `deny (incoming)`, 22/tcp and the role's port allowed; `passwordauthentication no`; `permitrootlogin no`; `APT::Periodic::Unattended-Upgrade "1"` and `apt-daily-upgrade.timer` enabled; Docker present; `kernel.kptr_restrict = 2` and `kernel.dmesg_restrict = 1` (effective values): all pass |
| Ansible | `ping` reached both servers; check mode reported `changed=0` on fresh servers, so both APT timers the playbook guards were already enabled and running |

Plans in this run took 2.5-16.0 s: the first drift check took 16.0 s, and every other plan 5.4 s or less.

### 9.15 Day 2: drift, locking, rebuilds, refactors

All from the same run:

| Demonstration | What the harness did | Observed |
| --- | --- | --- |
| Drift Terraform can see | `virsh autostart --disable jf-data-01`, then `make drift` | `~ autostart = false -> true`, `Plan: 0 to add, 1 to change, 0 to destroy.`, the `DRIFT:` marker; make exited 2 (§6) |
| Reverting it | `make plan`, `make policy`, `make apply`, then `make drift` | `Modifications complete after 32s`, then `make drift` exited 0. The guest's boot time moved from 13:35:59 to 13:38:37: **the in-place update restarted the VM**. After that reboot both kernel sysctls held and `ufw` was active. |
| Drift Terraform cannot see | `sudo ufw --force reset` on `jf-data-01` (every rule deleted, firewall off), then `make drift` | Exit 0: Terraform reported no changes |
| Ansible closes the gap | `make converge ANSIBLE_ARGS="--check --diff"`, then `make converge` twice | Check mode: `jf-data-01 ... changed=3` (allow 22, allow 8100, enable). The first converge applied them in that order; the second reported `changed=0` on both servers. `ufw` was active, `deny (incoming)`, with 22 and 8100 allowed. |
| State locking | An `apply` with a real change (`-replace` of one hash record) waits at `Do you want to perform these actions?`; then `terraform plan -lock-timeout=3s` | PostgreSQL showed 1 advisory lock. The plan failed after 3.1 s with `Error acquiring the state lock` and `Workspace is already locked: default`. The holder was answered `no`: `Apply cancelled.` |
| Lost seed files | Move the seed ISOs' directory (`terraform-provider-libvirt-cloudinit` in `SEED_DIR`) aside, then `make drift` | `DRIFT:` and `Plan: 4 to add, 2 to change, 2 to destroy.`: both cloud-init disks "will be created", both seed volumes replaced, both domains updated (each a restart). With the directory back, `make drift` exited 0. |
| Configuration change | `terraform plan` with a second SSH key | `Plan: 8 to add, 2 to change, 8 to destroy.`: per server, the cloud-init disk "must be replaced" (its content changed), and the seed volume, root disk and domain "will be replaced due to changes in replace_triggered_by". The 2 in-place changes are the `terraform_data` hash records. Not applied. |
| Deliberate rebuild | `make plan REPLACE='module.server["data-01"].terraform_data.config'`, then `make policy`: the image-rollout path of §9.9 | `Plan: 4 to add, 0 to change, 4 to destroy.`: the hash record "will be replaced, as requested", and `data-01`'s seed volume, root disk and domain "will be replaced due to changes in replace_triggered_by"; nothing of `compute-01`. Conftest passed the plan. Not applied. |
| Refactor | Rename `module "server"` to `module "servers"` in a copy of `envs/onprem` | Without a `moved` block: `Plan: 10 to add, 0 to change, 10 to destroy.` With one: 10 `has moved to` lines and `Plan: 0 to add, 0 to change, 0 to destroy.` Not applied. |

The lock error printed "Lock Info" with `Operation: OperationTypePlan`, although the holder was an `apply`. The `pg` backend's `Lock` (`internal/backend/remote-state/pg/client.go`, v1.17.3) returns the **requesting** run's own lock info, because advisory locks carry no metadata.
To find the holder, ask PostgreSQL: `SELECT pid, granted FROM pg_locks WHERE locktype = 'advisory'`, joined to `pg_stat_activity`. To reproduce the lock by hand, give the holder a change to approve: an `apply` with nothing to change never prompts, and holds the lock only while it refreshes.

### 9.16 Teardown

```bash
make destroy ENV=onprem                       # refuses: no CONFIRM
make destroy ENV=onprem CONFIRM=yes VAR_FILE=<run>/lab.tfvars
terraform -chdir=envs/onprem state list       # empty
virsh -c qemu:///system list --all --name; virsh -c qemu:///system net-list --all --name; virsh -c qemu:///system pool-list --all --name   # no jf-*
docker rm -f jf-tfstate-pg && docker volume rm jf-tfstate-pg
rm -rf <run>/secrets <run>/known_hosts        # the admin key, the database password, this run's host keys
rmdir ~/.local/state/juniper-fleet/onprem/terraform-provider-libvirt-cloudinit ~/.local/state/juniper-fleet/onprem   # empty once the seeds are destroyed
```

Observed: `make destroy` without `CONFIRM=yes` refused (make exited 2). With it: `Destroy complete! Resources: 13 destroyed.` in 6.3 s. Then `terraform state list` printed nothing, no `jf-*` domain, network or pool remained, the pool directory was gone, and the state database and its volume were removed. The provider deleted the seed ISOs with the servers, and the harness removed the empty seed directory. The verified image stays cached for the next run.

---

## 10. Known gaps and things to VERIFY

| # | Gap | Why it is open | How to close it |
| --- | --- | --- | --- |
| G1 | The AWS environment was never applied | No AWS account was used | Apply in a sandbox account. Check the SSM AMI path and IMDSv2 on a real instance. |
| G2 | The CI workflow never ran on GitHub | No repository hosts the example | Push it to a private repository with the variables in §9.13. Run the `check` job first. |
| G3 | Cause of the volume-disk `Permission denied` (§9.7) | The printk rate limit dropped the failed start's audit records, so the journal does not rule out AppArmor; file ownership was not checked | Install `auditd` (its log is not rate-limited), start with `source.volume` disks, read `sudo ausearch -m AVC -ts recent`, and compare the base volume's owner and mode (`sudo ls -ln` in the pool directory) with a `source.file` start |
| G4 | Cause of the q35 `D3cold` failure (§9.7) | Not isolated between QEMU and the guest kernel | Try another guest kernel on q35, or another QEMU, and compare |
| G5 | `-policies` against HCP Terraform | Only the `pg` and `local` backends were tested | Repeat §4.3 with a `cloud` block. Until then, do not gate on it. |
| G6 | OpenTofu feature parity with Terraform 1.10-1.17 | Not checked | Compare release notes feature by feature (§0.5.1) |
| G7 | HashiCorp key fingerprint on hashicorp.com/security | The page is rendered by script | Read it in a browser and compare it with §9.3 |
| G8 | The libvirt provider's license | GitHub reports no license file for the repository | Read the repository's files before redistributing the provider |
| G9 | TFLint's cosign signature | Only the checksum was checked | `cosign verify-blob` with TFLint's documented identity |
| G10 | The clean-room host preparation and the by-hand path (§9.2-§9.4, §9.14, §9.16) | The run used the author's upgraded workstation with the tools preinstalled; `docker.io` and the by-hand commands were never run | Follow them verbatim on a fresh Ubuntu 26.04 server and on a fresh desktop |
| G11 | Rebuilds when the seed ISO is missing (§9.7) | Observed, and mitigated with a durable `SEED_DIR`; a plan from another host, or after `SEED_DIR` is lost, still rebuilds every seed, and a plan by another account can fail (`Failed to Stat ISO`) | Plan and apply only on the host, and as the account, that hold `SEED_DIR` (the runner's account once CI applies), and back that directory up with the state |
| G12 | GitHub plan requirements of §9.13 | Required reviewers on a private repository need GitHub Enterprise | Check the plan before relying on `aws-production` and `onprem-production` |
| G13 | On-prem and cloud aspects not covered | Outside the example's scope | Availability (one KVM host; one AZ on AWS), disk backups and snapshots, a data volume that rebuilds keep (§2), guest identity (an instance profile for SSM Session Manager), and HCP Terraform versus self-hosted Terraform Enterprise |
| G14 | A module release workflow | The example uses local module paths only | Give each module a README and `examples/` (HashiCorp's standard module structure), tag releases, and consume them by version (§5) |
| G15 | Where a team keeps its secrets | The example shows only "keep them out of Git": the run's database password is a private file, CI's `PG_CONN_STR` a GitHub secret | Keep shared secrets encrypted (SOPS with age, as juniper-ml and the Kubernetes primer do, or a secrets manager such as Vault) and supply them at run time, never as plaintext in a committed file |
| G16 | Whether a `libvirt_domain` update powers the guest off hard (§9.7) | Inferred from the 32-33 s updates and the provider's 30 s forced-stop timeout | After an update, read the end of the guest's previous boot (`sudo journalctl -b -1 -n 20`: the admin user is in `sudo`, not `adm`, and without it sees only its own journal): a clean shutdown ends with systemd powering off, a forced one stops mid-log |
| G17 | The image rollout through CI (§9.13) has never run | actionlint passes the workflow, and its guard and rollout check were tested locally, but no GitHub run has dispatched it | Dispatch it against a test account: an address in another form must fail the Plan step, a well-formed key of no server must fail the rollout check, and a valid one must wait at `aws-production` before applying, where the account's plan offers required reviewers (**VERIFY**) |

---

## Appendix A. Running the example with the harness

```bash
# from the juniper-ml checkout
bash util/ad-hoc/2026-12-05_bootstrap_terraform_primer_tools.bash          # verified tools into tmp/terraform-primer/bin
bash util/ad-hoc/2026-12-05_fetch_terraform_primer_sources.bash             # the primary-source cache (optional)
H=util/ad-hoc/2026-12-05_run_terraform_primer_example.py
python3 $H static                                                          # extract from this file, make check, actionlint
python3 $H --image <image-dir>/ubuntu-26.04-server-cloudimg-amd64.img up   # LIVE: prints the run directory
python3 $H --run-dir <run-dir> demo                                        # LIVE: §9.15
python3 $H --run-dir <run-dir> down                                        # LIVE: §9.16
python3 $H evidence                                                        # offline evidence: no infrastructure
python3 $H --image <image> all                                             # all five in one run
```

Each step's output goes to `<run-dir>/NN-<step>.log`. Each step's exit code, duration and assertion go to `<run-dir>/summary.jsonl`. `up` refuses to run if a `jf-*` libvirt object, a route for the lab subnet, or a listener on port 55432 already exists. `down` deletes the run's private key and database password.

| Run | Source of the code | Outcome |
| --- | --- | --- |
| `20261219T142323Z` | Extracted from this document | The static stage after the workflow's G17 change: 3 records, all passed (`terraform version`, `make check`, actionlint with shellcheck). |
| `20261205T133414Z` | Extracted from this document, before the workflow's G17 change | **Definitive.** 104 records (72 commands, 32 assertions), all passed: static checks, the offline evidence below, and §9.14-§9.16. |
| `20261205T125103Z` | Extracted from the round-2-corrected draft | The definitive run that round 3 reviewed: 104 records, all passed. Round 3 changed the policy and its tests, so the run above replaced it. |
| `20261205T115825Z` | Extracted from the round-1-corrected draft | The definitive run that round 2 reviewed (Appendix B): 101 records, all passed. Round 2 changed the policy, the `admin_cidr` validation, the tests, the playbook and the Makefile, so the run above replaced it. |
| `20261205T115310Z` | Extracted from the round-1-corrected draft | Found the sysctl defect of §9.7 item 4 (`log_martians` read 0). Torn down by a separate `down`, which exposed a harness bug (a re-extracted tree lost its backend initialization; `demo` and `down` now run `make init` first). Showed that a 0600 password file works. |
| `20261205T114710Z`, `20261205T114711Z` | The working tree | A `TMPDIR` of about 140 characters made every provider fail its handshake (§9.7 item 6). |
| `20261205T114821Z`, `20261205T114841Z` | The working tree | The static checks and the offline evidence passing with a short `TMPDIR`. |
| `20261205T105719Z` | Extracted from the first draft | The first definitive run, reviewed in round 1 (Appendix B). Its lock demonstration was a race: the holder had nothing to change and never prompted. |
| `20261205T104720Z` | The working tree | Found four harness bugs, all fixed: SSH failed (rc 255) while the `autostart` update restarted the guest, the first sign of that reboot; Terraform's colored output broke text matches; a replacement check wrongly expected no in-place change; a key step was not re-runnable. |
| `20261205T104029Z`, `20261205T104132Z`, `20261205T104525Z` | The working tree | `validate` in a directory initialized against `pg` tried to log in to PostgreSQL (§3.1); actionlint rejected the `libvirt` label until given `-config-file` (§9.13). |
| `manual-1` | The working tree, by hand | The first three host failures of §9.7, the serial-console captures, and the first `-policies` observations (no exit codes were recorded there; the evidence run records them). |

**Offline evidence** (the `evidence` stage, no infrastructure):

- A cold `init` reports libvirt "self-signed" and aws "signed by HashiCorp".
- With a plugin cache but no lock file, `init` installs again; with the lock file, it uses the cache.
- Applying the older of two saved plans fails with `Saved plan is stale`.
- `plan -policies` exits 0 both without the plugin (`Failed to connect to policy engine`) and with it (`entitlement check failed`).
- `tfpolicy test` rejects a `>= 0.9.0` libvirt floor.
- `providers lock` before `init` fails in a root module that calls local modules.

The run directories stay under `tmp/terraform-primer/runs/` (gitignored), with every log and `summary.jsonl`, under the repository's retention rule for `tmp/`. The validators' probes, on which §3.2's check-block, §9.2's `apt-get -s` and §9.7 item 1's kernel-journal observations rest, stay beside them in `tmp/terraform-primer/validation/round<n>/lane<x>/`.

## Appendix B. Validation record

Each round gave the frozen draft to independent validator agents (all three in rounds 1-4; from round 5, only the lanes whose areas had not yet come back clean, as each row says), each with a different lens and told to refute rather than confirm, and to re-derive every claim from a primary source, a provider schema, a binary's behavior or a run log:

- **A, Terraform and tooling:** versions, release notes, documentation quotes, CLI behavior, provider schemas; it re-ran the static stage.
- **B, Linux, cloud and CI:** cloud-init, libvirt, AWS, GitHub Actions, and the clean-room procedure, against documentation, package indexes and the guests' logs.
- **C, conclusions and coverage:** every "observed" claim against the run logs, every recommendation against its evidence, internal consistency, coverage of the request, and conformance with the earlier primers.

| Round | Findings (blocker / major / minor / nit) | Outcome |
| --- | --- | --- |
| 1 | A 0/2/7/9, B 0/8/16/3, C 0/10/19/7: 81 in total | 52 of the lanes' edits applied as written after checking; the rest rewritten by the author where the code changed, or dropped as duplicates of another lane's edit. "Keep the plan role read-only" did not survive checking: S3-native locking needs lock-file writes. "Environments do not isolate a self-hosted runner" was rejected as missing from the cited page, wrongly: both GitHub pages say it (§7). |
| 2 | A 0/3/3/4, B 0/7/6/1, C 0/1/8/5: 38 in total, a few found by two or three lanes | All upheld on checking. Of the lanes' 72 proposed edits, 52 applied as written (41 to the text, 11 to the code), 14 dropped as duplicates of another lane's, and 6 rewritten by the author (four below; A2-06's §0.5 row was shortened to fit the table, and C2-13's §4.4 sentence reworded). Round 1's rejection of the self-hosted-runner sentence was overturned: GitHub's environments page says it. |
| 3 | A 0/1/3/1, B 0/2/2/2, C 0/1/2/8: 22 in total; all three lanes found the same major | All upheld on checking. Of the lanes' 33 proposed edits, 23 applied as written (15 to the text, 8 to the code), 6 dropped as duplicates, and 4 rewritten by the author (the clone URL, the `libvirtd` group's old name, and the cited source files, which the fetch script now saves). Round 2's reading of the kernel journal was withdrawn: the audit rate limit had dropped the failed start's records. |
| 4 | A 0/0/0/0, B 0/1/1/1, C 0/0/0/2: 5 in total, all in the text | All upheld on checking. Of the lanes' 5 proposed edits, 3 applied as written and 2 rewritten by the author: the downloads' location (which also corrected §9.4's "outside the working tree"), and the source files, whose fetch step was run instead of noted as unrun. The major: G17's CI input must be checked as an instance address, because the Makefile splices `REPLACE` into a shell recipe. No code changed, so the definitive run stands. |
| 5 | B 0/0/1/0, C 0/0/1/0: 2 in total; lane A did not run, its area unchanged after a clean round 4 | Both upheld on checking. C5-01's 3 edits applied as written: §9.4's block now enters the image directory and returns to the clone's root. B5-01 was reworded by the author: an instance address can still hold a quote in its key, so G17 now names the one address form to accept. No code changed. |
| 6 | B 0/0/0/0, C 0/0/1/0: 1 in total; lane A did not run | Upheld on checking and applied as written: this appendix's opening said three validators ran in every round. The author also shortened the G17 row, which sat at the 512-character limit. No code changed. |
| 7 | C 0/0/1/0: 1 in total; only lane C ran | Upheld on checking: the opening of this appendix named the lanes of particular rounds, so each new round made it stale again. The author rewrote it to defer to the rows instead of applying the lane's round-specific wording. No code changed. |
| 8 | C 0/0/0/0: 0 findings; only lane C ran | Clean. Every lane has now come back clean on an unchanged area, so validation closed. |
| 9 | B 0/2/3/1, C 0/1/3/0: 10 in total, two found by both lanes; review of the G17 change | All upheld on checking. The majors: §7's job table still described the old triggers, and the text promised reviewers that a manual rollout has only where the plan offers them. B9-05's silent no-op for an unknown key was fixed in the workflow, not only described. The lanes' duplicate edits were merged, and Appendix A cites the static run made after the code change. |
| 10 | B 0/0/1/0, C 0/0/1/2: 4 in total, the minor found by both lanes | All upheld on checking. The minor: the rollout check passed any plan that deleted the address, a plain destroy included, so it now requires exactly a replacement (sorted actions `create`, `delete`); it was re-tested on synthetic and real plans. The two nits applied as written. |
| 11 | B 0/0/0/0, C 0/0/0/0: 0 findings | Clean. Lane B planned every replacement form an instance can take (create-before-destroy, tainted, both with `-replace`) and each passed the rollout check, so validation of the G17 change closed. |

What round 1 changed in the example, not only the text:

- **Provider pinning:** the modules state floors, the root modules pin exact versions, and both root lock files are committed. libvirt's schema had broken in the patch release 0.9.1, so a cap below 0.10.0 protected nothing.
- **The SSH policy** fails closed on all-protocol rules, `::/0`, sources wider than /16 or /48, and sources unknown until apply; `admin_cidr` must be /16 or narrower.
- **The policy gate:** `make apply` now depends on `make policy`, and CI applies through `make apply`.
- **The AWS adapter** keeps the AMI each instance was built from, and new images roll out with `-replace`.
- **The machine-type workaround** moved from the module's default to the on-prem environment.
- **The Ansible playbook** re-opens SSH before enabling default-deny (no lockout after `ufw reset`), and maintains the real upgrade mechanism, not its shutdown helper.
- **The CI workflow:** the self-hosted jobs install their own tools, on-prem drift is scheduled, and the plan-tier limits of GitHub environments are stated.
- **The lock demonstration** now holds the lock with a real pending change.

Defects the corrected reruns found that no reviewer had: the sysctl baseline (§9.7 item 4: two keys never effective, one overridden by `ufw`) and the 108-byte socket limit on `TMPDIR` (item 6). They also observed the seed-loss rebuild (item 5), which lane B had derived from the provider's source.

What round 2 changed in the example:

- **The SSH policy** now also fails closed on a port or protocol unknown until apply, on the protocol `all`, and on a prefix-list source. It refuses inline `ingress` and `aws_security_group_rule`, whose rules it cannot check (16 Conftest tests, up from 13).
- **`admin_cidr`** refuses IPv6 forms (`::ffff:0.0.0.0/96` covers all of IPv4), and the module's tests now pin the /16 boundary: the author's alternative to a text change admitting it was untested.
- **An image rollout** goes through `make plan REPLACE=<address>` and the policy gate, demonstrated in §9.15. A lane proposed a direct `terraform plan -replace`; the author routed it through `make`, so the rollout uses the same variables, lock timeout and gate as every plan.
- **The playbook** keeps both APT timers enabled: `apt-daily.timer` refreshes the lists that `apt-daily-upgrade.timer` installs from.
- **The workflow's comment** states GitHub's plan limits correctly, and §9.13 gives `aws-plan` a branch rule for pull-request refs.
- **The harness** waits for the state database over TCP, because the image's first-start setup server answers only on its socket.
- **The fetch script** now fetches the kernel page §9.7 item 4 quotes. A lane proposed noting that it did not; the author fixed the script instead.

What round 3 changed in the example:

- **The inline-ingress rule** now refuses only a plan that sets or changes a group's inline list. The AWS provider copies every rule of a group into its `ingress` list, so round 2's rule refused every in-place update of a group, a tag change included.
- **`ssh_source_problem`** gives one answer per rule, so a world-open source beside one unknown until apply is denied, not stopped by OPA's conflict error.
- **An IPv4-mapped source** (`::ffff:0.0.0.0/96` in `cidr_ipv4`) is judged by its canonical IPv4 form, as the provider reads it (19 Conftest tests, up from 16).
- **The Makefile's rollout comment** no longer chains `make plan` into `make apply`: the plan is read first.
- **The fetch script** saves the source files Appendix C lists, the pinned database image's entrypoint included.

After round 8, the workflow implemented the image rollout that gap G17 asked for (G17 now records that it has not run on GitHub), and round 9 onward reviewed that change:

- **The workflow** takes a `replace` input on `workflow_dispatch`. A dispatch with it plans and applies an image rollout through `plan-aws` and `apply-aws`; one without it runs the drift checks, as before.
- **The Plan step** passes the input to `make plan` only as `$REPLACE`, after refusing any value outside `module.server["<key>"].aws_instance.this` with a key of `[a-z0-9-]+`.
- **A step after the policy gate** fails a rollout whose plan does not replace the given address, because `-replace` with an address no resource has plans nothing and exits 0 (round 9, B9-05); round 10 narrowed it to exactly a replacement, so a plain destroy fails too.
- **`plan-aws`** keeps a separate concurrency group per event, so a rollout plan does not cancel a push's plan, and it keeps the plan for `apply-aws` on every event but a pull request.
- The Makefile did not change, so the definitive run stands for everything else; the new path was checked with actionlint, a local test of the guard, and the rollout check against a real Terraform plan, not run on GitHub (G17).

## Appendix C. Sources

Fetched 2026-12-05 by [`util/ad-hoc/2026-12-05_fetch_terraform_primer_sources.bash`](../util/ad-hoc/2026-12-05_fetch_terraform_primer_sources.bash) unless noted.

- Terraform release metadata: `https://api.releases.hashicorp.com/v1/releases/terraform`; release notes v1.10.0-v1.17.3: `https://github.com/hashicorp/terraform/releases`.
- Terraform documentation (`https://developer.hashicorp.com/terraform/...`):
  `language/style`, `language/backend/pg`, `language/backend/s3`, `language/state/sensitive-data`, `language/state/workspaces`, `language/resources/provisioners/syntax`, `language/block/check`, `language/tests/mocking`, `language/modules/develop/providers`, `language/resources/terraform-data`, `cli/commands/plan`, `cli/commands/apply`, `cli/config/environment-variables`, `cli/config/config-file`, and `policy` (index, `compare`, `install`, `write/policies`, `write/tests`, `write/examples`).
- Terraform license: `https://github.com/hashicorp/terraform/blob/main/LICENSE` (Business Source License 1.1). OpenTofu: MPL-2.0 (GitHub license API); state encryption: `https://opentofu.org/docs/language/state/encryption/`.
- Provider versions: `https://registry.terraform.io/v1/providers/<namespace>/<name>/versions`. libvirt provider docs and examples at tag `v0.9.9`, and its `internal/provider/domain_resource_test.go` (the serial-console form).
- Canonical, finding Ubuntu AMIs: `https://documentation.ubuntu.com/aws/aws-how-to/instances/find-ubuntu-images/`. Ubuntu cloud images: `https://cloud-images.ubuntu.com/releases/resolute/release/`.
- GitHub Actions: secure use (self-hosted runners), OIDC concepts, deployments and environments (`https://docs.github.com/en/actions/...`); each pinned action's `action.yml` at its commit.
- Docker: packet filtering and firewalls, and the Linux post-installation steps (`https://docs.docker.com/engine/...`).
- The Linux kernel's IP sysctl documentation (`https://docs.kernel.org/networking/ip-sysctl.html`).
- Source files the text cites, which the fetch script saves under `source-files/`: the libvirt provider's `internal/provider/domain_resource.go` (v0.9.9), the AWS provider's EC2 instance and security-group resources (v6.75.0), OpenSSH's `sshconnect2.c` (V_10_2_P1), and the `docker-entrypoint.sh` of the pinned `postgres` image, read from the image itself. Beside them it saves the libvirt provider's `cloudinit_disk_resource.go` and Terraform's `pg` backend `client.go` (v1.17.3).
  The script gained the `source-files/` step after the 2026-12-05 fetch, so that step was run on 2026-12-19. Each file is pinned by tag or image digest, and each is byte-identical to the copy the validators checked the text against.
- Tool releases: GitHub `releases/latest` for Conftest, OPA, TFLint, Checkov, Trivy, setup-terraform, pre-commit-terraform, Terragrunt, Atlantis, actionlint, OpenTofu; `api.releases.hashicorp.com` for `tfpolicy` and `tfpolicy-plugin`.
- Related Juniper primers: [`JUNIPER_2026-08-13_JUNIPER-ECOSYSTEM_API-DESIGN-AND-IMPLEMENTATION-PRIMER.md`](JUNIPER_2026-08-13_JUNIPER-ECOSYSTEM_API-DESIGN-AND-IMPLEMENTATION-PRIMER.md), and the Kubernetes primer `JUNIPER_2026-09-24_JUNIPER-ECOSYSTEM_KUBERNETES-PRIMER.md`, which now lives in the private juniper-k8s repository.

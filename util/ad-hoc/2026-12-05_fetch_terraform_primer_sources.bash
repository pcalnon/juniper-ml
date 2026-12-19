#!/usr/bin/env bash
#####################################################################################################################################################################################################
# Project:       Juniper
# Sub-Project:   juniper-ml
# Application:   util/ad-hoc
# Purpose:       Rebuild the primary-source cache that the Terraform primer was verified against
#                (notes/JUNIPER_2026-12-05_JUNIPER-ECOSYSTEM_TERRAFORM-PRIMER.md, section 0.2, "How the claims were verified").
#
# Author:        Paul Calnon
# Version:       0.1.0
# File Name:     2026-12-05_fetch_terraform_primer_sources.bash
# File Path:     util/ad-hoc/
#
# Date Created:  2026-12-05
# Last Modified: 2026-12-05
#
# License:       MIT License
# Copyright:     Copyright (c) 2024-2026 Paul Calnon
#
# Usage:
#   bash util/ad-hoc/2026-12-05_fetch_terraform_primer_sources.bash [OUT_DIR]
#   OUT_DIR defaults to tmp/terraform-primer/sources under the repository root (gitignored), never the system temp directory.
#
# What it fetches (all public, unauthenticated, read-only):
#   - Terraform release metadata (api.releases.hashicorp.com) and the v1.10..v1.17 release notes (GitHub)
#   - provider version lists from registry.terraform.io
#   - the libvirt provider's docs and examples at the pinned tag
#   - the Terraform policy documentation pages (developer.hashicorp.com), stripped to text
#   - the Ubuntu 26.04 cloud-image SHA256SUMS
#
# Re-running it on a later date fetches LATER data: the primer records what it saw on 2026-12-05.
#####################################################################################################################################################################################################
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
OUT_DIR="${1:-${REPO_ROOT}/tmp/terraform-primer/sources}"
LIBVIRT_TAG="v0.9.9"
mkdir -p "${OUT_DIR}/libvirt-${LIBVIRT_TAG#v}" "${OUT_DIR}/policy-docs"
cd "${OUT_DIR}"

fetch() { curl -fsSL --retry 3 "$1" -o "$2"; }

# 1. Terraform releases and release notes.
fetch "https://api.releases.hashicorp.com/v1/releases/terraform?limit=20" terraform_releases.json
for product in tfpolicy tfpolicy-plugin; do
    fetch "https://api.releases.hashicorp.com/v1/releases/${product}?limit=5" "${product}_releases.json"
done
for v in 1.10.0 1.11.0 1.12.0 1.13.0 1.14.0 1.15.0 1.16.0 1.17.0 1.17.1 1.17.2 1.17.3; do
    fetch "https://api.github.com/repos/hashicorp/terraform/releases/tags/v${v}" "tf_release_v${v}.json"
done

# 2. Provider version lists.
for p in dmacvicar/libvirt hashicorp/aws hashicorp/cloudinit hashicorp/random hashicorp/tls hashicorp/local; do
    fetch "https://registry.terraform.io/v1/providers/${p}/versions" "registry_${p//\//_}.json"
done

# 3. Latest releases of the surrounding tools.
for r in opentofu/opentofu open-policy-agent/conftest open-policy-agent/opa terraform-linters/tflint bridgecrewio/checkov aquasecurity/trivy hashicorp/setup-terraform antonbabenko/pre-commit-terraform gruntwork-io/terragrunt runatlantis/atlantis rhysd/actionlint; do
    fetch "https://api.github.com/repos/${r}/releases/latest" "gh_${r//\//_}_latest.json"
done

# 4. The libvirt provider's documentation and examples at the pinned tag.
for f in docs/index.md docs/transports.md docs/schema-mapping.md docs/resources/cloudinit_disk.md docs/resources/domain.md docs/resources/network.md docs/resources/pool.md docs/resources/volume.md examples/two_vms_with_cloudinit.tf examples/domain_with_autostart.tf examples/domain_with_network.tf; do
    fetch "https://raw.githubusercontent.com/dmacvicar/terraform-provider-libvirt/${LIBVIRT_TAG}/${f}" "libvirt-${LIBVIRT_TAG#v}/${f//\//_}"
done

# 5. Terraform policy documentation, reduced to text (the pages are server-rendered HTML).
for page in "" compare install write write/policies write/tests write/examples write/plugins; do
    name="${page:-index}"
    fetch "https://developer.hashicorp.com/terraform/policy${page:+/${page}}" "policy-docs/${name//\//_}.html"
    python3 -I - "policy-docs/${name//\//_}.html" <<'PY'
import html, re, sys
path = sys.argv[1]
text = open(path, encoding="utf-8").read()
main = re.search(r"<main.*?</main>", text, re.S)
body = main.group(0) if main else text
body = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", body, flags=re.S)
body = re.sub(r"<[^>]+>", "\n", body)
lines = [line.strip() for line in html.unescape(body).split("\n") if line.strip()]
open(path[:-5] + ".txt", "w", encoding="utf-8").write("\n".join(lines) + "\n")
PY
done

# 5b. Terraform language / CLI documentation pages the primer cites, reduced to text the same way.
mkdir -p tf-docs
for page in language/style language/backend/pg language/backend/s3 language/state/locking language/tests language/tests/mocking \
            language/resources/provisioners/syntax language/validate language/block/moved language/block/removed language/block/import \
            language/files/dependency-lock language/values/variables language/expressions/operators cli/commands/plan cli/config/environment-variables \
            internals/json-format language/meta-arguments/lifecycle language/modules/develop/structure language/state/sensitive-data \
            cli/commands/providers/lock language/functions/coalesce cli/commands/apply language/state/workspaces \
            language/resources/terraform-data cli/workspaces language/block/check language/providers/configuration \
            language/resources/ephemeral language/modules/sources cli/config/config-file language/modules/develop/providers; do
    fetch "https://developer.hashicorp.com/terraform/${page}" "tf-docs/${page//\//_}.html" || { echo "WARN: no page at terraform/${page}" >&2; continue; }
    python3 -I - "tf-docs/${page//\//_}.html" <<'PY'
import html, re, sys
path = sys.argv[1]
text = open(path, encoding="utf-8").read()
main = re.search(r"<main.*?</main>", text, re.S)
body = main.group(0) if main else text
body = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", body, flags=re.S)
body = re.sub(r"<[^>]+>", "\n", body)
lines = [line.strip() for line in html.unescape(body).split("\n") if line.strip()]
open(path[:-5] + ".txt", "w", encoding="utf-8").write("\n".join(lines) + "\n")
PY
done

# 5c. action.yml of every GitHub Action the example workflow pins, at the pinned commit.
mkdir -p actions
for pin in actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 \
           hashicorp/setup-terraform@dfe3c3f87815947d99a8997f908cb6525fc44e9e \
           aws-actions/configure-aws-credentials@dc15517bef6b1d2dbba9c6871a971c61ecfbc08e \
           actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9 \
           actions/download-artifact@9000827ccba6bdab643e8b6fd33ac0654aef8333; do
    repo="${pin%@*}"; sha="${pin#*@}"
    fetch "https://raw.githubusercontent.com/${repo}/${sha}/action.yml" "actions/${repo//\//_}.action.yml"
done

# 5d. Canonical's page on finding Ubuntu AMIs (the SSM parameter path template).
fetch "https://documentation.ubuntu.com/aws/aws-how-to/instances/find-ubuntu-images/" canonical_find_ubuntu_images_aws.html

# 5e. Licenses (SPDX ids from the GitHub API), OpenTofu's state-encryption page, GitHub Actions security guidance.
for r in hashicorp/terraform opentofu/opentofu dmacvicar/terraform-provider-libvirt; do
    fetch "https://api.github.com/repos/${r}/license" "license_${r//\//_}.json" || echo "WARN: GitHub reports no license file for ${r}" >&2
done
mkdir -p other-docs
for u in "https://opentofu.org/docs/language/state/encryption/|opentofu_state_encryption" \
         "https://opentofu.org/docs/cli/commands/test/|tofu_test" \
         "https://opentofu.org/docs/language/ephemerality/write-only-attributes/|tofu_write_only" \
         "https://opentofu.org/docs/language/ephemerality/ephemeral-resources/|tofu_ephemeral_resources" \
         "https://docs.github.com/en/actions/reference/security/secure-use|gha_secure_use" \
         "https://docs.github.com/en/actions/concepts/security/openid-connect|gha_oidc" \
         "https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments|gha_environments" \
         "https://docs.docker.com/engine/network/packet-filtering-firewalls/|docker_packet_filtering" \
         "https://docs.docker.com/engine/install/linux-postinstall/|docker_linux_postinstall" \
         "https://docs.kernel.org/networking/ip-sysctl.html|kernel_ip_sysctl"; do
    fetch "${u%%|*}" "other-docs/${u##*|}.html" || { echo "WARN: could not fetch ${u%%|*}" >&2; continue; }
    python3 -I - "other-docs/${u##*|}.html" <<'PY'
import html, re, sys
path = sys.argv[1]
text = html.unescape(open(path, encoding="utf-8").read())
text = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", text, flags=re.S)
text = re.sub(r"<[^>]+>", "\n", text)
open(path[:-5] + ".txt", "w", encoding="utf-8").write(" ".join(text.split()) + "\n")
PY
done

# 5f. Source files the primer cites: the libvirt provider's cloud-init disk resource and Terraform's pg backend client.
fetch "https://raw.githubusercontent.com/dmacvicar/terraform-provider-libvirt/${LIBVIRT_TAG}/internal/provider/cloudinit_disk_resource.go" "libvirt-${LIBVIRT_TAG#v}/cloudinit_disk_resource.go"
fetch "https://raw.githubusercontent.com/dmacvicar/terraform-provider-libvirt/${LIBVIRT_TAG}/internal/provider/domain_resource_test.go" "libvirt-${LIBVIRT_TAG#v}/domain_resource_test.go"
fetch "https://raw.githubusercontent.com/hashicorp/terraform/v1.17.3/internal/backend/remote-state/pg/client.go" tf_pg_client_v1.17.3.go
# 5g. The other source files the primer's text and Appendix C cite: the libvirt provider's domain resource, the AWS
#     provider's EC2 instance and security-group resources, and OpenSSH's client key ordering. Tolerant: a failure warns.
mkdir -p source-files
for u in "dmacvicar/terraform-provider-libvirt/${LIBVIRT_TAG}/internal/provider/domain_resource.go|libvirt_${LIBVIRT_TAG}_domain_resource.go" \
         "hashicorp/terraform-provider-aws/v6.75.0/internal/service/ec2/ec2_instance.go|aws_v6.75.0_ec2_instance.go" \
         "hashicorp/terraform-provider-aws/v6.75.0/internal/service/ec2/vpc_security_group.go|aws_v6.75.0_vpc_security_group.go" \
         "hashicorp/terraform-provider-aws/v6.75.0/internal/service/ec2/vpc_security_group_ingress_rule.go|aws_v6.75.0_vpc_security_group_ingress_rule.go" \
         "openssh/openssh-portable/V_10_2_P1/sshconnect2.c|openssh_V_10_2_P1_sshconnect2.c"; do
    fetch "https://raw.githubusercontent.com/${u%%|*}" "source-files/${u##*|}" || echo "WARN: could not fetch ${u%%|*}" >&2
done
# The state database's entrypoint, read from the pinned image itself (needs Docker; pulls the image if it is missing).
PG_IMAGE="postgres@sha256:64c8b0d31e4ab6ea665e8426ea406a94bf52de3c05b3a4a8bf713704eefa9328"
docker run --rm --entrypoint cat "$PG_IMAGE" /usr/local/bin/docker-entrypoint.sh > source-files/postgres_pinned_docker-entrypoint.sh \
    || echo "WARN: could not read the entrypoint of $PG_IMAGE (is Docker available?)" >&2
fetch "https://api.github.com/repos/dmacvicar/terraform-provider-libvirt/releases/tags/v0.9.1" libvirt_release_v0.9.1.json

# 6. Ubuntu 26.04 ("resolute") cloud image checksums: the moving release/ and the dated build the primer used.
fetch "https://cloud-images.ubuntu.com/releases/resolute/release/SHA256SUMS" ubuntu-26.04-SHA256SUMS
fetch "https://cloud-images.ubuntu.com/releases/resolute/release-20261129/SHA256SUMS" ubuntu-26.04-release-20261129-SHA256SUMS

date -u +"fetched_at=%Y-%m-%dT%H:%M:%SZ" > FETCHED_AT
echo "sources cached in ${OUT_DIR}"

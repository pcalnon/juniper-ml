#!/usr/bin/env bash
#####################################################################################################################################################################################################
# Project:       Juniper
# Sub-Project:   juniper-ml
# Application:   util/ad-hoc
# Purpose:       Download and VERIFY the exact tool versions the Terraform primer's worked example was executed with
#                (notes/JUNIPER_2026-12-05_JUNIPER-ECOSYSTEM_TERRAFORM-PRIMER.md, sections 0.3 and 9.3), into a private bin dir.
#
# Author:        Paul Calnon
# Version:       0.1.0
# File Name:     2026-12-05_bootstrap_terraform_primer_tools.bash
# File Path:     util/ad-hoc/
#
# Date Created:  2026-12-05
# Last Modified: 2026-12-05
#
# License:       MIT License
# Copyright:     Copyright (c) 2024-2026 Paul Calnon
#
# Usage:
#   bash util/ad-hoc/2026-12-05_bootstrap_terraform_primer_tools.bash [WORK_DIR]
#   WORK_DIR defaults to tmp/terraform-primer under the repository root (gitignored). Binaries land in WORK_DIR/bin; nothing is installed system-wide.
#
# Verification:
#   - HashiCorp products (terraform, tfpolicy, tfpolicy-plugin): the SHA256SUMS file's detached signature is checked against
#     HashiCorp's release key, imported into a PRIVATE keyring (WORK_DIR/gnupg, never ~/.gnupg) and pinned by full fingerprint;
#     then the archive's SHA-256 is checked against that signed SHA256SUMS.
#   - conftest, tflint, actionlint: the archive's SHA-256 is checked against the release's checksums file (integrity against
#     the release page, not a signature; tflint's cosign keyless signature is NOT checked here).
# Any mismatch aborts the script (set -e).
#####################################################################################################################################################################################################
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
WORK_DIR="${1:-${REPO_ROOT}/tmp/terraform-primer}"
BIN_DIR="${WORK_DIR}/bin"
DL_DIR="${WORK_DIR}/downloads"
export GNUPGHOME="${WORK_DIR}/gnupg"

TERRAFORM_VERSION="1.17.3"
TFPOLICY_VERSION="0.5.0"
CONFTEST_VERSION="0.71.1"
TFLINT_VERSION="0.66.0"
ACTIONLINT_VERSION="1.7.12"
HASHICORP_FPR="C874011F0AB405110D02105534365D9472D7468F"

mkdir -p "${BIN_DIR}" "${DL_DIR}" "${GNUPGHOME}"
chmod 700 "${GNUPGHOME}"
cd "${DL_DIR}"

fetch() { curl -fsSL --retry 3 "$1" -o "$2"; }

# HashiCorp release key: fetch over HTTPS from hashicorp.com, import into the private keyring, pin the fingerprint.
fetch "https://www.hashicorp.com/.well-known/pgp-key.txt" hashicorp-pgp-key.txt
gpg --batch --quiet --import hashicorp-pgp-key.txt
actual_fpr="$(gpg --batch --with-colons --fingerprint security@hashicorp.com | awk -F: '/^fpr/ {print $10; exit}')"
if [[ "${actual_fpr}" != "${HASHICORP_FPR}" ]]; then
    echo "FATAL: HashiCorp key fingerprint ${actual_fpr} != pinned ${HASHICORP_FPR}" >&2
    exit 1
fi

hashicorp_product() {  # $1 = product, $2 = version, $3 = binary name inside the zip
    local product="$1" version="$2" binary="$3"
    local base="https://releases.hashicorp.com/${product}/${version}"
    local zip="${product}_${version}_linux_amd64.zip"
    fetch "${base}/${zip}" "${zip}"
    fetch "${base}/${product}_${version}_SHA256SUMS" "${product}_${version}_SHA256SUMS"
    fetch "${base}/${product}_${version}_SHA256SUMS.sig" "${product}_${version}_SHA256SUMS.sig"
    gpg --batch --verify "${product}_${version}_SHA256SUMS.sig" "${product}_${version}_SHA256SUMS"
    grep " ${zip}\$" "${product}_${version}_SHA256SUMS" | sha256sum -c -
    unzip -o -q "${zip}" "${binary}" -d "${BIN_DIR}"
}

hashicorp_product terraform "${TERRAFORM_VERSION}" terraform
hashicorp_product tfpolicy "${TFPOLICY_VERSION}" tfpolicy
hashicorp_product tfpolicy-plugin "${TFPOLICY_VERSION}" tfpolicy-plugin

github_tarball() {  # $1 = repo, $2 = tag, $3 = asset, $4 = checksums asset, $5 = binary name inside the archive
    local repo="$1" tag="$2" asset="$3" sums="$4" binary="$5"
    local base="https://github.com/${repo}/releases/download/${tag}"
    fetch "${base}/${asset}" "${asset}"
    fetch "${base}/${sums}" "${repo//\//_}_${sums}"
    grep " ${asset}\$" "${repo//\//_}_${sums}" | sha256sum -c -
    case "${asset}" in
        *.tar.gz) tar -xzf "${asset}" -C "${BIN_DIR}" "${binary}" ;;
        *.zip) unzip -o -q "${asset}" "${binary}" -d "${BIN_DIR}" ;;
    esac
}

github_tarball open-policy-agent/conftest "v${CONFTEST_VERSION}" "conftest_${CONFTEST_VERSION}_Linux_x86_64.tar.gz" checksums.txt conftest
github_tarball terraform-linters/tflint "v${TFLINT_VERSION}" tflint_linux_amd64.zip checksums.txt tflint
github_tarball rhysd/actionlint "v${ACTIONLINT_VERSION}" "actionlint_${ACTIONLINT_VERSION}_linux_amd64.tar.gz" "actionlint_${ACTIONLINT_VERSION}_checksums.txt" actionlint

chmod 755 "${BIN_DIR}"/*
for tool in terraform tfpolicy conftest tflint actionlint; do
    printf '%-12s ' "${tool}"
    "${BIN_DIR}/${tool}" --version 2>/dev/null | head -1 || "${BIN_DIR}/${tool}" version 2>/dev/null | head -1
done
echo "tools verified into ${BIN_DIR}"

#!/usr/bin/env bash
# Install Ollama on Linux from a checksum-verified GitHub release, with a hardened systemd unit.
#
# Project:    juniper-ml
# Sub-Project: local LLM hosting (Ollama)
# Author:     Paul Calnon (authored via Amp)
# Created:    2026-12-15
# Status:     permanent utility
# Related:    notes/JUNIPER_2026-12-15_JUNIPER-ECOSYSTEM_OLLAMA-LOCAL-LLM-INSTALL-AND-INTEGRATION-PLAN.md (§1, §3);
#             resources/install_ollama.bash (the official installer this replaces)
#
# Performs the official installer's Linux steps (resources/install_ollama.bash), with three changes:
#   - the release tarball is verified against the release's sha256sum.txt before anything is
#     extracted, and its member list is checked to stay inside bin/ and lib/ollama/;
#   - the systemd unit carries a fixed PATH instead of the invoking shell's;
#   - a drop-in adds sandboxing (NoNewPrivileges, ProtectSystem=strict, ...) and binds localhost.
# It never installs GPU drivers: the NVIDIA driver must already work (nvidia-smi).
#
# Usage:
#   bash util/ollama/install_ollama_verified.bash [--version X.Y.Z] [--download-only | --dry-run]
#   bash util/ollama/install_ollama_verified.bash --uninstall [--dry-run]
#   bash util/ollama/install_ollama_verified.bash --config-only [--dry-run]
#
#   --download-only  download and verify into the primary checkout's tmp/ollama/<version>/; no sudo
#   --dry-run        verify, then print each privileged command instead of running it
#   --uninstall      stop and remove the service, binary, libraries, user and models
#   --config-only    rewrite the unit and its drop-in and restart the service; touch nothing else
#
# Run it from a terminal: the privileged steps call sudo, which asks for a password.
# Downloads live under the primary checkout's tmp/ (never the system temp dir; AGENTS.md).
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OLLAMA_VERSION="0.40.22"
MODE="install"
DRY_RUN=0
ASSET="ollama-linux-amd64.tar.zst"
PREFIX="/usr/local"
OLLAMA_HOME="/usr/share/ollama"
UNIT="/etc/systemd/system/ollama.service"
DROPIN_DIR="/etc/systemd/system/ollama.service.d"
DROPIN="${DROPIN_DIR}/10-juniper.conf"

die() { echo "install_ollama_verified: ERROR: $*" >&2; exit 1; }
say() { echo ">>> $*" >&2; }

while [ $# -gt 0 ]; do
    case "$1" in
        --version) OLLAMA_VERSION="${2:?--version needs a value}"; shift 2 ;;
        --download-only) MODE="download"; shift ;;
        --uninstall) MODE="uninstall"; shift ;;
        --config-only) MODE="config"; shift ;;
        --dry-run) DRY_RUN=1; shift ;;
        -h|--help) sed -n '2,28p' "$0"; exit 0 ;;
        *) die "unknown argument: $1" ;;
    esac
done

# Privileged command runner: prints instead of running under --dry-run.
priv() {
    if [ "$DRY_RUN" -eq 1 ]; then
        printf '[dry-run] sudo'; printf ' %q' "$@"; printf '\n'
    else
        sudo "$@"
    fi
}

# Write stdin to a root-owned file (mode 0644).
priv_write() {
    local dest="$1"
    if [ "$DRY_RUN" -eq 1 ]; then
        echo "[dry-run] write ${dest}:"; sed 's/^/    /'
    else
        # Stage the file, then install it. `sudo install /dev/stdin` failed under Ubuntu 26.04's sudo-rs
        # ("install: No such file or directory") when sudo had to prompt for a password.
        local stage_dir staged
        stage_dir="$(bash "${SCRIPT_DIR}/../juniper_repo_tmp.bash" "$SCRIPT_DIR")/ollama/staged-config"
        mkdir -p "$stage_dir"
        staged="${stage_dir}/$(basename "$dest")"
        cat > "$staged"
        sudo install -o0 -g0 -m644 "$staged" "$dest"
    fi
}

uninstall() {
    say "Uninstalling Ollama"
    if systemctl list-unit-files ollama.service >/dev/null 2>&1; then
        priv systemctl disable --now ollama || true
    fi
    priv rm -f "$UNIT"
    priv rm -rf "$DROPIN_DIR"
    priv systemctl daemon-reload
    priv rm -f "${PREFIX}/bin/ollama"
    priv rm -rf "${PREFIX}/lib/ollama"
    if id ollama >/dev/null 2>&1; then
        priv userdel -r ollama || true
    fi
    if getent group ollama >/dev/null 2>&1; then
        priv groupdel ollama || true
    fi
    say "Uninstall complete"
}

write_config() {
    say "Writing ${UNIT} and ${DROPIN}"
    priv_write "$UNIT" <<EOF
[Unit]
Description=Ollama Service
After=network-online.target
Wants=network-online.target

[Service]
ExecStart=${PREFIX}/bin/ollama serve
User=ollama
Group=ollama
Restart=always
RestartSec=3
Environment="PATH=${PREFIX}/bin:/usr/bin:/bin"

[Install]
WantedBy=multi-user.target
EOF
    priv install -o0 -g0 -m755 -d "$DROPIN_DIR"
    priv_write "$DROPIN" <<EOF
# Juniper settings for Ollama. Plan: juniper-ml notes/JUNIPER_2026-12-15_JUNIPER-ECOSYSTEM_OLLAMA-LOCAL-LLM-INSTALL-AND-INTEGRATION-PLAN.md §3.3
[Service]
NoNewPrivileges=true
ProtectSystem=strict
ProtectHome=true
PrivateTmp=true
ReadWritePaths=${OLLAMA_HOME}
Environment="OLLAMA_HOST=127.0.0.1:11434"
Environment="OLLAMA_MAX_LOADED_MODELS=1"
Environment="OLLAMA_NUM_PARALLEL=1"
# Flash attention and an 8-bit KV cache roughly halve the cache, so an 8B model at 8k-16k context
# stays on the 8 GiB GPU; at the defaults qwen3:8b spilled to the CPU even at 8k (plan §5).
Environment="OLLAMA_FLASH_ATTENTION=1"
Environment="OLLAMA_KV_CACHE_TYPE=q8_0"
EOF

    priv systemctl daemon-reload
    priv systemctl enable ollama
    priv systemctl restart ollama
}

if [ "$MODE" = "uninstall" ]; then
    uninstall
    exit 0
fi
if [ "$MODE" = "config" ]; then
    write_config
    say "Rewrote ${UNIT} and ${DROPIN}; service restarted"
    exit 0
fi

[ "$(uname -s)" = "Linux" ] || die "Linux only"
[ "$(uname -m)" = "x86_64" ] || die "this script handles ${ASSET} (x86_64) only"
for tool in curl sha256sum tar /usr/bin/zstd; do
    command -v "$tool" >/dev/null || die "missing ${tool} (for zstd: sudo apt-get install zstd)"
done

# Download and verify (unprivileged).
repo_tmp="$(bash "${SCRIPT_DIR}/../juniper_repo_tmp.bash" "$SCRIPT_DIR")" || die "cannot resolve the repo tmp/ directory"
dl_dir="${repo_tmp}/ollama/${OLLAMA_VERSION}"
mkdir -p "$dl_dir"
base_url="https://github.com/ollama/ollama/releases/download/v${OLLAMA_VERSION}"

say "Fetching sha256sum.txt for v${OLLAMA_VERSION}"
curl --fail --silent --show-error --location -o "${dl_dir}/sha256sum.txt" "${base_url}/sha256sum.txt"
expected="$(awk -v a="$ASSET" '{ f=$2; sub(/^\*?\.?\/?/, "", f) } f==a { print $1 }' "${dl_dir}/sha256sum.txt")"
[[ "$expected" =~ ^[0-9a-f]{64}$ ]] || die "no sha256 for ${ASSET} in sha256sum.txt"

verify() { [ -f "${dl_dir}/${ASSET}" ] && [ "$(sha256sum "${dl_dir}/${ASSET}" | awk '{print $1}')" = "$expected" ]; }
if verify; then
    say "${ASSET} already downloaded and verified"
else
    say "Downloading ${ASSET}"
    curl --fail --show-error --location --progress-bar -o "${dl_dir}/${ASSET}.part" "${base_url}/${ASSET}"
    mv "${dl_dir}/${ASSET}.part" "${dl_dir}/${ASSET}"
    verify || die "sha256 mismatch for ${ASSET}: expected ${expected}; the file is left at ${dl_dir}/${ASSET} for inspection"
fi
say "sha256 verified: ${expected}"

# Refuse an archive with members outside bin/ and lib/ollama/, a '..' component, a link whose
# target is not a sibling file name, optionally './'-prefixed (a link out of the tree), or any member that is not a regular
# file, directory or symlink. The lists go to files, so no grep reads a pipe tar still writes.
say "Checking archive members"
/usr/bin/zstd -dc "${dl_dir}/${ASSET}" | tar -tf - > "${dl_dir}/members.txt"
/usr/bin/zstd -dc "${dl_dir}/${ASSET}" | tar -tvf - > "${dl_dir}/members-verbose.txt"
bad="$(grep -Ev '^(\./)?(bin/?|bin/ollama|lib/?|lib/ollama(/[^/]+)*/?)$' "${dl_dir}/members.txt" || true)"
bad+="$(grep -E '(^|/)\.\.(/|$)' "${dl_dir}/members.txt" || true)"
bad+="$(grep -Ev '^[-dl]' "${dl_dir}/members-verbose.txt" || true)"
bad+="$(grep -E '^l' "${dl_dir}/members-verbose.txt" | sed -E 's/.* -> //' | grep -Ev '^(\./)?[A-Za-z0-9._+-]+$' | grep -Ev '^\.\.?$' || true)"
[ -z "$bad" ] || die "unexpected archive members: $(echo "$bad" | head -5 | tr '\n' ' ')"
grep -Eqx '(\./)?bin/ollama' "${dl_dir}/members.txt" || die "archive has no bin/ollama"

if [ "$MODE" = "download" ]; then
    say "Download-only: verified archive at ${dl_dir}/${ASSET}"
    exit 0
fi

if ! nvidia-smi >/dev/null 2>&1; then
    say "WARNING: nvidia-smi is missing or failing; Ollama will run on the CPU (this script installs no drivers)"
fi

# Install (privileged), mirroring resources/install_ollama.bash.
if [ -d "${PREFIX}/lib/ollama" ]; then
    say "Removing previous ${PREFIX}/lib/ollama"
    priv rm -rf "${PREFIX}/lib/ollama"
fi
say "Extracting into ${PREFIX}"
priv install -o0 -g0 -m755 -d "${PREFIX}/bin" "${PREFIX}/lib/ollama"
if [ "$DRY_RUN" -eq 1 ]; then
    echo "[dry-run] zstd -dc ${dl_dir}/${ASSET} | sudo tar -xf - -C ${PREFIX} --no-same-owner"
else
    /usr/bin/zstd -dc "${dl_dir}/${ASSET}" | sudo tar -xf - -C "$PREFIX" --no-same-owner
fi

if ! id ollama >/dev/null 2>&1; then
    say "Creating system user ollama (home ${OLLAMA_HOME})"
    priv useradd -r -s /usr/sbin/nologin -U -m -d "$OLLAMA_HOME" ollama
fi
for group in render video; do
    if getent group "$group" >/dev/null 2>&1; then
        priv usermod -a -G "$group" ollama
    fi
done
invoking_user="${SUDO_USER:-$(id -un)}"
say "Adding ${invoking_user} to group ollama (takes effect at next login)"
priv usermod -a -G ollama "$invoking_user"

write_config
say "Installed Ollama v${OLLAMA_VERSION}; API at http://127.0.0.1:11434. Verify with util/ollama/verify_ollama.bash"

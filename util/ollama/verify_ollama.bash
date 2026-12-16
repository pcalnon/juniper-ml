#!/usr/bin/env bash
# The check functions below are called indirectly, through check().
# shellcheck disable=SC2329
# Verify an Ollama install made by util/ollama/install_ollama_verified.bash.
#
# Project:    juniper-ml
# Sub-Project: local LLM hosting (Ollama)
# Author:     Paul Calnon (authored via Amp)
# Created:    2026-12-15
# Status:     permanent utility
# Related:    notes/JUNIPER_2026-12-15_JUNIPER-ECOSYSTEM_OLLAMA-LOCAL-LLM-INSTALL-AND-INTEGRATION-PLAN.md (§4)
#
# Usage:
#   bash util/ollama/verify_ollama.bash [--version X.Y.Z] [--smoke [MODEL]]
#
#   --smoke [MODEL]  also pull MODEL (default qwen2.5-coder:1.5b, about 1 GB), run one prompt, check
#                    that `ollama ps` reports it 100% on the GPU, and make one Anthropic-API tool call
#
# Needs no sudo. Exit code: 0 when every check passes, 1 otherwise. Rerun after every upgrade.
set -uo pipefail

EXPECTED_VERSION="0.40.22"
SMOKE_MODEL=""
API="http://127.0.0.1:11434"

while [ $# -gt 0 ]; do
    case "$1" in
        --version) EXPECTED_VERSION="${2:?--version needs a value}"; shift 2 ;;
        --smoke)
            SMOKE_MODEL="qwen2.5-coder:1.5b"
            if [ $# -gt 1 ] && [ "${2#--}" = "$2" ]; then SMOKE_MODEL="$2"; shift; fi
            shift ;;
        -h|--help) sed -n '2,18p' "$0"; exit 0 ;;
        *) echo "verify_ollama: unknown argument: $1" >&2; exit 2 ;;
    esac
done

failures=0
check() {  # check NAME CONDITION-COMMAND...
    local name="$1"; shift
    if "$@"; then echo "PASS  ${name}"; else echo "FAIL  ${name}"; failures=$((failures + 1)); fi
}
warn_check() {  # like check, but a miss is a warning: it measures the model, not the install
    local name="$1"; shift
    if "$@"; then echo "PASS  ${name}"; else echo "WARN  ${name}"; fi
}

# Output is read into a variable before grep. `cmd | grep -q` under pipefail reports failure
# whenever grep exits on its first match before cmd finishes writing (cmd dies of SIGPIPE).

# A just-(re)started server spends several seconds discovering GPUs before it listens.
for _ in $(seq 1 30); do
    curl -fsS "${API}/api/version" >/dev/null 2>&1 && break
    sleep 1
done

binary_version() { local out; out="$(ollama --version 2>/dev/null)"; grep -q "${EXPECTED_VERSION}" <<<"$out"; }
service_active() { [ "$(systemctl is-active ollama 2>/dev/null)" = "active" ]; }
service_path() { local out; out="$(systemctl show ollama -p Environment 2>/dev/null)"; grep -Eq 'PATH=/usr/local/bin:/usr/bin:/bin( |$)' <<<"$out"; }
hardening() { [ "$(systemctl show ollama -p ProtectSystem --value 2>/dev/null)" = "strict" ]; }
tuned_kv() {
    local out
    out="$(systemctl show ollama -p Environment 2>/dev/null)"
    grep -q 'OLLAMA_FLASH_ATTENTION=1' <<<"$out" && grep -q 'OLLAMA_KV_CACHE_TYPE=q8_0' <<<"$out"
}
localhost_only() {
    local listeners
    listeners="$(ss -ltnH 'sport = :11434' 2>/dev/null | awk '{print $4}')"
    [ -n "$listeners" ] && ! grep -qv '^127\.0\.0\.1:11434$' <<<"$listeners"
}
api_version() { local out; out="$(curl -fsS "${API}/api/version" 2>/dev/null)"; grep -q "\"${EXPECTED_VERSION}\"" <<<"$out"; }
gpu_detected() { local out; out="$(journalctl -u ollama -b --no-pager 2>/dev/null)"; grep -Eq 'msg="inference compute".* library=CUDA' <<<"$out"; }

check "binary reports v${EXPECTED_VERSION}" binary_version
check "ollama.service is active" service_active
check "unit PATH is the fixed three entries" service_path
check "hardening drop-in applied (ProtectSystem=strict)" hardening
check "flash attention and 8-bit KV cache set (--config-only)" tuned_kv
check "listens on 127.0.0.1:11434 only" localhost_only
check "API /api/version answers v${EXPECTED_VERSION}" api_version
check "service log shows the CUDA GPU (journal access needs group adm or systemd-journal)" gpu_detected

if [ -n "$SMOKE_MODEL" ]; then
    smoke_pull() { ollama pull "$SMOKE_MODEL" >/dev/null 2>&1; }
    # Through the API, not `ollama run`, whose output interleaves terminal control codes with tokens.
    smoke_run() {
        local out
        out="$(curl -fsS "${API}/api/generate" -H 'Content-Type: application/json' \
            -d "{\"model\": \"${SMOKE_MODEL}\", \"stream\": false, \"prompt\": \"Write a Python function that reverses a string. Reply with code only.\"}" 2>/dev/null)"
        grep -q 'def ' <<<"$out"
    }
    smoke_gpu() { local out; out="$(ollama ps 2>/dev/null)"; grep -F "$SMOKE_MODEL" <<<"$out" | grep -q '100% GPU'; }
    tool_reply=""
    smoke_endpoint() {
        tool_reply="$(curl -fsS "${API}/v1/messages" -H 'Content-Type: application/json' -d @- 2>/dev/null <<EOF
{"model": "${SMOKE_MODEL}", "max_tokens": 256,
 "tools": [{"name": "get_weather", "description": "Get the current weather for a city",
            "input_schema": {"type": "object", "properties": {"city": {"type": "string"}}, "required": ["city"]}}],
 "messages": [{"role": "user", "content": "Use the get_weather tool for Chicago."}]}
EOF
)"
        grep -q '"type":"message"' <<<"$tool_reply"
    }
    smoke_tool_use() { grep -q '"type":"tool_use"' <<<"$tool_reply"; }
    check "pull ${SMOKE_MODEL}" smoke_pull
    check "${SMOKE_MODEL} answers with code" smoke_run
    check "${SMOKE_MODEL} runs 100% on the GPU" smoke_gpu
    check "Anthropic /v1/messages answers a request carrying a tool" smoke_endpoint
    warn_check "${SMOKE_MODEL} emits a structured tool_use block (small models often reply in text)" smoke_tool_use
fi

if [ "$failures" -eq 0 ]; then echo "All checks passed."; exit 0; fi
echo "${failures} check(s) failed."; exit 1

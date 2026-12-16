# Ollama on yamaguchi: install, local-model selection, and harness integration plan

- **Project**: Juniper ecosystem (host yamaguchi; the plan lives in juniper-ml)
- **Author**: Paul Calnon
- **Date**: 2026-12-15
- **Version**: 0.1.0
- **Status**: Approved by the Overtoad on 2026-12-15 (rulings in §11). Phases 0 to 3 are done (§4.1; juniper-ml#2974). Phase 4 is done: baseline (§5.5) and tuned (§5.6) results, with `qwen2.5-coder:7b` as the drafting model. Route B of Phase 6 is built and registered with Claude Code, Amp and Cursor (§6.2; juniper-ml#2975); route C stays parked. The tuned settings are applied to the system service (§5.6; juniper-ml#2977), and the host record is written (§3.4).

Install Ollama on yamaguchi with a checksum-verified, hardened version of the official installer's steps, then measure which coding models this machine can actually serve, then route simple Juniper tasks to the local model through a triage step, escalating everything else to the cloud model. The goal is to stop spending cloud-model limits on mechanical work, without letting a weaker model touch anything the repo's hazard list protects.

The install itself is small and low-risk. The integration work is the large part, and its main risk is not technical: a small local model on an 8 GiB GPU is far weaker than the cloud models, so the plan gates every integration step on measured speed and quality numbers rather than on assumptions.

---

## 1. Phase 0: the install script is safe to run here, with three fixes (validated)

`resources/install_ollama.bash` (the request named it `install-ollama.bash`; the file on disk uses an underscore) is Ollama's standard Linux/macOS installer: 461 lines, sha256 `8ba4a00b964807fda8dad73910cb6f6c72b72dc3644cbd7a245691cc6a3b616f`. It is wrapped in `main()` so a truncated download cannot run half a script.

### 1.1 What it does on yamaguchi, step by step

The path below was traced through the script against yamaguchi's measured state (Phase 1).

| Step | Action | Privileged | Effect here |
| --- | --- | --- | --- |
| 1 | Picks `BINDIR` as the first of `/usr/local/bin`, `/usr/bin`, `/bin` found in `$PATH` | no | `/usr/local/bin`, so the install root is `/usr/local` |
| 2 | Removes `/usr/local/lib/ollama` if it exists | yes | absent, so nothing is removed |
| 3 | Downloads `ollama-linux-amd64.tar.zst` (1.68 GB for v0.40.22) from `ollama.com/download`, pipes it through `zstd -d` into `sudo tar -x -C /usr/local` | yes | binary at `/usr/local/bin/ollama`, runtime libs under `/usr/local/lib/ollama` |
| 4 | Creates system user and group `ollama`, home `/usr/share/ollama` | yes | new account, shell `/bin/false` |
| 5 | Adds `ollama` to `render` and `video`; adds the invoking user (`pcalnon`) to group `ollama` | yes | takes effect at next login |
| 6 | Writes `/etc/systemd/system/ollama.service`, runs `daemon-reload`, `enable`, `restart` | yes | service listening on `127.0.0.1:11434` |
| 7 | Finds `nvidia-smi` and exits with "NVIDIA GPU installed." | no | **the CUDA branch never runs**: no NVIDIA apt repo, no `cuda-drivers`, no kernel headers, no `dkms`, no `modprobe`, no `/etc/modules-load.d` change |

Step 7 matters most: the driver-install code at the end of the script (apt keyring, `apt-get install cuda-drivers`, `dkms install`) is the only part that could disturb the host's working 580-series driver, and it is unreachable while `nvidia-smi` exists.

### 1.2 Findings

| # | Finding | Severity | Fix |
| --- | --- | --- | --- |
| S1 | **No integrity check.** The tarball is streamed from `ollama.com` straight into `sudo tar`. No checksum or signature is verified, and nothing is pinned. | Medium | Download the release asset from GitHub, verify it against the release's `sha256sum.txt`, then extract (§3). |
| S2 | **The unit bakes the installer's `$PATH` into a system service** (`Environment="PATH=$PATH"`). Today that is 17 entries, including `~/.nvm/...`, the active conda env `JuniperCascor1/bin`, `~/bin`, `~/.cargo/bin` and `~/.local/bin`. A root-managed service running as `ollama` then searches user-owned directories, and its behaviour depends on which conda env happened to be active at install time. | Medium | Write the unit ourselves with a fixed `PATH=/usr/local/bin:/usr/bin:/bin`. |
| S3 | **`zstd` resolves from the active conda env first** (`/opt/miniforge3/envs/JuniperCascor1/bin/zstd`), ahead of the system's `/usr/bin/zstd`, so which binary decompresses the tarball depends on the active env. | Low | Call `/usr/bin/zstd` by absolute path. |
| S4 | No systemd hardening (`NoNewPrivileges`, `ProtectSystem`, `ProtectHome`, `PrivateTmp`). | Low | Add a hardening drop-in (§3.3). |
| S5 | `WantedBy=default.target` on a system unit; `multi-user.target` is conventional. | Cosmetic | Use `multi-user.target`. |
| S6 | `trap install_success EXIT` replaces `trap cleanup EXIT`, so the `mktemp -d` directory is never removed. It is empty on this path, and `mktemp` follows `$TMPDIR`, so it lands in `juniper-ml/tmp/`, not `/tmp`. | Cosmetic | None needed with §3. |

Nothing in the script phones home beyond the download, opens a network listener beyond localhost, or signs in to Ollama's cloud.

## 2. Phase 1: yamaguchi can run small coding models on the GPU and mid-size MoE models split across GPU and RAM (validated)

| Resource | Measured (2026-12-15) | What it means |
| --- | --- | --- |
| OS / kernel | Ubuntu 26.04.1 LTS, 7.0.0-31-generic, systemd running | supported; script takes the systemd path |
| CPU | AMD Ryzen 7 2700, 8 cores / 16 threads (Zen+, AVX2, no AVX-512) | CPU-side layers run, but slowly; DDR4 bandwidth bounds token rate |
| GPU | GeForce RTX 2080, 8192 MiB, compute capability 7.5 | supported: Ollama needs CC ≥ 5.0 and driver ≥ 550 (docs.ollama.com/gpu) |
| Driver | 580.173.02, CUDA 13.0, `nvidia` and `nvidia_uvm` loaded | no driver work needed |
| VRAM free | about 6.8 GiB (1.3 GiB used by the desktop) | a model plus its KV cache must fit in roughly 6 GiB to stay fully on GPU |
| RAM | 92 GiB total, 55 used, 37 available | room for one split MoE model, not two |
| Swap | **20 GiB of 20 used** | **already saturated**; `duplicati-server` alone holds 15 GiB RSS |
| Disk | `/` (NVMe) 258 GB free; `/home` (`/dev/sdb3`) 849 GB free | keep models on the NVMe root, the installer default `/usr/share/ollama/.ollama/models` |
| Existing Ollama | none (no binary, user, unit, or listener on 11434) | clean install |
| Latest release | v0.40.22, published 2026-12-05, with `sha256sum.txt` | pin this version |

**The saturated swap is the one host problem to settle before Phase 4.** Loading a 15 to 20 GB model into RAM while swap is full risks the OOM killer picking a live process. Either reclaim memory first (restart `duplicati-server`, which holds 15 GiB), or limit Phase 4 to GPU-resident models until it is reclaimed.

## 3. Phase 2: install by the script's own steps, with verification and hardening

The install follows the script's steps from §1.1, done by hand so the tarball is verified and the unit is clean. Every helper lives under `util/`, every download under `juniper-ml/tmp/`, never `/tmp` (AGENTS.md § Temporary files; gate G-TMP).

### 3.1 Option chosen, and the alternative

- **Recommended (B): verified manual install.** A new script, `util/ollama/install_ollama_verified.bash`, pins `OLLAMA_VERSION=0.40.22`, downloads `ollama-linux-amd64.tar.zst` and `sha256sum.txt` from the GitHub release into `tmp/ollama/`, refuses to continue on a checksum mismatch, extracts into `/usr/local`, then creates the user and writes the unit from §3.3. It is idempotent and supports `--dry-run`.
- **Alternative (A): run the vendored script with `OLLAMA_VERSION=0.40.22`**, then replace its unit with §3.3. Fewer moving parts, but S1 stays open: the stream is still unverified.

### 3.2 Steps

1. Run `util/ollama/install_ollama_verified.bash --download-only`: it needs no `sudo`. Done on 2026-12-15: v0.40.22's `ollama-linux-amd64.tar.zst` matched `sha256sum.txt` (`6145ff43ff5238ad5ff4ddec271f45ab87e6f068dd6be8c288b95417e78c4bc2`). Its 80 members all sit under `bin/` and `lib/ollama/`, and its 28 symlinks all point at sibling files.
2. Run `util/ollama/install_ollama_verified.bash --dry-run`, read its plan, then run it for real. It calls `sudo` for the privileged steps only; an agent must not run it without the Overtoad present, since it needs his `sudo` password.
3. `sudo systemctl daemon-reload && sudo systemctl enable --now ollama`.
4. Log out and back in so `pcalnon` picks up the `ollama` group.

### 3.3 The unit and its drop-in

`/etc/systemd/system/ollama.service`:

```ini
[Unit]
Description=Ollama Service
After=network-online.target
Wants=network-online.target

[Service]
ExecStart=/usr/local/bin/ollama serve
User=ollama
Group=ollama
Restart=always
RestartSec=3
Environment="PATH=/usr/local/bin:/usr/bin:/bin"

[Install]
WantedBy=multi-user.target
```

`/etc/systemd/system/ollama.service.d/10-juniper.conf` (hardening plus server settings; the setting values are Phase 5's and start at these defaults):

```ini
[Service]
NoNewPrivileges=true
ProtectSystem=strict
ProtectHome=true
PrivateTmp=true
ReadWritePaths=/usr/share/ollama
Environment="OLLAMA_HOST=127.0.0.1:11434"
Environment="OLLAMA_MAX_LOADED_MODELS=1"
Environment="OLLAMA_NUM_PARALLEL=1"
```

`ProtectSystem=strict` must not break GPU access; Phase 3 checks that the model actually loads on the GPU, so a regression here shows up as a CPU-only load and is caught there. The server stays bound to localhost: no `0.0.0.0`, no firewall change.

### 3.4 Host record and rollback

- The record is `conf/hosts/yamaguchi/ollama.yaml`, and `python3 util/ollama/check_host_record.py` compares the host with it: GPU identity, Ollama version, the service's whole environment, `ProtectSystem`, every model by digest (an unrecorded model fails too), the role aliases, and the MCP server's installed copy and its Claude Code, Amp and Cursor registrations. Exit 0 matches, 1 is drift, 2 is an invalid record or another machine. Change the host and the record in the same PR.
- It is not an `expected.yaml`. Checked on 2026-12-16: `util/host_state_probe.bash` captures only macOS facts (`sw_vers`, `system_profiler`, `launchctl`, Homebrew paths), and `util/host_state_check.py` requires turing's macOS gates and VM block, so neither can evaluate a Linux host. Porting the gate system to Linux is a separate piece of work, not needed for Ollama.
- Rollback: `sudo systemctl disable --now ollama`; remove the unit and its drop-in; `sudo rm -rf /usr/local/bin/ollama /usr/local/lib/ollama`; `sudo userdel -r ollama` (removes `/usr/share/ollama` and every model); `sudo gpasswd -d pcalnon ollama`. The install script gets a matching `--uninstall`.

## 4. Phase 3: verify the install

Each check has a pass condition, and all must pass before Phase 4.

| Check | Command | Pass |
| --- | --- | --- |
| Binary | `ollama --version` | prints 0.40.22 |
| Service | `systemctl is-active ollama`; `systemctl show ollama -p Environment` | `active`; `PATH` is the fixed three entries |
| Listener | `ss -ltnp \| grep 11434` | `127.0.0.1:11434` only |
| API | `curl -s 127.0.0.1:11434/api/version` | JSON with the version |
| GPU | `journalctl -u ollama -b` after a load | names the RTX 2080 and CUDA, not "CPU only" |
| Smoke model | `ollama run qwen2.5-coder:1.5b "write a python function that reverses a string"`; then `ollama ps` | sensible code; `ollama ps` shows `100% GPU` |
| Anthropic API | `POST /v1/messages` with one tool definition | a `tool_use` block comes back |
| Hardening | the GPU and smoke rows above, under the drop-in | still pass |

The checks are `util/ollama/verify_ollama.bash` (`--smoke` adds the model rows), reused after every upgrade.

### 4.1 Results (2026-12-15)

The Overtoad ran the install at 18:54 CST, after restarting `duplicati` and cycling swap (swap use fell from 20 GiB to 4 GiB). Every check passes.

- The service runs under the drop-in, listens on `127.0.0.1:11434` only, and logs `library=CUDA compute=7.5 ... NVIDIA GeForce RTX 2080 ... available="6.2 GiB"`, loading `cuda_v13`. `ProtectSystem=strict` leaves the GPU usable.
- `qwen2.5-coder:1.5b` runs 100% on the GPU: prompt eval about 5,100 tokens/s, generation about 195 tokens/s.
- `/v1/messages` answers a request carrying a tool, but the 1.5B model writes the call as JSON text rather than a `tool_use` block. The script reports that as a warning: it measures the model, which is Phase 4's job (§5.3 item 4).
- The first verify run, made seconds after the restart, failed the listener and API rows: GPU discovery takes about 5 s before the server listens. The script now waits up to 30 s for the API.

Two server defaults from the startup log matter for Phase 5:

- **The context window defaults to 4,096 tokens** (`vram-based default context`), far below the ~20k-token prompt of an agentic session (§5.3 item 3). Phase 5 must set `OLLAMA_CONTEXT_LENGTH` or a per-model `num_ctx`.
- **`OLLAMA_NO_CLOUD` exists** (default `false`), and so does `OLLAMA_REMOTES=[ollama.com]`. Setting it `true` would enforce local-only. It is left `false`, because ruling 3 (§11) keeps paid cloud models open for later, and no sign-in exists, so no cloud model can run today anyway.

## 5. Phase 4: choose models by measurement, from a short list that fits 8 GiB of VRAM

### 5.1 What fits

Token generation is bound by memory bandwidth. Weights in VRAM (RTX 2080, about 450 GB/s) generate many times faster than weights in DDR4 (dual channel, about 40 GB/s). Two kinds of model are therefore practical here:

- **GPU-resident dense models**: about 7 to 8B parameters at 4-bit quantization, roughly 4.5 to 5.5 GB plus the KV cache. Fastest, weakest.
- **Mixture-of-experts (MoE) models with about 3B active parameters**, split across GPU and RAM. Only the active experts are read per token, so a 20 to 30B MoE can still generate at a usable rate from mostly-RAM weights. Stronger, slower, and they need the RAM that the saturated swap (§2) is currently eating.

Dense 14B and larger models split across GPU and RAM, and `qwen3-coder-next` (an 80B MoE, about 50 GB at 4-bit), are excluded: the first are too slow, the second exceeds the 37 GiB of available RAM.

### 5.2 Short list

Sizes are approximate, from the Ollama library listings; confirm each with `ollama show` at pull time.

| Model | Kind | Approx. size (4-bit) | Expected placement | Why it is on the list |
| --- | --- | --- | --- | --- |
| `qwen2.5-coder:7b` | dense 7B, tools | ~4.7 GB | 100% GPU | the fast baseline; long track record for code edits |
| `qwen3:8b` | dense 8B, tools, thinking | ~5.2 GB | 100% GPU at modest context | newer general model with tool calling |
| `gpt-oss:20b` | MoE, ~3.6B active, tools | ~14 GB | split | strong tool calling for its active size |
| `qwen3-coder:30b` | MoE, ~3.3B active, tools | ~19 GB | split | the strongest coding model that fits; Ollama's docs use it as the Claude Code example |

### 5.3 Benchmark protocol

A script, `util/ollama/bench_models.py`, runs each model and writes one JSONL row per run to `reports/ollama-bench/<date>/`. It measures:

1. **Speed**: prompt (prefill) tokens/s and generation tokens/s from the API's `prompt_eval_*` and `eval_*` fields, at context sizes of 8k, 16k and 32k.
2. **Placement and memory**: `ollama ps` GPU/CPU split, peak VRAM from `nvidia-smi`, RSS of the runner.
3. **Agentic prefill cost**: time to first token for a request carrying a Claude Code-sized system prompt and tool list (about 20k tokens). The local server has no prompt caching (docs: not supported), so this cost recurs on every turn and may dominate interactive use.
4. **Tool-call validity**: share of 50 tool-use requests through `/v1/messages` that return well-formed `tool_use` blocks with schema-valid input.
5. **Task quality**: pass rate on a fixed set of about 12 small Juniper tasks with mechanical checks, drawn from real work: add a missing docstring, write a unit test for a pure function, fix a flake8 finding, rename a symbol across one file, summarize a CI log, draft a commit message from a diff. Each is graded by a test, a linter, or an exact-match check, never by the model.

Server knobs measured alongside: `OLLAMA_FLASH_ATTENTION=1`, `OLLAMA_KV_CACHE_TYPE=q8_0` (halves KV cache memory, so more context fits on GPU) and `OLLAMA_CONTEXT_LENGTH`. Confirm the exact variable names against docs.ollama.com/faq at implementation time.

### 5.4 Acceptance thresholds (approved 2026-12-15)

| Use | Generation | Time to first token at 20k context | Tool-call validity | Task pass rate |
| --- | --- | --- | --- | --- |
| One-shot helper (§6, route B) | ≥ 20 tok/s | n/a (short prompts) | n/a | ≥ 8 of 12 |
| Agentic loop (§6, route C) | ≥ 10 tok/s | ≤ 30 s | ≥ 90% | ≥ 8 of 12 |

The expected outcome, which the benchmark confirms or refutes: a GPU-resident 7 to 8B model passes the one-shot bar, and the agentic bar is met by an MoE model, if at all. If no model meets the agentic bar, route C (§6.2) is dropped, and the plan says so rather than lowering the bar.

### 5.5 Baseline results at the server's default settings (2026-12-16)

`util/ollama/bench_models.py` ran each model with Ollama's defaults: a 16-bit KV cache and flash attention off. Rows are in `reports/ollama-bench/2026-12-16/results.jsonl`; thinking was off for the models that support it.

| Model | Gen tok/s at 8k (GPU share) | Gen tok/s at 32k | TTFT at ~20k | Tool validity | Tasks passed | One-shot bar | Agentic bar |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `qwen2.5-coder:7b` | 71.1 (100%) | 4.2 (82%) | 13.8 s | 0 of 50 | 9 of 12 | **pass** | miss |
| `qwen3:8b` | 11.3 (84%) | 0.9 | 27.3 s | 50 of 50 | 7 of 12 | miss | miss |
| `gpt-oss:20b` | 16.2 (split) | 15.0 | 44.3 s | 42 of 50 | **12 of 12** | miss | miss |
| `qwen3-coder:30b` | 19.2 (split) | 15.3 | 77.7 s | 34 of 50 | 11 of 12 | miss (by 0.8 tok/s) | miss |

For the split models, `ollama ps` reports only the GPU-resident part as the model's size (6.2 GB for the 13 GB `gpt-oss:20b`), so its GPU share overstates how much is on the GPU; the table says "split" instead.

What the baseline shows:

- **No model meets the agentic bar at the defaults**, and none comes close on time to first token for a long prompt except `qwen2.5-coder:7b`, which cannot call tools. Route C (a whole local agent session) therefore stays parked, as §5.4 said it would be if the bar was missed.
- **The KV cache, not the weights, decides speed on this card.** `qwen2.5-coder:7b` runs at about 70 tok/s while it fits and at 4 tok/s once a 32k context spills 18% of it to RAM. `qwen3:8b`'s weights fit, but at the default 16-bit cache it spills even at 8k, which is why it generates at 11 tok/s while its short task prompts run at about 21.
- **Quality and tool calling come from different models.** `qwen2.5-coder:7b` writes good code but sends every tool call as JSON text, never as a `tool_use` block (0 of 50; confirmed on a raw request, so the grader is not at fault). `qwen3:8b` calls tools perfectly but writes weaker code. `gpt-oss:20b` passes all 12 tasks and 84% of tool calls, at split-model speed; `qwen3-coder:30b` passes 11 and 68%, with the slowest prefill (77.7 s to first token at ~20k).
- **The MoE models hold their speed as context grows**: `gpt-oss:20b` generates 16.2 tok/s at 8k and 15.0 at 32k and `qwen3-coder:30b` 19.2 and 15.3, while the dense 7B falls from 71 to 4. Only about 3B parameters are read per token, so a long context costs them little.
- The failures are real bugs, not grader noise: for example `qwen2.5-coder:7b`'s semver pattern needs two digits after `rc.`, and its `retry` re-raises an unbound name.

### 5.6 Tuned results and the model roles (2026-12-16)

All four models were rerun with flash attention and an 8-bit KV cache, on a temporary user-level server (`127.0.0.1:11435`, reading the system server's model store) because changing the system unit needs `sudo`. Rows and a summary: `reports/ollama-bench/2026-12-16-fa-q8/`.

| Model | Gen tok/s at 8k / 16k / 32k | TTFT at ~20k | Tool validity | Tasks passed | One-shot bar | Agentic bar |
| --- | --- | --- | --- | --- | --- | --- |
| `qwen2.5-coder:7b` | 64.7 / 53.9 / 40.8 (all on GPU) | 11.9 s | 0 of 50 | 9 of 12 | **pass** | miss |
| `qwen3:8b` | 53.8 / 14.2 / 5.4 | 20.3 s | 50 of 50 | 7 of 12 | miss (tasks) | miss (tasks) |
| `gpt-oss:20b` | 18.4 / 17.5 / 15.9 | 39.4 s | 43 of 50 | **12 of 12** | miss (speed) | miss |
| `qwen3-coder:30b` | 15.8 / 16.8 / 13.8 | 75.1 s | 33 of 50 | 10 of 12 | miss (speed) | miss |

- **The tuning fixes the dense models.** `qwen2.5-coder:7b` now stays on the GPU at 32k and generates 40.8 tok/s there, against 4.2 at the defaults. `qwen3:8b` goes from 11.3 to 53.8 tok/s at 8k, though it still spills past 8k.
- **It barely moves the MoE models**, whose speed is set by the experts read from RAM: `gpt-oss:20b` gains 2 tok/s and 5 s of prefill; `qwen3-coder:30b`'s changes are within run-to-run noise.
- **Roles.** `juniper-local-fast` stays on `qwen2.5-coder:7b`, the only model that meets the one-shot bar. Route B sends plain chat requests, never tool calls, so its tool-call weakness does not matter there. `gpt-oss:20b` is the quality choice (12 of 12) at about 18 tok/s, a candidate for a second alias, `juniper-local-quality`, if drafts from the 7B prove too weak in use.
- **Route C stays parked**: no model meets the agentic bar. `qwen3:8b` comes closest, failing only on tasks (7 of 12) and on its spill past 8k; a run with thinking on is the one experiment left that could change that.
- **Apply the tuning to the system service**: `bash util/ollama/install_ollama_verified.bash --config-only` (needs the Overtoad's `sudo`). Until then the service runs the defaults, under which `qwen2.5-coder:7b` still stays on the GPU up to the 16k context route B uses (66 tok/s at 16k in §5.5).

## 6. Phase 5 and Phase 6: host the chosen models, then route simple work to them

### 6.1 Hosting (Phase 5)

- Set the chosen defaults in the `10-juniper.conf` drop-in (§3.3): context length, flash attention, KV cache type, and `OLLAMA_KEEP_ALIVE` (how long a model stays loaded; long enough to avoid a reload on every task, short enough to hand VRAM back to cascor training runs).
- Give each role a stable alias with `ollama cp`, for example `juniper-local-fast` and `juniper-local-agent`, so harness code names a role and the model behind it can change without code edits.
- One model loaded at a time (`OLLAMA_MAX_LOADED_MODELS=1`): two split MoE models do not fit.
- **GPU contention**: juniper-cascor training also uses this GPU. The local-model client checks free VRAM before a request and falls back to the cloud route when a training run holds the GPU, instead of evicting it or crawling on CPU.

### 6.2 Three ways to hand work to a local model

| Route | How | Fits | Cost to build | Risk |
| --- | --- | --- | --- | --- |
| **B. Local helper tool** (recommended first) | The cloud agent stays in charge and calls a local tool for a bounded one-shot job: an MCP server, `util/local_llm/`, exposing e.g. `draft_docstring`, `draft_test`, `summarize_log`, `draft_commit_message`, `explain_diff`. The result comes back as text or a diff, and the cloud agent reviews it before anything is written. | 7 to 8B GPU models | small | low: the local model never acts on its own |
| **C. Delegated local session** | A separate headless Claude Code process pointed at Ollama (`ANTHROPIC_BASE_URL=http://127.0.0.1:11434`, `ANTHROPIC_AUTH_TOKEN=ollama`) works one simple task end to end in its own worktree; the cloud side reviews its diff. Launched by a new `wake_the_claude.bash` backend flag. | MoE model, only if it passes the agentic bar | medium | medium: the local agent edits files and runs commands |
| **A. Whole interactive session on local** | The same environment variables, set by hand for a session. | manual opt-in only | trivial | the Overtoad's choice per session |

**Route B is built and registered (2026-12-16).** `util/local_llm/mcp_server.py` serves `local_llm_draft`, `local_llm_triage` and `local_llm_status`. `util/local_llm/install_mcp.bash` copies it to `~/.local/share/mcp-servers/juniper-local-llm/` and registers it at user scope with Claude Code (`claude mcp get` reports it connected), Amp (global settings) and Cursor (`~/.cursor/mcp.json`). A first draft through it, a commit message for a real diff, came back correct.
Its calls are logged to `~/.local/state/juniper/local_llm/calls.jsonl` rather than under `logs/`, because the installed copy belongs to no checkout. Operator detail: `docs/REFERENCE.md` § Local Models (Ollama).

Route B is an MCP server because all three harnesses the Overtoad named (§11, ruling 4) load MCP servers: Claude Code, Amp and Cursor. It is the one route that serves all three without per-tool work.
Route C and route A depend on each tool letting you point its own model at a local endpoint: Claude Code does (the two environment variables above); Amp is unchecked.
**Cursor cannot**: it sends every custom-model request through its own servers to build the prompt, so a base URL of `127.0.0.1` never reaches this machine (Cursor staff on forum.cursor.com, 2026-01 to 2026-05; ngrok's Cursor guide).
The only workaround is a public tunnel in front of Ollama, which would expose the GPU to the internet, and Cursor's Tab completion never uses a custom model anyway. So route B is Cursor's only safe route: an MCP server runs on the local machine, so Cursor's agent can call it like any other tool. Their ease-of-use work is Phase 8.

Why route B comes first: Claude Code's base URL is set per process, so a subagent inside a cloud session cannot be pointed at Ollama on its own (to verify against the current Claude Code docs before building). Local work therefore runs either as a tool call (B) or in a separate process (C). B saves cloud tokens on the bulky, mechanical outputs without giving a weaker model any authority. C saves more, but only pays off if the measured agentic numbers hold.

### 6.3 Triage: deciding what goes local

A triage step classifies each task before dispatch: `util/local_llm/triage.py`, deterministic first and conservative by default.

1. **Hard exclusions, always cloud**: anything touching commit signing, releases or publishing, `git push`, branch protection or rulesets, secrets or SOPS, CI workflow files, the orphan reaper or `KILL_WORKERS`, more than one repository, or the training-config pair `max_epochs` / `output_epochs`. These are the AGENTS.md hazards; a mistake there destroys work.
2. **Signals**: files and repositories touched, lines changed, whether new tests are required, keywords (refactor, concurrency, migration, security, design), and whether the task has a mechanical acceptance check.
3. **Tiers**: L0, local only (one-shot, mechanical check, no file writes by the local model); L1, local with cloud review (route C, one repo, a few files, tests exist); L2, cloud.
4. **Unknown means cloud.** A local model may later be added as a second-opinion classifier, but it can only lower a task's tier, never raise a task out of a hard exclusion.
5. **Escalation**: a local attempt that fails its check, emits a malformed tool call, or exceeds a retry budget (two attempts) is escalated to the cloud with a short summary of what was tried.
6. **Record every decision**: task id, tier, route, model, latency, outcome and escalation, one JSONL row under `logs/local_llm/`. Thresholds are tuned from this data, and Phase 9's go/no-go reads it.

The local agent never receives push, merge, release or signing permissions. Signing is a hazard in its own right: an unsigned commit makes a branch permanently unmergeable, and route C's agent must stop and hand back on a signing failure exactly as the AGENTS.md hazard requires, never retry with `--no-gpg-sign`.

## 7. Phase 7: an orchestrator agent, added only if routes B and C prove it is needed

The request anticipates an orchestration agent that tracks overall progress and coordinates the other agents. The plan adds one, but only after routes B and C produce real traffic, because with route B alone the cloud session already is the orchestrator.

- **Role**: `.claude/agents/orchestrator.md`. It reads a work-arc ledger, triages each pending task (§6.3), dispatches L2 work to `task-executor` and L1 work to the local route, reviews returned diffs, escalates failures, and updates the ledger.
- **State on disk, not in context**: the ledger is a file (`notes/` for a durable arc, `tmp/` for a short one), so it survives the mandatory thread handoff (AGENTS.md § Thread Handoff) without loss.
- **Boundaries with existing agents**: `planner` still writes plans, `task-executor` still lands code through PRs, `fleet-supervisor` still triages third-party PR batches read-only. The orchestrator dispatches and reviews; it does not write code itself and never merges.
- **Gate to build it**: route B or C is used on at least 20 tasks with a recorded escalation rate, and the Overtoad still finds manual coordination the bottleneck.

## 8. Phase 8: update tooling, agents and documentation to match

| Item | Change |
| --- | --- |
| Amp and Cursor | register the route-B MCP server in each tool's MCP configuration, with a short how-to in `docs/REFERENCE.md`; check whether either can point its own model at a local endpoint (route A/C) and record the answer |
| `scripts/wake_the_claude.bash` | a backend flag (e.g. `--backend ollama --model juniper-local-agent`) that sets the two Anthropic variables for that process only, never in settings `env` |
| `.claude/agents/` | `orchestrator.md` (Phase 7); a `local-task-executor.md` for route C, a restricted sibling of `task-executor` with no push and with the hard exclusions in its prompt |
| `prompts/agent_templates/` | a `local-task` template (class `execution`) registered in `manifest.yaml`, so `tests/test_template_library_drift.py` and `tests/test_template_selection.py` pass; `RUBRIC.md` gains the triage-tier check |
| `template-agent` skill | emits a triage tier alongside each generated prompt |
| `docs/REFERENCE.md` | a "Local models (Ollama)" section: install, verify, aliases, routes, triage rules, rollback |
| `AGENTS.md` | **no change** (decided 2026-12-16): the file has 279 characters of headroom under `conf/memory_budget.json`, and the MCP tools describe themselves to every agent that loads them, so a pointer line would spend the budget for nothing; no new hazard unless Phase 9 finds one |
| `tests/` | suites for `triage.py` (the hard exclusions, as asymmetric cases on both sides of each rule) and for the bench row schema, each wired into `ci.yml` (`tests/test_ci_test_wiring_drift.py` gates that) |
| `conf/hosts/yamaguchi/` | `ollama.yaml`, checked by `util/ollama/check_host_record.py` (§3.4) |

All repo changes land through a worktree under `worktrees/` and a signed PR, per the parent AGENTS.md. The install itself changes the host, not the repo, apart from the `util/ollama/` scripts and the host record.

## 9. Phase 9: roll out in stages, each with a go/no-go

| Stage | Go when |
| --- | --- |
| 1. Install and verify (Phases 2, 3) | every §4 check passes |
| 2. Benchmark (Phase 4) | report written; models chosen against §5.4 |
| 3. Route B live | 2 weeks of use; escalation rate and cloud tokens saved measured from `logs/local_llm/` |
| 4. Route C trial | an MoE model met the agentic bar; 10 L1 tasks attempted, merged-without-rework rate recorded |
| 5. Orchestrator | the §7 gate is met |

Any stage that misses its gate stops there, and the plan records why.

## 10. Risks

| Risk | Likelihood | Effect | Mitigation |
| --- | --- | --- | --- |
| Saturated swap plus a 19 GB model triggers the OOM killer | medium | a live service or experiment dies | reclaim memory first; `OLLAMA_MAX_LOADED_MODELS=1`; benchmark split models only after |
| Local model shares the GPU with cascor training | medium | training slows or fails to allocate | VRAM check before each request; cloud fallback; short keep-alive |
| Local output is plausibly wrong | high | bad code reaches review | route B never writes on its own; route C only with mechanical checks and cloud review; hard exclusions |
| Uncached ~20k-token prefill makes route C too slow | high | route C dropped | measured in §5.3 item 3 before anything is built |
| Ollama upgrade changes behaviour | low | a regression | pinned version; `verify_ollama.bash` after each upgrade; bump through the host record |
| Hardening drop-in blocks GPU access | low | CPU-only fallback, very slow | caught by the GPU check in §4 |

## 11. The Overtoad's rulings (2026-12-15)

1. **Install route**: the verified manual install (§3.1, option B).
2. **Memory**: restart `duplicati-server` before the benchmark. It was idle at the time (0.5% CPU; its daily backup runs at about 06:45). It held 14.3 GiB resident but only 0.5 GiB of swap, so the 20 GiB of swap belongs mostly to other processes and is reclaimed with a `swapoff -a && swapon -a` cycle once the restart frees RAM.
3. **Models**: local models preferred. Paid Ollama cloud models may come later, so the routing layer names a role (§6.1), never a model, and a cloud model can be slotted in behind a role without code changes. No sign-in or API key now.
4. **Harnesses**: Claude Code, Amp and Cursor must all be able to route to the local model. Claude Code has the strongest scripting and harness and goes first; Amp and Cursor may need extra ease-of-use work (§6.2, Phase 8).
5. **Thresholds**: §5.4's bars are approved as written.

## 12. What was validated, and what was not

Validated on 2026-12-15: the script's full contents and its path on this host (§1.1); every hardware row in §2; GPU support (docs.ollama.com/gpu); Anthropic-API support for messages, streaming, tool use and thinking, and the absence of prompt caching and `tool_choice` (docs.ollama.com/api/anthropic-compatibility); the latest release and its checksum file (GitHub API).

Not validated, and checked when its phase starts: model sizes and speeds (§5); whether a Claude Code subagent can target a different base URL (§6.2); whether Amp can point its own model at a local endpoint (§6.2); and whether the host-state gates could judge yamaguchi (§3.4: they cannot; they are macOS-only, so the host has its own record).

Validated by the install on 2026-12-15 (§4.1): the GPU stays usable under `ProtectSystem=strict`, and the server's startup config lists `OLLAMA_CONTEXT_LENGTH`, `OLLAMA_FLASH_ATTENTION` and `OLLAMA_KV_CACHE_TYPE` by those names (§5.3).

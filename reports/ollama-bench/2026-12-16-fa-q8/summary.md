# Ollama benchmark, flash attention and 8-bit KV cache (2026-12-16)

Server: Ollama 0.40.22 on yamaguchi (RTX 2080, 8 GiB), `OLLAMA_FLASH_ATTENTION=1`, `OLLAMA_KV_CACHE_TYPE=q8_0`, one model and one request at a time. Run against a temporary user-level server on `127.0.0.1:11435` with those settings, reading the system server's model store, because changing the system unit needs `sudo`. Rows: `results.jsonl` beside this file. Baseline at the default settings: `../2026-12-16/`.

`qwen2.5-coder:7b`'s first 8k measurement (10.8 tok/s, right after a two-minute load) was a one-off; a speed-only rerun (rows labelled `speed recheck`) measured 64.7, and the table uses it.

| Model | Gen tok/s at 8k / 16k / 32k | TTFT at ~20k (s) | Tool validity | Tasks passed | One-shot bar | Agentic bar |
| --- | --- | --- | --- | --- | --- | --- |
| `qwen2.5-coder:7b` | 64.7 / 53.9 / 40.8 | 11.9 | 0.00 | 9 of 12 | pass | miss |
| `qwen3:8b` | 53.8 / 14.2 / 5.4 (spills past 8k) | 20.3 | 1.00 | 7 of 12 | miss (tasks) | miss (tasks) |
| `gpt-oss:20b` | 18.4 / 17.5 / 15.9 | 39.4 | 0.86 | 12 of 12 | miss (speed) | miss |
| `qwen3-coder:30b` | 15.8 / 16.8 / 13.8 | 75.1 | 0.66 | 10 of 12 | miss (speed) | miss |

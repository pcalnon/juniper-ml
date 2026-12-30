# Logging checklist for the LAN hosts

- **Project**: Juniper ecosystem (the note lives in juniper-ml)
- **Author**: Paul Calnon
- **Date**: 2026-12-30
- **Status**: No host has been checked. Each check needs a person, or a session the Overtoad gives the host to.
- **Requirement**: LR-C8 and LR-82 of [`JUNIPER_2026-12-24_JUNIPER-ECOSYSTEM_LOGGING-REQUIREMENTS.md`](JUNIPER_2026-12-24_JUNIPER-ECOSYSTEM_LOGGING-REQUIREMENTS.md); PR 4.5 of [`JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md`](JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md).

CI runs juniper-logging's tests on Intel macOS and arm64 Linux (`ci-logging.yml`, job `lan-platforms`), and the worker's tests from its installed wheel on arm64 Linux (juniper-cascor-worker's `ci.yml`, job `installed-wheel`). A runner is not the host: it has no SD card, no Docker configuration of ours and no route to the cascor server. This checklist covers that rest.

---

## 1. Hosts

The Pis are from juniper-k8s's `inventory/hosts.yaml` (scan of 2026-09-27); turing and yamaguchi are from `conf/hosts/`.

| Host | Platform | Storage | Run | Checked |
|---|---|---|---|---|
| `pi-cluster-00`, `pi-cluster-04` | arm64 Linux | USB-SATA | §2 | no |
| `pi-cluster-01`, `pi-cluster-02` | arm64 Linux | **SD card** | §2 | no |
| `pi-cluster-03`, `pi-cluster-05`, `pi-cluster-06` | arm64 Linux | NVMe | §2 | no |
| turing | Intel macOS | internal | §3 | no |
| yamaguchi | x86-64 Linux | internal | None: juniper-deploy's `scripts/test_container_logs.sh` checks its containers | n/a |
| Accelerator boards | unknown | unknown | §4 | none in the lab |

---

## 2. Raspberry Pi: the worker in a container

Run the worker in 12-factor mode on the Pis, never in custom mode on `pi-cluster-01` or `pi-cluster-02`. LR-C8 asks for size-capped rotation there, and juniper-logging does not rotate its file: in custom mode the file grows until the card is full. The container's log driver does the capping.

1. Start it, with the server's address and token filled in. The server must listen on the LAN: juniper-deploy's compose file publishes cascor on `127.0.0.1` unless `BIND_HOST` says otherwise.

   ```bash
   docker run -d --name juniper-worker --read-only \
     --log-driver local --log-opt max-size=10m --log-opt max-file=5 \
     -e JUNIPER_CASCOR_WORKER_AUTH_TOKEN=<worker-token> \
     ghcr.io/pcalnon/juniper-cascor-worker:0.10.0 \
     --server-url ws://<cascor-host>:8201/ws/v1/workers
   ```

2. `docker logs juniper-worker` starts with a `[STATUS]` record that says `mode=12factor` and `file=stdout`, and later records say the worker connected. A `Connection attempt N failed` that repeats is the network or the token, not logging.
3. `docker logs juniper-worker 2>&1 >/dev/null` prints nothing: every record is on stdout.
4. `docker diff juniper-worker` prints nothing: nothing was written to the card through the image layer.
5. `docker inspect juniper-worker --format '{{.HostConfig.LogConfig}}'` shows `local`, `max-size:10m` and `max-file:5`. At most 50 MB of logs per container.
6. `docker exec juniper-worker python -c 'import platform, torch, candidate_unit.candidate_unit; print(platform.machine(), torch.__version__)'` prints `aarch64` and a torch version. A warning about `JUNIPER_CASCOR_SNAPSHOTS_DIR` is expected.

On Kubernetes, the chart sets the mode, and the node's kubelet caps the logs (`containerLogMaxSize`, `containerLogMaxFiles`).

---

## 3. turing: juniper-logging natively, the worker in Linux

**The worker does not install on macOS on an Intel CPU.** It needs `torch>=2.10.0`. PyPI has Intel macOS wheels for torch 2.2.2 and none for 2.3.0 or 2.16.0 (checked 2026-12-30). On turing, run it in a Linux container or VM, with §2's steps; step 6 prints `x86_64`.

Any other Juniper process that runs natively logs through juniper-logging:

1. In a new virtual environment, `pip install juniper-logging`.
2. From Terminal, not from an IDE:

   ```bash
   python -c 'import logging, juniper_logging; juniper_logging.configure("lan_check"); logging.getLogger("lan").warning("written by default")'
   ```

   The first record says `mode=custom` and names a directory under `~/Library/Logs/Juniper/lan_check`. The level names are coloured.
3. The same command with `| cat` appended prints no colour codes.
4. `grep "written by default" ~/Library/Logs/Juniper/lan_check/*.log` finds one line per run.
5. `rm -r ~/Library/Logs/Juniper/lan_check`.

---

## 4. Accelerator boards

No board is in the lab, so LR-C8's row for them stays open. When one arrives: 12-factor mode unless a writable volume is configured, and `import juniper_logging` must work without torch, which it does today because the package's one dependency, juniper-config-tools, has none of its own. Whether the worker runs depends on the board having a torch wheel; check that first.

---

## 5. Recording a result

In §1, replace `no` with the date and the image or package version. If a step fails, open an issue in the repository that owns the failure and link it there.

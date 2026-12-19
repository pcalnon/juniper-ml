#!/usr/bin/env bash
# =============================================================================
# Project:       Juniper
# Sub-Project:   juniper-ml (workstation backup infrastructure, host yamaguchi)
# Application:   Option-3 trial status exporter (trial T-13)
# Author:        Paul Calnon (drafted by Amp)
# Version:       0.1.0
# License:       MIT License
# Created:       2026-12-19
# =============================================================================
# Ad-hoc: runs only during the option-3 trials of
# notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_BACKUP-OPTION-3-TRIAL-RUNBOOK.md.
#
# Runs as the trial user inside the transient unit dbxtrial-export.service,
# with HOME=/srv/dbxtrial (the bind of /mnt/Backups/Trial) and a
# StateDirectory=, so systemd sets STATE_DIRECTORY. It asks the trial client,
# through the trial user's own command socket, for its version, its status and
# the filestatus of every trial folder and canary, and writes the answers to
# $STATE_DIRECTORY/status.txt, which pcalnon reads. No control command is sent.
#
# Never writes the link URL: `dropbox status` prints it while the client is
# unlinked, so every status line holding a URL is dropped and only counted.
# Writes nothing outside STATE_DIRECTORY (the new file is renamed into place).
set -u
: "${STATE_DIRECTORY:?run only inside dbxtrial-export.service (StateDirectory= unset)}"
shopt -s nullglob dotglob

cli=/usr/bin/dropbox
root="$HOME/Dropbox/Backups"
out="$STATE_DIRECTORY/status.txt"
new="$out.new"

{
    printf 'time %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    "$cli" version 2>&1 | sed 's/^/version /'
    status_text="$("$cli" status 2>&1)"
    dropped="$(printf '%s\n' "$status_text" | command grep -c -i -E 'https?://')"
    printf '%s\n' "$status_text" | command grep -v -i -E 'https?://' | sed 's/^/status /'
    printf 'status_lines_dropped %s\n' "$dropped"
    for path in "$root" "$root/Yamaguchi" "$root/Yamaguchi"/*; do
        "$cli" filestatus "$path" 2>&1 | sed "s|^$HOME/||; s/^/filestatus /"
    done
    printf 'end\n'
} >"$new"
mv -f "$new" "$out"

#!/usr/bin/env bash
#######################################################################################################################################################################################################################################################
# Project:       Juniper
# Sub-Project:   juniper-ml
# File Name:     juniper-backup.bash
# Author:        Paul Calnon
# Version:       1.3.0
#
# License:       MIT License
# Copyright:     Copyright (c) 2024-2026 Paul Calnon
#
# Description:
#     Archive the Juniper project tree ONE APPLICATION REPO PER ARCHIVE, encrypt each once, and
#     replicate each to every attached external drive.
#
#     Every repo listed in APPLICATION_REPOS becomes its own encrypted tarball. All archives from a
#     single run share one UUID and one timestamp, which is what groups them into one backup SET --
#     restoring a coherent snapshot means taking every archive bearing the same UUID.
#
#     An archive holds the repo's tree and, since 1.3.0, its top-level .git (branches, tags and stashes that
#     were never pushed live nowhere else). EXCLUDE_DIRS names what is left out; tmp/ is one of them.
#
#     Archives are bzip2 (`tar -cjf`) and named `.tbz2.gpg`. RESTORE:
#
#         gpg -d Juniper_<repo>_<uuid>_<stamp>.tbz2.gpg | tar -xjf -
#
#     Note -xjf, not -xzf. An earlier revision named these archives `.tgz` while writing bzip2, so
#     the documented gzip restore failed on every archive it produced. TAR_COMPRESS_FLAG and TAR_EXT
#     are now defined together and the dry-run preview is rendered from them.
#
#     Encryption is ASYMMETRIC (`gpg -r <recipient> -e`), to YubiKey-backed public keys. So no
#     YubiKey is needed to RUN this script -- only to RESTORE from its output. The consequence is
#     that key loss is a RESTORE-side single point of failure, which is why ENCRYPT_KEYS below holds
#     TWO independent recipients: any one of them can decrypt any archive. Add recipients before
#     writing archives; you cannot retro-fit one onto an archive already written.
#
# Usage:
#     util/juniper-backup.bash [--dry-run] [--source DIR] [--dest DIR] [--repos "LIST"] [--label TEXT]
#
#     --dry-run      Preview only. Writes nothing, exits 0.
#     --source DIR   Back up DIR instead of the live project tree. Any tree whose children are repos.
#     --dest DIR     Override the MEDIA_NAMES fan-out entirely; write one archive PER REPO to DIR.
#     --repos "LIST" Space-separated directory names to archive, replacing the built-in list. Use to
#                    cover trees the default list omits -- juniper-legacy, or a restored snapshot
#                    whose layout differs from today's.
#     --label TEXT   Insert TEXT into every archive name in this run. [A-Za-z0-9._-]+ only.
#                    The timestamp records when the BACKUP ran, never what the tree contains, so a
#                    backup of a restored 2026-02-27 snapshot is otherwise indistinguishable from a
#                    backup of today's tree. Label it.
#
#     Example -- re-archive a restored snapshot, including the legacy trees:
#       util/juniper-backup.bash --source ~/juniper-restore-2026-02-27 --label snapshot-2026-02-27 \
#           --repos "juniper-cascor juniper-data JuniperLegacy"
#
# Environment -- read under the SAME names, with the SAME defaults, by util/juniper-backup-scheduled.bash, which decides
# whether a run is due by testing these paths and then runs this script. Ignored under --dest.
#     JUNIPER_BACKUP_MEDIA_ROOT  Where configured drives are mounted. Default /run/media/$USER (udisks2 >= 2.10.91
#                                moved automounts there from /media/$USER on 2026-09-07).
#     JUNIPER_BACKUP_DEVICES     Space-separated MEDIA_NAMES, in build order, on ONE line (a newline is refused).
#                                Default "EBC5-F0A3 DFF3-2782". A name is a directory under the mount root. An entry
#                                beginning with / is an absolute mount root (an fstab-managed drive under /mnt/), used
#                                as-is; the scheduler does NOT take that form, so under it set the drive's parent as the
#                                root and its leaf as the name. Either way, the mount root must lie under /mnt/, /media/
#                                or /run/media/: mountpoint(1) is also true of /, /home, /tmp and /run/user/<uid>.
#     JUNIPER_BACKUP_DIR         Directory on each drive that receives the archives, as a path relative to the drive: one or more
#                                [A-Za-z0-9._-]+ components joined by single slashes, none of them . or .. (no leading, trailing or
#                                doubled /). Default Juniper-8.0.0.python; tier 3 (juniper-backup-full.service) uses Juniper/Backups.
#
#     Every configured device must be mounted for exit 0. With one of the two default sticks attached the run
#     writes that stick and exits 4 (PARTIAL), and the scheduler records FAILED and stamps nothing.
#
# Exit codes:
#     0  every configured device received a verified archive OF EVERY REPO
#     1  fatal -- nothing was written (bad source, no usable device, missing recipient, build failed)
#     2  misuse (bad argument, or a malformed or out-of-bounds JUNIPER_BACKUP_* value)
#     4  PARTIAL -- fewer archive copies landed than expected, across all repos and devices.
#        Deliberately non-zero: degraded redundancy must be visible to cron, not silent.
#        Judged on CROSS-REPO totals; per-repo counters alone let a mid-run failure report COMPLETE.
#
#######################################################################################################################################################################################################################################################
# Notes:
#     date +%Y%m%d_%H%M%S.%N-%Z : 20260821_085919.898543514-CDT
#
#     STREAMED, not staged. The original draft wrote a full plaintext .tgz to ${TOOL_DIR}/Juniper_<uuid>/ and then encrypted it.
#       Two problems with that: it needs as much free scratch space as the tree is large (~126 GB today), and it leaves an unencrypted copy of the entire project on local disk until something removes it -- nothing did.
#       Piping tar into gpg removes both. `set -o pipefail` is what makes the pipe safe to rely on.
#
#     BUILD ONCE, REPLICATE. The multi-device revision originally ran the whole `tar | gpg -e` pipeline once PER DEVICE -- reading, compressing and encrypting the tree twice.
#       It now builds each repo's archive to the first usable device and COPIES the finished ciphertext to the rest. Every device therefore holds a byte-identical archive under one filename (same UUID and timestamp), which is also what makes "these two files are the same backup" checkable.
#
#     SILENT EXCLUSION, THREE TIMES. `tar --exclude` and `du --exclude` both accept a malformed pattern, match nothing, and exit 0 -- so a broken exclude list is invisible unless you measure the OUTPUT SIZE.
#       Three revisions shipped one: a space-joined string quoted into a single argv element; then `printf '--exclude="%s" '`, which bakes literal quote characters into the value; and in both cases an ABSOLUTE pattern that cannot match the RELATIVE member names `tar -C` stores.
#       All three were shellcheck-clean. The `du` side masked it further by running its flags through `eval`, which re-parsed the quotes away -- so du reported ~205 MB while tar wrote ~103 GB of the same repo.
#       There is now ONE relative pattern list (`build_exclude_dirs_arg`) consumed by BOTH `du` and `tar` from the same working directory. Regression: util/ad-hoc/2026-08-28_exclude_arg_repro.bash.
#
#     THE BUG THIS REPLACES: the draft assigned `ENCRPYTED` but the gpg line read `${ENCRYPTED}`.
#       Undefined, so it expanded to empty, so `gpg -o ""`. Nothing ever landed on the drive, and with no `set -u` the script exited 0 while doing so. Both spellings are now gone; there is one variable, used once.
#
#     THE SECOND BUG OF THAT CLASS, and why the loop below recomputes its target:
#       The multi-device revision computed `GPG_PATH` ONCE from `MEDIA_NAMES[0]` and then reassigned only `EXT_DRIVE` inside the loop.
#       Both iterations wrote the SAME path on the FIRST drive, the second `gpg --yes` silently clobbered the first, and the second drive received nothing -- while the log printed the second drive's name and "OK".
#       A destination is now derived from its device in one place (`target_dir_for`) and never carried across an iteration.
#
#     MOUNT CHECK IS ON THE MOUNT ROOT, NOT THE BACKUP DIR.
#       Statement `mountpoint -q` is true only for an actual mount point. When `BACKUP_DIR` was appended to `EXT_DRIVE`, the check began testing `<mount>/Juniper-8.0.0.python` -- a plain subdirectory, never a mount point -- so preflight FATALed on every run even with both drives correctly attached.
#       The two questions are now asked separately: is the DEVICE mounted, and does its BACKUP_DIR exist and accept writes.
#
#     THE MOUNT ROOT MOVED UNDER IT (2026-09-07; fixed in 1.0.0, 2026-10-03).
#       udisks2 2.10.91 moved removable-media automounts from /media/<user>/<UUID> to /run/media/<user>/<UUID>. This script built /media/pcalnon/<name> from two hard-coded constants, so every run after the upgrade
#       read "SKIP <name>: ... is not a mount point" for BOTH drives and exited 1 with "no usable destination", whatever was plugged in -- the mount guard did its job, on a path nothing mounts any more.
#       No monitor noticed: this lane had no timer and no alerting until the scheduler (util/juniper-backup-scheduled.bash) was designed, and that scheduler already looked under /run/media -- so every run it
#       judged due would have ended here, rc 1. The root is now ONE setting the two share (JUNIPER_BACKUP_MEDIA_ROOT, with the device list and backup dir beside it, same names and defaults), resolved for the
#       guard and the write in ONE place (mount_root_for). An entry beginning with / is an absolute mount root, for the fstab-managed drive of the design's §7.9.
#       1.0.0 is the first revision to carry a version; the notes above, and `git log -- util/juniper-backup.bash`, are its history.
#
#     THE MOUNT GUARD IS NOT A SYSTEM-DISK GUARD (found by the 1.0.0 review, 2026-10-03).
#       The first draft of the absolute form said the mount guard "stands between it and the system disk". It does not: `mountpoint -q` is TRUE of /, /home, /tmp, /run and /run/user/<uid> on this host,
#       and a review dry run with JUNIPER_BACKUP_DEVICES=/run/user/1000 JUNIPER_BACKUP_DIR=systemd printed "OK" and a build line into a RAM-backed tmpfs. The relative form reached the same places
#       through the root (JUNIPER_BACKUP_MEDIA_ROOT=/ with a device named tmp). Only a pre-existing writable BACKUP_DIR stood in the way. So every device's resolved mount root, in either form, must now lie
#       strictly under DRIVE_PARENTS (/mnt, /media, /run/media), written plainly, or the run exits 2 before anything is probed. DRIVE_PARENTS is a literal list, not a setting: a bound the environment
#       could widen would bound nothing.
#
#     THE BACKUP DIR MAY BE A PATH (1.1.0, 2026-10-25).
#       Tier 3's drive (design §7.9, D-5 ruled 2026-10-25) receives its full sets in Juniper/Backups/, two components, and JUNIPER_BACKUP_DIR accepted one ([A-Za-z0-9._-]+, not . or ..), so the first full
#       set had to go by hand through --dest. The rule is now a relative path of such components joined by single slashes (is_backup_dir): still no . or .. component, and so still no walk off the drive,
#       and no leading, trailing or doubled slash. Every one-component value the old rule accepted is accepted unchanged. util/juniper-backup-scheduled.bash had NO check of its own, so it judged a drive
#       usable from a value this script then refused; it now runs the same function, body byte-identical (pinned by tests/test_juniper_backup_tier3_lane.py), and refuses the same values first.
#
#     .git IS ARCHIVED, IN ITS OWN ORDER (1.3.0, 2026-12-30; Overtoad ruling of that day, which reverses the .git half of the 2026-12-26 one).
#       A repo's .git holds what GitHub does not: branches never pushed, local-only tags (util/close_merged_branches.py keeps each closed branch as archive/branch/<branch>--<sha8>), stashes, reflogs.
#       Other sessions commit, fetch and repack while this script runs, and tar walking a live .git is NOT safe. Measured by util/ad-hoc/2026-12-30_backup_live_git_tar_probe.py against a repository
#       committed to without pause: 15 of 15 restored copies failed `git fsck`, 10 of them from a tar that exited 0 (tar only WARNS when a directory changes under it). So the tree walk skips .git,
#       and build_git_members_arg names its members after the tree in the one order that keeps a copy consistent: everything that NAMES objects (refs, packed-refs, logs, HEAD, index, worktrees/)
#       first, the loose object directories next, objects/pack last. git writes an object before the name that points at it, and removes an object only after a pack holding it is in place, so every
#       object a name read earlier points at is still loose or in a pack that exists when objects/pack is listed. A pack listed and then removed (a repack) makes tar exit 1; the build is then run
#       again, GIT_BUILD_ATTEMPTS times in all. Same probe: 12 of 12 clean under constant commits; with `git gc --prune=now` every 40 commits, 5 clean and 7 exit 1, none silent.
#       --hard-dereference goes with it: git links a finished loose object from its temporary name, so for an instant it has two links, and tar then stored it as a hard link to an unrelated file
#       whose inode number it had reused (a deleted ref): 9 of 12 restored copies failed fsck until the flag was added.
#######################################################################################################################################################################################################################################################

#######################################################################################################################################################################################################################################################
# Define constants and environment variables for the script.
#######################################################################################################################################################################################################################################################
set -euo pipefail

TRUE="0"
FALSE="1"


#######################################################################################################################################################################################################################################################
# Environment constants
DEVELOPMENT_NAME="Development"
LANGUAGE_NAME="python"
PROJECT_NAME="Juniper"
APPLICATION_REPOS=( "juniper-canopy" "juniper-cascor" "juniper-cascor-client" "juniper-cascor-worker" "juniper-data" "juniper-data-client" "juniper-deploy" "juniper-ml" "juniper-orchestrator" "juniper-recurrence" "juniper-slacker" )

#######################################################################################################################################################################################################################################################
# Exclude directories from the backup
# Named for what it DOES. The previous name said INCLUDE_CASCOR_SNAPSHOTS while setting it to TRUE *added* cascor-snapshots to the
#   EXCLUDE list -- so the flag did the opposite of its name, and reading it told you the wrong thing about the archive's contents.
#   FALSE (current, deliberate): cascor-snapshots IS archived. It is ~1.7 GB / 28k files and is the corpus the snapshot arc depends on.
EXCLUDE_CASCOR_SNAPSHOTS="${FALSE}"

# `tmp` was added 2026-12-26 (Overtoad ruling): juniper-ml's `tmp/` alone had reached 40 GB of a 40 GB repo, so every archive carried
#   scratch data. `.git` was added with it and LEFT this list on 2026-12-30 (Overtoad ruling): it is archived again, by
#   build_git_members_arg below and not by the tree walk. Do not put it back here to "exclude it from the walk": du reads this list too.
EXCLUDE_DIRS=( ".amp" ".benchmarks" ".claude" ".mypy_cache" ".playwright-mcp" ".pytest_cache" ".ruff_cache" ".serena" ".trunk" "dist" "logs" "reports" "resources" "data" "build" "tmp" "venv" )
EXCLUDE_DIRS_ARG=()

if [[ "${EXCLUDE_CASCOR_SNAPSHOTS:-${FALSE}}" == "${TRUE}" ]]; then
    EXCLUDE_DIRS=( "${EXCLUDE_DIRS[@]}" "cascor-snapshots" )
fi


#######################################################################################################################################################################################################################################################
# Every attached device named here receives a copy of the SAME archive. Order matters only in that the first usable device is the one the archive is BUILT on; the rest are copies of it.
#   ONE SETTING, TWO READERS. The mount root, the device list and the backup dir are read under the SAME names, with the SAME defaults, as util/juniper-backup-scheduled.bash, which tests exactly these paths to
#   decide that a run is due and then runs this script. While this script forced /media/pcalnon/<name> and the scheduler looked under /run/media/<user>, every run the scheduler started would have ended
#   "no usable destination" (§4.5 and §7.8 of notes/JUNIPER_2026-09-21_JUNIPER-ECOSYSTEM_BACKUP-INFRASTRUCTURE-INTEGRATED-DESIGN.md, "the design" below). Change a default here and change it there in the same commit.
#   The agreement holds for the RELATIVE form only. The scheduler builds ${MEDIA_ROOT}/<entry> unconditionally, so an absolute entry is runner-only: the runner writes it, the scheduler never sees it
#   mounted and never stamps it, until the scheduler learns the form.
#   `${USER:-$(id -un)}` where the scheduler has a bare `${USER}`: identical whenever USER is set (systemd --user always sets it), and a run from cron -- which sets HOME and LOGNAME but not USER
#   (crontab(5)) -- resolves the same root instead of dying on set -u. (A bare `env -i` run still dies, on HOME, a few lines below.)
MEDIA_ROOT="${JUNIPER_BACKUP_MEDIA_ROOT:-/run/media/${USER:-$(id -un)}}"
read -r -a MEDIA_NAMES <<< "${JUNIPER_BACKUP_DEVICES:-EBC5-F0A3 DFF3-2782}"
BACKUP_DIR="${JUNIPER_BACKUP_DIR:-Juniper-8.0.0.python}"
#   WHERE A DRIVE MAY BE MOUNTED. Every device's mount root, in either form, must lie strictly under one of these, or the run exits 2 before anything is probed: /run/media (udisks2 >= 2.10.91,
#   design §4.5), /mnt (fstab-managed drives, design §7.9) and /media (udisks2 before 2.10.91, and hand mounts). The mount guard cannot do this job, because `mountpoint -q` is also TRUE of /, /home,
#   /tmp, /run and /run/user/<uid>. A literal list, not a setting: a bound the environment could widen would bound nothing.
DRIVE_PARENTS=( "/mnt" "/media" "/run/media" )


#######################################################################################################################################################################################################################################################
# Derived paths
ROOT_DIR="${HOME}/${DEVELOPMENT_NAME}/${LANGUAGE_NAME}"
PROJECT_DIR="${ROOT_DIR}/${PROJECT_NAME}"


#######################################################################################################################################################################################################################################################
# Define archive naming. Computed ONCE so that every device holds the same filename for one backup.
DATE_STAMP="$(date +%Y%m%d_%H%M%S.%N-%Z)"
UUID_VALUE="$(uuidgen)"


#######################################################################################################################################################################################################################################################
# Define constants for the script.
ORDER_OF_MAGNITUDE_LABELS=("B" "KB" "MB" "GB" "TB" "PB" "EB" "ZB" "YB")
ORDER_OF_MAGNITUDE=1024

# The extension MUST name the compressor the build actually uses. It previously said "tgz" while the build ran `tar -cjf` (bzip2), so
#   every archive this script wrote was undecompressable by the documented `gpg -d | tar -xzf -` restore recipe. An archive that exists
#   and does not restore is the worst failure a backup tool has. TAR_COMPRESS_FLAG and TAR_EXT are defined adjacently, and the dry-run
#   preview is rendered FROM them, so the name and the format cannot drift apart again.
TAR_COMPRESS_FLAG="-j"      # bzip2  -- paired with TAR_EXT below
TAR_EXT="tbz2"              # restore: gpg -d <archive> | tar -xjf -
GPG_EXT="gpg"


#######################################################################################################################################################################################################################################################
# Define tar arguments
IGNORE_FAILED_READ_ARG="--ignore-failed-read"

EXCLUDE_BACKUPS_ARG="--exclude-backups"
# --exclude-caches-all drops the CACHEDIR.TAG directory entirely; --exclude-caches-under drops its contents but keeps the directory.
#   Passing both is redundant and the weaker one only muddies intent, so only the total form is used.
EXCLUDE_CACHES_ALL_ARG="--exclude-caches-all"
# EXCLUDE_VCS_ARG="--exclude-vcs"

EXCLUDE_ARGS=( "${EXCLUDE_BACKUPS_ARG}" "${EXCLUDE_CACHES_ALL_ARG}" )

# A build that includes a .git is run up to this many times: a repack that removes a pack tar has listed makes tar exit 1, and the
#   next attempt lists the packs that replaced it. A tree without a .git gets ONE attempt, as before 1.3.0.
GIT_BUILD_ATTEMPTS=3
GIT_BUILD_RETRY_SECONDS=30


#######################################################################################################################################################################################################################################################
# MULTIPLE RECIPIENTS, deliberately. gpg encrypts a session key to each, so ANY ONE of these keys can decrypt the archive independently.
#   This is the mitigation for the restore-side single point of failure: `gpg -r <pub> -e` needs no YubiKey to WRITE a backup, only to READ one -- so with a single recipient, losing that one key makes every archive it ever produced unrecoverable.
#   Cost of an extra recipient is a few hundred bytes per archive, once. Add more here rather than re-encrypting later; you cannot retro-fit a recipient onto archives already written.
ENCRYPT_KEYS=(
    "Paul Calnon (PaulCalnon_overtoad.research@gmail.com_Yubikey-3c_2026-08-06) <paul.calnon@gmail.com>"
    "Paul Calnon (PaulCalnon_overtoad.research@gmail.com_Yubikey-3a_2026-08-11) <paul.calnon@gmail.com>"
)


#######################################################################################################################################################################################################################################################
# Parse and Validate Command line arguments
#######################################################################################################################################################################################################################################################
DRY_RUN=0
DEST_OVERRIDE=""
LABEL=""

while (( $# > 0 )); do
    case "$1" in
        --dry-run) DRY_RUN=1; shift ;;
        --source)  PROJECT_DIR="${2:?--source requires a DIR}"; shift 2 ;;
        --dest)    DEST_OVERRIDE="${2:?--dest requires a DIR}"; shift 2 ;;
        --label)   LABEL="${2:?--label requires TEXT}"; shift 2 ;;
        # Space-separated list. Deliberately re-split, so `--repos "a b c"` is one shell word from the caller's side.
        --repos)   read -r -a APPLICATION_REPOS <<< "${2:?--repos requires a space-separated LIST}"; shift 2 ;;
        # Anchored to the header's own markers, not to line numbers. The previous form was `sed -n '33,46p'`, which silently
        #   printed whatever happened to sit on those lines after any header edit -- a help text that drifts away from the flags
        #   it documents, with nothing to notice.
        -h|--help) sed -n '/^# Usage:/,/^# Exit codes:/p' "$0" | sed '$d' | sed 's/^# \{0,1\}//'; exit 0 ;;
        *) echo "unknown argument: $1" >&2; exit 2 ;;
    esac
done

#######################################################################################################################################################################################################################################################
# Both overrides land in FILENAMES and in PATHS, so both are validated before anything is built.
#   A repo name reaching `${PROJECT_DIR}/${REPO}` unchecked would let `--repos ../../etc` archive a tree outside the project, and a
#   label reaching the archive name unchecked would let a `/` invent a directory or a space split a downstream filename.
if [[ -n "${LABEL}" ]]; then
    [[ "${LABEL}" =~ ^[A-Za-z0-9._-]+$ ]] || { echo "FATAL: --label must match [A-Za-z0-9._-]+ : ${LABEL}" >&2; exit 2; }
fi
(( ${#APPLICATION_REPOS[@]} > 0 )) || { echo "FATAL: --repos was given an empty list" >&2; exit 2; }
for _repo in "${APPLICATION_REPOS[@]}"; do
    [[ "${_repo}" =~ ^[A-Za-z0-9._-]+$ ]] || { echo "FATAL: repo name must match [A-Za-z0-9._-]+ : ${_repo}" >&2; exit 2; }
    [[ "${_repo}" != "." && "${_repo}" != ".." ]] || { echo "FATAL: invalid repo name: ${_repo}" >&2; exit 2; }
done
#######################################################################################################################################################################################################################################################
# Is this JUNIPER_BACKUP_DIR a path that stays on the drive? One or more [A-Za-z0-9._-]+ components joined by single slashes, none of them "." or "..": relative to the drive's mount root (no leading
#   slash), with no empty component (no trailing or doubled slash), and with no walk off the drive. Lexical only, like the drive bound below. util/juniper-backup-scheduled.bash runs this same function, its
#   body byte-identical, so the scheduler never judges a drive usable under a value this script refuses. Juniper-8.0.0.python (tier 2) is one component; Juniper/Backups (tier 3) is two.
function is_backup_dir() {
    local dir="$1"
    local components_re='^[A-Za-z0-9._-]+(/[A-Za-z0-9._-]+)*$'
    [[ "${dir}" =~ ${components_re} && "/${dir}/" != *"/./"* && "/${dir}/" != *"/../"* ]]
}

#######################################################################################################################################################################################################################################################
# The mount root of one configured device. ONE definition, used by the bound below, the mount guard and target_dir_for, so the path that is bounded, the path that is probed and the path that is written
#   cannot drift apart. Defined here, ahead of the other functions, because the device validation that follows must resolve every device before anything is probed.
#   An entry beginning with / IS its mount root (an fstab-managed drive under /mnt/, design §7.9); any other entry is a directory under MEDIA_ROOT (where udisks2 automounts).
function mount_root_for() {
    local media_name="$1"
    if [[ "${media_name}" == /* ]]; then
        printf '%s\n' "${media_name}"
    else
        printf '%s\n' "${MEDIA_ROOT}/${media_name}"
    fi
}

#######################################################################################################################################################################################################################################################
# Does this mount root lie strictly under one of DRIVE_PARENTS, written plainly? Every component after the parent must match [A-Za-z0-9._-]+ and none may be "." or "..", so the prefix test can be
#   neither walked out of (/mnt/../home) nor padded (/mnt//x). Lexical only: nothing is probed, so it can run before anything else does.
function is_drive_mount_root() {
    local path="$1" parent rest
    local components_re='^(/[A-Za-z0-9._-]+)+$'
    for parent in "${DRIVE_PARENTS[@]}"; do
        [[ "${path}" == "${parent}/"* ]] || continue
        rest="/${path#"${parent}/"}"
        if [[ "${rest}" =~ ${components_re} && "${rest}/" != *"/./"* && "${rest}/" != *"/../"* ]]; then
            return 0
        fi
    done
    return 1
}

# The device settings land in PATHS too, and they now come from the environment, so they get the same scrutiny. Not under --dest: it bypasses the fan-out entirely, and a malformed
#   JUNIPER_BACKUP_DEVICES must not block a run that never reads it. A relative device is ONE directory under the root -- a slash in it is a typo for an absolute root or a walk out of the root, and
#   neither is guessed at. An absolute entry is taken as written. NEITHER FORM IS PROTECTED BY THE MOUNT GUARD: `mountpoint -q` is true of /, /home, /tmp and /run/user/<uid> too, so the guard
#   cannot tell a backup drive from the system disk. The bound is DRIVE_PARENTS, applied to every device's resolved mount root, absolute or relative. A newline in the list is refused rather than
#   read past: `read -r -a` keeps the first line only, and the scheduler would then silently skip every device after it.
if [[ -z "${DEST_OVERRIDE}" ]]; then
    [[ "${MEDIA_ROOT}" == /* ]] || { echo "FATAL: JUNIPER_BACKUP_MEDIA_ROOT must be an absolute path: ${MEDIA_ROOT}" >&2; exit 2; }
    [[ "${JUNIPER_BACKUP_DEVICES-}" != *$'\n'* ]] || { echo "FATAL: JUNIPER_BACKUP_DEVICES must be ONE line, space-separated: a newline would silently drop every device after it" >&2; exit 2; }
    (( ${#MEDIA_NAMES[@]} > 0 )) || { echo "FATAL: JUNIPER_BACKUP_DEVICES names no device" >&2; exit 2; }
    for _media in "${MEDIA_NAMES[@]}"; do
        if [[ "${_media}" != /* ]]; then
            [[ "${_media}" =~ ^[A-Za-z0-9._-]+$ && "${_media}" != "." && "${_media}" != ".." ]] || { echo "FATAL: device must be a name under ${MEDIA_ROOT} ([A-Za-z0-9._-]+) or an absolute mount root: ${_media}" >&2; exit 2; }
        fi
        _mount_root="$(mount_root_for "${_media}")"
        is_drive_mount_root "${_mount_root}" || { echo "FATAL: device ${_media}: mount root ${_mount_root} is not strictly under ${DRIVE_PARENTS[*]} (written plainly) -- refusing a path the system disk may hold" >&2; exit 2; }
    done
    is_backup_dir "${BACKUP_DIR}" || { echo "FATAL: JUNIPER_BACKUP_DIR must be a relative path of [A-Za-z0-9._-]+ components joined by single slashes, none of them . or .. : ${BACKUP_DIR}" >&2; exit 2; }
fi


#######################################################################################################################################################################################################################################################
# Define functions to be used throughout the script.
#######################################################################################################################################################################################################################################################

#######################################################################################################################################################################################################################################################
# Validate application repos.
APPLICATION_REPOS_ARGS=()
function check_application_repos() {
    for REPO in "${APPLICATION_REPOS[@]}"; do
        if [[ ! -d "${PROJECT_DIR}/${REPO}" ]]; then
            echo "WARNING: application repo not found: ${PROJECT_DIR}/${REPO}" >&2
            continue
        fi
        APPLICATION_REPOS_ARGS+=("${REPO}")
    done
}

#######################################################################################################################################################################################################################################################
# Build the exclude flags for ONE application repo, as a real argv array.
#
#   THE THIRD BUG OF THE SILENT-EXCLUSION CLASS. Two earlier revisions produced exclude flags that tar accepted and ignored, so the
#   archive silently contained everything the exclude list named. Both were invisible to shellcheck. Neither made tar complain.
#
#     rev 1  a single space-joined string, array-quoted at two of its three call sites, so tar saw ONE run-on pattern.
#     rev 2  `printf -- '--exclude="%s" '` -- which bakes LITERAL double-quote characters and a trailing space INTO the argv value.
#            tar then searched for a path beginning with a `"` character. Nothing matches that, ever.
#
#   Quoting is a shell-PARSE artifact, not part of a value. An argv element must hold the pattern and nothing else. The `"` only ever
#   disappeared on the `du` side because that path ran the string back through `eval`, which re-parsed the quotes away -- which is
#   exactly WHY du and tar disagreed about what was excluded. That divergence WAS the bug: du sized ~205 MB while tar wrote ~103 GB.
#
#   The pattern must also be RELATIVE, not an absolute realpath. `tar -C <parent> <leaf>` stores members as "<leaf>/...", and tar
#   matches --exclude against the stored MEMBER NAME. An absolute pattern cannot match a relative member name, so removing the quotes
#   alone still left the excludes inert -- proved in util/ad-hoc/2026-08-28_exclude_arg_repro.bash step 4a.
#
#   Emitting "<leaf>/<name>" also anchors each pattern to the repo's TOP level, matching what the `-d` test below actually checked. An
#   unanchored bare "<name>" matches at ANY depth, which would silently drop src/**/data/ and src/**/build/ -- source loss, not cache loss.
#
#   ONE list feeds BOTH consumers. `du` is run from ${PROJECT_DIR} against the same relative leaf, so it constructs the same
#   "<leaf>/..." names tar stores and the same patterns apply. Structurally, du and tar can no longer disagree.
EXCLUDE_DIRS_ARG=()
function build_exclude_dirs_arg() {
    local application_leaf="$1"
    local exclude_dirs_arg=()
    local exclude_dir=""
    for exclude_dir in "${EXCLUDE_DIRS[@]}"; do
        if [[ -d "${PROJECT_DIR}/${application_leaf}/${exclude_dir}" ]]; then
            exclude_dirs_arg+=( "--exclude=${application_leaf}/${exclude_dir}" )
        fi
    done
    EXCLUDE_DIRS_ARG=( "${exclude_dirs_arg[@]}" )
    return 0
}

#######################################################################################################################################################################################################################################################
# Uncompressed size of one repo, measured with the SAME exclude flags tar will be given, from the SAME working directory.
#   Never re-derive the flags here and never route them through `eval`; that is precisely how the two paths drifted apart before.
function repo_source_bytes() {
    local application_leaf="$1"
    ( cd "${PROJECT_DIR}" && du -sb "${EXCLUDE_DIRS_ARG[@]}" "${application_leaf}" | cut -f1 )
}

#######################################################################################################################################################################################################################################################
# Build, for ONE application repo, the two argument lists that archive its top-level .git directory (see ".git IS ARCHIVED, IN ITS OWN ORDER" in the header):
#
#   GIT_WALK_ARGS     keeps the tree walk out of .git, and stores every file by content.
#                     `--no-recursion --exclude=<leaf>/.git --recursion`: an exclude pattern given under --no-recursion matches the NAME alone, not everything beneath it. Under the default
#                     (--recursion) the same pattern would also drop every member GIT_MEMBERS_ARG names, and the archive would silently hold no .git at all. --recursion then restores the default for
#                     the members that follow. Both options are positional in GNU tar.
#   GIT_MEMBERS_ARG   the members of .git, relative like the leaf itself, in the order that keeps the copy consistent: names, then loose objects, then objects/info and objects/pack.
#
#   Both are empty when the leaf has no .git DIRECTORY (juniper-legacy, the parent-level notes / prompts / util, a linked worktree's .git file): tar then runs exactly as it did before 1.3.0.
#   A lock file at the top of .git is skipped: it is another process's write in progress, and gone before tar could read it. Only the TOP-level .git is handled, like every EXCLUDE_DIRS entry.
#   du needs neither list: it measures <leaf>/.git as part of the leaf, which is why .git is not in EXCLUDE_DIRS.
GIT_WALK_ARGS=()
GIT_MEMBERS_ARG=()
function build_git_members_arg() {
    local application_leaf="$1"
    local git_dir="${PROJECT_DIR}/${application_leaf}/.git"
    local entries=() object_entries=() loose=() last=()
    local entry=""
    GIT_WALK_ARGS=()
    GIT_MEMBERS_ARG=()
    [[ -d "${git_dir}" && ! -L "${git_dir}" ]] || return 0
    GIT_WALK_ARGS=( "--no-recursion" "--exclude=${application_leaf}/.git" "--recursion" "--hard-dereference" )
    mapfile -d '' -t entries < <(find "${git_dir}" -mindepth 1 -maxdepth 1 -printf '%f\0' | LC_ALL=C sort -z)
    for entry in "${entries[@]}"; do
        [[ "${entry}" == "objects" || "${entry}" == *.lock ]] && continue
        GIT_MEMBERS_ARG+=( "${application_leaf}/.git/${entry}" )
    done
    if [[ -d "${git_dir}/objects" ]]; then
        mapfile -d '' -t object_entries < <(find "${git_dir}/objects" -mindepth 1 -maxdepth 1 -printf '%f\0' | LC_ALL=C sort -z)
        for entry in "${object_entries[@]}"; do
            case "${entry}" in
                info) last=( "${application_leaf}/.git/objects/info" "${last[@]}" ) ;;
                pack) last+=( "${application_leaf}/.git/objects/pack" ) ;;
                *)    loose+=( "${application_leaf}/.git/objects/${entry}" ) ;;
            esac
        done
        GIT_MEMBERS_ARG+=( "${loose[@]}" "${last[@]}" )
    fi
    return 0
}

#######################################################################################################################################################################################################################################################
# Get the order of magnitude of a given directory tree size in bytes and display it in a human-readable format. This function echo's output for use with command substitution.
function get_order_of_magnitude_display() {
    local value="$1"
    local magnitude=0
    while (( value >= ORDER_OF_MAGNITUDE )); do
        value=$( echo "${value} / ${ORDER_OF_MAGNITUDE}" | bc )
        magnitude=$(( magnitude + 1 ))
    done
    echo "${value} ${ORDER_OF_MAGNITUDE_LABELS[${magnitude}]}"
}

#######################################################################################################################################################################################################################################################
# Remove the IN-PROGRESS archive on failure, so a partial write is never left looking like a backup.
#   Only ${IN_PROGRESS} is removed. Archives already written AND verified on earlier devices are deliberately KEPT: if device 2 fails, a good archive on device 1 is exactly what a backup tool exists to have produced, and deleting it would turn a partial success into a total loss.
IN_PROGRESS=""
function cleanup_partial() {
    local rc=$?
    if (( rc != 0 )) && [[ -n "${IN_PROGRESS}" && -f "${IN_PROGRESS}" ]]; then
        echo "FAILED (exit ${rc}) -- removing partial archive ${IN_PROGRESS}" >&2
        rm -f "${IN_PROGRESS}"
    fi
    return "${rc}"
}
trap cleanup_partial EXIT

#######################################################################################################################################################################################################################################################
# Where a given device's archive goes. ONE definition, so a destination can never be carried over from a previous loop iteration (see "THE SECOND BUG OF THAT CLASS" above).
function target_dir_for() {
    local mount_root
    mount_root="$(mount_root_for "$1")"
    printf '%s\n' "${mount_root}/${BACKUP_DIR}"
}

#######################################################################################################################################################################################################################################################
# The archive basename for one repo. ONE definition for the same reason as target_dir_for: this string was previously rebuilt
#   identically at three call sites (sizing, dry-run, build), which is exactly the shape that let the dry-run preview drift away from
#   what the build actually did.
#
#   ${LABEL} exists because --source can point at ANY tree -- a restored snapshot, a scratch copy -- while DATE_STAMP always records
#   when the BACKUP ran, not what the tree contains. Without a label, a backup of a 2026-02-27 snapshot taken today is
#   indistinguishable from today's live backup except by UUID.
function archive_root_for() {
    local application_name="$1"
    if [[ -n "${LABEL}" ]]; then
        printf '%s\n' "${PROJECT_NAME}_${LABEL}_${application_name}_${UUID_VALUE}_${DATE_STAMP}"
    else
        printf '%s\n' "${PROJECT_NAME}_${application_name}_${UUID_VALUE}_${DATE_STAMP}"
    fi
}

#######################################################################################################################################################################################################################################################
# Validate one device and report why it is unusable. Returns 0 if writable, 1 otherwise.
#   The mount check is on the MOUNT ROOT: `mountpoint -q` is only ever true of an actual mount point, so asking it about the BACKUP_DIR subdirectory is always false. Without the mount check, an unmounted drive leaves a stale empty directory and the archive silently fills the system disk.
function validate_external_media() {
    local media_name="$1"
    local mount_root
    mount_root="$(mount_root_for "${media_name}")"
    local backup_path
    backup_path="$(target_dir_for "${media_name}")"
    if ! mountpoint -q "${mount_root}" 2>/dev/null; then
        echo "  SKIP ${media_name}: ${mount_root} is not a mount point -- drive not attached?" >&2
        echo "       (writing to an unmounted path would silently fill the system disk)" >&2
        return 1
    fi
    if [[ ! -d "${backup_path}" ]]; then
        echo "  SKIP ${media_name}: ${backup_path} does not exist" >&2
        return 1
    fi
    if [[ ! -w "${backup_path}" ]]; then
        echo "  SKIP ${media_name}: not writable: ${backup_path}" >&2
        return 1
    fi
    return 0
}

#######################################################################################################################################################################################################################################################
# Verify an archive WITHOUT a YubiKey. `--list-packets` parses the OpenPGP structure and confirms the recipient key ids, so it is safe to run unattended.
#   It does NOT prove the tar inside is intact. The PIPELINE that produces it was proven byte-for-byte on 2026-08-26 by util/ad-hoc/2026-08-26_backup_restore_drill.bash; what remains unproven is that the Overtoad's YubiKey-backed key can decrypt a REAL archive. See the lifecycle design SS6.4.2 q3.
function verify_archive() {
    local path="$1"
    [[ -s "${path}" ]] || { echo "FATAL: archive is empty: ${path}" >&2; return 1; }
    if ! gpg --list-packets --list-only "${path}" >/dev/null 2>&1; then
        echo "FATAL: output is not a parseable OpenPGP message: ${path}" >&2
        return 1
    fi
    # Count the pubkey-encrypted session-key packets. One per recipient -- so this proves the redundancy actually landed, rather than assuming it did because the command line asked for it.
    local found
    found="$(gpg --list-packets --list-only "${path}" 2>/dev/null | grep -c '^:pubkey enc packet:' || true)"
    if [[ "${found}" -ne "${#ENCRYPT_KEYS[@]}" ]]; then
        echo "FATAL: archive encrypted to ${found} recipient(s), expected ${#ENCRYPT_KEYS[@]}: ${path}" >&2
        return 1
    fi
    echo "  verified: valid OpenPGP message, ${found} recipient(s)"
    return 0
}


#######################################################################################################################################################################################################################################################
# Preflight -- every one of these is a way the draft failed silently
#######################################################################################################################################################################################################################################################

#######################################################################################################################################################################################################################################################
# Validate project directory.
[[ -d "${PROJECT_DIR}" ]] || { echo "FATAL: source not found: ${PROJECT_DIR}" >&2; exit 1; }

#######################################################################################################################################################################################################################################################
# Validate application repos.
check_application_repos
(( ${#APPLICATION_REPOS_ARGS[@]} == 0 )) && { echo "FATAL: no application repos found" >&2; exit 1; }
echo "application repos args: ${APPLICATION_REPOS_ARGS[*]}"

#######################################################################################################################################################################################################################################################
# Every recipient must resolve BEFORE we spend an hour building a tarball. A missing key here is also the failure that would quietly halve the redundancy this list exists to provide. Device independent, so it is checked ONCE rather than per device.
GPG_RECIPIENT_ARGS=()
for _key in "${ENCRYPT_KEYS[@]}"; do
    gpg --list-keys "${_key}" >/dev/null 2>&1 || { echo "FATAL: gpg recipient not found: ${_key}" >&2; exit 1; }
    GPG_RECIPIENT_ARGS+=(-r "${_key}")
done
echo "recipients: ${#ENCRYPT_KEYS[@]} (archive is readable by any one of them)"

#######################################################################################################################################################################################################################################################
# Resolve the target list. --dest overrides the fan-out entirely: one explicit directory, validated for writability but not for mount status, because an explicit path is the caller's decision.
TARGET_DIRS=()
TARGET_LABELS=()
CONFIGURED_COUNT=0
if [[ -n "${DEST_OVERRIDE}" ]]; then
    CONFIGURED_COUNT=1
    if [[ -d "${DEST_OVERRIDE}" && -w "${DEST_OVERRIDE}" ]]; then
        TARGET_DIRS+=("${DEST_OVERRIDE}")
        TARGET_LABELS+=("--dest")
    else
        echo "FATAL: --dest is not a writable directory: ${DEST_OVERRIDE}" >&2
        exit 1
    fi
else
    CONFIGURED_COUNT="${#MEDIA_NAMES[@]}"
    echo "devices: checking ${CONFIGURED_COUNT} configured (mount root ${MEDIA_ROOT}; an entry beginning with / is its own root)"
    for MEDIA_NAME in "${MEDIA_NAMES[@]}"; do
        if validate_external_media "${MEDIA_NAME}"; then
            TARGET_DIRS+=("$(target_dir_for "${MEDIA_NAME}")")
            TARGET_LABELS+=("${MEDIA_NAME}")
            echo "  OK   ${MEDIA_NAME}"
        fi
    done
fi

#######################################################################################################################################################################################################################################################
# A missing drive degrades redundancy; it must not cancel the backup to the drive that IS present. Zero usable devices is the only fatal case.
if (( ${#TARGET_DIRS[@]} == 0 )); then
    echo "FATAL: no usable destination -- is any external drive attached?" >&2
    exit 1
fi


#######################################################################################################################################################################################################################################################
# Validate the archive size and available space on each target device.
#######################################################################################################################################################################################################################################################
for REPO in "${APPLICATION_REPOS_ARGS[@]}"; do
    APPLICATION_NAME="${REPO}"
    APPLICATION_DIR="${PROJECT_DIR}/${APPLICATION_NAME}"
    ARCHIVE_ROOT="$(archive_root_for "${APPLICATION_NAME}")"
    GPG_FILE="${ARCHIVE_ROOT}.${TAR_EXT}.${GPG_EXT}"
    build_exclude_dirs_arg "${APPLICATION_NAME}"
    SOURCE_BYTES="$(repo_source_bytes "${APPLICATION_NAME}")"
    echo "source bytes: ${SOURCE_BYTES}"
    SOURCE_SIZE_DISPLAY="$(get_order_of_magnitude_display "${SOURCE_BYTES}")"
    printf 'source: %s  (%s uncompressed)\n' "${APPLICATION_DIR}" "${SOURCE_SIZE_DISPLAY}"
    for _index in "${!TARGET_DIRS[@]}"; do
        DEST_DIR="${TARGET_DIRS[${_index}]}"
        DEST_BYTES="$(df --block-size=1 "${DEST_DIR}" | awk 'NR==2 {print $4}')"
        DEST_SIZE_DISPLAY="$(get_order_of_magnitude_display "${DEST_BYTES}")"
        echo "dest:   ${DEST_DIR}/${GPG_FILE}"
        echo "free:   ${DEST_SIZE_DISPLAY} on ${DEST_DIR}"
        # Two thresholds, because this tree is mostly ALREADY-COMPRESSED .h5 / .npz / .gpg and gzip does not reliably reach 2:1 on it -- it can even expand incompressible input slightly.
        # So "free space >= half the source" is NOT the safe line; "free space >= the whole uncompressed source" is the only one that survives a 1:1 outcome. A single <50% warning let a drive with barely break-even headroom pass silently.
        if (( DEST_BYTES < SOURCE_BYTES / 2 )); then
            echo "WARNING: ${DEST_DIR} has under HALF the uncompressed source size free (${DEST_SIZE_DISPLAY} vs ${SOURCE_SIZE_DISPLAY})." >&2
            echo "         This needs better than 2:1 compression to fit, which this tree does not reliably give." >&2
        elif (( DEST_BYTES < SOURCE_BYTES )); then
            echo "WARNING: ${DEST_DIR} has less free space than the uncompressed source (${DEST_SIZE_DISPLAY} vs ${SOURCE_SIZE_DISPLAY})." >&2
            echo "         It fits only if compression helps; on mostly .h5/.npz content that is not guaranteed." >&2
        fi
    done
    echo "----------------------------------------"
done
echo -ne "\n"


#######################################################################################################################################################################################################################################################
# Perform a dry run if the DRY_RUN flag is set.
#######################################################################################################################################################################################################################################################
if (( DRY_RUN )); then
    for REPO in "${APPLICATION_REPOS_ARGS[@]}"; do
        APPLICATION_NAME="${REPO}"
        APPLICATION_DIR="${PROJECT_DIR}/${APPLICATION_NAME}"
        SOURCE_PARENT="${PROJECT_DIR}"
        SOURCE_LEAF="${APPLICATION_NAME}"
        ARCHIVE_ROOT="$(archive_root_for "${APPLICATION_NAME}")"
        GPG_FILE="${ARCHIVE_ROOT}.${TAR_EXT}.${GPG_EXT}"
        build_exclude_dirs_arg "${APPLICATION_NAME}"
        build_git_members_arg "${APPLICATION_NAME}"
        TAR_ARGS=( "${EXCLUDE_DIRS_ARG[@]}" "${GIT_WALK_ARGS[@]}" "${EXCLUDE_ARGS[@]}" "${IGNORE_FAILED_READ_ARG}" )
        echo "tar args: ${TAR_ARGS[*]}"
        # The members are counted, not printed: a repo has one per loose-object directory, up to 256 of them.
        GIT_MEMBERS_NOTE=""
        if (( ${#GIT_MEMBERS_ARG[@]} > 0 )); then
            GIT_MEMBERS_NOTE=" <${#GIT_MEMBERS_ARG[@]} .git members: ${GIT_MEMBERS_ARG[0]} ... ${GIT_MEMBERS_ARG[-1]}>"
        fi
        # Rendered from the SAME variables the real build uses. The previous preview hardcoded `tar -czf` and a bare `gpg -e` while the
        #   build ran `tar -cjf` with `--compress-algo=none -z 0` -- so --dry-run, the one tool for checking what WOULD happen, described
        #   a pipeline that was never run. A preview that can drift from the build is worse than no preview.
        echo "[dry-run] would build once: tar -c${TAR_COMPRESS_FLAG#-}f - ${TAR_ARGS[*]} -C ${SOURCE_PARENT} ${SOURCE_LEAF}${GIT_MEMBERS_NOTE} | gpg --batch --yes ${GPG_RECIPIENT_ARGS[*]} --compress-algo=none -z 0 -e -o ${TARGET_DIRS[0]}/${GPG_FILE}"
        echo "[dry-run]   restore with: gpg -d ${GPG_FILE} | tar -x${TAR_COMPRESS_FLAG#-}f -"
        echo "[dry-run]   would archive: $(get_order_of_magnitude_display "$(repo_source_bytes "${APPLICATION_NAME}")") uncompressed"
        for _index in "${!TARGET_DIRS[@]}"; do
            if (( _index == 0 )); then
                echo "[dry-run]   build  -> ${TARGET_DIRS[0]}/${GPG_FILE}"
            else
                echo "[dry-run]   copy   -> ${TARGET_DIRS[${_index}]}/${GPG_FILE}"
            fi
        done
        echo "----------------------------------------"
    done
    # --dry-run PREVIEWS; it must never write. Without this exit, control fell through into the build loop below and --dry-run
    #   produced real encrypted archives on the real destination -- hours of work and ~100 GB written by the one command whose
    #   entire purpose is to tell you what WOULD happen. Caught by util/ad-hoc/2026-08-28_backup_exclude_e2e.bash, which found
    #   twice as many archives as repos and a "COMPLETE: every configured device holds a verified archive" line from a dry run.
    echo "[dry-run] no archives were written."
    exit 0
fi


#######################################################################################################################################################################################################################################################
# Build the compressed, encrypted archive once, on the first usable device, then replicate the finished ciphertext to the remaining devices.
#######################################################################################################################################################################################################################################################

#######################################################################################################################################################################################################################################################
# Build ONCE on the first usable device.  Script uses tar with -C so paths are stored relative to the parent ("Juniper/..."), not as absolute paths that tar would strip with a warning and that restore into an unexpected location.
#######################################################################################################################################################################################################################################################
# Cross-repo accounting. These MUST live outside the per-repo loop.
#   THE FOURTH BUG OF THE REPORT-SUCCESS-PRODUCE-NOTHING CLASS: SUCCEEDED / FAILED_LABELS were reset at the top of each repo iteration,
#   so the final report described only the LAST repo. A copy failure on repo 3 of 10 was erased by repo 4, and the script printed
#   "COMPLETE: every configured device holds a verified archive" over a backup set that was missing an archive.
TOTAL_EXPECTED=0
TOTAL_WRITTEN=0
FAILED_LABELS=()
REPO_REPORT_LINES=()

for REPO in "${APPLICATION_REPOS_ARGS[@]}"; do
    APPLICATION_NAME="${REPO}"
    ARCHIVE_ROOT="$(archive_root_for "${APPLICATION_NAME}")"
    GPG_FILE="${ARCHIVE_ROOT}.${TAR_EXT}.${GPG_EXT}"
    SOURCE_PARENT="${PROJECT_DIR}"
    SOURCE_LEAF="${APPLICATION_NAME}"
    build_exclude_dirs_arg "${APPLICATION_NAME}"
    BUILD_PATH="${TARGET_DIRS[0]}/${GPG_FILE}"
    IN_PROGRESS="${BUILD_PATH}"
    SUCCEEDED=0
    TOTAL_EXPECTED=$(( TOTAL_EXPECTED + CONFIGURED_COUNT ))

    #######################################################################################################################################################################################################################################################
    # Build the tarball on the first usable device.
    echo "building ${APPLICATION_NAME} tarball on ${TARGET_LABELS[0]} ..."
    # The .git members are listed afresh for every attempt: the packs a repack wrote are what the next attempt must name. `if` keeps a failed pipeline from ending the script under
    #   `set -e`, and pipefail still makes the pipeline's status tar's when gpg succeeds. A failure that is not retried exits with that status, as the bare pipeline did.
    for (( _attempt = 1; ; _attempt++ )); do
        build_git_members_arg "${APPLICATION_NAME}"
        TAR_ARGS=( "${EXCLUDE_DIRS_ARG[@]}" "${GIT_WALK_ARGS[@]}" "${EXCLUDE_ARGS[@]}" "${IGNORE_FAILED_READ_ARG}" )
        if tar -c"${TAR_COMPRESS_FLAG#-}"f - "${TAR_ARGS[@]}" -C "${SOURCE_PARENT}" "${SOURCE_LEAF}" "${GIT_MEMBERS_ARG[@]}" | gpg --batch --yes "${GPG_RECIPIENT_ARGS[@]}" --compress-algo=none -z 0 -e -o "${BUILD_PATH}"; then
            break
        else
            _build_rc=$?
        fi
        if (( ${#GIT_MEMBERS_ARG[@]} == 0 || _attempt >= GIT_BUILD_ATTEMPTS )); then
            echo "FATAL: building ${APPLICATION_NAME} failed (exit ${_build_rc}) on attempt ${_attempt}" >&2
            exit "${_build_rc}"
        fi
        echo "WARNING: building ${APPLICATION_NAME} failed (exit ${_build_rc}) on attempt ${_attempt} of ${GIT_BUILD_ATTEMPTS}; its .git may have been repacked under tar. Trying again in ${GIT_BUILD_RETRY_SECONDS} s." >&2
        sleep "${GIT_BUILD_RETRY_SECONDS}"
    done
    verify_archive "${BUILD_PATH}" || exit 1
    sync
    IN_PROGRESS=""
    SUCCEEDED=1
    TOTAL_WRITTEN=$(( TOTAL_WRITTEN + 1 ))
    echo "OK  $(du -h "${BUILD_PATH}" | cut -f1)  ${BUILD_PATH}"

    #######################################################################################################################################################################################################################################################
    # Replicate the finished ciphertext to all remaining devices. A copy failure on one device leaves every already-verified archive in place and is reported as PARTIAL, never as success.
    for _index in "${!TARGET_DIRS[@]}"; do
        (( _index == 0 )) && continue
        COPY_PATH="${TARGET_DIRS[${_index}]}/${GPG_FILE}"
        IN_PROGRESS="${COPY_PATH}"
        echo "copying to ${TARGET_LABELS[${_index}]} ..."
        if ! cp -- "${BUILD_PATH}" "${COPY_PATH}"; then
            echo "ERROR: copy to ${TARGET_LABELS[${_index}]} failed" >&2
            rm -f "${COPY_PATH}"
            FAILED_LABELS+=("${APPLICATION_NAME}:${TARGET_LABELS[${_index}]}")
            IN_PROGRESS=""
            continue
        fi
        if ! verify_archive "${COPY_PATH}"; then
            echo "ERROR: verification failed on ${TARGET_LABELS[${_index}]}" >&2
            rm -f "${COPY_PATH}"
            FAILED_LABELS+=("${APPLICATION_NAME}:${TARGET_LABELS[${_index}]}")
            IN_PROGRESS=""
            continue
        fi
        sync
        IN_PROGRESS=""
        SUCCEEDED=$(( SUCCEEDED + 1 ))
        TOTAL_WRITTEN=$(( TOTAL_WRITTEN + 1 ))
        echo "OK  $(du -h "${COPY_PATH}" | cut -f1)  ${COPY_PATH}"
    done
    REPO_REPORT_LINES+=("$(printf '  %-24s %d/%d device(s)  %s' "${APPLICATION_NAME}" "${SUCCEEDED}" "${CONFIGURED_COUNT}" "${GPG_FILE}")")
    echo "Completed ${APPLICATION_NAME} tarball replication: ${SUCCEEDED}/${CONFIGURED_COUNT} device(s)"
    echo "----------------------------------------"
done
echo -ne "\n"


#######################################################################################################################################################################################################################################################
# Report. Degraded redundancy exits non-zero so it is visible to cron rather than silent.
#######################################################################################################################################################################################################################################################
echo "----------------------------------------"
echo "backup set: ${UUID_VALUE} ${DATE_STAMP}"
echo "restore:    gpg -d <archive> | tar -x${TAR_COMPRESS_FLAG#-}f -"
echo "per-repo:"
printf '%s\n' "${REPO_REPORT_LINES[@]}"
echo "written and verified: ${TOTAL_WRITTEN} of ${TOTAL_EXPECTED} expected archive copies across ${#APPLICATION_REPOS_ARGS[@]} repo(s)"
if (( ${#FAILED_LABELS[@]} > 0 )); then
    echo "failed: ${FAILED_LABELS[*]}" >&2
fi
# Judged on the CROSS-REPO totals. Judging on the last repo's counters is what let a mid-run failure print COMPLETE.
if (( TOTAL_WRITTEN < TOTAL_EXPECTED )); then
    echo "PARTIAL: redundancy is degraded -- ${TOTAL_WRITTEN} of ${TOTAL_EXPECTED} expected archive copies were written." >&2
    exit 4
fi
echo "COMPLETE: every configured device holds a verified archive of every repo."
echo "----------------------------------------"
echo -ne "\n"

#!/usr/bin/env bash
########################################################################################################################
# Project:      Juniper
# Sub-Project:  juniper-ml
# File Name:    util/ad-hoc/2026-12-30_backup_git_restore_drill.bash
# Author:       Paul Calnon (authored via Amp)
# Created:      2026-12-30
# License:      MIT License
#
# Status:       ad-hoc -- investigation
# Retire when:  RETAINED -- ad-hoc scripts are kept as provenance of record
# Related:      util/juniper-backup.bash 1.3.0 (".git IS ARCHIVED, IN ITS OWN ORDER");
#               util/ad-hoc/2026-12-30_backup_live_git_tar_probe.py (why the order matters)
#
# Description:
#     Restore drill for the .git half of util/juniper-backup.bash 1.3.0, against the LIVE repositories. It runs the
#     runner beside this script, for real, on the named repos with --dest and a gpg stub that keeps the tar stream (the
#     real archives are encrypted to YubiKey-backed keys, so an unattended run cannot read them back). Then, for each
#     archive: restore it, run `git fsck --full` on the restored .git, compare its refs with the live repository's, and
#     check that tmp/ stayed out and the tree came along. `sync` is a stub too: the real one flushes the whole host.
#
#     It reads the repositories and writes only under OUT. It never touches a drive, a unit or the scheduler's state.
#
# Usage:        bash util/ad-hoc/2026-12-30_backup_git_restore_drill.bash OUT PARENT REPO [REPO ...]
#                   OUT     scratch directory under a repo's tmp/ (created; must not exist)
#                   PARENT  the directory whose children the REPOs are (the Juniper parent)
# Output:       one TSV row per repo on stdout: repo, archive bytes, members, .git members, fsck rc, refs live, refs
#               restored, refs equal, tmp members, tree files restored. The runner's own output goes to OUT/runner.log.
# Exit codes:   0 every archive restored and passed fsck; 1 otherwise; 2 misuse
########################################################################################################################
set -euo pipefail

(( $# >= 3 )) || { echo "usage: $0 OUT PARENT REPO [REPO ...]" >&2; exit 2; }
OUT="$1"; PARENT="$(cd "$2" && pwd)"; shift 2
[[ ! -e "${OUT}" ]] || { echo "FATAL: ${OUT} exists" >&2; exit 2; }
RUNNER="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/juniper-backup.bash"

mkdir -p "${OUT}/stubs" "${OUT}/dest" "${OUT}/restore"
OUT="$(cd "${OUT}" && pwd)"
cat > "${OUT}/stubs/gpg" <<'STUB'
#!/usr/bin/env bash
case "${1:-}" in
    --list-keys) exit 0 ;;
    --list-packets) printf ':pubkey enc packet: a\n:pubkey enc packet: b\n'; exit 0 ;;
esac
out=""
while (( $# > 0 )); do [[ "$1" == "-o" ]] && out="$2"; shift; done
[[ -n "${out}" ]] || exit 97
cat > "${out}"
STUB
printf '#!/usr/bin/env bash\nexit 0\n' > "${OUT}/stubs/sync"
chmod +x "${OUT}/stubs/gpg" "${OUT}/stubs/sync"

runner_rc=0
PATH="${OUT}/stubs:${PATH}" bash "${RUNNER}" --source "${PARENT}" --repos "$*" --dest "${OUT}/dest" --label gitdrill > "${OUT}/runner.log" 2>&1 || runner_rc=$?
echo "runner exit ${runner_rc}; $(grep -c '^OK ' "${OUT}/runner.log" || true) archive(s); $(grep -c 'WARNING: building' "${OUT}/runner.log" || true) retried build(s)" >&2

failed=$(( runner_rc != 0 ))
printf 'repo\tbytes\tmembers\tgit_members\tfsck_rc\trefs_live\trefs_restored\trefs_equal\ttmp_members\ttree_files\n'
for repo in "$@"; do
    archive="$(find "${OUT}/dest" -maxdepth 1 -name "Juniper_gitdrill_${repo}_*.tbz2.gpg" | head -n 1)"
    if [[ -z "${archive}" ]]; then
        printf '%s\tNO ARCHIVE\n' "${repo}"; failed=1; continue
    fi
    tar -tjf "${archive}" > "${OUT}/${repo}.members"
    members="$(wc -l < "${OUT}/${repo}.members")"
    git_members="$(grep -c "^${repo}/\.git/" "${OUT}/${repo}.members" || true)"
    tmp_members="$(grep -c "^${repo}/tmp/" "${OUT}/${repo}.members" || true)"
    tar -xjf "${archive}" -C "${OUT}/restore"
    fsck_rc=0; refs_live="-"; refs_restored="-"; refs_equal="-"
    if [[ -d "${PARENT}/${repo}/.git" ]]; then
        GIT_DIR="${OUT}/restore/${repo}/.git" git fsck --full --no-dangling --no-progress > "${OUT}/${repo}.fsck" 2>&1 || fsck_rc=$?
        GIT_DIR="${PARENT}/${repo}/.git" git for-each-ref > "${OUT}/${repo}.refs-live"
        GIT_DIR="${OUT}/restore/${repo}/.git" git for-each-ref > "${OUT}/${repo}.refs-restored" 2>/dev/null || true
        refs_live="$(wc -l < "${OUT}/${repo}.refs-live")"
        refs_restored="$(wc -l < "${OUT}/${repo}.refs-restored")"
        refs_equal="$(cmp -s "${OUT}/${repo}.refs-live" "${OUT}/${repo}.refs-restored" && echo yes || echo no)"
        (( fsck_rc == 0 )) || failed=1
    fi
    tree_files="$(find "${OUT}/restore/${repo}" -path "${OUT}/restore/${repo}/.git" -prune -o -type f -print | wc -l)"
    printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "${repo}" "$(stat -c %s "${archive}")" "${members}" "${git_members}" "${fsck_rc}" "${refs_live}" "${refs_restored}" "${refs_equal}" "${tmp_members}" "${tree_files}"
    rm -rf "${OUT}/restore/${repo}" "${archive}"
done
exit "${failed}"

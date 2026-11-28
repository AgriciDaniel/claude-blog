#!/usr/bin/env bash
set -euo pipefail

# claude-blog uninstaller
# Removes verified package-owned files and preserves unknown or edited content.
#
#   bash uninstall.sh [--force-adopt]
#
#   --force-adopt  Also remove installed files that were edited after install.
#                  Each edited file is first copied to
#                  ~/.claude/claude-blog-backups/<timestamp>/.

# The ownership engine prints "refusing symlinked path component <path>" for a
# symlinked profile directory. Older installed copies of the engine print the
# cryptic "unsafe parent at skills: Not a directory"; rewrite that into the
# same clear message so users always see which directory is the problem.
run_ownership_engine() {
    local errors status=0
    errors="$(mktemp -t claude-blog-ownership-err.XXXXXX)"
    python3 "$@" 2>"${errors}" || status=$?
    if [ -s "${errors}" ]; then
        sed -E \
            -e 's#ERROR: installation path has an unsafe parent at ([^:]+): Not a directory#ERROR: refusing symlinked path component \1 (a directory in the Claude profile is a symlink, not a real directory)#' \
            -e 's#ERROR: Claude profile path has an unsafe ancestor at ([^:]+): Not a directory#ERROR: refusing symlinked path component \1#' \
            "${errors}" >&2
    fi
    rm -f "${errors}"
    return "${status}"
}

main() {
    local MANIFEST="${HOME}/.claude/claude-blog-manifest.txt"
    local SCRIPT_DIR
    local FORCE_ADOPT=0

    local arg
    for arg in "$@"; do
        case "${arg}" in
            --force-adopt) FORCE_ADOPT=1 ;;
            -h|--help)
                sed -n '/^# claude-blog uninstaller/,/^$/p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'
                return 0
                ;;
            *)
                echo "ERROR: unknown option: ${arg} (supported: --force-adopt, --help)" >&2
                return 2
                ;;
        esac
    done

    if [ -f "${BASH_SOURCE[0]:-}" ] && [ -d "$(dirname "${BASH_SOURCE[0]}")/skills/blog" ]; then
        SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
    else
        SCRIPT_DIR=""
    fi

    echo "=== Uninstalling claude-blog ==="
    echo ""

    if ! command -v python3 &>/dev/null; then
        echo "ERROR: python3 3.11+ is required for ownership-safe uninstall." >&2
        echo "  On macOS install a current Python (for example: brew install python@3.12) and open a new terminal." >&2
        return 1
    fi
    # Keep uninstall floor at 3.11 (not 3.11.5) so users on Debian 12 (3.11.2)
    # can still cleanly uninstall older installations.
    if ! python3 -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 11) else 1)' >/dev/null 2>&1; then
        local python3_version python3_path
        python3_version="$(python3 -c 'import sys; print("%d.%d.%d" % sys.version_info[:3])' 2>/dev/null || echo unknown)"
        python3_path="$(command -v python3)"
        echo "ERROR: python3 ${python3_version} (${python3_path}) found; python3 3.11+ is required for ownership-safe uninstall." >&2
        return 1
    fi

    if [ ! -e "${MANIFEST}" ] && [ ! -L "${MANIFEST}" ]; then
        echo "  No installation manifest found at ${MANIFEST}."
        echo "  Nothing was removed: this uninstaller only deletes files that a manifest proves it installed."
        echo "  - Installed as a Claude Code plugin? Remove it with:  /plugin uninstall claude-blog@agricidaniel-blog"
        echo "  - Installed by an older release, or the manifest was deleted? Files under ~/.claude/skills/blog*,"
        echo "    ~/.claude/agents/blog-*.md and ~/.claude/scripts/ are left untouched. Review them yourself"
        echo "    before deleting anything; a name prefix alone does not prove ownership."
        return 0
    fi

    local OWNERSHIP_ENGINE
    # Bash 3.2 treats an empty array as unset under nounset. Keep the
    # required command arguments in this array for standalone removal too.
    local OWNERSHIP_ARGS=(
        uninstall --profile "${HOME}/.claude" --manifest "${MANIFEST}"
    )
    if [ "${FORCE_ADOPT}" = "1" ]; then
        OWNERSHIP_ARGS+=(--force-adopt)
    fi
    if [ -n "${SCRIPT_DIR}" ] && [ -f "${SCRIPT_DIR}/scripts/installer_ownership.py" ]; then
        OWNERSHIP_ENGINE="${SCRIPT_DIR}/scripts/installer_ownership.py"
        OWNERSHIP_ARGS+=(--legacy-inventory "${SCRIPT_DIR}/data/legacy-install-ownership.json")
    elif [ ! -L "${MANIFEST}" ] && [ -f "${MANIFEST}" ] \
        && [ ! -L "${HOME}/.claude/scripts/installer_ownership.py" ] \
        && [ -f "${HOME}/.claude/scripts/installer_ownership.py" ]; then
        # Verify the installed ownership engine against its v2 manifest SHA-256
        # (matching uninstall.ps1) before executing it outside a repo checkout.
        if ! python3 - "${MANIFEST}" "${HOME}/.claude/scripts/installer_ownership.py" <<'PY'
import hashlib, json, sys
from pathlib import Path
manifest = Path(sys.argv[1])
helper = Path(sys.argv[2])
if manifest.is_symlink() or manifest.parent.is_symlink() or helper.is_symlink() or helper.parent.is_symlink():
    raise SystemExit("refusing symlinked manifest, profile dir, or ownership helper")
try:
    receipt = json.loads(manifest.read_text(encoding="utf-8"))
except Exception as exc:
    raise SystemExit(f"cannot verify standalone ownership helper: invalid v2 receipt ({exc})")
if not isinstance(receipt, dict) or receipt.get("schema_version") != 2 or receipt.get("owner") != "claude-blog-unix-installer":
    raise SystemExit("cannot verify standalone ownership helper: invalid v2 receipt header")
entries = receipt.get("files")
expected = None
if isinstance(entries, dict):
    rec = entries.get(str(helper))
    if isinstance(rec, dict):
        expected = rec.get("sha256")
elif isinstance(entries, list):
    for item in entries:
        if isinstance(item, dict) and item.get("path") == "scripts/installer_ownership.py":
            expected = item.get("sha256")
            break
if not isinstance(expected, str) or len(expected) != 64:
    raise SystemExit("cannot verify standalone ownership helper: missing sha256 in v2 receipt")
actual = hashlib.sha256(helper.read_bytes()).hexdigest()
if actual != expected:
    raise SystemExit("the installed ownership helper was modified; run uninstall.sh from the reviewed repository")
PY
        then
            return 1
        fi
        OWNERSHIP_ENGINE="${HOME}/.claude/scripts/installer_ownership.py"
    else
        echo "ERROR: ownership engine is unavailable; use uninstall.sh from the complete reviewed repository." >&2
        return 1
    fi

    run_ownership_engine "${OWNERSHIP_ENGINE}" "${OWNERSHIP_ARGS[@]}"

    echo "  Shared Google credentials under ~/.config/claude-seo were left intact."
    echo ""
    echo "=== claude-blog uninstalled ==="
    echo ""
    echo "Restart Claude Code to complete removal."
}

main "$@"

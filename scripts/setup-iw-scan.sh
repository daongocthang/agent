#!/bin/bash
# agent:interactive

set -euo pipefail

USERNAME="$(id -un)"
IW_PATH="/usr/sbin/iw"
SUDOERS="/etc/sudoers.d/agent-iw-scan"

RULE="$USERNAME ALL=(root) NOPASSWD: $IW_PATH ^dev [a-zA-Z0-9_.-]+ scan$"

setup() {
    TEMP_FILE="$(mktemp)"
    trap 'rm -f "$TEMP_FILE"' EXIT

    printf '%s\n' "$RULE" > "$TEMP_FILE"

    sudo visudo -cf "$TEMP_FILE"
    sudo install -o root -g root -m 0440 \
        "$TEMP_FILE" "$SUDOERS"
}

check() {
    INTERFACE="$("$IW_PATH" dev | awk '/Interface/ {print $2; exit}')"

    if [[ -z "$INTERFACE" ]]; then
        echo "No Wi-Fi interface found" >&2
        exit 1
    fi

    sudo -n "$IW_PATH" dev "$INTERFACE" scan > /dev/null
}

remove() {
    sudo rm -f "$SUDOERS"
}

case "${1:-setup}" in
    setup)
        setup
        ;;
    check)
        check
        ;;
    remove)
        remove
        ;;
    *)
        echo "Usage: $0 [setup|check|remove]" >&2
        exit 1
        ;;
esac

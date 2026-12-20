#!/usr/bin/env bash
set -euo pipefail

if ! command -v apt-get >/dev/null; then
    printf '%s\n' 'Run this on a Debian or Ubuntu machine.' >&2
    exit 1
fi

admin=()
if (( EUID != 0 )); then
    admin=(sudo)
fi
"${admin[@]}" apt-get update
"${admin[@]}" apt-get install -y build-essential clangd cmake ninja-build gdb

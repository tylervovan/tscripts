#!/usr/bin/env bash
set -euo pipefail

usage() {
    printf '%s\n' 'Usage: ./setup-editor.sh [neovim|vim]' \
        'Install Neovim by default, or install Vim.'
}

if (( $# > 1 )); then
    usage >&2
    exit 2
fi
package=${1:-neovim}
case "$package" in
    neovim) editor=nvim ;;
    vim) editor=vim ;;
    -h|--help) usage; exit 0 ;;
    *) usage >&2; exit 2 ;;
esac

if ! command -v apt-get >/dev/null; then
    printf '%s\n' 'Run this on a Debian or Ubuntu machine.' >&2
    exit 1
fi

admin=()
if (( EUID != 0 )); then
    admin=(sudo)
fi
"${admin[@]}" apt-get update
"${admin[@]}" apt-get install -y "$package"
printf 'Run %s to open your editor.\n' "$editor"

#!/usr/bin/env bash
set -euo pipefail

usage() {
    printf '%s\n' 'Usage: ./macos-setup/setup.sh {neovim|vim|cpp-tools}' >&2
}

if [[ $(uname -s) != Darwin ]]; then
    printf '%s\n' 'Run this on macOS.' >&2
    exit 1
fi
if (( $# != 1 )); then
    usage
    exit 2
fi

install_with_brew() {
    if ! command -v brew >/dev/null; then
        printf '%s\n' 'Install Homebrew from https://brew.sh/, then rerun the target.' >&2
        return 1
    fi
    HOMEBREW_NO_INSTALL_CLEANUP=1 brew install "$@"
}

case "$1" in
    neovim)
        install_with_brew neovim
        ;;
    vim)
        install_with_brew vim
        ;;
    cpp-tools)
        if ! xcrun --find clangd >/dev/null 2>&1 || ! xcrun --find lldb >/dev/null 2>&1; then
            printf '%s\n' 'Run xcode-select --install for the Apple compiler tools, then rerun make cpp-tools.' >&2
            exit 1
        fi
        install_with_brew cmake ninja
        ;;
    *)
        usage
        exit 2
        ;;
esac

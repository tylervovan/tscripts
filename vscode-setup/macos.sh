#!/usr/bin/env bash
set -euo pipefail

if [[ $(uname -s) != Darwin ]]; then
    printf '%s\n' 'Run this on macOS.' >&2
    exit 1
fi

if [[ ! -d '/Applications/Visual Studio Code.app' &&
      ! -d "$HOME/Applications/Visual Studio Code.app" ]]; then
    if ! command -v brew >/dev/null; then
        printf '%s\n' 'Install Homebrew from https://brew.sh/, then rerun make vscode-ssh.' >&2
        exit 1
    fi
    HOMEBREW_NO_INSTALL_CLEANUP=1 brew install --cask visual-studio-code
fi
if ! launchctl print system/com.openssh.sshd >/dev/null 2>&1; then
    if ! sudo /usr/sbin/systemsetup -setremotelogin on ||
        ! launchctl print system/com.openssh.sshd >/dev/null 2>&1; then
        printf '%s\n' 'Enable Remote Login in System Settings > General > Sharing, then rerun make vscode-ssh.' >&2
        exit 1
    fi
fi
printf '%s\n' 'VS Code is installed and macOS Remote Login is enabled.'

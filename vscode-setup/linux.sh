#!/usr/bin/env bash
set -euo pipefail

if [[ ${1:-} == -h || ${1:-} == --help ]]; then
    printf '%s\n' 'Usage: ./vscode-setup/linux.sh' \
        'Install VS Code and start OpenSSH Server on Debian or Ubuntu.'
    exit 0
fi
if (( $# != 0 )); then
    printf '%s\n' 'Usage: ./vscode-setup/linux.sh' >&2
    exit 2
fi

if ! command -v apt-get >/dev/null || ! command -v dpkg >/dev/null; then
    printf '%s\n' 'Run this on a Debian or Ubuntu machine.' >&2
    exit 1
fi
if ! systemctl show --property=Version --value >/dev/null 2>&1; then
    printf '%s\n' 'This script needs a running systemd instance to start SSH.' >&2
    exit 1
fi

admin=()
if (( EUID != 0 )); then
    admin=(sudo)
fi

download=
if [[ $(dpkg-query -W -f='${Status}' code 2>/dev/null || true) != 'install ok installed' ]] &&
    ! { command -v snap >/dev/null && snap list code >/dev/null 2>&1; }; then
    arch=$(dpkg --print-architecture)
    case "$arch" in
        amd64) download=linux-deb-x64 ;;
        arm64) download=linux-deb-arm64 ;;
        *)
            printf 'VS Code desktop packages are available for amd64 and arm64. This machine is %s.\n' "$arch" >&2
            exit 1
            ;;
    esac
fi

packages=(openssh-server)
"${admin[@]}" apt-get update
if [[ -n "$download" ]]; then
    if ! command -v curl >/dev/null; then
        "${admin[@]}" apt-get install -y ca-certificates curl
    fi

    download_dir=$(mktemp -d)
    trap 'rm -f -- "$download_dir/code.deb"; rmdir -- "$download_dir"' EXIT
    chmod 0755 "$download_dir"
    package="$download_dir/code.deb"
    curl --fail --silent --show-error --location --retry 3 --proto '=https' --proto-redir '=https' \
        --output "$package" "https://update.code.visualstudio.com/latest/$download/stable"
    chmod 0644 "$package"
    if [[ $(dpkg-deb --field "$package" Package) != code ||
          $(dpkg-deb --field "$package" Architecture) != "$arch" ]]; then
        printf '%s\n' 'The downloaded package is not VS Code for this architecture.' >&2
        exit 1
    fi
    packages+=("$package")
fi

"${admin[@]}" apt-get install -y "${packages[@]}"

# Ubuntu can listen through ssh.socket, while Debian commonly uses ssh.service.
ssh_unit=ssh.service
if systemctl is-active --quiet ssh.socket ||
    { ! systemctl is-active --quiet ssh.service && systemctl is-enabled --quiet ssh.socket; }; then
    ssh_unit=ssh.socket
fi
"${admin[@]}" systemctl enable --now "$ssh_unit"
systemctl is-active --quiet "$ssh_unit"

printf 'VS Code is installed and %s is active.\n' "$ssh_unit"
printf 'From another machine, connect as %s using this machine’s IP address.\n' "${SUDO_USER:-$(id -un)}"
if addresses=$(hostname -I 2>/dev/null) && [[ -n "$addresses" ]]; then
    printf 'IP addresses: %s\n' "$addresses"
fi

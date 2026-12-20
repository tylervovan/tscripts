#!/usr/bin/env bash
set -euo pipefail

wrapper="$HOME/.local/bin/code"
legacy_socket="$HOME/.cache/mac-vscode.sock"

if [[ ! -x "$wrapper" ]]; then
    printf '%s\n' 'Pair this machine from your Mac with make install VM=user@linux-host first.' >&2
    exit 1
fi

if grep -Fq '# remote-vscode managed wrapper' "$wrapper"; then
    if [[ -n ${REMOTE_VSCODE_SOCKET:-} ]]; then
        sockets=("$REMOTE_VSCODE_SOCKET")
    else
        sockets=()
        for candidate in "$HOME"/.cache/rvscode/*.sock; do
            if [[ -S "$candidate" && -O "$candidate" ]]; then
                sockets+=("$candidate")
            fi
        done
    fi

    if (( ${#sockets[@]} != 1 )) || [[ ! -S "${sockets[0]}" || ! -O "${sockets[0]}" ]]; then
        printf '%s\n' \
            'Open the paired Mac session with make connect VM=user@linux-host, then run make alias there.' >&2
        exit 1
    fi
    socket=${sockets[0]}
elif [[ -S "$legacy_socket" && -O "$legacy_socket" ]] && grep -Fq 'mac-vscode.sock' "$wrapper"; then
    socket=$legacy_socket
else
    printf '%s\n' 'Pair this machine from your Mac with make install VM=user@linux-host first.' >&2
    exit 1
fi

config_dir="$HOME/.config/vscode-script-remote-ssh"
mkdir -p -- "$config_dir"
staged=$(mktemp "$config_dir/alias.XXXXXX")
trap 'rm -f -- "$staged"' EXIT

{
    printf 'vscode_remote_ssh_socket=%q\n' "$socket"
    cat <<'ALIAS'
vscode_remote_ssh_code() {
    REMOTE_VSCODE_SOCKET="${REMOTE_VSCODE_SOCKET:-$vscode_remote_ssh_socket}" \
        "$HOME/.local/bin/code" "$@"
}
alias code=vscode_remote_ssh_code
ALIAS
} > "$staged"
mv -f -- "$staged" "$config_dir/alias.bash"

bashrc="$HOME/.bashrc"
source_line='[ ! -r "$HOME/.config/vscode-script-remote-ssh/alias.bash" ] || . "$HOME/.config/vscode-script-remote-ssh/alias.bash"'
if [[ ! -f "$bashrc" ]] || ! grep -Fxq -- "$source_line" "$bashrc"; then
    printf '\n%s\n' "$source_line" >> "$bashrc"
fi

printf '%s\n' 'Bash alias installed. Run source ~/.bashrc or open a new Bash session, then use code . from any folder.'

#!/usr/bin/env bash
set -euo pipefail

case ${1:-} in
    ''|--install) ;;
    *)
        printf '%s\n' 'Usage: ./kitty/setup.sh [--install]' >&2
        exit 2
        ;;
esac
if (( $# > 1 )); then
    printf '%s\n' 'Usage: ./kitty/setup.sh [--install]' >&2
    exit 2
fi

case $(uname -s) in
    Darwin) platform=macos ;;
    Linux) platform=linux ;;
    *)
        printf '%s\n' 'The checked-in Kitty profiles support Linux and macOS.' >&2
        exit 1
        ;;
esac

profile_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
profile="$profile_dir/kitty-$platform.conf"
if [[ ! -r "$profile" ]]; then
    printf 'Cannot read Kitty profile %s.\n' "$profile" >&2
    exit 1
fi

if [[ ${1:-} == --install ]] && ! command -v kitty >/dev/null; then
    if [[ "$platform" == macos ]]; then
        if [[ ! -x /Applications/kitty.app/Contents/MacOS/kitty &&
              ! -x "$HOME/Applications/kitty.app/Contents/MacOS/kitty" ]]; then
            if ! command -v brew >/dev/null; then
                printf '%s\n' 'Install Kitty or Homebrew, then rerun make kitty.' >&2
                exit 1
            fi
            brew install --cask kitty
        fi
    else
        if ! command -v apt-get >/dev/null; then
            printf '%s\n' 'Install Kitty with your package manager, then run make recopy-kitty.' >&2
            exit 1
        fi
        admin=()
        if (( EUID != 0 )); then
            admin=(sudo)
        fi
        "${admin[@]}" apt-get update
        "${admin[@]}" apt-get install -y kitty
    fi
fi

config_dir=${KITTY_CONFIG_DIRECTORY:-${XDG_CONFIG_HOME:-$HOME/.config}/kitty}
mkdir -p -- "$config_dir"
config="$config_dir/kitty.conf"
staged=$(mktemp "$config_dir/.kitty.conf.XXXXXX")
trap 'rm -f -- "$staged"' EXIT
printf '# Configuration is maintained in tyler-dotfiles.\ninclude %s\n' "$profile" > "$staged"
if cmp -s "$staged" "$config"; then
    printf 'Kitty already uses %s.\n' "$profile"
    exit 0
fi
if [[ -e "$config" || -L "$config" ]]; then
    backup=$(mktemp "$config_dir/kitty.conf.backup.XXXXXX")
    cp -p -- "$config" "$backup"
    printf 'Saved the previous Kitty configuration to %s.\n' "$backup"
fi
mv -f -- "$staged" "$config"
printf 'Linked Kitty to %s. Reload Kitty to use the profile.\n' "$profile"

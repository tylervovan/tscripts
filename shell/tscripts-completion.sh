# Loaded into Bash and Zsh by the Tyler Scripts alias setup.

_tscripts_checkout() {
    case $1 in
        tscripts) printf '%s\n' "$TYLER_SCRIPTS_ROOT" ;;
        nnode) printf '%s\n' "${_tscripts_network_node_root-}" ;;
        prover) printf '%s\n' "${_tscripts_prototype_rover_root-}" ;;
        *) return 1 ;;
    esac
}

_tscripts_run_checkout() {
    local shortcut=$1 checkout
    checkout=$(_tscripts_checkout "$shortcut") || return
    shift
    if [ "$#" -eq 1 ] && [ "$1" = . ]; then
        builtin cd -- "$checkout"
    elif [ "$shortcut" = tscripts ] && [ "${1-}" = tscopy ]; then
        shift
        command python3 "$checkout/shell/tscopy.py" "$@"
    elif [ "$shortcut" = nnode ] && [ -f "$checkout/.env" ]; then
        (
            set -a
            . "$checkout/.env" || exit
            command make -C "$checkout" "$@"
        )
    else
        command make -C "$checkout" "$@"
    fi
}

# Remove the alias from older versions when the current shell sources this block.
case "$(alias tscripts 2>/dev/null)" in
    *"='make -C $TYLER_SCRIPTS_ROOT'" | \
    *"='make -C ${TYLER_SCRIPTS_ROOT%/*}/tyler-scripts'" | \
    *"='make -C \"\$TYLER_SCRIPTS_ROOT\"'")
        unalias tscripts ;;
esac

case "$(typeset -f networkNode 2>/dev/null)" in
    *'_tscripts_run_checkout networkNode '*)
        unset -f networkNode
        if [ -n "${ZSH_VERSION-}" ] && command -v compdef >/dev/null 2>&1; then
            compdef -d networkNode
        elif [ -n "${BASH_VERSION-}" ]; then
            complete -r networkNode 2>/dev/null || :
        fi ;;
esac

if ! command -v tscripts >/dev/null 2>&1; then
    function tscripts { _tscripts_run_checkout tscripts "$@"; }
fi
if [ -n "${_tscripts_network_node_root-}" ] && ! command -v nnode >/dev/null 2>&1; then
    function nnode { _tscripts_run_checkout nnode "$@"; }
fi
if [ -n "${_tscripts_prototype_rover_root-}" ] && ! command -v prover >/dev/null 2>&1; then
    function prover { _tscripts_run_checkout prover "$@"; }
fi
# Remove only wrappers registered by our earlier setup when reloading this shell.
_tscripts_remove_copy_wrapper() {
    local name=$1
    case "$(alias "$name" 2>/dev/null)" in
        *"='python3 \"\$TYLER_SCRIPTS_ROOT/shell/$name.py\"'") unalias "$name" ;;
    esac
    case "$(typeset -f "$name" 2>/dev/null)" in
        *"command python3 \"\$TYLER_SCRIPTS_ROOT/shell/$name.py\" \"\$@\""*) unset -f "$name" ;;
    esac
    if [ -n "${ZSH_VERSION-}" ] && command -v compdef >/dev/null 2>&1 &&
        [ "${_comps[$name]-}" = "_tscripts_${name}_zsh" ]; then
        compdef -d "$name"
    elif [ -n "${BASH_VERSION-}" ]; then
        case "$(complete -p "$name" 2>/dev/null)" in
            *" -F _tscripts_${name}_bash "*) complete -r "$name" ;;
        esac
    fi
}
_tscripts_remove_copy_wrapper rcopy
_tscripts_remove_copy_wrapper tscopy

_tscripts_checkout_targets() {
    local checkout
    checkout=$(_tscripts_checkout "$1") || return
    [ -r "$checkout/Makefile" ] || return
    printf '%s\n' .
    # Query an empty goal to list expanded phony targets without running project recipes.
    printf '%s\n' '__tscripts_completion__: ;' |
        command make -C "$checkout" -f Makefile -f - -rRqp __tscripts_completion__ 2>/dev/null |
        awk '/^\.PHONY:/ { for (i = 2; i <= NF; i++) if (!seen[$i]++) print $i }'
}

_tscripts_register_completion() {
    case $- in
        *i*) ;;
        *) return 0 ;;
    esac

    local shortcut
    if [ -n "${ZSH_VERSION-}" ]; then
        if ! command -v compdef >/dev/null 2>&1; then
            autoload -Uz compinit
            compinit -D
        fi
        _tscripts_complete_zsh() {
            if [[ "$words[1]" == tscripts && "$words[2]" == tscopy && $CURRENT -ge 3 ]]; then
                _tscripts_tscopy_zsh
                return
            fi
            local target
            local -a targets
            targets=()
            while IFS= read -r target; do
                targets+=("$target")
            done < <(_tscripts_checkout_targets "$words[1]")
            compadd -- "${targets[@]}"
        }
        for shortcut in tscripts nnode prover; do
            typeset -f "$shortcut" >/dev/null && compdef _tscripts_complete_zsh "$shortcut"
        done
        _tscripts_tscopy_zsh() {
            local target
            local -a targets
            targets=()
            while IFS= read -r target; do
                targets+=("$target")
            done < <(alias | python3 "$TYLER_SCRIPTS_ROOT/shell/tscopy.py" --complete="$PREFIX")
            if [[ "$PREFIX" == -* ]]; then
                compadd -- "${targets[@]}"
            else
                compadd -S '' -- "${targets[@]}"
            fi
        }
    elif [ -n "${BASH_VERSION-}" ]; then
        _tscripts_complete_bash() {
            if [[ "$1" == tscripts && "${COMP_WORDS[1]-}" == tscopy && $COMP_CWORD -ge 2 ]]; then
                if type compopt >/dev/null 2>&1; then
                    compopt -o filenames -o nospace 2>/dev/null || :
                fi
                _tscripts_tscopy_bash "$@"
                return
            fi
            local target prefix=$2
            COMPREPLY=()
            while IFS= read -r target; do
                case $target in
                    "$prefix"*) COMPREPLY+=("$target") ;;
                esac
            done < <(_tscripts_checkout_targets "$1")
        }
        for shortcut in tscripts nnode prover; do
            declare -F "$shortcut" >/dev/null && complete -F _tscripts_complete_bash "$shortcut"
        done
        _tscripts_tscopy_bash() {
            local target index=$COMP_CWORD word=${COMP_WORDS[COMP_CWORD]-} previous leading
            # Bash may split an SSH destination at @ or : before calling us.
            while (( index > 2 )); do
                previous=${COMP_WORDS[index-1]}
                if [[ "$previous" != @ && "$previous" != : && "$word" != [@:]* ]]; then
                    break
                fi
                word=$previous$word
                index=$((index - 1))
            done
            leading=${word%"$2"}
            COMPREPLY=()
            while IFS= read -r target; do
                COMPREPLY+=("${target#"$leading"}")
            done < <(alias | python3 "$TYLER_SCRIPTS_ROOT/shell/tscopy.py" --complete="$word")
        }
    fi
    return 0
}

_tscripts_register_completion

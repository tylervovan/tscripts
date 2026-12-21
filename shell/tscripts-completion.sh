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
    local checkout
    checkout=$(_tscripts_checkout "$1") || return
    shift
    if [ "$#" -eq 1 ] && [ "$1" = . ]; then
        builtin cd -- "$checkout"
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
    elif [ -n "${BASH_VERSION-}" ]; then
        _tscripts_complete_bash() {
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
    fi
    return 0
}

_tscripts_register_completion

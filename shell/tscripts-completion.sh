# Loaded by the Tyler Scripts alias setup.
case $- in
    *i*) ;;
    *) return 0 ;;
esac

if [ -n "${ZSH_VERSION-}" ]; then
    if ! command -v compdef >/dev/null 2>&1; then
        autoload -Uz compinit
        compinit -D
    fi
elif [ -n "${BASH_VERSION-}" ]; then
    _tyler_scripts_complete() {
        local target prefix=$2
        local makefiles=("$TYLER_SCRIPTS_ROOT/Makefile")
        if [ -r "$TYLER_SCRIPTS_ROOT/private/Makefile" ]; then
            makefiles+=("$TYLER_SCRIPTS_ROOT/private/Makefile")
        fi
        COMPREPLY=()
        while IFS= read -r target; do
            case $target in
                "$prefix"*) COMPREPLY+=("$target") ;;
            esac
        done < <(awk '
            /^\.PHONY[[:blank:]]*:/ {
                sub(/^[^:]*:[[:blank:]]*/, "")
                phony = 1
            }
            phony {
                sub(/#.*/, "")
                phony = sub(/\\[[:blank:]]*$/, "")
                for (i = 1; i <= NF; i++)
                    if (!seen[$i]++) print $i
            }
        ' "${makefiles[@]}")
    }
    complete -F _tyler_scripts_complete tscripts
fi

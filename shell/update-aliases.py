#!/usr/bin/env python3
"""Load the aliases from this checkout in Bash or Zsh."""

import os
import re
import shlex
import shutil
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BEGIN = "# >>> Tyler Scripts aliases >>>"
END = "# <<< Tyler Scripts aliases <<<"


def alias_name(line):
    if not re.match(r"^[ \t]*alias[ \t]+", line):
        return None
    lexer = shlex.shlex(line, posix=True, punctuation_chars=";&|()<>")
    lexer.whitespace_split = True
    try:
        args = list(lexer)[1:]
    except ValueError:
        return None
    if args[:1] == ["--"]:
        args = args[1:]
    if len(args) == 1 and "=" in args[0]:
        return args[0].split("=", 1)[0]
    return None


def remove_managed_aliases(contents, names, path):
    outside_block = True
    lines = []
    for line in contents.splitlines(keepends=True):
        marker = line.strip()
        if marker == BEGIN and outside_block:
            outside_block = False
        elif marker == END and not outside_block:
            outside_block = True
        elif marker in (BEGIN, END):
            sys.exit(f"Check the Tyler Scripts alias markers in {path}.")
        elif outside_block:
            name = alias_name(line)
            if name in names:
                indent = line[:len(line) - len(line.lstrip(" \t"))]
                # A definition may have been the only command in a conditional or function.
                lines.append(f"{indent}: # {name} is defined in Tyler Scripts\n")
            else:
                lines.append(line)
    if not outside_block:
        sys.exit(f"Check the Tyler Scripts alias markers in {path}.")
    return "".join(lines)


def write_startup(path, contents, updated):
    if updated == contents:
        return
    path = path.resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", errors="surrogateescape",
        dir=path.parent, prefix=f".{path.name}.", delete=False,
    ) as temporary:
        temporary.write(updated)
        staged = Path(temporary.name)
    try:
        if path.exists():
            with tempfile.NamedTemporaryFile(dir=path.parent, prefix=f"{path.name}.before-tyler-", delete=False) as backup:
                shutil.copy2(path, backup.name)
            staged.chmod(path.stat().st_mode & 0o777)
        staged.replace(path)
    finally:
        staged.unlink(missing_ok=True)


def main():
    home = Path.home()
    shell = Path(os.environ.get("SHELL") or "bash").name
    if shell == "bash":
        startup = home / ".bashrc"
        files = (home / ".bash_aliases", startup)
    elif shell == "zsh":
        startup = Path(os.environ.get("ZDOTDIR") or home) / ".zshrc"
        files = (startup,)
    else:
        sys.exit(f"Tyler Scripts alias setup supports Bash and Zsh. Your shell is {shell}.")

    definitions = (ROOT / "shell" / "aliases.sh").read_text()
    names = [alias_name(line) for line in definitions.splitlines() if line.strip() and not line.lstrip().startswith("#")]
    if None in names or len(names) != len(set(names)):
        sys.exit("Use one unique alias definition per line in shell/aliases.sh.")

    tscripts_alias = shlex.quote(f"tscripts=make -C {shlex.quote(str(ROOT))}")
    previous_tscripts_alias = shlex.quote("='make -C \"$TYLER_SCRIPTS_ROOT\"'")
    block = (
        f"{BEGIN}\n"
        f"TYLER_SCRIPTS_ROOT={shlex.quote(str(ROOT))}\n"
        'if [ -r "$TYLER_SCRIPTS_ROOT/shell/aliases.sh" ]; then\n'
        '    . "$TYLER_SCRIPTS_ROOT/shell/aliases.sh"\n'
        "fi\n"
        'if [ -r "$TYLER_SCRIPTS_ROOT/private/aliases.sh" ]; then\n'
        '    . "$TYLER_SCRIPTS_ROOT/private/aliases.sh"\n'
        "fi\n"
        'case "$(alias tscripts 2>/dev/null)" in' "\n"
        f"    *{previous_tscripts_alias}) unalias tscripts ;;\n"
        "esac\n"
        "if ! command -v tscripts >/dev/null 2>&1; then\n"
        f"    alias {tscripts_alias}\n"
        '    if [ -r "$TYLER_SCRIPTS_ROOT/shell/tscripts-completion.sh" ]; then' "\n"
        '        . "$TYLER_SCRIPTS_ROOT/shell/tscripts-completion.sh"' "\n"
        "    fi\n"
        "fi\n"
        f"{END}\n"
    )
    updates = []
    for path in files:
        if path != startup and not path.exists():
            continue
        contents = path.read_text(encoding="utf-8", errors="surrogateescape") if path.exists() else ""
        updated = remove_managed_aliases(contents, names, path)
        if path == startup:
            updated = updated.rstrip("\n")
            updated = f"{updated}\n\n{block}" if updated else block
        updates.append((path, contents, updated))

    for path, contents, updated in updates:
        write_startup(path, contents, updated)

    reference = ROOT / "nvim" / "binds.md"
    config = Path(os.environ.get("XDG_CONFIG_HOME") or home / ".config")
    app = Path(os.environ.get("NVIM_APPNAME") or "nvim")
    previous = config / app / "binds.md"
    if (not app.is_absolute() and ".." not in app.parts
            and app != Path(".") and reference.is_file() and not previous.is_symlink() and previous.is_file()):
        if previous.read_bytes() == reference.read_bytes():
            previous.unlink()
            print(f"Removed the duplicate command reference at {previous}.")

    print(f"Loaded Tyler Scripts aliases in {startup}. Open a new shell to use them.")


if __name__ == "__main__":
    try:
        main()
    except OSError as error:
        sys.exit(f"Could not update Tyler Scripts aliases: {error}")

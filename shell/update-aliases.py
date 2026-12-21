#!/usr/bin/env python3
"""Load the aliases from this checkout in Bash or Zsh."""

import argparse
import os
import re
import shlex
import shutil
import sys
import tempfile
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parent
BEGIN = "# >>> Tyler Scripts aliases >>>"
END = "# <<< Tyler Scripts aliases <<<"
LOGIN_BEGIN = "# >>> Tyler Scripts Bash login >>>"
LOGIN_END = "# <<< Tyler Scripts Bash login <<<"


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


def remove_managed_aliases(contents, names, path, begin=BEGIN, end=END):
    outside_block = True
    lines = []
    for line in contents.splitlines(keepends=True):
        marker = line.strip()
        if marker == begin and outside_block:
            outside_block = False
        elif marker == end and not outside_block:
            outside_block = True
        elif marker in (begin, end):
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


def find_checkout(home, variable, *relative_paths):
    override = os.environ.get(variable)
    candidates = [Path(override).expanduser()] if override else [home / path for path in relative_paths]
    for candidate in candidates:
        if (candidate / "Makefile").is_file():
            return str(candidate.resolve())
    if override:
        sys.exit(f"{variable} must point to a checkout with a Makefile.")
    return ""


def append_block(contents, block):
    contents = contents.rstrip("\n")
    return f"{contents}\n\n{block}" if contents else block


def bash_login_update(home):
    candidates = [home / name for name in (".bash_profile", ".bash_login", ".profile")]
    path = next((candidate for candidate in candidates if candidate.is_file()), candidates[-1])
    contents = path.read_text(encoding="utf-8", errors="surrogateescape") if path.exists() else ""
    if re.search(r"^[ \t]*(?:source|\.)[ \t]+[^\n]*\.bashrc", contents, re.MULTILINE):
        return None
    updated = remove_managed_aliases(contents, (), path, LOGIN_BEGIN, LOGIN_END)
    block = (
        f"{LOGIN_BEGIN}\n"
        'if [ -n "${BASH_VERSION-}" ] && [ -r "$HOME/.bashrc" ]; then\n'
        '    . "$HOME/.bashrc"\n'
        "fi\n"
        f"{LOGIN_END}\n"
    )
    return path, contents, append_block(updated, block)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--install", action="store_true", help="Set up a checkout and its shell shortcuts.")
    parser.add_argument("checkout", nargs="?", type=Path, default=SCRIPT_DIR.parent)
    args = parser.parse_args()
    root = args.checkout.expanduser().resolve()
    install_root = root
    if args.install and root.name == "tyler-scripts" and not (root / ".git").is_file():
        install_root = root.with_name("tscripts")
        if install_root.exists() or install_root.is_symlink():
            sys.exit(f"{install_root} already exists. Run make install-tscripts from the checkout you want to use.")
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

    definitions = (root / "shell" / "aliases.sh").read_text()
    names = [alias_name(line) for line in definitions.splitlines() if line.strip() and not line.lstrip().startswith("#")]
    if None in names or len(names) != len(set(names)):
        sys.exit("Use one unique alias definition per line in shell/aliases.sh.")

    network_node = find_checkout(home, "NETWORK_NODE_ROOT", "network-node",
                                 "workspaces/saddleback_robotics/non-ros-repos/network-node")
    prototype_rover = find_checkout(home, "PROTOTYPE_ROVER_ROOT", "prototype_rover",
                                     "workspaces/saddleback_robotics/prototype_rover")
    shortcuts = (SCRIPT_DIR / "tscripts-completion.sh").read_text()
    block = (
        f"{BEGIN}\n"
        f"TYLER_SCRIPTS_ROOT={shlex.quote(str(install_root))}\n"
        f"_tscripts_network_node_root={shlex.quote(network_node)}\n"
        f"_tscripts_prototype_rover_root={shlex.quote(prototype_rover)}\n"
        'if [ -r "$TYLER_SCRIPTS_ROOT/shell/aliases.sh" ]; then\n'
        '    . "$TYLER_SCRIPTS_ROOT/shell/aliases.sh"\n'
        "fi\n"
        'if [ -r "$TYLER_SCRIPTS_ROOT/private/aliases.sh" ]; then\n'
        '    . "$TYLER_SCRIPTS_ROOT/private/aliases.sh"\n'
        "fi\n"
        f"{shortcuts.rstrip()}\n"
        f"{END}\n"
    )
    updates = []
    for path in files:
        if path != startup and not path.exists():
            continue
        contents = path.read_text(encoding="utf-8", errors="surrogateescape") if path.exists() else ""
        updated = remove_managed_aliases(contents, names, path)
        if path == startup:
            updated = append_block(updated, block)
        updates.append((path, contents, updated))

    if args.install and shell == "bash":
        login_update = bash_login_update(home)
        if login_update:
            updates.append(login_update)

    if root != install_root:
        install_root.mkdir()
        try:
            root.rename(install_root)
        except OSError:
            install_root.rmdir()
            raise
        print(f"Renamed {root} to {install_root}.")

    for path, contents, updated in updates:
        write_startup(path, contents, updated)

    reference = install_root / "nvim" / "binds.md"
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

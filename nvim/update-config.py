#!/usr/bin/env python3
"""Apply Tyler's checked-in Neovim config, backing up files that differ."""

import argparse
import fcntl
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


SOURCE = Path(__file__).resolve().parent / "tyler-config"
FILES = ("after/plugin/markdown-injections.lua", "binds.md", "lazy-lock.json", "init.lua")
BINDS_ALIAS = """alias nvimbinds='nvim -- "${XDG_CONFIG_HOME:-$HOME/.config}/${NVIM_APPNAME:-nvim}/binds.md"'"""
ALIAS_DEFINITION = re.compile(r"""^[ 	]*alias[ 	]+(?:--[ 	]+)?["']?nvimbinds=""", re.MULTILINE)
BASH_ALIASES_INCLUDE = re.compile(
    r"""^[ 	]*(?:source|\.)[ 	]+["']?(?:~/|\$HOME/|\${HOME}/)\.bash_aliases(?:["']|\s|;|$)""",
    re.MULTILINE,
)


def install_alias():
    home = Path.home()
    shell = Path(os.environ.get("SHELL") or "bash").name
    if shell == "bash":
        bashrc = home / ".bashrc"
        aliases = home / ".bash_aliases"
        bashrc_contents = bashrc.read_text() if bashrc.is_file() else ""
        target = aliases if BASH_ALIASES_INCLUDE.search(bashrc_contents) else bashrc
        startup_files = (bashrc, aliases)
    elif shell == "zsh":
        target = Path(os.environ.get("ZDOTDIR") or home) / ".zshrc"
        startup_files = (target,)
    else:
        print(f"The nvimbinds alias setup supports Bash and Zsh. Your shell is {shell}.")
        return

    for path in startup_files:
        if path.is_file() and ALIAS_DEFINITION.search(path.read_text()):
            print(f"nvimbinds is already defined in {path}.")
            return

    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("a+") as startup:
        fcntl.flock(startup, fcntl.LOCK_EX)
        startup.seek(0)
        existing = startup.read()
        if ALIAS_DEFINITION.search(existing):
            print(f"nvimbinds is already defined in {target}.")
            return
        if existing and not existing.endswith("\n"):
            startup.write("\n")
        startup.write(BINDS_ALIAS + "\n")
    print(f"Added nvimbinds to {target}. Open a new shell to use it.")


def apply_config(config, binds_only):
    editor = None if binds_only else shutil.which("nvim")
    if editor and subprocess.run(
        [editor, "--clean", "--headless", "-n", "-i", "NONE",
         '+if !has("nvim-0.11.3") | cquit | endif', "+qa!"],
        stdout=subprocess.DEVNULL,
    ).returncode:
        sys.exit("This config needs Neovim 0.11.3 or newer. Upgrade Neovim, then run make update-neovim.")

    files = ("binds.md",) if binds_only else FILES
    updates = {}
    for name in files:
        target = config / name
        if target.exists() and not target.is_file():
            sys.exit(f"Expected a config file at {target}.")
        contents = (SOURCE / name).read_bytes()
        if not target.is_file() or target.read_bytes() != contents:
            updates[name] = contents

    legacy = config / "init.vim"
    if not binds_only and legacy.exists() and not legacy.is_file():
        sys.exit(f"Expected a config file at {legacy}.")
    replace_legacy = not binds_only and os.path.lexists(legacy)
    label = "Neovim reference" if binds_only else "Neovim config"
    if not updates and not replace_legacy:
        print(f"{label} is already up to date in {config}.")
        return

    config.mkdir(parents=True, exist_ok=True)
    existing = {name for name in updates if os.path.lexists(config / name)}
    if replace_legacy:
        existing.add("init.vim")
    backup = None
    if existing:
        backup = Path(tempfile.mkdtemp(prefix=".tyler-backup-", dir=config))
        for name in sorted(existing):
            saved = backup / name
            saved.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(config / name, saved, follow_symlinks=False)
        print(f"Backed up replaced config files to {backup}.", flush=True)

    with tempfile.TemporaryDirectory(prefix=".tyler-stage-", dir=config) as directory:
        stage = Path(directory)
        for name, contents in updates.items():
            staged = stage / name
            staged.parent.mkdir(parents=True, exist_ok=True)
            staged.write_bytes(contents)
            (config / name).parent.mkdir(parents=True, exist_ok=True)

        applied = []
        try:
            if "init.vim" in existing:
                legacy.unlink()
                applied.append("init.vim")
            for name in updates:
                (stage / name).replace(config / name)
                applied.append(name)
        except OSError:
            for name in reversed(applied):
                if name in existing:
                    (backup / name).replace(config / name)
                else:
                    (config / name).unlink()
            raise

    print(f"Applied Tyler's {label} to {config}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binds-only", action="store_true", help="install only the command reference and alias")
    args = parser.parse_args()

    app = Path(os.environ.get("NVIM_APPNAME") or "nvim")
    if app.is_absolute() or ".." in app.parts or app == Path("."):
        sys.exit("Set NVIM_APPNAME to a relative Neovim config directory.")
    config = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / app

    apply_config(config, args.binds_only)
    install_alias()


if __name__ == "__main__":
    try:
        main()
    except OSError as error:
        sys.exit(f"Could not update the Neovim config: {error}")

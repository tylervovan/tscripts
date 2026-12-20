#!/usr/bin/env python3
"""Apply Tyler's checked-in Neovim config, backing up files that differ."""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


SOURCE = Path(__file__).resolve().parent / "tyler-config"
FILES = ("after/plugin/markdown-injections.lua", "lazy-lock.json", "init.lua")


def apply_config(config):
    editor = shutil.which("nvim")
    if editor and subprocess.run(
        [editor, "--clean", "--headless", "-n", "-i", "NONE",
         '+if !has("nvim-0.11.3") | cquit | endif', "+qa!"],
        stdout=subprocess.DEVNULL,
    ).returncode:
        sys.exit("This config needs Neovim 0.11.3 or newer. Upgrade Neovim, then run make update-neovim.")

    updates = {}
    for name in FILES:
        target = config / name
        if target.exists() and not target.is_file():
            sys.exit(f"Expected a config file at {target}.")
        contents = (SOURCE / name).read_bytes()
        if not target.is_file() or target.read_bytes() != contents:
            updates[name] = contents

    legacy = config / "init.vim"
    if legacy.exists() and not legacy.is_file():
        sys.exit(f"Expected a config file at {legacy}.")
    replace_legacy = os.path.lexists(legacy)
    if not updates and not replace_legacy:
        print(f"Neovim config is already up to date in {config}.")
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

    print(f"Applied Tyler's Neovim config to {config}.")


def main():
    app = Path(os.environ.get("NVIM_APPNAME") or "nvim")
    if app.is_absolute() or ".." in app.parts or app == Path("."):
        sys.exit("Set NVIM_APPNAME to a relative Neovim config directory.")
    config = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / app

    apply_config(config)


if __name__ == "__main__":
    try:
        main()
    except OSError as error:
        sys.exit(f"Could not update the Neovim config: {error}")

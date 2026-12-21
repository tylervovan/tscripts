# Linux setup

Run these commands from the root of Tyler Scripts on the Debian or Ubuntu machine you want to set up. The installers use `sudo` when needed.

```sh
make neovim
# Or, for Vim:
make vim
```

For VS Code and SSH, see [VS Code setup](../vscode-setup/README.md).

`make neovim` installs Neovim, which you launch with `nvim`. `make vim` installs Vim. Both editors use their existing user configuration.

If you copied just this folder, run `./setup-editor.sh` for Neovim or `./setup-editor.sh vim` for Vim.

For C/C++ development, run `make cpp-tools` from the checkout root. See the [Neovim setup](../nvim/README.md) for completion and CMake integration.

[Neovim installation](https://neovim.io/doc/install/)

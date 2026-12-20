# Linux setup

Run these commands from the root of Tyler Scripts on the Debian or Ubuntu machine you want to set up. The installers use `sudo` when needed.

```sh
make vscode-ssh
make neovim
# Or, for Vim:
make vim
```

`make vscode-ssh` installs Microsoft’s VS Code package on amd64 or arm64 and starts the OpenSSH server. On another computer, run `ssh your-user@linux-ip` using an account and a reachable IP address on the Linux machine. The script uses the machine’s existing SSH authentication, firewall, and network settings.

`make neovim` installs Neovim, which you launch with `nvim`. `make vim` installs Vim. Both editors use their existing user configuration.

If you only copied the `linux-setup` folder, run `./setup-vscode-ssh.sh` from that folder. Use `./setup-editor.sh` for Neovim or `./setup-editor.sh vim` for Vim.

For C/C++ development, run `make cpp-tools` from the checkout root. See the [Neovim setup](../nvim/README.md) for completion and CMake integration.

[VS Code installation](https://code.visualstudio.com/docs/setup/linux) · [Ubuntu OpenSSH setup](https://documentation.ubuntu.com/server/how-to/security/openssh-server/) · [Neovim installation](https://neovim.io/doc/install/)

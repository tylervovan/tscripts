# Linux setup

Run the scripts on the Debian or Ubuntu machine you want to set up, from this directory. They use `sudo` when needed.

```sh
./setup-vscode-ssh.sh
./setup-editor.sh
```

The first script installs Microsoft’s VS Code package on amd64 or arm64 and starts the OpenSSH server. On another computer, run `ssh your-user@linux-ip` using an account and a reachable IP address on the Linux machine. The script uses the machine’s existing SSH authentication, firewall, and network settings.

The second script installs Neovim, which you launch with `nvim`. For Vim, run `./setup-editor.sh vim`. Both editors use their existing user configuration.

[VS Code installation](https://code.visualstudio.com/docs/setup/linux) · [Ubuntu OpenSSH setup](https://documentation.ubuntu.com/server/how-to/security/openssh-server/) · [Neovim installation](https://neovim.io/doc/install/)

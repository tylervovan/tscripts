# tscripts

Personal scripts and configuration for macOS, Linux, and VMs.

- [Kitty](kitty/README.md) contains the shared appearance settings and platform-specific terminal shortcuts.
- [Neovim](nvim/README.md) covers C/C++ completion and CMake setup.
- [Linux setup](linux-setup/README.md) installs terminal editors and C/C++ tools on Debian and Ubuntu.
- [macOS setup](macos-setup/README.md) uses Homebrew and Apple’s existing developer tools.
- [VS Code setup](vscode-setup/README.md) contains the Linux and macOS installers for VS Code and SSH.

Run `tscripts gitaddcommitpush` from any Git checkout to stage all changes, commit with today’s date (for example, `Dec 21 2026`), and push its current branch to `origin`. `tscripts scripts-push` runs the same steps in the tscripts checkout.

Run `tscripts commands` to open the [useful commands reference](commands.md), or `tscripts nvimbinds` to open the [Neovim quick reference](nvim/binds.md). Both open in Neovim.

Run `make install-tscripts` after cloning on a Mac or Linux machine. It registers the checkout’s actual path in Bash or Zsh and sets up `nnode` and `prover` when their checkouts are present. A standalone checkout named `tyler-scripts` is renamed to `tscripts` when that sibling path is available. Open a new shell, then press Tab after a shortcut to complete a Make target, or pass `.` to move the terminal to the checkout. Set `NETWORK_NODE_ROOT` or `PROTOTYPE_ROVER_ROOT` during setup if a checkout lives elsewhere. The [commands reference](commands.md#checkout-shortcuts) lists the shortcuts.

For other shortcuts, add them to the [shared alias list](shell/aliases.sh) and run `make aliases-update` to load them in Bash or Zsh.

If you have access to the private commands, run `git submodule update --init private` from the checkout. Its Makefile adds targets to `tscripts help`. Run `make aliases-update` and open a new shell to load its aliases after the shared aliases.

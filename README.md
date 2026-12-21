# tscripts

Personal scripts and configuration for macOS, Linux, and VMs.

- [Kitty](kitty/README.md) contains the shared appearance settings and platform-specific terminal shortcuts.
- [Neovim](nvim/README.md) covers C/C++ completion and CMake setup.
- [Linux setup](linux-setup/README.md) installs terminal editors and C/C++ tools on Debian and Ubuntu.
- [macOS setup](macos-setup/README.md) uses Homebrew and Apple’s existing developer tools.
- [VS Code setup](vscode-setup/README.md) contains the Linux and macOS installers for VS Code and SSH.

Run `tscripts scripts-push` to stage all changes, commit with today’s date, and push the current branch to `origin`.

Run `tscripts commands` to open the [useful commands reference](commands.md), or `tscripts nvimbinds` to open the [Neovim quick reference](nvim/binds.md). Both open in Neovim.

Run `make tscripts` in this checkout to set up `tscripts`. Open a new shell, then run `tscripts help` or `tscripts neovim` from any directory. The shortcut takes the same arguments as `make` and activates when the name is available. Press Tab after `tscripts ` to complete a target.

For other shortcuts, add them to the [shared alias list](shell/aliases.sh) and run `make aliases-update` to load them in Bash or Zsh.

If you have access to the private commands, run `git submodule update --init private` from the checkout. Its Makefile adds targets to `tscripts help`. Run `make aliases-update` and open a new shell to load its aliases after the shared aliases.

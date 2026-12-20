# Tyler Scripts

Personal scripts and configuration for macOS, Linux, and VMs.

- [Kitty](kitty/README.md) contains the shared appearance settings and platform-specific terminal shortcuts.
- [Neovim](nvim/README.md) covers C/C++ completion and CMake setup.
- [Linux setup](linux-setup/README.md) installs VS Code, OpenSSH Server, and a terminal editor.
- [macOS setup](macos-setup/README.md) uses Homebrew and Apple’s existing developer tools.

Run `make scripts-push` from this checkout to stage all changes, commit with today’s date, and push the current branch to `origin`.

Edit the [shared alias list](shell/aliases.sh) and run `make aliases-update` on each computer to load it in Bash or Zsh. Existing definitions for those names are replaced with the shared ones. After opening a new shell, `scripts-push` runs the push target from any directory.

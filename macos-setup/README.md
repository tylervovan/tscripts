# macOS setup

Run the targets from the root of Tyler Scripts on your Mac. Install [Homebrew](https://brew.sh/) if a package needs to be installed.

```sh
make neovim
make update-neovim
```

The first target installs Neovim with Homebrew. The second applies [Tyler’s config](../nvim/README.md) and the shared aliases. Open a new shell after updating the aliases.

- `make vim` installs Homebrew Vim.
- `make cpp-tools` installs CMake and Ninja and uses clangd and LLDB from the Apple Command Line Tools. Run `xcode-select --install` if those tools are missing.
- `make kitty` installs Kitty if needed and applies the macOS profile.
- `make vscode-ssh` installs VS Code if needed and enables macOS Remote Login. If the command requires additional permissions, enable Remote Login in **System Settings → General → Sharing**. [Apple Remote Login guide](https://support.apple.com/guide/mac-help/allow-a-remote-computer-to-access-your-mac-mchlp1066/mac)

# VS Code setup

Run `make vscode-ssh` from the tscripts root on the machine you want to configure.

- On Debian or Ubuntu, the launcher installs VS Code for amd64 or arm64 and enables OpenSSH using the host’s existing authentication and firewall settings.
- On macOS, the launcher uses Homebrew if VS Code needs to be installed and enables Remote Login. If macOS prompts you to enable it manually, use **System Settings → General → Sharing**.

# Open VM files in Mac VS Code from Kitty

Run `code .` in a VM shell to open that folder in the VS Code app on your Mac. The files and VS Code's integrated terminal stay on the VM. You can also run `code README.md`, or use `code -n .` for a new window.

You need a Mac with Kitty, Python 3.8 or newer, VS Code, and Microsoft's **Remote – SSH** extension. The VM needs an SSH server that allows Unix socket forwarding, Bash, and Python 3.8 or newer. The background tunnel needs a trusted SSH host key and an SSH key available without a prompt. Connect once to verify and accept the host key before installing.

From the root of your checkout, run this in a **local Kitty tab on the Mac**. Replace `my-vm` with your VM’s SSH destination or an alias from your Mac’s SSH config.

```sh
vm='my-vm'
/usr/bin/ssh -o BatchMode=yes -o ClearAllForwardings=yes "$vm" true &&
  python3 remote-vscode/install.py "$vm"
```

If VS Code isn’t in `/Applications`, pass `--code /absolute/path/to/code` to the installer.

The installer prints a `connect` command. Run it in a **local Kitty tab** to start a VM session, then try this at the VM prompt:

```sh
code .
```

Use the printed command when starting future sessions. Each launcher session on this Mac uses the same private VM socket. Multiple tabs can share it, and each Mac gets its own socket. If you are upgrading from the per-session tunnel, rerun the installer and open a new tab with the printed command once to pick up the managed socket. Reinstalling the managed version reuses that socket.

macOS starts the receiver and SSH tunnel at login and restarts either if it exits. The tunnel checks for a stale VM socket before binding it again. If the socket is missing or refusing connections, `code .` waits up to 15 seconds for the tunnel to come back. Closing a Kitty tab leaves the tunnel running.

The installer copies the VM wrapper to `~/.local/bin/code` and saves any prior executable as `~/.local/bin/code-before-remote-vscode`. The wrapper falls back to that executable outside launcher sessions. On the Mac, the installer puts the receiver, tunnel, and launcher under `~/.local/share/remote-vscode/` and loads two per-destination LaunchAgents. The launcher sets the socket and PATH for its VM shell. Installation requires no changes to Bash startup files or SSH config.

If `code .` cannot reach the Mac, check `tunnel.log` and `receiver.log` beside the printed `connect` command. For authentication errors, check that macOS can use your SSH key without an interactive prompt. For forwarding errors, check the VM's SSH server configuration. If the Mac window opens but can't connect, run **Remote-SSH: Connect to Host…** in VS Code and try the same SSH destination directly.

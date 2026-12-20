# vscode-script-remote-ssh

Run `code .` in a VM shell to open that folder in the VS Code app on your Mac. The files and VS Code's integrated terminal stay on the VM. You can also run `code README.md`, or use `code -n .` for a new window.

You need a Mac with Kitty, Make, Python 3.8 or newer, VS Code, and Microsoft's **Remote – SSH** extension. The VM needs an SSH server that allows Unix socket forwarding, Bash, and Python 3.8 or newer. The background tunnel needs a trusted SSH host key and an SSH key available without a prompt. Connect once to verify and accept the host key before installing.

## Get the scripts onto your Mac

Clone the repo on the Mac that runs VS Code. The repo is private, so this requires GitHub access.

```sh
git clone https://github.com/tylervovan/tyler-scripts.git
cd tyler-scripts/vscode-script-remote-ssh
```

If you keep a checkout on another machine, you can also copy the whole `vscode-script-remote-ssh/` folder to your Mac. Run this in a Mac terminal and replace the SSH destination and source path with those of your checkout.

```sh
scp -r user@source-host:/path/to/tyler-scripts/vscode-script-remote-ssh .
cd vscode-script-remote-ssh
```

## Connect a Linux machine

Run these one at a time from the `vscode-script-remote-ssh` directory on your Mac. Replace `user@linux-host` with the same SSH destination or alias each time.

```sh
make check VM=user@linux-host
make install VM=user@linux-host
make connect VM=user@linux-host
```

- `check` checks Mac VS Code and Remote - SSH, then checks Linux SSH authentication, Python 3.8 or newer, and Bash. Run `make check-vscode` to check only the Mac.
- `install` repeats the Mac check before setting up the bridge and the Linux `code` command. With a custom Mac VS Code install, pass `CODE='/absolute/path/to/code'` to the check and install targets.
- `connect` opens the configured SSH session. Use this target again for future sessions.

The Mac check verifies that Remote - SSH is installed and enabled in VS Code’s Default profile. If you use a different profile or disable extensions per workspace, check Remote - SSH in that profile or workspace too.

At the Linux prompt, change to a folder you want to open, then run:

```sh
code .
```

Each launcher session on this Mac uses the same private VM socket. Multiple tabs can share it, and each Mac gets its own socket. If you are upgrading from the per-session tunnel, rerun the installer and open a new tab with the printed command once to pick up the managed socket. Reinstalling the managed version reuses that socket.

macOS starts the receiver and SSH tunnel at login and restarts either if it exits. The tunnel checks for a stale VM socket before binding it again. If the socket is missing or refusing connections, `code .` waits up to 15 seconds for the tunnel to come back. Closing a Kitty tab leaves the tunnel running.

The installer copies the VM wrapper to `~/.local/bin/code` and saves any prior executable as `~/.local/bin/code-before-remote-vscode`. The wrapper falls back to that executable outside launcher sessions. On the Mac, the installer puts the receiver, tunnel, and launcher under `~/.local/share/remote-vscode/` and loads two per-destination LaunchAgents. The launcher sets the socket and PATH for its VM shell. Installation requires no changes to Bash startup files or SSH config.

If `code .` cannot reach the Mac, check `tunnel.log` and `receiver.log` beside the printed `connect` command. For authentication errors, check that macOS can use your SSH key without an interactive prompt. For forwarding errors, check the VM's SSH server configuration. If the Mac window opens but can't connect, run **Remote-SSH: Connect to Host…** in VS Code and try the same SSH destination directly.

## Update later

In a Git checkout, run `git pull --ff-only` to update the source. If you used SCP, copy the updated folder to your Mac. Run `make install VM=user@linux-host` again for each Linux destination you want to update. The installer copies the updated scripts into place.

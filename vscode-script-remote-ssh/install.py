#!/usr/bin/env python3
"""Install the bridge on this Mac and the wrapper on an SSH-accessible VM."""

import argparse
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import plistlib
import re
import shlex
import shutil
import sqlite3
import subprocess
import sys
import uuid

from tunnel import SSH

SOURCE = Path(__file__).resolve().parent
DEFAULT_CODE = "/Applications/Visual Studio Code.app/Contents/Resources/app/bin/code"
REMOTE_SSH = "ms-vscode-remote.remote-ssh"

REMOTE_INSTALL = """
import os
from pathlib import Path
import sys

home = Path.home()
socket_dir = home / ".cache" / "rvscode"
socket_path = socket_dir / sys.argv[1]
if len(os.fsencode(socket_path)) > 107 or ":" in str(socket_path):
    sys.exit(f"Invalid VM Unix socket path: {socket_path}")
socket_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
socket_dir.chmod(0o700)

code = home / ".local" / "bin" / "code"
code.parent.mkdir(parents=True, exist_ok=True)
backup = code.with_name("code-before-remote-vscode")
if code.exists() or code.is_symlink():
    with code.open("rb") as stream:
        managed = b"# remote-vscode managed wrapper" in stream.read(128)
    if not managed:
        if backup.exists() or backup.is_symlink():
            sys.exit(f"Move {backup} aside before installing over {code}")
        code.rename(backup)

staged = code.with_name(f".code-remote-vscode-{os.getpid()}")
staged.write_text(sys.stdin.read())
staged.chmod(0o755)
staged.replace(code)
print(socket_path)
"""


def check_vscode(code):
    code = code.expanduser().resolve()
    if not code.is_file() or not os.access(code, os.X_OK):
        sys.exit(f"VS Code CLI is missing or not executable: {code}. Install VS Code or set CODE.")

    # Match the receiver's environment when it launches VS Code.
    env = {key: value for key, value in os.environ.items() if not key.startswith("VSCODE_")}
    try:
        extensions = subprocess.check_output(
            [str(code), "--list-extensions"], env=env, text=True, timeout=15,
        )
    except (OSError, subprocess.SubprocessError) as error:
        sys.exit(f"Could not list installed VS Code extensions: {error}")
    if REMOTE_SSH not in extensions.casefold().splitlines():
        sys.exit("Install Microsoft's Remote - SSH extension in the Default profile of Mac VS Code.")

    # The VS Code CLI lists installed extensions even when they are disabled.
    try:
        bundle = next((parent for parent in code.parents if parent.suffix == ".app"), None)
        app_data = Path.home() / "Library" / "Application Support" / "Code"
        if bundle is not None:
            product_file = bundle / "Contents" / "Resources" / "app" / "product.json"
            product = json.loads(product_file.read_text())
            app_data = app_data.with_name(product["nameShort"])
            portable_name = product.get("portable") or f"{product['applicationName']}-portable-data"
            portable_data = bundle.parent / portable_name
            if "target" not in product and portable_data.is_dir():
                app_data = portable_data / "user-data"
        database = app_data / "User" / "globalStorage" / "state.vscdb"
        if database.exists():
            with closing(sqlite3.connect(database.as_uri() + "?mode=ro", uri=True)) as storage:
                row = storage.execute(
                    "SELECT value FROM ItemTable WHERE key = ?", ("extensionsIdentifiers/disabled",),
                ).fetchone()
            if row and any(entry["id"].casefold() == REMOTE_SSH for entry in json.loads(row[0])):
                sys.exit("Remote - SSH is disabled in the Default profile. Enable it in Mac VS Code.")
    except (OSError, ValueError, KeyError, TypeError, AttributeError, sqlite3.Error) as error:
        sys.exit(f"Could not verify Remote - SSH enablement in the Default profile: {error}")

    print("VS Code is installed and Remote - SSH is enabled in the Default profile.", flush=True)
    return code


def install_agent(domain, agents, label, program, log):
    service = f"{domain}/{label}"
    plist = agents / f"{label}.plist"
    running = subprocess.run(["launchctl", "print", service], capture_output=True)
    if running.returncode == 0:
        subprocess.run(["launchctl", "bootout", service], check=True)
    plist.write_bytes(plistlib.dumps({
        "Label": label,
        "ProgramArguments": program,
        "KeepAlive": True,
        "StandardErrorPath": str(log),
    }))
    subprocess.run(["launchctl", "bootstrap", domain, str(plist)], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", nargs="?", help="SSH destination, e.g. user@hostname or an SSH config alias")
    parser.add_argument(
        "--code", default=os.environ.get("REMOTE_VSCODE_CODE") or DEFAULT_CODE,
        type=Path, help="path to the Mac VS Code CLI",
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check-vscode", action="store_true", help="check the Mac VS Code and Remote - SSH setup")
    mode.add_argument("--connect", action="store_true", help="open the installed SSH launcher")
    args = parser.parse_args()

    if sys.platform != "darwin":
        parser.error("Run this on the Mac that runs VS Code")
    if args.check_vscode:
        check_vscode(args.code)
        return
    if not args.target or not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.@-]*", args.target):
        parser.error("Provide an SSH alias or a user@hostname destination")
    instance = hashlib.sha256(args.target.encode()).hexdigest()[:10]
    root = Path.home() / ".local" / "share" / "remote-vscode" / instance
    launcher = root / "connect"

    if args.connect:
        try:
            os.execv(str(launcher), [str(launcher)])
        except FileNotFoundError:
            parser.error(f"No launcher for {args.target}. Run make install VM={args.target} first.")

    code = check_vscode(args.code)

    local_socket = root / "open.sock"
    if len(os.fsencode(local_socket)) > 103 or ":" in str(local_socket):
        parser.error(f"Invalid local Unix socket path: {local_socket}")

    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    root.chmod(0o700)
    # Reuse this Mac's socket on reinstall while giving other Macs their own.
    socket_name_file = root / "socket-name"
    try:
        with socket_name_file.open("x") as stream:
            stream.write(f"{uuid.uuid4().hex[:16]}.sock\n")
    except FileExistsError:
        pass
    socket_name = socket_name_file.read_text().strip()
    if not re.fullmatch(r"[0-9a-f]{16}\.sock", socket_name):
        sys.exit(f"Invalid socket name in {socket_name_file}")

    install_command = shlex.join(["python3", "-c", REMOTE_INSTALL, socket_name])
    vm = subprocess.run(
        [
            SSH, "-o", "BatchMode=yes", "-o", "ConnectTimeout=5", "-o", "ControlPath=none",
            "-o", "ClearAllForwardings=yes", args.target, install_command,
        ],
        input=(SOURCE / "vm-code.py").read_text(), text=True, stdout=subprocess.PIPE, check=True,
    )
    remote_socket = vm.stdout.rstrip("\n").split("\n")[-1]
    if not remote_socket.startswith("/") or not remote_socket.endswith(f"/.cache/rvscode/{socket_name}"):
        sys.exit(f"Unexpected VM socket path: {remote_socket}")

    shutil.copyfile(SOURCE / "server.py", root / "server.py")
    shutil.copyfile(SOURCE / "tunnel.py", root / "tunnel.py")
    label = f"local.remote-vscode.{instance}"
    agents = Path.home() / "Library" / "LaunchAgents"
    agents.mkdir(parents=True, exist_ok=True)
    domain = f"gui/{os.getuid()}"
    install_agent(domain, agents, label, [
        sys.executable, str(root / "server.py"), "--socket", str(local_socket),
        "--target", args.target, "--code", str(code),
    ], root / "receiver.log")
    install_agent(domain, agents, f"{label}-tunnel", [
        sys.executable, str(root / "tunnel.py"), "--target", args.target,
        "--remote-socket", remote_socket, "--local-socket", str(local_socket),
    ], root / "tunnel.log")

    shell = (
        f"export REMOTE_VSCODE_SOCKET={shlex.quote(remote_socket)}; "
        'export PATH="$HOME/.local/bin:$PATH"; exec bash -i'
    )
    connect = shlex.join([SSH, "-t", "-o", "ClearAllForwardings=yes", args.target, shell])
    launcher.write_text(f"#!/bin/sh\nexport TERM=xterm-256color\nexec {connect}\n")
    launcher.chmod(0o700)
    print(f"Run from a local Kitty tab: {shlex.quote(str(launcher))}")


if __name__ == "__main__":
    main()

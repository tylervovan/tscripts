#!/usr/bin/env python3
# remote-vscode managed wrapper
"""Send a VM file or folder to the VS Code app on your Mac."""

import argparse
import errno
import json
import os
from pathlib import Path
import socket
import sys
import time


def main():
    socket_path = os.environ.get("REMOTE_VSCODE_SOCKET")
    previous = Path(__file__).with_name("code-before-remote-vscode")
    cli_command = sys.argv[1:2] in (["tunnel"], ["agent"], ["serve-web"], ["version"], ["update"])
    if previous.exists() and (not socket_path or cli_command):
        os.execv(str(previous), [str(previous), *sys.argv[1:]])

    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("-n", dest="mode", action="store_const", const="-n")
    mode.add_argument("-r", dest="mode", action="store_const", const="-r")
    parser.add_argument("paths", nargs="*", default=["."])
    args = parser.parse_args()

    if not socket_path:
        sys.exit("Open a VM shell from your Mac with make connect VM=user@linux-host first.")

    entries = []
    for value in args.paths:
        path = Path(value).expanduser().resolve()
        entries.append((str(path), "folder" if path.is_dir() else "file"))

    try:
        with socket.socket(socket.AF_UNIX) as connection:
            connection.settimeout(40)
            deadline = time.monotonic() + 15
            while True:
                try:
                    connection.connect(socket_path)
                    break
                except OSError as error:
                    if error.errno not in (errno.ENOENT, errno.ECONNREFUSED) or time.monotonic() >= deadline:
                        raise
                    time.sleep(0.25)
            connection.sendall(json.dumps({"entries": entries, "mode": args.mode}).encode() + b"\n")
            reply = json.loads(connection.makefile("rb").readline(65537))
    except (OSError, ValueError) as error:
        sys.exit(f"Could not reach Mac VS Code. Check receiver.log and tunnel.log beside the Mac launcher.\n{error}")
    if not reply.get("ok"):
        sys.exit(reply["error"])


if __name__ == "__main__":
    main()

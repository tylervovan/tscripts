#!/usr/bin/env python3
"""Maintain a reverse SSH socket from the VM to the Mac receiver."""

import argparse
import os
import shlex
import subprocess


SSH = "/usr/bin/ssh"

# sshd can leave the socket file behind after a disconnect. Remove it only
# after confirming that it still names the same inactive, user-owned socket.
PREPARE_SOCKET = """
import errno
import os
from pathlib import Path
import socket
import stat
import sys

path = Path(sys.argv[1])
path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
try:
    original = path.lstat()
except FileNotFoundError:
    sys.exit(0)
if original.st_uid != os.getuid() or not stat.S_ISSOCK(original.st_mode):
    sys.exit(f"Unexpected file at {path}")

with socket.socket(socket.AF_UNIX) as probe:
    probe.settimeout(2)
    try:
        probe.connect(str(path))
    except FileNotFoundError:
        sys.exit(0)
    except OSError as error:
        if error.errno != errno.ECONNREFUSED:
            raise
    else:
        sys.exit(f"Another process is listening at {path}")

try:
    if not os.path.samestat(original, path.lstat()):
        sys.exit(f"Socket changed while checking {path}")
    path.unlink()
except FileNotFoundError:
    pass
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", required=True)
    parser.add_argument("--remote-socket", required=True)
    parser.add_argument("--local-socket", required=True)
    args = parser.parse_args()

    ssh = [SSH, "-T", "-o", "BatchMode=yes", "-o", "ConnectTimeout=5", "-o", "ControlPath=none"]
    prepare = shlex.join(["python3", "-c", PREPARE_SOCKET, args.remote_socket])
    subprocess.run([*ssh, "-o", "ClearAllForwardings=yes", args.target, prepare], check=True)

    os.execv(SSH, [
        *ssh, "-N", "-o", "ExitOnForwardFailure=yes",
        "-o", "ServerAliveInterval=10", "-o", "ServerAliveCountMax=2",
        "-R", f"{args.remote_socket}:{args.local_socket}", args.target,
    ])


if __name__ == "__main__":
    main()

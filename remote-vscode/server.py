#!/usr/bin/env python3
"""Open VM paths in the local VS Code app through a private Unix socket."""

import argparse
import json
import os
from pathlib import Path
import socketserver
import subprocess
from urllib.parse import quote


class OpenRequest(socketserver.StreamRequestHandler):
    def handle(self):
        self.connection.settimeout(10)
        line = self.rfile.readline(65537)
        if not line:
            return

        try:
            if len(line) > 65536:
                raise ValueError("Request is too large")
            request = json.loads(line)
            entries = request["entries"]
            mode = request.get("mode")
            if mode not in (None, "-n", "-r") or not 1 <= len(entries) <= 32:
                raise ValueError("Provide 1 to 32 paths and an optional window mode")

            args = [self.server.code]
            if mode:
                args.append(mode)
            authority = quote(self.server.target, safe="@.-_+")
            for path, kind in entries:
                if not path.startswith("/") or "\0" in path or kind not in ("file", "folder"):
                    raise ValueError("Expected an absolute VM file or folder")
                args.extend([f"--{kind}-uri", f"vscode-remote://ssh-remote+{authority}{quote(path)}"])

            env = {key: value for key, value in os.environ.items() if not key.startswith("VSCODE_")}
            result = subprocess.run(args, env=env, capture_output=True, text=True, timeout=30)
            if result.returncode:
                raise RuntimeError(result.stderr.strip() or f"VS Code exited with {result.returncode}")
            reply = {"ok": True}
        except (ValueError, KeyError, TypeError, AttributeError, OSError, RuntimeError,
                subprocess.TimeoutExpired) as error:
            reply = {"ok": False, "error": str(error)}

        self.wfile.write(json.dumps(reply).encode() + b"\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--socket", required=True, type=Path)
    parser.add_argument("--target", required=True)
    parser.add_argument("--code", required=True)
    args = parser.parse_args()

    os.umask(0o077)
    args.socket.unlink(missing_ok=True)
    with socketserver.ThreadingUnixStreamServer(str(args.socket), OpenRequest) as server:
        server.code = args.code
        server.target = args.target
        server.serve_forever()


if __name__ == "__main__":
    main()

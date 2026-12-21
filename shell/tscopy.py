#!/usr/bin/env python3
"""Copy the contents of the current directory to a local or SSH destination."""

import argparse
import re
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path


SSH_DESTINATION = re.compile(r"((?:[\w.-]+@)?(?:[\w.-]+|\[[\w:.%~-]+\])):(.*)", re.ASCII)
SSH_LOGIN = re.compile(r"([\w.-]+)@([\w.-]+)", re.ASCII)
DESTINATION_DIRTY = 42


def confirm(question):
    print(f"{question} [y/N] ", end="", file=sys.stderr, flush=True)
    return sys.stdin.readline().strip().lower() in {"y", "yes"}


def confirm_create(destination, dry_run):
    print(f"Warning: destination directory {destination!r} does not exist.", file=sys.stderr)
    if dry_run:
        sys.exit(1)
    if not confirm("Create it and copy the current directory into it?"):
        sys.exit("Copy cancelled.")


def remote_shell_path(path):
    if path in {"", "~", "~/"}:
        return '"$HOME"'
    if path.startswith("~/"):
        return '"$HOME"/' + shlex.quote(path[2:])
    return shlex.quote(path)


def ssh_command(host):
    login, separator, hostname = host.rpartition("@")
    return ["ssh", "--", login + separator + hostname.strip("[]")]


def completion_hosts():
    ssh_dir = Path.home() / ".ssh"
    for name in ("config", "known_hosts"):
        path = ssh_dir / name
        if not path.is_file():
            continue
        for line in path.read_text(errors="replace").splitlines():
            if name == "config":
                entry = re.match(r"\s*Host[\s=]+([^#]+)", line, re.IGNORECASE)
                if entry:
                    yield from entry[1].split()
            else:
                fields = line.split()
                if fields:
                    yield from fields[0].split(",")


def ssh_alias_logins(aliases):
    for line in aliases:
        if "ssh " not in line:
            continue
        try:
            assignment = shlex.split(line.removeprefix("alias "))
        except ValueError:
            continue
        if len(assignment) != 1 or "=" not in assignment[0]:
            continue
        command = assignment[0].split("=", 1)[1].split()
        if len(command) == 2 and command[0] == "ssh":
            login = SSH_LOGIN.fullmatch(command[1])
            if login:
                yield login.groups()


def completion_candidates(prefix, aliases=()):
    remote = SSH_DESTINATION.fullmatch(prefix)
    if remote:
        host, path = remote.groups()
        directory, separator, partial = path.rpartition("/")
        base = directory + separator
        # Keep completion noninteractive on a slow or unfamiliar host.
        pattern = ".*/" if partial.startswith(".") else "*/"
        command = (
            f"cd -- {remote_shell_path(base or '.')} && "
            f"for entry in {pattern}; do "
            '[ ! -d "$entry" ] || printf "%s\\n" "$entry"; done'
        )
        ssh = ssh_command(host)
        try:
            result = subprocess.run(
                [ssh[0], "-o", "BatchMode=yes", "-o", "ConnectTimeout=2",
                 "-o", "StrictHostKeyChecking=yes", *ssh[1:], command],
                capture_output=True, text=True, errors="replace", timeout=3,
            )
        except (OSError, subprocess.TimeoutExpired):
            return []
        return [f"{host}:{base}{entry}" for entry in result.stdout.splitlines()
                if result.returncode == 0 and entry.startswith(partial) and entry.endswith("/")]

    if prefix.startswith("-"):
        return [option for option in ("--dry-run", "--help") if option.startswith(prefix)]

    directory, separator, partial = prefix.rpartition("/")
    base = directory + separator
    try:
        local = [f"{base}{entry.name}/" for entry in Path(base or ".").expanduser().iterdir()
                 if entry.name.startswith(partial) and entry.is_dir()
                 and (partial.startswith(".") or not entry.name.startswith("."))
                 and "\n" not in entry.name]
    except OSError:
        local = []
    if separator:
        return sorted(local)
    logins = set(ssh_alias_logins(aliases))
    user, at, host_prefix = prefix.partition("@")
    if not at:
        usernames = {f"{login}@" for login, _ in logins if login.startswith(user)}
        return sorted(set(local) | usernames)

    hosts = {host for login, host in logins if login == user}
    hosts.update(completion_hosts())
    destinations = {f"{user}@{host}:" for host in hosts if host.startswith(host_prefix)
                    and re.fullmatch(r"[\w.-]+", host, re.ASCII)}
    return sorted(set(local) | destinations)


def sync_git(run_at_destination, dry_run):
    if not Path(".git").exists():
        return

    branch_result = subprocess.run(["git", "symbolic-ref", "--quiet", "--short", "HEAD"],
                                   text=True, capture_output=True, check=False)
    if branch_result.returncode:
        sys.exit("Check out the Git branch you want to copy before running tscopy.")
    branch = branch_result.stdout.strip()
    commit = subprocess.check_output(["git", "rev-parse", "--verify", "HEAD"], text=True).strip()
    branch_arg = shlex.quote(branch)
    commit_arg = shlex.quote(commit)
    if dry_run:
        print(f"Would transfer Git branch {branch} at {commit[:12]} using a bundle.", flush=True)
        return

    # The receiver writes only a temporary bundle. Its own remotes and refs stay in Git's control.
    receive = f"""
set -eu
bundle=$(mktemp)
trap 'rm -f -- "$bundle"' EXIT
cat >"$bundle"
if [ ! -e .git ]; then
    git clone --branch {branch_arg} "$bundle" .
    git remote remove origin
    exit 0
fi
git fetch --no-tags "$bundle" {shlex.quote("refs/heads/" + branch)}
if [ "$(git symbolic-ref --quiet --short HEAD)" != {branch_arg} ]; then
    echo "Git commits fetched into FETCH_HEAD. Check out the destination branch {branch_arg} and retry." >&2
    exit 1
fi
if ! git merge-base --is-ancestor HEAD {commit_arg}; then
    echo 'Git commits fetched into FETCH_HEAD. The destination branch cannot fast-forward.' >&2
    exit 1
fi
if [ -n "$(git status --porcelain --ignore-submodules=dirty)" ]; then
    exit {DESTINATION_DIRTY}
fi
git merge --ff-only {commit_arg}
"""
    with tempfile.TemporaryDirectory(prefix="tscopy-") as directory:
        bundle = Path(directory) / "commits.bundle"
        subprocess.run(["git", "bundle", "create", str(bundle), "HEAD", "--branches", "--tags"], check=True)
        with bundle.open("rb") as stream:
            result = run_at_destination(receive, stdin=stream)
    if result.returncode == DESTINATION_DIRTY:
        if not confirm("The destination has local edits or untracked files. Save them in a Git stash before copying?"):
            sys.exit("Git commits are available in FETCH_HEAD. Working files were not copied.")
        run_at_destination(
            f'test "$(git symbolic-ref --quiet --short HEAD)" = {branch_arg} && '
            f"git merge-base --is-ancestor HEAD {commit_arg} && "
            "git stash push --include-untracked -m 'tscopy: destination edits before transfer' && "
            'test -z "$(git status --porcelain --ignore-submodules=dirty)" && '
            f"git merge --ff-only {commit_arg}",
            check=True,
        )
    else:
        result.check_returncode()


def copy_local(destination, rsync, dry_run):
    target = Path(destination).expanduser().resolve()
    source = Path.cwd()
    if target == source or source in target.parents:
        sys.exit("Choose a destination outside the current directory.")
    if not target.is_dir():
        if target.exists():
            sys.exit(f"Destination {destination!r} is not a directory.")
        confirm_create(destination, dry_run)
        target.mkdir(parents=True, exist_ok=True)
    sync_git(lambda script, **kwargs: subprocess.run(["sh", "-c", script], cwd=target, **kwargs), dry_run)
    return subprocess.run([*rsync, "--", "./", f"{target}/"]).returncode


def copy_remote(destination, host, path, rsync, dry_run):
    if path.startswith(":"):
        sys.exit("Use an SSH destination in the form user@host:path.")
    ssh = ssh_command(host)
    remote_path = remote_shell_path(path)

    probe = (
        f"if [ -d {remote_path} ]; then exit 0; "
        f"elif [ -e {remote_path} ] || [ -L {remote_path} ]; then exit 3; "
        "else exit 4; fi"
    )
    result = subprocess.run([*ssh, probe], stdin=subprocess.DEVNULL).returncode
    if result == 3:
        sys.exit(f"Destination {destination!r} is not a directory.")
    if result == 4:
        confirm_create(destination, dry_run)
        subprocess.run([*ssh, f"mkdir -p -- {remote_path}"], stdin=subprocess.DEVNULL, check=True)
    elif result != 0:
        sys.exit(f"Could not check destination {destination!r} over SSH.")

    sync_git(lambda script, **kwargs: subprocess.run(
        [*ssh, f"cd -- {remote_path} && sh -c {shlex.quote(script)}"], **kwargs
    ), dry_run)

    # macOS openrsync splits --rsync-path into words before passing it to SSH.
    # Keep the quoted destination inside a temporary receiver script instead.
    install = (
        'helper=$(mktemp /tmp/tscopy-rsync.XXXXXX) || exit; '
        'if ! cat >"$helper" || ! chmod 700 "$helper"; then rm -f -- "$helper"; exit 1; fi; '
        'printf "%s\\n" "$helper"'
    )
    helper = subprocess.check_output(
        [*ssh, install], input=f'#!/bin/sh\ncd -- {remote_path} || exit\nexec rsync "$@"\n', text=True
    ).strip()
    if not re.fullmatch(r"/tmp/tscopy-rsync\.[a-zA-Z0-9]+", helper):
        sys.exit("Could not identify the temporary rsync receiver.")
    try:
        return subprocess.run([*rsync, "-e", "ssh", f"--rsync-path={helper}", "--", "./", f"{host}:./"]).returncode
    finally:
        subprocess.run([*ssh, f"rm -f -- {helper}"], stdin=subprocess.DEVNULL, check=False)


def main():
    parser = argparse.ArgumentParser(
        prog="tscripts tscopy",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Examples
  tscripts tscopy -n scr-node@scr-node-1.local:tscripts/
  tscripts tscopy scr-node@scr-node-1.local:tscripts/
  tscripts tscopy ../project-copy/

In an SSH destination, put the remote username before @, the hostname after @,
and the remote directory after the colon. Relative paths start in the remote
user's home directory. Tab completes usernames from your SSH aliases, then
hostnames and directories.

A copy asks before creating a missing destination. Run from the root of a
Git checkout to transfer its current branch's commits in a Git bundle.""",
    )
    parser.add_argument("destination", nargs="?", help="local directory or username@hostname:directory/")
    parser.add_argument(
        "-n", "--dry-run", action="store_true",
        help="preview the transfer to an existing directory without copying files or updating Git",
    )
    parser.add_argument("--complete", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.complete is not None:
        for match in completion_candidates(args.complete, () if sys.stdin.isatty() else sys.stdin):
            print(match)
        return 0
    if args.destination is None:
        if args.dry_run:
            parser.error("--dry-run requires a destination directory")
        parser.print_help()
        return 0
    if "://" in args.destination:
        parser.error("use a local path or an SSH destination in the form user@host:path")

    rsync = ["rsync", "-av", "--exclude=.git", "--exclude=.DS_Store"]
    if args.dry_run:
        rsync.append("--dry-run")

    remote = SSH_DESTINATION.fullmatch(args.destination)
    if remote and not remote[2]:
        parser.error("add a directory after the hostname, such as username@hostname:tscripts/ or username@hostname:~/")
    try:
        if remote:
            return copy_remote(args.destination, *remote.groups(), rsync, args.dry_run)
        return copy_local(args.destination, rsync, args.dry_run)
    except KeyboardInterrupt:
        print("\nCopy cancelled.", file=sys.stderr)
        return 130
    except (OSError, subprocess.CalledProcessError) as error:
        sys.exit(f"tscopy: {error}")


if __name__ == "__main__":
    sys.exit(main())

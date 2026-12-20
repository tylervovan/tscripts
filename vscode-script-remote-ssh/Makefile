.DEFAULT_GOAL := help

export VM
export REMOTE_VSCODE_CODE = $(CODE)

.PHONY: help check-vscode check install connect alias require-vm

help:
	@printf '%s\n' \
		'make check-vscode                Check Mac VS Code and Remote - SSH' \
		'make check VM=user@linux-host    Check Mac VS Code and Linux SSH, Python 3.8+, and Bash' \
		'make install VM=user@linux-host  Install the Mac bridge and Linux code wrapper' \
		'make connect VM=user@linux-host  Open the configured SSH session' \
		'make alias                      Set up code in Bash on the paired Linux machine'

check-vscode:
	@exec python3 -B install.py --check-vscode

check: require-vm check-vscode
	@ssh -o BatchMode=yes -o ClearAllForwardings=yes -- "$$VM" \
		'hostname && python3 --version && python3 -c "import sys; sys.exit(sys.version_info < (3, 8))" && command -v bash'

install: require-vm
	@exec python3 -B install.py "$$VM"

connect: require-vm
	@exec python3 -B install.py --connect "$$VM"

alias:
	@exec bash setup-alias.sh

require-vm:
	@test -n "$$VM" || { printf '%s\n' 'Set VM=user@linux-host or use an SSH config alias.' >&2; exit 2; }

.DEFAULT_GOAL := help

export VM CODE

.PHONY: help check install connect require-vm

help:
	@printf '%s\n' \
		'make check VM=user@linux-host    Check SSH, Python 3.8+, and Bash' \
		'make install VM=user@linux-host  Install the Mac bridge and Linux code wrapper' \
		'make connect VM=user@linux-host  Open the configured SSH session'

check: require-vm
	@ssh -o BatchMode=yes -o ClearAllForwardings=yes -- "$$VM" \
		'hostname && python3 --version && python3 -c "import sys; sys.exit(sys.version_info < (3, 8))" && command -v bash'

install: require-vm
	@set -- "$$VM"; \
	if [ -n "$$CODE" ]; then set -- "$$@" --code "$$CODE"; fi; \
	exec python3 -B install.py "$$@"

connect: require-vm
	@exec python3 -B install.py --connect "$$VM"

require-vm:
	@test -n "$$VM" || { printf '%s\n' 'Set VM=user@linux-host or use an SSH config alias.' >&2; exit 2; }

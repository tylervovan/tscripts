.DEFAULT_GOAL := help

.PHONY: help vscode-ssh neovim update-neovim nvimbinds vim cpp-tools kitty recopy-kitty
.NOTPARALLEL:

help:
	@printf '%s\n' \
		'make vscode-ssh  Install VS Code and start OpenSSH Server' \
		'make neovim      Install Neovim' \
		'make update-neovim  Apply Tyler’s checked-in Neovim config' \
		'make nvimbinds   Install the Neovim command reference and alias' \
		'make vim         Install Vim' \
		'make cpp-tools   Install clangd, CMake, Ninja, a compiler, and GDB' \
		'make kitty       Install Kitty if needed and link its config' \
		'make recopy-kitty  Link the checked-in Kitty config'

vscode-ssh:
	./linux-setup/setup-vscode-ssh.sh

neovim:
	./linux-setup/setup-editor.sh neovim

update-neovim:
	python3 nvim/update-config.py

nvimbinds:
	python3 nvim/update-config.py --binds-only

vim:
	./linux-setup/setup-editor.sh vim

cpp-tools:
	./linux-setup/setup-cpp-tools.sh

kitty:
	./kitty/setup.sh --install

recopy-kitty:
	./kitty/setup.sh

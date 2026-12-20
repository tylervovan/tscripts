.DEFAULT_GOAL := help

.PHONY: help vscode-ssh neovim vim
.NOTPARALLEL:

help:
	@printf '%s\n' \
		'make vscode-ssh  Install VS Code and start OpenSSH Server' \
		'make neovim      Install Neovim' \
		'make vim         Install Vim'

vscode-ssh:
	./linux-setup/setup-vscode-ssh.sh

neovim:
	./linux-setup/setup-editor.sh neovim

vim:
	./linux-setup/setup-editor.sh vim

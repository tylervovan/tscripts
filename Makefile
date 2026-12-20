.DEFAULT_GOAL := help

.PHONY: help scripts-push aliases-update vscode-ssh neovim update-neovim nvimbinds vim cpp-tools kitty recopy-kitty
.NOTPARALLEL:

help:
	@printf '%s\n' \
		'make scripts-push  Stage changes, commit with today’s date, and push' \
		'make aliases-update  Apply the shared Bash or Zsh aliases' \
		'make vscode-ssh  Install VS Code and start OpenSSH Server' \
		'make neovim      Install Neovim' \
		'make update-neovim  Apply Tyler’s checked-in Neovim config' \
		'make nvimbinds   Apply the shared aliases, including nvimbinds' \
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
	python3 shell/update-aliases.py

nvimbinds: aliases-update

aliases-update:
	python3 shell/update-aliases.py

vim:
	./linux-setup/setup-editor.sh vim

cpp-tools:
	./linux-setup/setup-cpp-tools.sh

kitty:
	./kitty/setup.sh --install

recopy-kitty:
	./kitty/setup.sh

scripts-push:
	git add -A
	@if git diff --cached --quiet; then \
		printf '%s\n' 'No changes to commit.'; \
	else \
		git commit -m "$$(LC_ALL=C date '+%b %d %Y')"; \
	fi
	git push --set-upstream origin HEAD

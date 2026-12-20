.DEFAULT_GOAL := help

.PHONY: help scripts-push aliases-update tscripts vscode-ssh neovim update-neovim nvimbinds commands vim cpp-tools kitty recopy-kitty
.NOTPARALLEL:

ifeq ($(shell uname -s),Darwin)
EDITOR_SETUP := ./macos-setup/setup.sh
CPP_SETUP := ./macos-setup/setup.sh cpp-tools
VSCODE_SSH_SETUP := ./macos-setup/setup.sh vscode-ssh
else
EDITOR_SETUP := ./linux-setup/setup-editor.sh
CPP_SETUP := ./linux-setup/setup-cpp-tools.sh
VSCODE_SSH_SETUP := ./linux-setup/setup-vscode-ssh.sh
endif

help:
	@printf '%s\n' \
		'make scripts-push  Stage changes, commit with today’s date, and push' \
		'make aliases-update  Apply the shared Bash or Zsh aliases' \
		'make tscripts    Set up the tscripts shortcut' \
		'make vscode-ssh  Install VS Code and enable SSH access' \
		'make neovim      Install Neovim' \
		'make update-neovim  Apply Tyler’s checked-in Neovim config' \
		'make nvimbinds   Open the Neovim quick reference' \
		'make commands    Open the useful commands reference in Neovim' \
		'make vim         Install Vim' \
		'make cpp-tools   Set up C/C++ build and language tools' \
		'make kitty       Install Kitty if needed and link its config' \
		'make recopy-kitty  Link the checked-in Kitty config'

vscode-ssh:
	$(VSCODE_SSH_SETUP)

neovim:
	$(EDITOR_SETUP) neovim

update-neovim:
	python3 nvim/update-config.py
	python3 shell/update-aliases.py

nvimbinds:
	@nvim -- nvim/binds.md

commands:
	@nvim -- commands.md

tscripts: aliases-update

aliases-update:
	python3 shell/update-aliases.py

vim:
	$(EDITOR_SETUP) vim

cpp-tools:
	$(CPP_SETUP)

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

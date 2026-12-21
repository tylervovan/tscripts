.DEFAULT_GOAL := help

.PHONY: help scripts-push gitaddcommitpush tscopy aliases-update tscripts install-tscripts vscode-ssh neovim update-neovim nvimbinds commands vim cpp-tools kitty
.NOTPARALLEL:

ifeq ($(shell uname -s),Darwin)
EDITOR_SETUP := ./macos-setup/setup.sh
CPP_SETUP := ./macos-setup/setup.sh cpp-tools
VSCODE_SSH_SETUP := ./vscode-setup/macos.sh
else
EDITOR_SETUP := ./linux-setup/setup-editor.sh
CPP_SETUP := ./linux-setup/setup-cpp-tools.sh
VSCODE_SSH_SETUP := ./vscode-setup/linux.sh
endif

help:
	@printf '%s\n' \
		'make scripts-push  Stage changes, commit with today’s date, and push' \
		'tscripts gitaddcommitpush  Stage, date-commit, and push the current Git repo' \
		'tscripts tscopy <destination>  Copy the current directory and its Git commits' \
		'make aliases-update  Apply the shared Bash or Zsh aliases' \
		'make install-tscripts  Set up the checkout, shortcuts, and shell completion' \
		'make vscode-ssh  Install VS Code and enable SSH access' \
		'make neovim      Install Neovim' \
		'make update-neovim  Apply Tyler’s checked-in Neovim config' \
		'make nvimbinds   Open the Neovim quick reference' \
		'make commands    Open the useful commands reference in Neovim' \
		'make vim         Install Vim' \
		'make cpp-tools   Set up C/C++ build and language tools' \
		'make kitty       Install Kitty if needed and apply its config'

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

tscripts: install-tscripts

install-tscripts:
	python3 shell/update-aliases.py --install

aliases-update:
	python3 shell/update-aliases.py

vim:
	$(EDITOR_SETUP) vim

cpp-tools:
	$(CPP_SETUP)

kitty:
	./kitty/setup.sh --install

scripts-push:
	./shell/git-add-commit-push.sh

# Make runs recipes from the tscripts checkout, but inherits the caller's PWD.
gitaddcommitpush: export TSCRIPTS_CALLER_DIRECTORY := $(value PWD)
gitaddcommitpush:
	./shell/git-add-commit-push.sh "$$TSCRIPTS_CALLER_DIRECTORY"

tscopy: export TSCRIPTS_CALLER_DIRECTORY := $(value PWD)
tscopy: export TSCRIPTS_COPY_DEST = $(DEST)
tscopy:
	@cd -- "$${TSCRIPTS_CALLER_DIRECTORY:-$(CURDIR)}" && \
		if [ -n "$$TSCRIPTS_COPY_DEST" ]; then \
			python3 "$(CURDIR)/shell/tscopy.py" -- "$$TSCRIPTS_COPY_DEST"; \
		else \
			python3 "$(CURDIR)/shell/tscopy.py" --help; \
		fi

-include private/Makefile

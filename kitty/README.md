# Kitty

Both profiles preserve Tyler's installed master configuration, including the Chalk theme, font, and Command-key shortcuts. The Linux profile intentionally preserves shortcuts and shell paths without Linux translation. Commented default examples are omitted. Shared settings live in `common.conf`; shortcuts live in the OS-specific files.

## Architecture

```text
kitty-linux.conf
├── common.conf       # Shared appearance and behavior; includes linux-theme.conf (Chalk)
└── linux.conf        # Master shortcuts, without Linux translation

kitty-macos.conf
├── common.conf       # Shared appearance and behavior; includes linux-theme.conf (Chalk)
└── macos.conf        # macOS shortcuts
```

## Setup

From the root of Tyler Scripts, run `make kitty` to install Kitty if needed and apply the profile for your OS. It uses Homebrew on macOS and APT on Debian or Ubuntu. If you already have Kitty, run `make recopy-kitty` to apply just the profile.

The setup backs up your current `kitty.conf` if it differs, then puts an `include` in its place. Keep the checkout at that path so Kitty can load it. Reload Kitty after changing profiles.

## macOS shortcuts

Press **Command+Shift+X** to zoom the focused pane to fill its tab. Press it again to restore the previous split layout. This does not enter macOS fullscreen.

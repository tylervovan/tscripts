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

To use a profile by default, back up `~/.config/kitty/kitty.conf`, then replace its contents with an include pointing to your checkout:

```conf
# Linux
    include [path to workspace]/tyler-dotfiles/kitty/kitty-linux.conf
```

```conf
# macOS (adjust the checkout path)
include [path to workspace]/tyler-dotfiles/kitty/kitty-macos.conf
```

Restart Kitty after changing profiles.

## macOS shortcuts

Press **Command+Shift+X** to zoom the focused pane to fill its tab. Press it again to restore the previous split layout. This does not enter macOS fullscreen.

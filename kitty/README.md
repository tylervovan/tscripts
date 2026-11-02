# Kitty

`common.conf` sets opacity and layouts. Each OS profile loads it plus its own settings.

## Architecture

```text
kitty-linux.conf
├── common.conf       # Shared opacity and layouts
└── linux.conf        # Linux home-directory shortcuts

kitty-macos.conf
├── common.conf       # Shared opacity and layouts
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

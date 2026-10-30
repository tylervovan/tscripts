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

Each entry point includes `common.conf` first, then its OS settings. Later settings override earlier ones. Linux current-directory shortcuts are defined in `kitty-linux.conf`.

## Setup

Launch from the repository root:

```sh
# Linux
kitty --config "$PWD/kitty/kitty-linux.conf"

# macOS
kitty --config "$PWD/kitty/kitty-macos.conf"
```

To use a profile by default, back up `~/.config/kitty/kitty.conf`, then replace its contents with an include pointing to your checkout:

```conf
# Linux
include ~/workspaces/tyler-dotfiles/kitty/kitty-linux.conf
```

```conf
# macOS (adjust the checkout path)
include ~/workspaces/tyler-dotfiles/kitty/kitty-macos.conf
```

Restart Kitty after changing profiles.

## Shortcuts

| Action | Linux | macOS |
| --- | --- | --- |
| Split left/right, current directory | Ctrl+Shift+E | Command+Shift+E |
| Split top/bottom, current directory | Ctrl+Shift+O | Command+Shift+O |
| New tab, current directory | Ctrl+Shift+T | Command+T |
| Close focused pane | Ctrl+Shift+W | Command+W |
| Split left/right, home directory | Ctrl+Shift+Alt+E | Command+Shift+Option+E |
| Split top/bottom, home directory | Ctrl+Shift+Alt+O | Command+Shift+Option+O |
| New tab, home directory | Ctrl+Shift+Alt+T | Command+Shift+Option+T |

Home-directory shortcuts use `~`. Ctrl+Shift+Q is disabled on both platforms; Command+Shift+W is also disabled on macOS.

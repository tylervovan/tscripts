# Tyler dotfiles

Personal configuration for Linux and macOS.

```text
kitty/
  common.conf       # Shared appearance, layouts, and shortcuts
  linux.conf        # Linux workspace shortcuts
  macos.conf        # macOS overrides (placeholder)
  kitty-linux.conf  # Linux entry point
  kitty-macos.conf  # macOS entry point
```

The Kitty settings were copied from `~/.config/kitty/kitty.conf`.
The active configuration was left unchanged.

## Try Kitty profiles

From the repository root:

```sh
# Linux
kitty --config "$PWD/kitty/kitty-linux.conf"
# macOS
kitty --config "$PWD/kitty/kitty-macos.conf"
```

The macOS profile currently uses the shared settings. Linux workspace shortcuts
point to `~/workspaces`; macOS shortcuts can be added to `macos.conf`
when the workspace path is known. Later includes can override shared settings.

## Use a profile by default

Back up your existing `~/.config/kitty/kitty.conf` first. Then put one include
line in that file, using the absolute path to this checkout:

```conf
# Linux example
include ~/workspaces/tyler-dotfiles/kitty/kitty-linux.conf
```

On macOS, use your checkout path and `kitty-macos.conf` instead.

Future shell and Neovim configurations can live in `shell/` and `nvim/`.
Keep credentials and other secrets outside this repository.

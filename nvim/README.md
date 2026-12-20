# Neovim

Tyler’s VM setup uses Blink for completion, clangd for C/C++, and Pyright for Python.

## Apply Tyler’s config

From the root of Tyler Scripts, run `make update-neovim`. It copies the [Lua config](tyler-config/init.lua), the Markdown fix, and the plugin lockfile into your Neovim config directory. It backs up any files it replaces there.

Use Neovim 0.11.3 or newer. Open Neovim again after applying the config. If the machine already has different plugin versions, run `:Lazy restore` to match the checked-in revisions. [Lazy lockfile documentation](https://lazy.folke.io/usage/lockfile)

This config includes render-markdown.nvim, GitSigns for change markers, Fugitive for `:Git` commands, and OSC 52 clipboard support for terminals such as Kitty. [Neovim clipboard providers](https://neovim.io/doc/user/provider/#clipboard-osc52)

## Quick command reference

The [command reference](binds.md) lists editing keys and commands for Markdown, GitSigns, and Fugitive. Edit it directly in the repo. `nvimbinds` opens this file in Neovim.

`make aliases-update` sets up the shared Bash or Zsh aliases. `make nvimbinds` runs the same setup, and `make update-neovim` runs it after applying the editor config. Open a new shell to use the updated aliases.

## C/C++ tools

From the root of Tyler Scripts, run `make cpp-tools`. On Debian and Ubuntu it installs the compiler, clangd, CMake, Ninja, and GDB. On macOS it installs CMake and Ninja and uses clangd and LLDB from the Apple Command Line Tools. Run builds in the same environment where the project’s dependencies are installed.

## CMake in Neovim

For an existing lazy.nvim configuration, copy the [CMake plugin spec](cmake-tools.lua) from the repo root:

```sh
cp nvim/cmake-tools.lua "${XDG_CONFIG_HOME:-$HOME/.config}/nvim/cmake-tools.lua"
```

Add this line to the list passed to `require("lazy").setup` in your `init.lua`:

```lua
dofile(vim.fn.stdpath("config") .. "/cmake-tools.lua"),
```

Restart Neovim and run `:Lazy sync`. In the project, use `:CMakeGenerate`, `:CMakeBuild`, and `:CMakeRun`. Use `:CMakeSelectConfigurePreset` when the project has `CMakePresets.json`.

clangd uses `compile_commands.json` for real include paths and compiler flags. The default `build/` directory works with clangd’s lookup. If your preset writes elsewhere, set `CompileFlags.CompilationDatabase` in the project’s `.clangd`. ROS projects can keep using their existing colcon build and compilation database.

## Zephyr in Docker

From a terminal on the Docker host, find the running container and open a shell in its mounted workspace. Replace `container-name` and use the mount path from your container if it differs.

```sh
docker ps
docker exec -it -w /workspace container-name bash
```

Run Neovim and clangd inside the container so they see the same SDK, headers, and paths as `west`. If the image lacks them, install both in the image for repeat use. Match the Neovim version to your config. An older base image’s APT package may predate the LSP API your config uses.

Build with your usual board and app arguments. Add `-- -DCMAKE_EXPORT_COMPILE_COMMANDS=ON` to the `west build` command, or append the flag to your existing CMake arguments. Use the app’s build directory in `.clangd` if the database is outside clangd’s normal search path.

[Docker exec](https://docs.docker.com/reference/cli/docker/container/exec/) · [Zephyr west build](https://docs.zephyrproject.org/latest/develop/west/build-flash-debug.html) · [Neovim releases](https://github.com/neovim/neovim/releases)

[clangd setup](https://clangd.llvm.org/installation) · [CMake Tools commands](https://github.com/Civitasv/cmake-tools.nvim/blob/master/docs/all_commands.md)

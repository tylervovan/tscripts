-- 1. Basic Settings
vim.g.clipboard = "osc52"
vim.g.mapleader = " "         -- Sets spacebar as the leader key
vim.opt.mouse = "a"           -- Enables mouse for all modes (clicking, resizing, scrolling)
vim.opt.number = true         -- Shows line numbers
vim.opt.autowriteall = true   -- Save modified files on quit and when changing files
vim.opt.termguicolors = true  -- Enables 24-bit RGB colors (required for most UI plugins)

-- 2. Bootstrap Lazy.nvim (Auto-installs if missing)
local lazypath = vim.fn.stdpath("data") .. "/lazy/lazy.nvim"
if not vim.loop.fs_stat(lazypath) then
  vim.fn.system({
    "git",
    "clone",
    "--filter=blob:none",
    "https://github.com/folke/lazy.nvim.git",
    "--branch=stable",
    lazypath,
  })
end
vim.opt.rtp:prepend(lazypath)

-- Stop clangd's "unused function" (DiagnosticUnnecessary) from greying out static functions,
-- while letting each colorscheme use its own native function colors.
local function clear_unused_dimming()
  vim.api.nvim_set_hl(0, "DiagnosticUnnecessary", {})
end

vim.api.nvim_create_autocmd("ColorScheme", {
  group = vim.api.nvim_create_augroup("ClearUnusedDimming", { clear = true }),
  callback = clear_unused_dimming,
})

-- 3. Install and Configure Plugins
require("lazy").setup({
  -- Colorschemes collection for live previewing
  {
    "folke/tokyonight.nvim",
    lazy = false,
    priority = 1000,
    config = function()
      require("tokyonight").setup({
        style = "night",
        transparent = true,
        styles = {
          sidebars = "transparent",
          floats = "transparent",
        },
      })
      vim.cmd.colorscheme("tokyonight")
      clear_unused_dimming()
    end,
  },
  { "catppuccin/nvim", name = "catppuccin", lazy = false, priority = 1000, opts = { transparent_background = true } },
  { "rebelot/kanagawa.nvim", lazy = false, priority = 1000, opts = { transparent = true } },
  { "rose-pine/neovim", name = "rose-pine", lazy = false, priority = 1000, opts = { styles = { transparency = true } } },
  { "ellisonleao/gruvbox.nvim", lazy = false, priority = 1000, opts = { transparent_mode = true } },
  { "navarasu/onedark.nvim", lazy = false, priority = 1000, opts = { transparent = true } },
  { "EdenEast/nightfox.nvim", lazy = false, priority = 1000, opts = { options = { transparent = true } } },
  { "Mofiqul/vscode.nvim", lazy = false, priority = 1000, opts = { transparent = true } },

  -- Themery: Interactive theme picker with live preview (like kitten-themes)
  {
    "zaldih/themery.nvim",
    lazy = false,
    config = function()
      require("themery").setup({
        themes = {
          { name = "Tokyo Night (Night)", colorscheme = "tokyonight-night" },
          { name = "Tokyo Night (Storm)", colorscheme = "tokyonight-storm" },
          { name = "Tokyo Night (Moon)", colorscheme = "tokyonight-moon" },
          { name = "Catppuccin Mocha", colorscheme = "catppuccin-mocha" },
          { name = "Catppuccin Macchiato", colorscheme = "catppuccin-macchiato" },
          { name = "Catppuccin Frappe", colorscheme = "catppuccin-frappe" },
          { name = "Kanagawa Wave", colorscheme = "kanagawa-wave" },
          { name = "Kanagawa Dragon", colorscheme = "kanagawa-dragon" },
          { name = "Rose Pine", colorscheme = "rose-pine-main" },
          { name = "Rose Pine Moon", colorscheme = "rose-pine-moon" },
          { name = "Nightfox", colorscheme = "nightfox" },
          { name = "Carbonfox", colorscheme = "carbonfox" },
          { name = "Gruvbox Dark", colorscheme = "gruvbox" },
          { name = "OneDark", colorscheme = "onedark" },
          { name = "VSCode Dark", colorscheme = "vscode" },
        },
        livePreview = true,
      })
      -- Press Space + t + h (or run :Themery) to open the live theme picker
      vim.keymap.set("n", "<leader>th", "<cmd>Themery<CR>", { desc = "Live Theme Picker" })
    end,
  },

  -- Treesitter for rich syntax highlighting (C, CMake, Kconfig, Devicetree, etc.)
  {
    "nvim-treesitter/nvim-treesitter",
    branch = "master",
    build = ":TSUpdate",
    config = function()
      local ok, configs = pcall(require, "nvim-treesitter.configs")
      if ok then
        configs.setup({
          ensure_installed = {
            "c",
            "cpp",
            "cmake",
            "kconfig",
            "lua",
            "vim",
            "vimdoc",
            "yaml",
            "bash",
            "markdown",
          },
          auto_install = true,
          highlight = {
            enable = true,
            additional_vim_regex_highlighting = false,
          },
          indent = {
            enable = true,
          },
        })
      end
    end,
  },

  {
    "MeanderingProgrammer/render-markdown.nvim",
    ft = { "markdown" },
    dependencies = {
      "nvim-treesitter/nvim-treesitter",
      "nvim-tree/nvim-web-devicons",
    },
    opts = {},
  },

  -- Git gutter and Git commands
  { "lewis6991/gitsigns.nvim", opts = {} },
  { "tpope/vim-fugitive" },

  -- Autocomplete Menu (VSCode-style IntelliSense)
  {
    "saghen/blink.cmp",
    version = "1.*",
    opts = {
      -- Use Tab and Shift-Tab to navigate completion suggestions.
      keymap = { preset = "super-tab" },
      appearance = { nerd_font_variant = "mono" },
      completion = {
        documentation = { auto_show = true, auto_show_delay_ms = 200 },
      },
      sources = {
        default = { "lsp", "path", "snippets", "buffer" },
      },
    },
  },

  -- Mason: Auto-installs LSP servers (TypeScript, Python, C/C++, etc.)
  {
    "mason-org/mason.nvim",
    opts = {},
  },
  {
    "mason-org/mason-lspconfig.nvim",
    dependencies = { "mason-org/mason.nvim", "neovim/nvim-lspconfig" },
    opts = {
      -- Add any other languages you want here (e.g., "lua_ls", "rust_analyzer")
      ensure_installed = {"ts_ls", "pyright" },
      automatic_enable = true,
    },
  },

  -- LSP Configuration for Code Intelligence
  {
    "neovim/nvim-lspconfig",
    dependencies = { "saghen/blink.cmp" },
    config = function()
      -- Pass blink.cmp autocomplete capabilities to all LSP servers
      local capabilities = require("blink.cmp").get_lsp_capabilities()
      vim.lsp.config("*", {
        capabilities = capabilities,
      })

      -- Custom settings for clangd
      vim.lsp.config("clangd", {
        cmd = {
          "clangd",
          "--background-index",
          "--clang-tidy",
        },
      })
      vim.lsp.enable("clangd")

      -- Map Ctrl + Left Click to "Go to Definition"
      vim.keymap.set("n", "<C-LeftMouse>", "<LeftMouse><cmd>lua vim.lsp.buf.definition()<CR>", { desc = "Go to Definition" })

      -- Map Ctrl + Right Click to "Go Back"
      vim.keymap.set("n", "<C-RightMouse>", "<C-t>", { desc = "Jump Back" })

      -- Hover docs (like hovering with your mouse in VSCode)
      vim.keymap.set("n", "K", vim.lsp.buf.hover, { desc = "Hover Documentation" })
    end,
  },

  -- Transparent Background
  {
    "xiyaowong/transparent.nvim",
    config = function()
      require("transparent").setup({
        extra_groups = {
          "NeoTreeNormal",
          "NeoTreeNormalNC",
          "NormalFloat",
          "NvimTreeNormal"
        },
      })
    end
  },

  -- Neo-tree: VSCode-style sidebar file explorer
  {
    "nvim-neo-tree/neo-tree.nvim",
    branch = "v3.x",
    dependencies = {
      "nvim-lua/plenary.nvim",
      "nvim-tree/nvim-web-devicons", -- Adds file icons
      "MunifTanjim/nui.nvim",
    },
    config = function()
      require("neo-tree").setup({
        window = {
          mappings = {
            -- Copy the selected entry, then paste into the selected folder.
            ["c"] = "copy_to_clipboard",
            ["p"] = "paste_from_clipboard",
          },
        },
        default_component_configs = {
          name = {
            use_git_status_colors = false,
            use_filtered_colors = false,
          },
        },
        filesystem = {
          filtered_items = {
            hide_dotfiles = false,
            hide_gitignored = false, -- Forces Neo-tree to show Zephyr build artifacts and ignored modules
            hide_hidden = false,
          }
        }
      })

      -- Keep sidebar names white, including after a colorscheme change.
      local function white_tree_names()
        for _, group in ipairs({
          "NeoTreeFileName",
          "NeoTreeDirectoryName",
          "NeoTreeRootName",
          "NeoTreeFileNameOpened",
        }) do
          vim.api.nvim_set_hl(0, group, { fg = "#ffffff" })
        end
      end
      vim.api.nvim_create_autocmd("ColorScheme", {
        group = vim.api.nvim_create_augroup("WhiteTreeNames", { clear = true }),
        callback = white_tree_names,
      })
      white_tree_names()

      -- Press '\' (backslash) to open or close the sidebar
      vim.keymap.set('n', '\\', ':Neotree toggle<CR>', { desc = 'Toggle Neo-tree' })
    end,
  },

  -- Bufferline: VSCode-style clickable tabs at the top
  {
    "akinsho/bufferline.nvim",
    version = "*",
    dependencies = "nvim-tree/nvim-web-devicons",
    config = function()
      require("bufferline").setup{
        options = {
          -- Clickable 'x' buttons on tabs and right-click to close
          close_command = "bdelete! %d",
          right_mouse_command = "bdelete! %d",
          diagnostics = "nvim_lsp",
        }
      }
    end,
  },
})

-- 4. Standard VSCode Shortcuts
local map = vim.keymap.set

-- Force Neovim to sync with the system clipboard
vim.opt.clipboard = "unnamedplus"

-- Ctrl+C to copy (highlighted text)
map('v', '<C-c>', '"+y', { desc = "Copy" })

-- Ctrl+X to cut (highlighted text)
map('v', '<C-x>', '"+d', { desc = "Cut" })

-- Ctrl+V to paste
map('i', '<C-v>', '<C-r>+', { desc = "Paste while typing" })
map('n', '<C-v>', '"+p', { desc = "Paste while not typing" })

-- Ctrl+Z to undo
map('i', '<C-z>', '<C-o>u', { desc = "Undo while typing" })
map('n', '<C-z>', 'u', { desc = "Undo while not typing" })

-- Ctrl+Y to redo
map('i', '<C-y>', '<C-o><C-r>', { desc = "Redo while typing" })
map('n', '<C-y>', '<C-r>', { desc = "Redo while not typing" })

-- Ctrl+S to save
map({'n', 'i', 'v'}, '<C-s>', '<cmd>w<cr><esc>', { desc = "Save" })

-- Ctrl+A to select all
map({'n', 'i', 'v'}, '<C-a>', '<esc>ggVG', { desc = "Select All" })

-- Ctrl+Q to quit
map({'n', 'i', 'v'}, '<C-q>', '<cmd>qa<cr>', { desc = "Quit All" })

-- Ctrl+/ to toggle comments
-- Note: Linux terminals often read Ctrl+/ as Ctrl+_ (underscore) under the hood, so we map both to be safe.
map('n', '<C-/>', 'gcc', { desc = "Toggle Comment", remap = true })
map('n', '<C-_>', 'gcc', { desc = "Toggle Comment", remap = true })

map('v', '<C-/>', 'gc', { desc = "Toggle Comment", remap = true })
map('v', '<C-_>', 'gc', { desc = "Toggle Comment", remap = true })

map('i', '<C-/>', '<C-o>gcc', { desc = "Toggle Comment", remap = true })
map('i', '<C-_>', '<C-o>gcc', { desc = "Toggle Comment", remap = true })

-- Search (Ctrl+F)
map('n', '<C-f>', '/', { desc = "Search" })
map('i', '<C-f>', '<Esc>/', { desc = "Search" })
map('v', '<C-f>', '/', { desc = "Search" })

-- Next Match (Ctrl+N)
map('n', '<C-n>', 'n', { desc = "Next Search Match" })
map('i', '<C-n>', '<C-o>n', { desc = "Next Search Match" })
map('v', '<C-n>', 'n', { desc = "Next Search Match" })

-- Previous Match (Ctrl+P)
map('n', '<C-p>', 'N', { desc = "Previous Search Match" })
map('i', '<C-p>', '<C-o>N', { desc = "Previous Search Match" })
map('v', '<C-p>', 'N', { desc = "Previous Search Match" })

-- Clear search highlights and close diagnostics/quickfix list with Esc
map('n', '<Esc>', '<cmd>nohlsearch | cclose | lclose<CR><Esc>', { desc = "Clear Search Highlights & Close Diagnostics" })

-- Backspace/Delete removes highlighted text without overwriting your clipboard
map('v', '<BS>', '"_d', { desc = "Delete Selection" })
map('v', '<Del>', '"_d', { desc = "Delete Selection" })

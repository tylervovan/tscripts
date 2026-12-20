-- Use Neovim's Markdown injection query with the legacy nvim-treesitter plugin.
-- Its fenced-code directive passes an incompatible capture on Neovim 0.12.
if vim.fn.has("nvim-0.12") == 1 then
  local path = vim.env.VIMRUNTIME .. "/queries/markdown/injections.scm"
  local query = table.concat(vim.fn.readfile(path), "\n")
  vim.treesitter.query.set("markdown", "injections", query)
end

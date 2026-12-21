# Neovim quick reference

## Editing

- `Ctrl+s` Save the current file.
- `Ctrl+a` Select the whole file.
- `Ctrl+c` / `Ctrl+x` Copy / cut the selection in Visual mode.
- `Ctrl+v` Paste from the system clipboard in Normal or Insert mode.
- `Ctrl+z` / `Ctrl+y` Undo / redo in Normal or Insert mode.
- `Ctrl+/` Toggle comments.
- `Ctrl+f` Search in the current file. `Ctrl+n` / `Ctrl+p` go to the next / previous match.
- `Ctrl+q` Quit all windows if there are no unsaved changes.
- `:q!` Quit the current window without saving.
- `\` Toggle the Neo-tree file explorer.
- `y` `yy` Copy vs copy a whole line
- `d` `dd` `4dd` deletes section, deletes one line, deletes whole line 

## Code and Markdown

- `Ctrl+Space` Show completions in Insert mode. `↑` / `↓` select and `Tab` accepts.
- `K` Show documentation for the symbol under the cursor.
- `Ctrl+left-click` Jump to a definition. `Ctrl+right-click` jumps back.
- `:RenderMarkdown buf_toggle` Toggle rendering in the current Markdown buffer.
- `:RenderMarkdown preview` Open a rendered preview beside the editor.

## GitSigns

- `:Gitsigns nav_hunk next` / `:Gitsigns nav_hunk prev` Jump between changed blocks.
- `:Gitsigns preview_hunk` Show the change under the cursor.
- `:Gitsigns stage_hunk` Stage the change under the cursor. Run it again to unstage that hunk.
- `:Gitsigns blame_line` Show the commit for the current line.
- `:Gitsigns diffthis` Compare the current file with the Git index.

## Fugitive

- `:Git` Open the Git status window.
- `s` / `u` Stage / unstage the item under the cursor in the Git status window.
- `g?` Show available shortcuts in the Git status window.
- `:Git log --oneline` Show the commit history.
- `:Git commit` Start a commit.
- `:Gdiffsplit` Compare the working file with its staged version in a split.

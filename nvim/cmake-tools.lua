return {
  "Civitasv/cmake-tools.nvim",
  dependencies = { "nvim-lua/plenary.nvim" },
  opts = {
    cmake_use_preset = true,
    cmake_regenerate_on_save = false,
    cmake_build_directory = "build",
    cmake_generate_options = { "-DCMAKE_EXPORT_COMPILE_COMMANDS=ON" },
    cmake_compile_commands_options = { action = "none" },
  },
}

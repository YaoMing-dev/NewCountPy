"""
PyInstaller hook for customtkinter
Ensures all customtkinter assets and modules are included
"""
from PyInstaller.utils.hooks import collect_all, collect_data_files, collect_submodules

# Collect everything from customtkinter
datas, binaries, hiddenimports = collect_all('customtkinter')

# Also collect submodules explicitly
hiddenimports += collect_submodules('customtkinter')

# Ensure theme files are included
datas += collect_data_files('customtkinter', subdir='assets')

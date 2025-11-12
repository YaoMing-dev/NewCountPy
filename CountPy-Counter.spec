# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller Spec File for CountPy-Counter v2.0
Build: EXE + External Data Folder (FIXED)
"""

import sys
import os
from PyInstaller.utils.hooks import collect_all, collect_data_files, collect_submodules

block_cipher = None

# Collect ALL from customtkinter (comprehensive)
ctk_datas, ctk_binaries, ctk_hiddenimports = collect_all('customtkinter')

# Additional hidden imports
additional_imports = [
    # Core
    'customtkinter',
    'customtkinter.windows',
    'customtkinter.windows.widgets',
    'customtkinter.windows.ctk_tk',
    'customtkinter.windows.ctk_toplevel',
    'customtkinter.widgets',
    'customtkinter.widgets.core_rendering',
    'customtkinter.widgets.theme',
    'customtkinter.widgets.font',
    'customtkinter.widgets.scaling',
    # Tkinter
    'tkinter',
    'tkinter.filedialog',
    'tkinter.messagebox',
    '_tkinter',
    'PIL._tkinter_finder',
    # CV & ML
    'cv2',
    'numpy',
    'numpy.core',
    'torch',
    'torchvision',
    'ultralytics',
    'ultralytics.nn',
    'ultralytics.models',
    'ultralytics.engine',
    # Data
    'pandas',
    'openpyxl',
    'sqlite3',
]

# Analysis
a = Analysis(
    ['src\\main.py'],
    pathex=[],
    binaries=ctk_binaries,
    datas=[
        *ctk_datas,
        # Source files
        ('src\\database.py', 'src'),
        ('src\\utils.py', 'src'),
        ('src\\detection_engine_ultra.py', 'src'),
        ('src\\__init__.py', 'src'),
        # GUI modules
        ('src\\gui\\*.py', 'src\\gui'),
    ],
    hiddenimports=ctk_hiddenimports + additional_imports,
    hookspath=['hooks'],  # Use custom hooks
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'matplotlib',
        'scipy',
        'notebook',
        'IPython',
        'jupyter',
        'pytest',
        'setuptools',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

# Filter out model files (keep external)
a.datas = [
    (dest, src, type_)
    for dest, src, type_ in a.datas
    if not (
        'yolov8' in src.lower() and src.endswith('.pt')
    )
]

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='CountPy-Counter',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,  # True for debug, False for release
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,  # Add 'icon.ico' if you have one
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='CountPy-Counter',
)

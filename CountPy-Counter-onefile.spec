# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller Spec File for CountPy-Counter v2.0
Build: ONEFILE MODE - FINAL FIX
"""

import sys
import os
from PyInstaller.utils.hooks import collect_all

block_cipher = None

# CRITICAL: Collect ALL from customtkinter
ctk_datas, ctk_binaries, ctk_hiddenimports = collect_all('customtkinter')

# Analysis
a = Analysis(
    ['src\\main.py'],
    pathex=['src'],  # Add src to path!
    binaries=ctk_binaries,
    datas=[
        # CustomTkinter assets
        *ctk_datas,
        # Source files as DATA (for resources)
        ('src\\database.py', '.'),
        ('src\\utils.py', '.'),
        ('src\\detection_engine_ultra.py', '.'),
        ('src\\__init__.py', '.'),
        # GUI modules
        ('src\\gui\\__init__.py', 'gui'),
        ('src\\gui\\app.py', 'gui'),
        ('src\\gui\\image_tab.py', 'gui'),
        ('src\\gui\\camera_tab.py', 'gui'),
        ('src\\gui\\batch_tab.py', 'gui'),
        ('src\\gui\\history_tab.py', 'gui'),
    ],
    hiddenimports=[
        # CustomTkinter (comprehensive)
        *ctk_hiddenimports,
        'customtkinter',
        # OUR MODULES (CRITICAL!)
        'database',
        'utils',
        'detection_engine_ultra',
        'gui',
        'gui.app',
        'gui.image_tab',
        'gui.camera_tab',
        'gui.batch_tab',
        'gui.history_tab',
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
        'torch._C',
        'torchvision',
        'ultralytics',
        'ultralytics.nn',
        'ultralytics.nn.modules',
        'ultralytics.nn.tasks',
        'ultralytics.models',
        'ultralytics.models.yolo',
        'ultralytics.models.yolo.detect',
        'ultralytics.engine',
        'ultralytics.engine.predictor',
        'ultralytics.utils',
        'ultralytics.utils.checks',
        'ultralytics.utils.ops',
        'ultralytics.data',
        'ultralytics.data.augment',
        # Data
        'pandas',
        'openpyxl',
        'sqlite3',
    ],
    hookspath=[],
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

# ONEFILE MODE - Everything in one EXE
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='CountPy-Counter',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,  # True for debug, False for release
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,
)

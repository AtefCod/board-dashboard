# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec file for Board of Directors Dashboard
Build command: pyinstaller board_dashboard.spec
"""

block_cipher = None

a = Analysis(
    ['launcher.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('app.py', '.'),
        ('utils', 'utils'),
        ('components', 'components'),
        ('.streamlit/config.toml', '.streamlit'),
        ('data', 'data'),
    ],
    hiddenimports=[
        'streamlit',
        'pandas',
        'plotly',
        'plotly.graph_objects',
        'plotly.express',
        'pptx',
        'fpdf',
        'openpyxl',
        'xlrd',
        'pywin32',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludedimports=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='Board Dashboard',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # Set to False for GUI (no console window)
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='icon.ico',  # Optional: add icon file if available
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='Board Dashboard',
)

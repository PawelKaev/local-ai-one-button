# -*- mode: python ; coding: utf-8 -*-

import os, glob
block_cipher = None

# Ищем все DLL в llama_cpp
llama_libs = glob.glob('venv/Lib/site-packages/llama_cpp/lib/*.dll')
binaries = [(dll, 'llama_cpp/lib') for dll in llama_libs]

a = Analysis(
    ['app.py'],
    pathex=[],
    binaries=binaries,
    datas=[
        ('recipes/', 'recipes/'),
        ('study_materials/', 'study_materials/'),
        ('medical_knowledge/', 'medical_knowledge/'),
        ('therapy_knowledge/', 'therapy_knowledge/'),
    ],
    hiddenimports=[
        'llama_cpp',
        'llama_cpp.llama_cpp',
        'chromadb',
        'sentence_transformers',
        'sounddevice',
        '_sounddevice_data',
        'sv_ttk',
        'PIL',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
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
    name='LocalAI',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

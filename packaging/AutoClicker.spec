# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec para o Auto Clicker e Macro Keyboard.

Build (a partir da raiz do projeto):
    pyinstaller packaging/AutoClicker.spec --noconfirm

Gera dist/AutoClicker/AutoClicker.exe (modo onedir).
"""
import os
from PyInstaller.utils.hooks import collect_all

# Raiz do projeto (a pasta acima de packaging/)
ROOT = os.path.abspath(os.path.join(os.getcwd()))
PACKAGING = os.path.join(ROOT, "packaging")
ASSETS = os.path.join(PACKAGING, "assets")

# Recursos da propria aplicacao (lidos via dirname(dirname(__file__)) -> _internal)
datas = [
    (os.path.join(ROOT, "config"), "config"),
    (os.path.join(ROOT, "themes"), "themes"),
    (os.path.join(ROOT, "translations.json"), "."),
    # icone usado em tempo de execucao (favicon da janela)
    (os.path.join(ASSETS, "app.ico"), "assets"),
]
binaries = []
hiddenimports = []

# customtkinter embute temas/fontes proprios que precisam ser coletados
for pkg in ("customtkinter", "pynput", "pygetwindow"):
    pkg_datas, pkg_bins, pkg_hidden = collect_all(pkg)
    datas += pkg_datas
    binaries += pkg_bins
    hiddenimports += pkg_hidden


block_cipher = None

a = Analysis(
    [os.path.join(ROOT, "main.py")],
    pathex=[ROOT],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="AutoClicker",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,            # app GUI: sem janela de console
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=os.path.join(ASSETS, "app.ico"),
    version=os.path.join(PACKAGING, "version_info.txt"),
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="AutoClicker",
)

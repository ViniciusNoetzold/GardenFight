# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['main.py'],
    pathex=['.'],
    binaries=[],
    datas=[('recursos', 'recursos')],
    hiddenimports=[
        'pyttsx3.drivers',
        'pyttsx3.drivers.sapi5',
        'comtypes',
        'pyaudio',
        'speech_recognition',
        'aifc',
        'chunk',
        'ambient_life',
        'attacks',
        'bosses',
        'chest_ui',
        'comandos',
        'encyclopedia_ui',
        'events_hazards',
        'gamepad_support',
        'garden_beds',
        'ground_enemies',
        'menu_scene',
        'meta_progression',
        'meta_shop_ui',
        'pixel_art',
        'player_sprites',
        'replay_systems',
        'save_system',
        'settings_ui',
        'shrine_ui',
        'skins_ui',
        'upgrades',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)

# Remove unused offline pocketsphinx models and non-Windows flac binaries
_skip_tokens = ('pocketsphinx-data', 'flac-linux', 'flac-mac')
a.binaries = [b for b in a.binaries if not any(tok in b[0].lower() for tok in _skip_tokens)]
a.datas = [d for d in a.datas if not any(tok in d[0].lower() for tok in _skip_tokens)]

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='AtaqueAHorta',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['recursos/gameIcon.ico'],
)

# -*- mode: python ; coding: utf-8 -*-
# fraterlink.spec
# PyInstaller spec para o FraterLink.
#
# Gerar o build:
#   pyinstaller fraterlink.spec
#
# Resultado em:  dist/FraterLink/FraterLink.exe  (modo COLLECT — recomendado)
# Para onefile:  comente o bloco COLLECT e descomente o bloco EXE onefile

from pathlib import Path
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

project_root = Path.cwd()

# ============================================================
# HOOKS — coleta automática de dados binários do numpy/pandas
# ============================================================
numpy_datas        = collect_data_files("numpy")
pandas_datas       = collect_data_files("pandas")
tkcalendar_datas   = collect_data_files("tkcalendar")

# ============================================================
# DATAS — apenas arquivos não-Python que precisam ir junto
# ============================================================
datas = [

    # Ícone e assets visuais
    (str(project_root / "assets"), "assets"),

    # README para o usuário final (opcional — remova se não quiser)
    (str(project_root / "README.md"), "."),

    # Criadores de serviço e script de serviço.
    (str(project_root / "instalar_servico.bat"), "."),
    (str(project_root / "desinstalar_servico.bat"), "."),
    (str(project_root / "windows_service.py"), "."),

] + numpy_datas + pandas_datas + tkcalendar_datas

# ============================================================
# HIDDEN IMPORTS — módulos não detectados automaticamente
# ============================================================
hiddenimports = [
    # --- Tkinter ---
    "tkinter",
    "tkinter.ttk",
    "tkinter.filedialog",
    "tkinter.messagebox",
    "tkinter.simpledialog",

    # --- tkcalendar ---
    "tkcalendar",
    "babel.numbers",       # dependência interna do tkcalendar

    # --- Telegram ---
    "telegram",
    "telegram.error",
    "telegram.ext",
    "telegram.request",
    "httpx",
    "httpcore",
    "anyio",
    "sniffio",
    "certifi",

    # --- Pandas / NumPy (críticos para import dinâmico) ---
    "pandas",
    "pandas._libs",
    "pandas._libs.tslibs",
    "pandas._libs.tslibs.np_datetime",
    "pandas._libs.tslibs.nattype",
    "pandas._libs.tslibs.timestamps",
    "pandas.core.arrays.masked",
    "pandas.core.arrays.integer",
    "pandas.core.arrays.floating",
    "pandas.io.formats.style",

    "numpy",
    "numpy._core",
    "numpy._core._multiarray_umath",
    "numpy._core._methods",
    "numpy._core.multiarray",
    "numpy._core.umath",
    "numpy._core.numeric",
    "numpy.lib.stride_tricks",
    "numpy.random",

    # --- openpyxl ---
    "openpyxl",
    "openpyxl.styles",
    "openpyxl.styles.differential",
    "openpyxl.utils",
    "openpyxl.workbook",
    "openpyxl.worksheet._reader",
    "openpyxl.worksheet.table",
    "et_xmlfile",

    # --- schedule / dotenv ---
    "schedule",
    "dotenv",
    "python_dateutil",
    "dateutil",
    "dateutil.relativedelta",
    "tzdata",
    "six",

    # --- pystray (bandeja — opcional, mas não pode falhar no import) ---
    "pystray",
    "PIL",
    "PIL.Image",
    "PIL.ImageDraw",

    # --- Módulos internos do FraterLink ---
    "database.excel_handler",
    "telegram_bot.bot_sender",
    "scheduler.job_scheduler",
    "ui.main_window",
    "ui.dark_theme",
    "ui.light_theme",
    "utils.logger",
    "utils.message_templates",
    "utils.relationship_handler",
]

# ============================================================
# EXCLUDES — o que definitivamente não vai junto
# ============================================================
excludes = [
    # Testes e debug (não necessários no executável)
    "tkinter.test",
    "unittest",
    "pdb",
    "doctest",
    # Libs científicas pesadas que não são usadas
    "matplotlib",
    "scipy",
    "IPython",
    "jupyter",
    # Compiladores / ferramentas de build
    "distutils",
    "setuptools",
    "pip",
    "pkg_resources",
    # Backends gráficos não usados
    "cairocffi",
    "wx",
    "PyQt5",
    "PyQt6",
]

# ============================================================
# ANALYSIS
# ============================================================
a = Analysis(
    ["main.py"],
    pathex=[str(project_root)],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

# ============================================================
# MODO COLLECT — pasta com .exe + arquivos (recomendado)
# Gera: dist/FraterLink/FraterLink.exe
# Início mais rápido, fácil de atualizar arquivos individuais.
# ============================================================
exe = EXE(
    pyz,
    a.scripts,
    [],                         # binaries ficam no COLLECT, não aqui
    exclude_binaries=True,      # obrigatório quando usa COLLECT
    name="FraterLink",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,              # sem janela de terminal
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    icon="assets/icons/fraterlink.ico",
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="FraterLink",
)

# ============================================================
# MODO ONEFILE — um único .exe autossuficiente
# Gera: dist/FraterLink.exe
# Descomente este bloco E comente o bloco COLLECT acima.
# Início mais lento (extrai para temp a cada execução).
# ============================================================
# exe_onefile = EXE(
#     pyz,
#     a.scripts,
#     a.binaries,
#     a.datas,
#     [],
#     name="FraterLink",
#     debug=False,
#     bootloader_ignore_signals=False,
#     strip=False,
#     upx=True,
#     upx_exclude=[],
#     runtime_tmpdir=None,
#     console=False,
#     disable_windowed_traceback=False,
#     argv_emulation=False,
#     target_arch=None,
#     icon="assets/icons/fraterlink.ico",
# )
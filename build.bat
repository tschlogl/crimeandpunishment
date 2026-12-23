@echo off
cd /d "%~dp0"
py -c "import glob,py_compile;[py_compile.compile(f,doraise=True) for f in glob.glob('src/*.py')]" || (pause & exit /b 1)
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
py -m PyInstaller --noconfirm --onedir --windowed --name CrimeAndPunishment --paths src --add-data "assets;assets" --add-data "data;data" --add-data "i18n;i18n" src\main.py
pause

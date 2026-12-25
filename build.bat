@echo off
cd /d "%~dp0"
py -c "import glob,py_compile;[py_compile.compile(f,doraise=True) for f in glob.glob('src/*.py')]" || (pause & exit /b 1)
if exist build rmdir /s /q build
if exist dist\CrimeAndPunishment\saves if exist saves_exe rmdir /s /q saves_exe
if exist dist\CrimeAndPunishment\saves xcopy /e /i /q /y dist\CrimeAndPunishment\saves saves_exe >nul
if exist dist rmdir /s /q dist
py -m PyInstaller --noconfirm --onedir --windowed --icon assets\images\ui\icone.ico --name CrimeAndPunishment --paths src --add-data "assets;assets" --add-data "data;data" --add-data "i18n;i18n" src\main.py
if exist saves_exe if exist dist\CrimeAndPunishment xcopy /e /i /q /y saves_exe dist\CrimeAndPunishment\saves >nul && rmdir /s /q saves_exe
pause

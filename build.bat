@echo off
cd /d "%~dp0"
python -m pip install pywebview pyinstaller pystray pillow psutil || goto fail
python frolow.py --make-icon || goto fail
python -m PyInstaller --noconfirm --distpath dist-release FROLOW.spec || goto fail
set "ISCC=%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" goto fail
"%ISCC%" installer.iss || goto fail
echo.
echo Done! Installer: installer\FrolowSetup.exe
pause
exit /b
:fail
echo.
echo Build failed. Send a screenshot of this window.
pause

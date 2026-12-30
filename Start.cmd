@echo off
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" goto ready
py -3.12 -m venv .venv || python -m venv .venv || goto fail
:ready
.venv\Scripts\python.exe -c "import PIL,pillow_heif" 2>nul || .venv\Scripts\python.exe -m pip install Pillow pillow-heif || goto fail
.venv\Scripts\python.exe app.py %*
if errorlevel 1 goto fail
exit /b
:fail
echo Install 64-bit Python 3.12 with the Python launcher. Check your internet connection and close any running Rack instance.
pause

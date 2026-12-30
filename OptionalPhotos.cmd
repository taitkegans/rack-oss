@echo off
cd /d "%~dp0"
.venv\Scripts\python.exe -m pip install "rembg[cpu]"
pause

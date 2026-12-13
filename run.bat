@echo off
cd /d "%~dp0"
if exist "AI Project\main.py" cd /d "AI Project"
set PY=python
if exist ".venv\Scripts\python.exe" set PY=.venv\Scripts\python.exe
%PY% main.py
if errorlevel 1 pause
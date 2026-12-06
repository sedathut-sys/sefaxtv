@echo off
setlocal EnableExtensions DisableDelayedExpansion
chcp 65001 >nul
cd /d "%~dp0" || exit /b 1
set "PYTHONNOUSERSITE=1"
set "HF_HUB_OFFLINE=1"
set "TRANSFORMERS_OFFLINE=1"
set "HF_HUB_DISABLE_TELEMETRY=1"
if defined SEFAXTV_PYTHON goto launch
if exist "D:\SefaXTV\.venv311\Scripts\python.exe" set "SEFAXTV_PYTHON=D:\SefaXTV\.venv311\Scripts\python.exe"
if defined SEFAXTV_PYTHON goto launch
if exist "D:\SefaXTV\.venv\Scripts\python.exe" set "SEFAXTV_PYTHON=D:\SefaXTV\.venv\Scripts\python.exe"
if defined SEFAXTV_PYTHON goto launch
if exist ".venv311\Scripts\python.exe" set "SEFAXTV_PYTHON=%CD%\.venv311\Scripts\python.exe"
if defined SEFAXTV_PYTHON goto launch
echo Mevcut Python 3.11 ortamı bulunamadı. CODEX_KURULUM.md dosyasını Codex'e verin.
pause
exit /b 1
:launch
"%SEFAXTV_PYTHON%" "pilot055\launch.py" %*
set "RC=%ERRORLEVEL%"
if not "%RC%"=="0" pause
exit /b %RC%

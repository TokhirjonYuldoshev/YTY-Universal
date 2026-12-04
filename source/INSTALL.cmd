@echo off
setlocal
chcp 65001 >nul
set "PYTHONUTF8=1"
where py >nul 2>nul
if errorlevel 1 goto fallback
py -3 "%~dp0install.py" %*
exit /b %errorlevel%
:fallback
where python >nul 2>nul
if errorlevel 1 (
  echo Python 3.10+ not detected. No changes made.
  exit /b 1
)
python "%~dp0install.py" %*
exit /b %errorlevel%

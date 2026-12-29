@echo off
chcp 65001 >nul
cd /d "%~dp0"
if exist "dist\lzk的大作.exe" (
  start "" "dist\lzk的大作.exe"
  exit /b
)
pythonw app.py
if errorlevel 1 (
  python app.py
  pause
)

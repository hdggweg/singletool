@echo off
chcp 65001 >nul
cd /d "%~dp0"
python -m pip install -r requirements.txt
if errorlevel 1 exit /b 1
python -m PyInstaller --noconfirm --clean --onefile --windowed --collect-all customtkinter --collect-all tzdata --collect-all pypinyin --collect-all zxingcpp --collect-all qrcode --icon assets/app-icon.ico --add-data "assets;assets" --version-file version_info.txt --name "lzk的大作" app.py
pause

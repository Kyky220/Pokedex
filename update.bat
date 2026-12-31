@echo off
cd /d "%~dp0"
python "D:\Streaming\Pokedex MixItUp\Pokedex\build_data.py"
if errorlevel 1 exit /b 1

git add data.json
git diff --cached --quiet
if %errorlevel% equ 0 exit /b 0

git commit -m "Auto update pokedex"
git push origin main
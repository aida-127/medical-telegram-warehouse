@echo off
echo Starting Medical Telegram Warehouse Bot...
echo.

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Run the bot
python src/bot.py

pause

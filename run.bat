@echo off
chcp 65001 >nul
cd /d "D:\PycharmProjects\flaskbot2"
call venv\Scripts\activate
python --version
where python
echo Starting Telegram bot...
start "" cmd /k "cd /d D:\PycharmProjects\flaskbot2 && call venv\Scripts\activate && python run_telegram_bot.py"
echo Starting Flask server...
start "" cmd /k "cd /d D:\PycharmProjects\flaskbot2 && call venv\Scripts\activate && python main.py"
pause
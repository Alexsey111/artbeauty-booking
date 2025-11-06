@echo off
echo ========================================
echo Запуск Telegram бота ArtBeauty
echo ========================================
echo.

REM Проверяем наличие Python
python --version >nul 2>&1
if errorlevel 1 (
    echo Ошибка: Python не найден. Установите Python и попробуйте снова.
    pause
    exit /b 1
)

REM Проверяем наличие виртуального окружения
if not exist "venv" (
    echo Создание виртуального окружения...
    python -m venv venv
)

REM Активируем виртуальное окружение
echo Активация виртуального окружения...
call venv\Scripts\activate.bat

REM Устанавливаем зависимости
echo Установка зависимостей...
pip install -r requirements.txt

REM Запускаем Telegram бота
echo Запуск Telegram бота...
echo Нажмите Ctrl+C для остановки
echo.

python scripts\run_bot.py

pause
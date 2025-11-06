@echo off
echo Запуск веб-сайта ArtBeauty...
echo.

REM Проверяем наличие Python
python --version >nul 2>&1
if errorlevel 1 (
    echo Ошибка: Python не найден. Пожалуйста, установите Python.
    pause
    exit /b 1
)

REM Проверяем наличие виртуального окружения
if not exist venv (
    echo Создание виртуального окружения...
    python -m venv venv
)

REM Активируем виртуальное окружение
echo Активация виртуального окружения...
call venv\Scripts\activate.bat

REM Устанавливаем зависимости
echo Установка зависимостей...
pip install -r requirements.txt

REM Запускаем сайт
echo.
echo Запуск сайта...
echo Сайт будет доступен по адресу: http://localhost:5000
echo Для остановки нажмите Ctrl+C
echo.
python run_website.py

pause
@echo off
echo ========================================
echo Запуск Flask приложения ArtBeauty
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

REM Запускаем Flask приложение
echo Запуск Flask приложения на http://localhost:5000
echo Нажмите Ctrl+C для остановки
echo.

python main.py

pause
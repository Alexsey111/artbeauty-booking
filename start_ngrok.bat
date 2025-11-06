@echo off
echo ========================================
echo Запуск ngrok для ArtBeauty
echo ========================================
echo.

REM Проверяем наличие ngrok.exe
if not exist "ngrok.exe" (
    echo Ошибка: ngrok.exe не найден в текущей директории.
    echo Пожалуйста, скачайте ngrok с https://ngrok.com/download
    echo и поместите ngrok.exe в эту папку.
    pause
    exit /b 1
)

REM Проверяем наличие конфигурации
if not exist "ngrok.yml" (
    echo Ошибка: ngrok.yml не найден.
    pause
    exit /b 1
)

REM Запускаем ngrok
echo Запуск ngrok...
echo Ngrok создаст публичный URL для вашего локального сервера
echo.

REM Попробуем прочитать NGROK_AUTH_TOKEN из .env и зарегистрировать его перед запуском
if exist ".env" (
    for /f "usebackq tokens=1,* delims==" %%A in (`findstr /R /C:"^NGROK_AUTH_TOKEN=" .env`) do (
        set "NGROK_AUTH_TOKEN=%%B"
    )
)

if defined NGROK_AUTH_TOKEN (
    echo Регистрируем NGROK_AUTH_TOKEN из .env...
    ngrok authtoken %NGROK_AUTH_TOKEN% >nul 2>&1
    echo Authtoken применён.
) else (
    echo NGROK_AUTH_TOKEN не найден в .env — пропускаем автодобавление токена.
)

ngrok start flask-app --config ngrok.yml

pause
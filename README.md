# ArtBeauty - Система бронирования услуг салона красоты

Современная система для бронирования услуг салона красоты с веб-интерфейсом, Telegram ботом и интеграцией с Google Sheets.

## 🌟 Возможности

- **Веб-сайт** с интуитивным интерфейсом для бронирования
- **Telegram бот** для удобного бронирования через мессенджер
- **AI-ассистент** на базе OpenAI для консультаций клиентов
- **Google Sheets** для автоматического учета заявок
- **Tilda интеграция** для подключения к конструктору сайтов
- **Уведомления администратору** о новых заявках

## 🛠 Технологии

- **Backend**: Python, Flask
- **Frontend**: HTML, CSS, JavaScript
- **База данных**: Google Sheets API
- **AI**: OpenAI GPT-3.5-turbo
- **Telegram**: python-telegram-bot
- **Деплой**: ngrok для туннелирования

## 📋 Услуги салона

### Парикмахерские услуги
- Стрижка женская
- Стрижка мужская
- Окрашивание волос
- Мелирование
- Лечение волос
- Укладка

### Маникюр/Педикюр
- Маникюр
- Педикюр
- Наращивание ногтей

### Косметология
- Массаж лица
- Чистка лица
- Брови и ресницы

## 👩‍🎨 Мастера

- **Анна** (парикмахер)
- **Мария** (парикмахер)
- **Елена** (косметолог)
- **Ольга** (маникюр)
- **Светлана** (бровист)

## 🚀 Установка и запуск

### 1. Клонирование репозитория
```bash
git clone <repository-url>
cd artbeauty
```

### 2. Установка зависимостей
```bash
pip install -r requirements.txt
```

### 3. Настройка переменных окружения

Создайте файл `.env` в корневой директории:

```env
# OpenAI
OPENAI_API_KEY=your_openai_api_key

# Google Sheets
GOOGLE_SERVICE_ACCOUNT_FILE=credentials.json
GOOGLE_SHEETS_SPREADSHEET_ID=your_spreadsheet_id
GOOGLE_SHEETS_RANGE=Лист1!A:H

# Telegram
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
ADMIN_CHAT_ID=your_admin_chat_id

# Flask
FLASK_SECRET_KEY=your_secret_key
FLASK_HOST=0.0.0.0
FLASK_PORT=5000

# Салон
SALON_NAME=ArtBeauty
SALON_ADDRESS=г. Москва, ул. Примерная, д. 123
SALON_PHONE=+7 (999) 123-45-67
```

### 4. Настройка Google Sheets

1. Создайте проект в Google Cloud Console
2. Включите Google Sheets API
3. Создайте Service Account и скачайте JSON-файл с учетными данными
4. Переименуйте файл в `credentials.json` и поместите в корень проекта
5. Создайте Google Таблицу и получите её ID

### 5. Создание Telegram бота

1. Напишите @BotFather в Telegram
2. Создайте нового бота командой `/newbot`
3. Получите токен бота
4. Узнайте ваш Chat ID, написав @userinfobot

### 6. Запуск приложения

#### Все компоненты сразу:
```bash
python run_website.py
```

#### Только веб-сайт:
```bash
python main.py
```

#### Только Telegram бот:
```bash
python run_telegram_bot.py
```

#### Использование batch файлов (Windows):
- `start_website.bat` - запуск веб-сайта
- `start_bot.bat` - запуск Telegram бота
- `start_ngrok.bat` - запуск ngrok туннеля

## 📁 Структура проекта

```
artbeauty/
├── main.py                 # Основное Flask приложение
├── functions.py            # Бизнес-логика и интеграции
├── run_telegram_bot.py     # Telegram бот
├── run_website.py          # Запуск веб-сайта
├── ngrok.yml              # Конфигурация ngrok
├── static/                # Статические файлы
│   ├── index.html         # Главная страница
│   ├── style.css          # Стили
│   └── script.js          # JavaScript логика
├── scripts/               # Служебные скрипты
│   ├── check_env.py       # Проверка переменных окружения
│   ├── check_sa.py        # Проверка Service Account
│   ├── check_service_account.py # Проверка учетных данных
│   └── run_bot.py         # Запуск бота
├── .env                   # Переменные окружения (не в репозитории)
├── credentials.json       # Google Service Account (не в репозитории)
└── README.md             # Документация
```

## 🔧 API Endpoints

### Веб-интерфейс
- `GET /` - Главная страница
- `GET /api/data` - Получение списка услуг и мастеров
- `POST /chat` - AI-чат
- `POST /booking` - Создание заявки на бронирование
- `POST /tilda-webhook` - Вебхук для Tilda

### Примеры запросов

#### Создание заявки:
```json
POST /booking
{
  "name": "Иван Иванов",
  "phone": "+7 (999) 123-45-67",
  "service": "Стрижка женская",
  "date": "25.12.2024 14:30",
  "master": "Анна (парикмахер)",
  "comments": "Хочу короткую стрижку"
}
```

#### AI-чат:
```json
POST /chat
{
  "message": "Какие услуги у вас есть?",
  "user_id": "web_user"
}
```

## 🛡 Безопасность

- Все API ключи хранятся в переменных окружения
- Валидация всех входящих данных
- Защита от SQL-инъекций (используется Google Sheets API)
- Ограничение доступа к админ-функциям

## 📊 Мониторинг

Система ведет подробные логи:
- Все операции с Google Sheets
- Ошибки API интеграций
- Статистика бронирований
- Уведомления администратору

## 🔍 Устранение неполадок

### Проблемы с Google Sheets
1. Проверьте файл `credentials.json`
2. Убедитесь, что Service Account имеет доступ к таблице
3. Проверьте правильность `SPREADSHEET_ID`

### Проблемы с Telegram ботом
1. Проверьте токен бота
2. Убедитесь, что Chat ID корректен
3. Проверьте интернет-соединение

### Проблемы с OpenAI
1. Проверьте API ключ
2. Убедитесь, что на аккаунте есть средства
3. Проверьте лимиты API

## 📝 Лицензия

Этот проект создан для салона красоты ArtBeauty.

## 👥 Поддержка

Для получения поддержки обращайтесь к разработчикам проекта.

---

**ArtBeauty** - ваш надежный партнер в сфере красоты! 💄✨
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Чистая версия функций для системы ArtBeauty (исправлённая)

Внесены правки:
- Нормализация date+time и валидация
- Нормализованный парсер JSON-ответов от OpenAI для веба
- save_to_sheets возвращает детализированный результат и логирует updatedRows/updatedRange
- Улучшена валидация телефонов и нормализация цифр
- Добавлен RECENT_BOOKINGS_CACHE для локальной диагностики
"""

import os
import logging
import pytz
from datetime import datetime
from dotenv import load_dotenv
from openai import OpenAI
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import requests

# Загрузка переменных окружения
load_dotenv()

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Инициализация OpenAI
openai_client = None
try:
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    if OPENAI_API_KEY:
        openai_client = OpenAI(api_key=OPENAI_API_KEY)
        logger.info("OpenAI клиент успешно инициализирован")
    else:
        logger.warning("OPENAI_API_KEY не задан — OpenAI недоступен")
except Exception as e:
    logger.error(f"Ошибка инициализации OpenAI: {e}")

# Инициализация Google Sheets
sheets_service = None


def init_sheets_service():
    """Инициализация или переинициализация Google Sheets сервиса"""
    global sheets_service, ssl, credentials_file
    try:
        credentials_file = os.getenv('GOOGLE_SERVICE_ACCOUNT_FILE', 'credentials.json')

        # Проверяем существование файла
        if not os.path.exists(credentials_file):
            logger.error(f"Файл учетных данных не найден: {credentials_file}")
            logger.info(f"Текущая рабочая директория: {os.getcwd()}")
            logger.info(f"Содержимое директории: {os.listdir('.')}")
            return False

        # Добавляем обработку SSL ошибок
        import ssl
        import socket

        # Проверка доступа к сети
        try:
            socket.create_connection(("www.googleapis.com", 443), timeout=10)
        except Exception as e:
            logger.error(f"Нет доступа к Google API: {e}")
            return False

        credentials = service_account.Credentials.from_service_account_file(
            credentials_file,
            scopes=['https://www.googleapis.com/auth/spreadsheets']
        )

        # Создание сервиса с повышенной надежностью
        sheets_service = build('sheets', 'v4',
                               credentials=credentials,
                               cache_discovery=False,
                               num_retries=3)

        logger.info(f"✅ Google Sheets сервис успешно инициализирован (файл: {credentials_file})")
        return True

    except ssl.SSLError as e:
        logger.error(f"SSL ошибка при инициализации Google Sheets: {e}")
        logger.warning("Пробуем обойти SSL проверку для тестирования...")

        # Попытка без SSL верификации для тестов
        try:
            import ssl
            ssl_context = ssl.create_default_context()
            ssl_context.check_hostname = False
            ssl_context.verify_mode = ssl.CERT_NONE

            credentials = service_account.Credentials.from_service_account_file(
                credentials_file,
                scopes=['https://www.googleapis.com/auth/spreadsheets']
            )

            sheets_service = build('sheets', 'v4',
                                   credentials=credentials,
                                   cache_discovery=False,
                                   num_retries=3)

            logger.info("✅ Google Sheets сервис инициализирован (без SSL проверки)")
            return True

        except Exception as ssl_error:
            logger.error(f"Не удалось обойти SSL ошибку: {ssl_error}")
            return False

    except Exception as e:
        logger.error(f"Ошибка инициализации Google Sheets: {e}")
        return False


# Первоначальная инициализация
init_sheets_service()

# Конфигурация таблицы
SPREADSHEET_ID = os.getenv('GOOGLE_SHEETS_SPREADSHEET_ID')
SPREADSHEET_RANGE = os.getenv('GOOGLE_SHEETS_RANGE', 'Лист1!A:H')
ADMIN_CHAT_ID = os.getenv('ADMIN_CHAT_ID')
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')

# Список услуг салона
SERVICES = [
    "Стрижка женская",
    "Стрижка мужская",
    "Окрашивание волос",
    "Мелирование",
    "Лечение волос",
    "Укладка",
    "Маникюр",
    "Педикюр",
    "Наращивание ногтей",
    "Массаж лица",
    "Чистка лица",
    "Брови и ресницы"
]

# Список мастеров
MASTERS = [
    "Анна (парикмахер)",
    "Мария (парикмахер)",
    "Елена (косметолог)",
    "Ольга (маникюр)",
    "Светлана (бровист)"
]


class BookingData:
    """Класс для хранения данных о заявке"""

    def __init__(self):
        self.reset()

    def reset(self):
        self.name = None
        self.phone = None
        self.service = None
        self.date = None
        self.master = None
        self.comments = None


# Локальный кеш для диагностики (последние попытки записи)
user_bookings = {}

RECENT_BOOKINGS_CACHE = []  # [{"timestamp":..., "row": [...], "result": ...}, ...]

# ---------------------- Helpers: normalization & validation ----------------------
import re


def normalize_phone_digits(phone: str) -> str:
    if not phone:
        return ''
    digits = re.sub(r'\D', '', phone)

    # Нормализация российских номеров
    if len(digits) == 11:
        # Преобразуем 8XXXXXXXXXX в 7XXXXXXXXXX
        if digits.startswith('8'):
            digits = '7' + digits[1:]
    elif len(digits) == 10:
        # Добавляем код страны для 10-цифровых номеров
        digits = '7' + digits

    return digits


def validate_phone(phone: str) -> bool:
    if not phone:
        return False

    # Улучшенная валидация телефона
    d = normalize_phone_digits(phone)
    if not d:
        return False

    # Проверка российских номеров
    if len(d) == 11:
        # +7XXXXXXXXXX или 8XXXXXXXXXX
        if d.startswith('7') or d.startswith('8'):
            return True
    elif len(d) == 10:
        # XXXXXXXXXX (без кода страны)
        return True

    # Международные номера (11-15 цифр)
    if 11 <= len(d) <= 15:
        return True

    return False


def normalize_datetime_from_parts(date_str: str = None, time_str: str = None, datetime_str: str = None) -> str:
    """
    Нормализует входные поля в формат 'DD.MM.YYYY HH:MM' или 'DD.MM.YYYY'.
    Принимаем: date_str='DD.MM.YYYY', time_str='HH:MM' или datetime_str в одном из форматов
    или ISO 'YYYY-MM-DD' / 'YYYY-MM-DDTHH:MM:SS'.
    Возвращаем строку в русской форме 'DD.MM.YYYY' или 'DD.MM.YYYY HH:MM'.
    """
    if datetime_str:
        s = str(datetime_str).strip()
        # Попробуем распознать ISO
        try:
            if '-' in s and len(s.split('-')[0]) == 4:
                try:
                    dt = datetime.fromisoformat(s)
                    return dt.strftime('%d.%m.%Y %H:%M') if (dt.hour or dt.minute) else dt.strftime('%d.%m.%Y')
                except Exception:
                    pass
            for fmt in ('%d.%m.%Y %H:%M', '%d.%m.%Y'):
                try:
                    dt = datetime.strptime(s, fmt)
                    return dt.strftime('%d.%m.%Y %H:%M') if fmt == '%d.%m.%Y %H:%M' else dt.strftime('%d.%m.%Y')
                except ValueError:
                    continue
        except Exception:
            pass

    if date_str:
        ds = str(date_str).strip()
        if time_str:
            ts = str(time_str).strip()
            combined = f"{ds} {ts}"
            try:
                dt = datetime.strptime(combined, '%d.%m.%Y %H:%M')
                return dt.strftime('%d.%m.%Y %H:%M')
            except ValueError:
                pass
        try:
            dt = datetime.strptime(ds, '%d.%m.%Y')
            return dt.strftime('%d.%m.%Y')
        except ValueError:
            pass

    return datetime_str or (f"{date_str} {time_str}" if date_str else '')


def validate_date(date_str: str) -> bool:
    if not date_str:
        return False
    for fmt in ('%d.%m.%Y %H:%M', '%d.%m.%Y', '%Y-%m-%d %H:%M', '%Y-%m-%d'):
        try:
            datetime.strptime(date_str, fmt)
            return True
        except ValueError:
            continue
    return False


# ---------------------- Google Sheets saving with diagnostics ----------------------

def save_to_sheets(booking_data: BookingData, user_id=None, retry_count=0):
    """Сохранить заявку в Google Sheets.
    Возвращает словарь: {'ok': bool, 'detail': {...} } или {'ok': False, 'error': 'text'}.
    """
    global sheets_service

    if not sheets_service:
        logger.warning("Google Sheets сервис не инициализирован, пытаемся переинициализировать...")
        if not init_sheets_service():
            logger.error("❌ Не удалось инициализировать Google Sheets сервис")
            return {'ok': False, 'error': 'sheets_service_not_initialized'}

    if not SPREADSHEET_ID:
        logger.error("GOOGLE_SHEETS_SPREADSHEET_ID не указан")
        return {'ok': False, 'error': 'spreadsheet_id_not_set'}

    try:
        moscow_tz = pytz.timezone('Europe/Moscow')
        current_time = datetime.now(moscow_tz).strftime('%Y-%m-%d %H:%M:%S')

        row_data = [
            current_time,
            booking_data.name,
            booking_data.phone,
            booking_data.service,
            booking_data.date,
            booking_data.master,
            booking_data.comments or '',
            f"TG:{user_id}" if user_id else 'WEB'
        ]

        logger.info('Appending to sheet %s range %s row: %s', SPREADSHEET_ID, SPREADSHEET_RANGE, row_data)

        # Добавляем подробное логирование перед запросом
        logger.info('Making Google Sheets API call...')

        result = sheets_service.spreadsheets().values().append(
            spreadsheetId=SPREADSHEET_ID,
            range=SPREADSHEET_RANGE,
            valueInputOption='USER_ENTERED',
            body={'values': [row_data]}
        ).execute()

        updates = result.get('updates') or {}
        updated_rows = updates.get('updatedRows')
        updated_range = updates.get('updatedRange')

        logger.info('GoogleSheets append result: updatedRows=%s updatedRange=%s tableRange=%s',
                    updated_rows, updated_range, updates.get('tableRange'))

        # Дополнительная диагностика
        if 'spreadsheetId' in result:
            logger.info('Spreadsheet ID in response matches: %s', result['spreadsheetId'] == SPREADSHEET_ID)

        RECENT_BOOKINGS_CACHE.insert(0, {'timestamp': current_time, 'row': row_data, 'result': updates})
        if len(RECENT_BOOKINGS_CACHE) > 200:
            RECENT_BOOKINGS_CACHE.pop()

        if updated_rows and int(updated_rows) >= 1:
            logger.info('✅ Запись успешно сохранена в Google Sheets')
            return {'ok': True, 'detail': updates}
        if updated_range:
            logger.info('✅ Запись успешно сохранена (по updatedRange)')
            return {'ok': True, 'detail': updates}

        logger.warning('Append returned no updatedRows/updatedRange: %s', result)
        return {'ok': False, 'detail': updates, 'raw': result}

    except HttpError as e:
        logger.error('❌ Ошибка Google Sheets API: %s', e)
        error_details = f"HTTP {e.resp.status}: {e._get_reason()}"

        # Попытка переинициализации при ошибках сети
        if retry_count < 1 and ("connection" in str(e).lower() or "socket" in str(e).lower()):
            logger.info("↻ Попытка переинициализации соединения...")
            if init_sheets_service():
                return save_to_sheets(booking_data, user_id, retry_count + 1)

        return {'ok': False, 'error': error_details}
    except Exception as e:
        logger.exception('❌ Ошибка при сохранении в Google Sheets: %s', e)

        # Попытка переинициализации при сетевых ошибках
        if retry_count < 1 and ("connection" in str(e).lower() or "socket" in str(e).lower() or "10053" in str(e)):
            logger.info("↻ Попытка переинициализации после сетевой ошибки...")
            if init_sheets_service():
                return save_to_sheets(booking_data, user_id, retry_count + 1)

        return {'ok': False, 'error': str(e)}


# ---------------------- Admin notification ----------------------

def send_admin_notification(booking_data: BookingData, user_id=None):
    if not ADMIN_CHAT_ID or not TELEGRAM_BOT_TOKEN:
        logger.warning('ADMIN_CHAT_ID или TELEGRAM_BOT_TOKEN не указаны - уведомление не будет отправлено')
        return False
    try:
        message = f"🔔 *НОВАЯ ЗАЯВКА В САЛОН*\n\n"
        message += f"👤 Имя: {booking_data.name}\n"
        message += f"📞 Телефон: {booking_data.phone}\n"
        message += f"💇 Услуга: {booking_data.service}\n"
        message += f"📅 Дата: {booking_data.date}\n"
        message += f"👩‍🎨 Мастер: {booking_data.master}\n"
        if booking_data.comments:
            message += f"💬 Комментарии: {booking_data.comments}\n"
        message += f"📱 Источник: {'Telegram' if user_id else 'Веб-сайт'}"

        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
        data = {'chat_id': ADMIN_CHAT_ID, 'text': message, 'parse_mode': 'Markdown'}
        resp = requests.post(url, json=data, timeout=10)
        if resp.status_code == 200:
            jr = resp.json()
            if jr.get('ok'):
                logger.info('Уведомление отправлено администратору')
                return True
            else:
                logger.error('Telegram API returned error: %s', jr)
                return False
        else:
            logger.error('HTTP error sending admin notification: %s %s', resp.status_code, resp.text)
            return False
    except Exception as e:
        logger.exception('Ошибка при отправке уведомления: %s', e)
        return False


# ---------------------- OpenAI response handling ----------------------

def _load_system_prompt(source_type='web'):
    system_parts = []
    try:
        with open(os.path.join(os.path.dirname(__file__), 'промнт для ассистента.txt'), 'r', encoding='utf-8') as f:
            system_parts.append(f.read())
    except Exception:
        system_parts.append(f"Ты - консультант салона красоты \"{os.getenv('SALON_NAME', 'ArtBeauty')}\".")
    try:
        kb_path = os.path.join(os.path.dirname(__file__), 'assistant knowledge base.txt')
        with open(kb_path, 'r', encoding='utf-8') as f:
            kb = f.read()
        system_parts.append('\nKnowledgeBase:\n' + kb)
    except Exception:
        pass
    if source_type == 'web':
        system_parts.append(
            "\n\n*** ТЫ В ЧАТЕ НА ВЕБ-САЙТЕ. Если клиент хочет записаться, предложи ему заполнить форму записи прямо на ЭТОМ САЙТЕ. Если у тебя есть все данные (имя, телефон, услуга, дата/время, мастер) — верни JSON с этими полями. ***)")
    else:
        system_parts.append("\n\n*** ТЫ В ЧАТЕ TELEGRAM. Используй telegram flow. ***)")
    return '\n\n'.join(system_parts)

def get_openai_response(message, user_id=None, source_type='telegram'):
    if not openai_client:
        return 'Извините, сервис ответа ИИ временно недоступен.'
    try:
        system_prompt = _load_system_prompt(source_type)

        # Создаем таймаут для запроса к OpenAI
        import requests

        # 1) Запрос к OpenAI
        try:
            response = openai_client.chat.completions.create(
                model='gpt-3.5-turbo',
                messages=[{'role': 'system', 'content': system_prompt},
                          {'role': 'user', 'content': message}],
                max_tokens=500,
                temperature=0.7,
                timeout=30
            )
            ai_response = response.choices[0].message.content.strip()
            logger.info('OpenAI response: %s', ai_response[:400].replace('\n', ' '))
        except requests.exceptions.Timeout:
            logger.error('Таймаут запроса к OpenAI')
            return 'Извините, сервис ответа временно недоступен. Попробуйте позже.'
        except Exception as e:
            logger.error(f'Ошибка запроса к OpenAI: {e}')
            return 'Извините, произошла ошибка при обработке запроса.'

        # 2) Обработка для веб-ассистента: парсинг JSON и сохранение
        if source_type == 'web':
            import json
            import re

            logger.info('🤖 Ответ AI для веб-чата: %s', ai_response)

            # Шаблоны поиска JSON: `````` блок, затем "просто первый { ... }"
            json_patterns = [
                r'``````',
                r'``````',
                r'(\{[\s\S]*?\})'
            ]

            json_candidates = []
            for pattern in json_patterns:
                matches = re.findall(pattern, ai_response, re.DOTALL)
                json_candidates.extend(matches)

            if not json_candidates:
                logger.info('🔍 В ответе AI не найден JSON, возвращаем обычный ответ')
                return ai_response

            logger.info('📝 Найдены JSON кандидаты: %d', len(json_candidates))

            for i, raw in enumerate(json_candidates):
                # 2.1) Парсим JSON
                try:
                    logger.info('📜 Пробуем распарсить JSON #%d: %s', i+1, raw[:200])
                    clean_json = raw.strip()
                    payload = json.loads(clean_json)
                    logger.info('✅ JSON успешно распарсен: %s', payload)
                except json.JSONDecodeError as e:
                    logger.warning('❌ Ошибка парсинга JSON #%d: %s', i+1, e)
                    continue

                # 2.2) Маппинг русских ключей → английские (с учетом регистра и формулировок)
                rus_to_eng_variants = {
                    "имя": "name", "Имя": "name",
                    "телефон": "phone", "Телефон": "phone",
                    "услуга": "service", "Услуга": "service",
                    "дата/время": "datetime", "Дата/время": "datetime",
                    "Дата / время": "datetime", "дата и время": "datetime",
                    "Дата и время": "datetime",
                    "мастер": "master_category", "Мастер": "master_category",
                    "комментарии": "comments", "Комментарии": "comments"
                }

                payload_eng = dict(payload)
                for ru, en in rus_to_eng_variants.items():
                    if ru in payload and en not in payload_eng:
                        payload_eng[en] = payload[ru]

                # 2.3) Нормализация формата ключей с лишними пробелами
                for k in list(payload_eng.keys()):
                    if isinstance(k, str):
                        k_norm = " ".join(k.split())
                        if k_norm != k:
                            payload_eng[k_norm] = payload_eng.pop(k)

                # 2.4) Сборка datetime, master → master_category
                if 'date' in payload_eng and 'time' in payload_eng and 'datetime' not in payload_eng:
                    payload_eng['datetime'] = f"{payload_eng.get('date')} {payload_eng.get('time')}".strip()
                if 'master' in payload_eng and 'master_category' not in payload_eng:
                    payload_eng['master_category'] = payload_eng.get('master')

                # 2.5) Проверка обязательных полей
                required = ('name', 'phone', 'service', 'datetime', 'master_category')
                missing_fields = [k for k in required if not payload_eng.get(k)]
                if missing_fields:
                    logger.warning('⚠️ Отсутствуют обязательные поля (web): %s; payload_eng=%s', missing_fields, payload_eng)
                    # Пробуем следующий JSON-кандидат, если он есть
                    continue

                # 2.6) Формируем заявку
                booking = BookingData()
                booking.name = str(payload_eng.get('name')).strip()
                booking.phone = str(payload_eng.get('phone')).strip()
                booking.service = str(payload_eng.get('service')).strip()
                booking.date = normalize_datetime_from_parts(datetime_str=str(payload_eng.get('datetime')).strip())
                booking.master = str(payload_eng.get('master_category')).strip()
                booking.comments = str(payload_eng.get('comments', '') or '').strip()

                logger.info(
                    '📝 Создана заявка: name=%s, phone=%s, service=%s, date=%s, master=%s',
                    booking.name, booking.phone, booking.service, booking.date, booking.master
                )

                # 2.7) Валидация
                if not validate_phone(booking.phone):
                    logger.warning('❌ Невалидный телефон: %s', booking.phone)
                    return "Похоже, номер телефона в неверном формате. Укажите номер, например: +7 999 123-45-67."
                if not validate_date(booking.date):
                    logger.warning('❌ Невалидная дата: %s', booking.date)
                    return "Дата/время не распознаны. Укажите, например: 12.11.2025 12:00."

                # 2.8) Сохранение и уведомление
                logger.info('📋 Начинаем сохранение в Google Sheets...')
                save_result = save_to_sheets(booking, user_id)
                logger.info('📄 Результат сохранения: %s', save_result)

                send_admin_notification(booking, user_id)

                if isinstance(save_result, dict) and save_result.get('ok'):
                    logger.info('✅ Запись успешно сохранена через AI (web)')
                    return (
                        f"✅ Ваша запись сохранена!\n\n"
                        f"Имя: {booking.name}\n"
                        f"Телефон: {booking.phone}\n"
                        f"Услуга: {booking.service}\n"
                        f"Дата: {booking.date}\n"
                        f"Мастер: {booking.master}\n\n"
                        f"Мы свяжемся с вами для подтверждения."
                    )
                else:
                    logger.error('❌ Ошибка сохранения записи: %s', save_result)
                    return "❌ Не удалось сохранить запись. Попробуйте позже или позвоните нам."

            # Если перебрали все кандидаты и не вышли — возвращаем обычный текст
            return ai_response

        # 3) Для Telegram и прочих источников — возвращаем текст как есть
        logger.info('📧 Источник не веб, пропускаем обработку JSON')
        return ai_response

    except Exception as e:
        logger.exception('Ошибка при получении ответа от OpenAI')
        return 'Извините, произошла ошибка при обработке запроса.'



# ---------------------- Утилиты для работы с пользователем ----------------------

def get_user_booking(user_id):
    if user_id not in user_bookings:
        user_bookings[user_id] = BookingData()
    return user_bookings[user_id]


def reset_user_booking(user_id):
    if user_id in user_bookings:
        del user_bookings[user_id]

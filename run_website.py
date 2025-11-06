#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Скрипт для запуска веб-сайта ArtBeauty
"""

import logging
import os
import sys

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


def main():
    """Главная функция для запуска сайта"""
    try:
        # Импортируем и запускаем основное приложение
        from main import app

        # Проверяем переменные окружения
        required_vars = [
            'FLASK_SECRET_KEY',
            'TELEGRAM_BOT_TOKEN',
            'OPENAI_API_KEY',
            'GOOGLE_SERVICE_ACCOUNT_FILE',
            'GOOGLE_SHEETS_SPREADSHEET_ID',
            'ADMIN_CHAT_ID'
        ]

        missing_vars = []
        for var in required_vars:
            if not os.getenv(var):
                missing_vars.append(var)

        if missing_vars:
            logger.warning(f"Отсутствуют переменные окружения: {missing_vars}")
            logger.warning("Некоторые функции могут не работать корректно")

        # Конфигурация запуска
        host = os.getenv('FLASK_HOST', '0.0.0.0')
        port = int(os.getenv('FLASK_PORT', 5000))
        debug = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'

        logger.info(f"Запуск веб-сайта ArtBeauty на {host}:{port}")
        logger.info(f"Откройте в браузере: http://localhost:{port}")

        # Запускаем Flask приложение
        app.run(host=host, port=port, debug=debug)

    except ImportError as e:
        logger.error(f"Ошибка импорта: {e}")
        logger.error("Убедитесь, что все зависимости установлены: pip install -r requirements.txt")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Ошибка при запуске сайта: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()

import os
import sys
import asyncio
import importlib
from pathlib import Path

# Ensure project root is on sys.path so imports like `import functions` work
project_root = str(Path(__file__).resolve().parents[1])
if project_root not in sys.path:
    sys.path.insert(0, project_root)
try:
    _dotenv = importlib.import_module('dotenv')
    load_dotenv = getattr(_dotenv, 'load_dotenv', lambda *a, **k: None)
    load_dotenv()
except Exception:
    load_dotenv = lambda *a, **k: None

import main as app_main

if __name__ == '__main__':
    application = app_main.setup_telegram_bot()
    if application:
        asyncio.run(application.run_polling())
    else:
        print('Ошибка инициализации бота')

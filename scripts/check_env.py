import os
import importlib
try:
    _dotenv = importlib.import_module('dotenv')
    load_dotenv = getattr(_dotenv, 'load_dotenv', lambda *a, **k: None)
    load_dotenv()
except Exception:
    load_dotenv = lambda *a, **k: None
import re

# Expected keys discovered in code
EXPECTED = {
    'TELEGRAM_BOT_TOKEN': 'telegram token (bot_token:xxx:yyy)',
    'ADMIN_CHAT_ID': 'admin chat id (numeric)',
    'OPENAI_API_KEY': 'openai api key',
    'GOOGLE_SHEETS_SPREADSHEET_ID': 'google sheets id',
    'FLASK_SECRET_KEY': 'flask secret',
    'FLASK_HOST': 'host',
    'FLASK_PORT': 'port',
    'NGROK_AUTH_TOKEN': 'ngrok token',
    'SALON_NAME': 'salon name',
    'SALON_PHONE': 'salon phone',
    'SALON_ADDRESS': 'salon address',
    'DISABLE_EXTERNAL': "0 or 1",
}

checks = []

for key in EXPECTED:
    val = os.getenv(key)
    status = 'OK' if val else 'MISSING'
    info = ''

    if val:
        # basic format checks
        if key == 'TELEGRAM_BOT_TOKEN':
            if ':' not in val or len(val) < 20:
                status = 'INVALID'
                info = 'expected format like 123456:ABC-DEF'
        elif key == 'ADMIN_CHAT_ID':
            if not re.match(r'^-?\d+$', val):
                status = 'INVALID'
                info = 'should be numeric chat id'
        elif key == 'OPENAI_API_KEY':
            if not (val.startswith('sk-') or val.startswith('sk-proj-') or val.startswith('org-')):
                status = 'WARNING'
                info = 'key format looks unusual (does not start with sk- / sk-proj- / org-)'
        elif key == 'FLASK_PORT':
            if not val.isdigit():
                status = 'INVALID'
                info = 'port should be numeric'
        elif key == 'DISABLE_EXTERNAL':
            if val not in ('0', '1'):
                status = 'INVALID'
                info = 'should be "0" or "1"'
        elif key == 'SALON_PHONE':
            clean = re.sub(r'[^\d]', '', val)
            if len(clean) < 7:
                status = 'INVALID'
                info = 'phone too short'

    checks.append((key, status, info, val))

# check credentials.json once
cred_ok = False
cred_info = ''
cred_path = os.path.join(os.path.dirname(__file__), '..', 'credentials.json')
cred_path = os.path.normpath(cred_path)
if os.path.exists(cred_path):
    try:
        import json
        with open(cred_path, 'r', encoding='utf-8') as f:
            json.load(f)
        cred_ok = True
    except Exception as e:
        cred_info = str(e)

checks.append(('credentials.json', 'OK' if cred_ok else 'MISSING_OR_INVALID', cred_info, cred_path))
# Print summary
print('Environment check summary:')
for key, status, info, val in checks:
    display_val = val if status != 'OK' and val else ('[REDACTED]' if val else '')
    print(f"- {key}: {status}{' - '+info if info else ''} {display_val}")

# Exit code
missing = [k for k, s, *_ in checks if s == 'MISSING']
invalid = [k for k, s, *_ in checks if s == 'INVALID']
if missing or invalid:
    print('\nSome keys are missing or invalid. Fix .env or set environment variables before running the app.')
    raise SystemExit(2)

print('\nAll required environment variables are present (or warnings only).')

import os
import logging
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import functions as fn
from datetime import datetime
import pytz

# Инициализация Flask-приложения
app = Flask(__name__, static_folder='static', static_url_path='/static')
CORS(app)
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'your-secret-key')

# Логирование
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

@app.route('/')
def index():
    return send_from_directory('static', 'index.html')

@app.route('/api/data')
def get_api_data():
    try:
        return jsonify({
            'services': fn.SERVICES,
            'masters': fn.MASTERS
        })
    except Exception as e:
        logger.error(f"Ошибка при предоставлении API данных: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/chat', methods=['POST'])
def chat_web():
    try:
        data = request.get_json()
        if not data or 'message' not in data:
            return jsonify({'error': 'Message is required'}), 400

        user_message = data['message']
        user_id = data.get('user_id', 'web_user')

        ai_response = fn.get_openai_response(user_message, user_id, source_type="web")
        moscow = pytz.timezone('Europe/Moscow')
        ts = datetime.now(moscow).isoformat()

        return jsonify({'response': ai_response, 'timestamp': ts})
    except Exception as e:
        logger.error(f"Ошибка в веб-чате: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/booking', methods=['POST'])
def booking_web():
    try:
        data = request.get_json(silent=True) or request.form.to_dict()
        if not data:
            return jsonify({'error': 'No data received'}), 400

        required_fields = ['name', 'phone', 'service', 'date', 'master']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400

        booking = fn.BookingData()
        booking.name = data['name']
        booking.phone = data['phone']
        booking.service = data['service']
        booking.date = data['date']
        booking.master = data['master']
        booking.comments = data.get('comments', '')

        if not fn.validate_phone(booking.phone):
            return jsonify({'error': 'Invalid phone format'}), 400
        if not fn.validate_date(booking.date):
            return jsonify({'error': 'Invalid date format'}), 400

        sheets_result = fn.save_to_sheets(booking)
        success_sheets = bool(sheets_result.get('ok')) if isinstance(sheets_result, dict) else bool(sheets_result)
        success_notification = fn.send_admin_notification(booking)

        if success_sheets:
            return jsonify({'success': True, 'message': 'Заявка успешно принята'})
        else:
            logger.error(f"Ошибка сохранения в Google Sheets: {sheets_result}")
            return jsonify({'error': 'Failed to save booking'}), 500
    except Exception as e:
        logger.exception(f"Ошибка обработки заявки: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/tilda-webhook', methods=['POST'])
def tilda_webhook():
    try:
        data = request.form.to_dict()

        name = data.get('Name', data.get('name', ''))
        phone = data.get('Phone', data.get('phone', ''))
        email = data.get('Email', data.get('email', ''))
        message = data.get('Message', data.get('message', data.get('Комментарии', '')))

        service = "Не указана"
        master = "Не указан"
        date = "Не указана"

        if message:
            message_lower = message.lower()
            services_keywords = {
                'маникюр': 'Маникюр',
                'педикюр': 'Педикюр',
                'стрижка': 'Стрижка женская',
                'окрашивание': 'Окрашивание волос',
                'мелирование': 'Мелирование',
                'уход': 'Лечение волос',
                'укладка': 'Укладка',
                'массаж': 'Массаж лица',
                'чистка': 'Чистка лица',
                'брови': 'Брови и ресницы'
            }
            for keyword, service_name in services_keywords.items():
                if keyword in message_lower:
                    service = service_name
                    break

            masters_keywords = {
                'анна': 'Анна (парикмахер)',
                'мария': 'Мария (парикмахер)',
                'елена': 'Елена (косметолог)',
                'ольга': 'Ольга (маникюр)',
                'светлана': 'Светлана (бровист)'
            }
            for keyword, master_name in masters_keywords.items():
                if keyword in message_lower:
                    master = master_name
                    break

        booking = fn.BookingData()
        booking.name = name
        booking.phone = phone
        booking.service = service
        booking.date = date
        booking.master = master
        booking.comments = f"Email: {email}\nСообщение: {message}" if email else message

        if not name or not phone:
            return "Ошибка: Заполните обязательные поля имя и телефон", 400
        if not fn.validate_phone(phone):
            return "Ошибка: Неверный формат телефона", 400

        sheets_result = fn.save_to_sheets(booking)
        success_sheets = bool(sheets_result.get('ok')) if isinstance(sheets_result, dict) else bool(sheets_result)
        success_notification = fn.send_admin_notification(booking)

        if success_sheets:
            return "Заявка успешно принята!"
        else:
            return "Ошибка при сохранении заявки, позвоните напрямую.", 500
    except Exception as e:
        logger.exception(f"Ошибка в Tilda вебхуке: {e}")
        return f"Внутренняя ошибка: {str(e)}", 500

if __name__ == '__main__':
    port = int(os.getenv('FLASK_PORT', 5000))
    host = os.getenv('FLASK_HOST', '0.0.0.0')

    logger.info(f"Запуск Flask сервера на {host}:{port}")
    app.run(host=host, port=port, debug=False)


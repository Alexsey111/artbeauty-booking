#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Запуск только Telegram бота
"""

import os
import asyncio
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes
import functions as fn

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Состояния для Telegram бота
class States:
    WAITING_NAME = 1
    WAITING_PHONE = 2
    WAITING_SERVICE = 3
    WAITING_DATE = 4
    WAITING_MASTER = 5
    WAITING_COMMENTS = 6

# Словарь для хранения состояний пользователей
user_states = {}

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    user_id = update.effective_user.id
    user_states[user_id] = States.WAITING_NAME
    
    # Сбрасываем предыдущие данные
    fn.reset_user_booking(user_id)
    
    keyboard = [
        [InlineKeyboardButton("📝 Записаться на услугу", callback_data="book_service")],
        [InlineKeyboardButton("💬 Задать вопрос", callback_data="ask_question")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    welcome_text = f"""
🌸 *Добро пожаловать в салон красоты {os.getenv('SALON_NAME', 'ArtBeauty')}!* 🌸

Я ваш персональный ассистент. Чем могу помочь?

Выберите опцию ниже:
    """
    
    await update.message.reply_text(welcome_text, reply_markup=reply_markup, parse_mode='Markdown')

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик нажатий на кнопки"""
    query = update.callback_query
    await query.answer()
    user_id = update.effective_user.id
    
    if query.data == "book_service":
        user_states[user_id] = States.WAITING_NAME
        await query.edit_message_text(
            "📝 *Запись на услугу*\n\n"
            "Давайте начнем! Как вас зовут?",
            parse_mode='Markdown'
        )
    
    elif query.data == "ask_question":
        user_states[user_id] = None
        await query.edit_message_text(
            "💬 *Задать вопрос*\n\n"
            "Задайте ваш вопрос, и я с радостью помогу вам!",
            parse_mode='Markdown'
        )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик текстовых сообщений"""
    user_id = update.effective_user.id
    message_text = update.message.text
    
    # Если пользователь не в процессе записи, используем OpenAI
    if user_id not in user_states or user_states[user_id] is None:
        ai_response = fn.get_openai_response(message_text, user_id)
        await update.message.reply_text(ai_response)
        return
    
    state = user_states[user_id]
    booking = fn.get_user_booking(user_id)
    
    if state == States.WAITING_NAME:
        booking.name = message_text.strip()
        user_states[user_id] = States.WAITING_PHONE
        await update.message.reply_text(
            f"Приятно познакомиться, {booking.name}! 📞\n\n"
            "Введите ваш номер телефона для связи:"
        )
    
    elif state == States.WAITING_PHONE:
        if fn.validate_phone(message_text):
            booking.phone = message_text.strip()
            user_states[user_id] = States.WAITING_SERVICE
            
            # Создаем клавиатуру с услугами
            keyboard = []
            for i, service in enumerate(fn.SERVICES):
                keyboard.append([InlineKeyboardButton(service, callback_data=f"service_{i}")])
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(
                "Отлично! 💇‍♀️\n\n"
                "Выберите услугу из списка:",
                reply_markup=reply_markup
            )
        else:
            await update.message.reply_text(
                "❌ Неверный формат телефона. Пожалуйста, введите корректный номер:\n"
                "Допустимые форматы: +7(999)123-45-67, 89991234567 или 9991234567\n"
                "(можно ввести с пробелами/дефисами — мы их удалим автоматически)"
            )
    
    elif state == States.WAITING_DATE:
        if fn.validate_date(message_text):
            booking.date = message_text.strip()
            user_states[user_id] = States.WAITING_MASTER
            
            # Создаем клавиатуру с мастерами
            keyboard = []
            for master in fn.MASTERS:
                keyboard.append([InlineKeyboardButton(master, callback_data=f"master_{master}")])
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(
                "Принято! 📅\n\n"
                "Выберите мастера:",
                reply_markup=reply_markup
            )
        else:
            await update.message.reply_text(
                "❌ Неверный формат даты. Пожалуйста, введите дату в одном из форматов:\n"
                "- ДД.MM.YYYY\n- ДД.MM.YYYY ЧЧ:ММ\n"
                "Примеры: 25.12.2024 или 25.12.2024 14:30"
            )
    
    elif state == States.WAITING_COMMENTS:
        booking.comments = message_text.strip()
        
        # Сохраняем заявку
        success_sheets = fn.save_to_sheets(booking, user_id)
        success_notification = fn.send_admin_notification(booking, user_id)
        
        # Debug log: записываем результаты для диагностики
        logger.info(
            f"Результаты сохранения заявки: Google Sheets={success_sheets}, "
            f"Уведомление={success_notification}, Пользователь={user_id}"
        )
        
        # Считаем заявку успешной, если хотя бы сохранение в Sheets прошло успешно
        if success_sheets:
            await update.message.reply_text(
                "✅ *Ваша заявка успешно принята!*\n\n"
                f"📋 Детали записи:\n"
                f"👤 Имя: {booking.name}\n"
                f"📞 Телефон: {booking.phone}\n"
                f"💇 Услуга: {booking.service}\n"
                f"📅 Дата: {booking.date}\n"
                f"👩‍🎨 Мастер: {booking.master}\n"
                f"💬 Комментарии: {booking.comments}\n\n"
                f"📍 Наш адрес: {os.getenv('SALON_ADDRESS')}\n"
                f"📞 Телефон: {os.getenv('SALON_PHONE')}\n\n"
                "Мы свяжемся с вами для подтверждения записи!",
                parse_mode='Markdown'
            )
            
            # Если уведомление не отправилось, логируем это, но не показываем пользователю
            if not success_notification:
                logger.warning("Уведомление администратору не отправлено, но заявка сохранена в таблице")
                
        else:
            # Если даже в таблицу не сохранилось - показываем ошибку
            await update.message.reply_text(
                "❌ Произошла ошибка при сохранении заявки. Пожалуйста, позвоните нам напрямую."
            )
        
        # Сбрасываем состояние
        del user_states[user_id]
        fn.reset_user_booking(user_id)

async def service_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик выбора услуги"""
    query = update.callback_query
    await query.answer()
    user_id = update.effective_user.id
    
    if query.data.startswith("service_"):
        service_index = int(query.data.split("_")[1])
        booking = fn.get_user_booking(user_id)
        booking.service = fn.SERVICES[service_index]
        
        user_states[user_id] = States.WAITING_DATE
        
        await query.edit_message_text(
            f"Отличный выбор! ✨\n\n"
            f"Услуга: {booking.service}\n\n"
            "Введите желаемую дату и время в одном из форматов:\n"
            "- ДД.MM.YYYY\n- ДД.MM.YYYY ЧЧ:ММ\n"
            "Примеры: 25.12.2024 или 25.12.2024 14:30"
        )

async def master_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик выбора мастера"""
    query = update.callback_query
    await query.answer()
    user_id = update.effective_user.id
    
    if query.data.startswith("master_"):
        master_name = query.data.replace("master_", "").replace("_", " ")
        booking = fn.get_user_booking(user_id)
        booking.master = master_name
        
        user_states[user_id] = States.WAITING_COMMENTS
        
        await query.edit_message_text(
            f"Отлично! 👩‍🎨\n\n"
            f"Мастер: {booking.master}\n\n"
            "Остался последний шаг! Введите ваши комментарии или пожелания (или напишите 'нет'):"
        )

def setup_telegram_bot():
    """Настройка Telegram бота"""
    bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
    if not bot_token:
        logger.error("TELEGRAM_BOT_TOKEN не указан")
        return None
    
    application = Application.builder().token(bot_token).build()
    
    # Добавляем обработчики
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CallbackQueryHandler(button_callback, pattern="^(book_service|ask_question)$"))
    application.add_handler(CallbackQueryHandler(service_callback, pattern="^service_"))
    application.add_handler(CallbackQueryHandler(master_callback, pattern="^master_"))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    return application

async def main():
    """Основная функция"""
    logger.info("Запуск Telegram бота...")
    
    application = setup_telegram_bot()
    if not application:
        logger.error("Не удалось настроить бота")
        return
    
    # Запуск бота
    await application.run_polling(drop_pending_updates=True)

if __name__ == '__main__':
    logger.info("Запуск Telegram бота...")
    
    application = setup_telegram_bot()
    if not application:
        logger.error("Не удалось настроить бота")
        exit(1)
    
    # Запуск бота
    application.run_polling(drop_pending_updates=True)
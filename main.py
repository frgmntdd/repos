import os
import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, filters
from google import genai
from google.generativeai.types import GenerationConfig

# Настройка логирования для отладки
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# Словарь для хранения истории чатов для каждого пользователя
user_chats = {}

# --- НАСТРОЙКИ ---
# Укажите ваш API ключ от Gemini
# Рекомендуется хранить его в переменной окружения для безопасности
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") 
if not GEMINI_API_KEY:
    # Если переменная окружения не найдена, вставьте ключ сюда (менее безопасно)
    GEMINI_API_KEY = "AIzaSyDqHmTuToJGJKsg63-s7sG1bGEsIKweDqw" 

# Укажите токен вашего Telegram-бота
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
if not TELEGRAM_BOT_TOKEN:
    # Если переменная окружения не найдена, вставьте токен сюда (менее безопасно)
    TELEGRAM_BOT_TOKEN = "8216528525:AAFbp-RMDiZ4Z34_v_QnOB9dOvQGX2zDhio"

# Выбор модели Gemini. Можно изменить на "gemini-2.5-flash" для более быстрых ответов
GEMINI_MODEL = "gemini-2.5-pro"

# Настройка параметров генерации
# Например, можно задать "температуру" для более или менее креативных ответов
generation_config = GenerationConfig(
    temperature=0.7,
)
# -----------------


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обрабатывает входящие текстовые сообщения от пользователей."""
    user_id = update.effective_chat.id
    user_message = update.message.text

    # Показываем статус "печатает..." в чате
    await context.bot.send_chat_action(chat_id=user_id, action='typing')

    try:
        # Получаем или создаем сессию чата для пользователя
        if user_id not in user_chats:
            # Инициализируем клиент Gemini
            client = genai.Client(api_key=GEMINI_API_KEY)
            # Создаем новый объект чата с выбранной моделью и настройками
            chat = client.chats.create(
                model=GEMINI_MODEL,
                generation_config=generation_config
            )
            user_chats[user_id] = chat
        
        chat = user_chats[user_id]

        # Отправляем сообщение пользователя в Gemini и получаем ответ
        response = chat.send_message(user_message)

        # Отправляем ответ от Gemini пользователю в Telegram
        await update.message.reply_text(response.text)

    except Exception as e:
        logging.error(f"Произошла ошибка: {e}")
        await update.message.reply_text(
            "Извините, произошла ошибка при обработке вашего запроса. Попробуйте позже."
        )

if __name__ == '__main__':
    # Проверяем, что токены заданы
    if GEMINI_API_KEY == "YOUR_GEMINI_API_KEY" or TELEGRAM_BOT_TOKEN == "YOUR_TELEGRAM_BOT_TOKEN":
        print("Пожалуйста, укажите ваши API ключи в коде или через переменные окружения.")
    else:
        # Создаем приложение бота
        application = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()
        
        # Создаем обработчик для всех текстовых сообщений
        message_handler = MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message)
        
        # Регистрируем обработчик в приложении
        application.add_handler(message_handler)
        
        # Запускаем бота
        print("Бот запущен и готов к работе!")
        application.run_polling()
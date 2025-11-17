import os
import requests
import telebot

# Токены берем из переменных окружения
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY")

if not TELEGRAM_TOKEN:
    raise ValueError("Не найден TELEGRAM_TOKEN в переменных окружения")
if not OPENROUTER_API_KEY:
    raise ValueError("Не найден OPENROUTER_API_KEY в переменных окружения")

bot = telebot.TeleBot(TELEGRAM_TOKEN)

SYSTEM_PROMPT = """
Ты — переводчик субтиттров для кулинарных видео на YouTube.
Всегда переводишь текст с русского на английский.
Отвечай ТОЛЬКО переводом на английском, без кавычек, пояснений и комментариев.
Стиль — простой, разговорный, как у обычного американца.
Не добавляй ничего от себя и не сокращай текст.
Если текст разбит на строки — переводи построчно, сохраняя формат.
"""

MODEL_NAME = "qwen/qwen-2.5-7b-instruct"  # при желании можно сменить модель


def translate(text: str) -> str:
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://render.com",
        "X-Title": "Telegram Subtitle Translator Bot"
    }

    data = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": text}
        ]
    }

    resp = requests.post(url, headers=headers, json=data, timeout=60)
    resp.raise_for_status()
    j = resp.json()
    return j["choices"][0]["message"]["content"].strip()


@bot.message_handler(func=lambda m: True)
def handle_message(message):
    ru_text = message.text or ""
    if not ru_text.strip():
        bot.reply_to(message, "Пришли текст на русском, я переведу на английский 🙂")
        return

    try:
        en_text = translate(ru_text)
        bot.reply_to(message, en_text)
    except Exception as e:
        bot.reply_to(message, f"Ошибка при переводе: {e}")


if __name__ == "__main__":
    print("Bot is running...")
    bot.polling(none_stop=True, interval=0, timeout=60)

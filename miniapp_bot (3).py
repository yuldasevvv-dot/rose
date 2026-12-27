import json
import telebot
from telebot import types

TOKEN = "ВСТАВЬТЕ_ТОКЕН"
URL = "https://yuldasevvv-dot.github.io/rose/?v=21"

bot = telebot.TeleBot(TOKEN)

# напишите свои причины, каждую в кавычках и с запятой в конце
REASONS = [
    "Мне с тобой легко быть собой",
    "Когда ты улыбаешься у меня тоже настроение поднимается",
    "Когда что-то происходит хочется рассказать именно тебе",
    "Даже когда я туплю ты мне очень важна",
    "Мне нравится как ты смеёшься",
    "Твой голос меня успокаивает",
    "С тобой даже молчать нормально",
    "Твоё сообщение делает день лучше",
    "Мне нравится слушать как ты что-то рассказываешь",
    "Ты умеешь меня рассмешить",
    "Мне интересно что у тебя в голове",
    "Твои глаза",
    "Твоя улыбка",
    "С тобой время летит быстро",
    "Мне нравится как ты радуешься мелочам",
    "Ты настоящая",
    "С тобой хочется стать лучше",
    "Мне нравится твой характер даже когда ты упрямая",
    "Ты милая когда дуешься но лучше не обижайся",
    "Я скучаю когда тебя долго нет",
    "Мне нравится желать тебе спокойной ночи",
    "И доброе утро от тебя самое приятное",
    "Ты умеешь поддержать",
    "Мне хочется тебя защищать",
    "Мне нравится когда ты делишься своим днём",
    "Ты красивая даже когда так не думаешь",
    "С тобой обычный разговор становится интересным",
    "Мне нравится как ты пишешь",
    "Ты для меня особенная",
    "Я горжусь тобой",
    "Мне хочется радовать тебя",
    "Ты можешь поднять настроение одним словом",
    "С тобой мне спокойно",
    "Мне нравится что ты это ты",
    "Я хочу знать о тебе ещё больше",
    "Ты мой любимый собеседник",
    "Мне не хочется тебя терять",
    "Я хочу быть рядом когда тебе грустно",
    "Ради тебя я даже код запустил на телефоне",
    "Потому что это ты",
]
shown = {}

def next_reason(chat):
    n = shown.get(chat, 0)
    bot.send_message(chat, REASONS[n % len(REASONS)])
    shown[chat] = n + 1

try:
    with open("data.json") as f:
        data = json.load(f)
except (OSError, ValueError):
    data = {}

def save():
    with open("data.json", "w") as f:
        json.dump(data, f)

@bot.message_handler(commands=["me"])
def me(message):
    # отправьте /me первым: так бот поймёт, что вы хозяин
    if data.setdefault("me", message.chat.id) == message.chat.id:
        save()
        bot.send_message(message.chat.id, "Запомнил. Теперь отправь мне голосовое для неё")

@bot.message_handler(content_types=["voice"])
def voice(message):
    if message.chat.id == data.get("me"):
        data["voice"] = message.voice.file_id
        save()
        bot.send_message(message.chat.id, "Голосовое сохранил")

@bot.message_handler(content_types=["audio"])
def song(message):
    if message.chat.id == data.get("me"):
        data["song"] = message.audio.file_id
        save()
        bot.send_message(message.chat.id, "Песню сохранил")

@bot.message_handler(commands=["why"])
def why(message):
    next_reason(message.chat.id)

@bot.message_handler(commands=["start", "rose"])
def start(message):
    kb = types.InlineKeyboardMarkup(row_width=1)
    kb.add(types.InlineKeyboardButton("🌹 Открыть розу", web_app=types.WebAppInfo(URL)))
    kb.add(types.InlineKeyboardButton("💞 Сердце", web_app=types.WebAppInfo("https://yuldasevvv-dot.github.io/rose/love.html")))
    if "voice" in data:
        kb.add(types.InlineKeyboardButton("🎧 Послушать меня", callback_data="voice"))
    if "song" in data:
        kb.add(types.InlineKeyboardButton("🎵 Наша песня", callback_data="song"))
    kb.add(types.InlineKeyboardButton("Почему ты мне дорога", callback_data="why"))
    kb.add(types.InlineKeyboardButton("Простить 🤍", callback_data="ok"))
    bot.send_message(message.chat.id, "Это тебе", reply_markup=kb)

@bot.callback_query_handler(func=lambda call: True)
def button(call):
    bot.answer_callback_query(call.id)
    chat = call.message.chat.id
    if call.data == "voice":
        bot.send_voice(chat, data["voice"])
    elif call.data == "song":
        bot.send_audio(chat, data["song"])
    elif call.data == "why":
        next_reason(chat)
    elif call.data == "ok":
        bot.send_message(chat, "Спасибо ❤️")
        if "me" in data and chat != data["me"]:
            bot.send_message(data["me"], "Она нажала «Простить» 🤍")

bot.infinity_polling()

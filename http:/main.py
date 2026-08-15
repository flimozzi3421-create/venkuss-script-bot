import asyncio
import os
from aiohttp import web
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart, Command, CommandObject
from aiogram.utils.keyboard import InlineKeyboardBuilder

# ================= ВАШИ ДАННЫЕ =================
TOKEN = "8872974485:AAGBZD0CwCHNsrOfJyoBELgmHA4kNYGFm3k"
CHANNEL_ID = "@venkuss"
CHANNEL_LINK = "https://t.me/venkuss"

# ================= СПИСОК СКРИПТОВ =================
SCRIPTS = {
    "adopt_me": {
        "title": "Adopt Me",
        "code": 'loadstring(game:HttpGet("https://raw.githubusercontent.com/eeeiqjj876y/adoptme.github.io/refs/heads/main/ringta.lua"))()'
    }
}

bot = Bot(token=TOKEN)
dp = Dispatcher()

# Кнопки подписки и проверки
def get_sub_keyboard(script_key: str):
    builder = InlineKeyboardBuilder()
    builder.button(text="📢 Подписаться на канал", url=CHANNEL_LINK)
    builder.button(text="Проверить подписку", callback_data=f"check_{script_key}")
    builder.adjust(1)
    return builder.as_markup()

# Главное меню со всеми скриптами
def get_main_menu():
    builder = InlineKeyboardBuilder()
    for key, data in SCRIPTS.items():
        builder.button(text=f"📜 {data['title']}", url=f"https://t.me/Venkuss_bot?start={key}")
    builder.button(text="📢 Наш Канал", url=CHANNEL_LINK)
    builder.adjust(1)
    return builder.as_markup()

# Функция проверки подписки
async def is_subscribed(user_id: int) -> bool:
    try:
        member = await bot.get_chat_member(chat_id=CHANNEL_ID, user_id=user_id)
        return member.status in ["member", "administrator", "creator"]
    except Exception:
        return False

# Обработка команды /start
@dp.message(CommandStart())
async def start_handler(message: types.Message, command: CommandObject):
    script_key = command.args

    if not script_key or script_key not in SCRIPTS:
        await message.answer(
            "👋 Привет! Добро пожаловать в бота со скриптами.\n\n"
            "Выберите нужный плейс из списка ниже или переходите по ссылкам из нашего канала:",
            reply_markup=get_main_menu(),
            parse_mode="Markdown"
        )
        return

    if await is_subscribed(message.from_user.id):
        script_code = SCRIPTS[script_key]["code"]
        await message.answer("✅ Вы успешно подписаны!")
        await message.answer(
            f"Вот ваш скрипт:\n\n<pre><code class=\"language-lua\">{script_code}</code></pre>", 
            parse_mode="HTML"
        )
    else:
        await message.answer(
            f"Подпишитесь на канал, чтобы получить скрипт:\n{CHANNEL_ID}",
            reply_markup=get_sub_keyboard(script_key)
        )

# Команда /scripts для вызова меню
@dp.message(Command("scripts"))
async def scripts_handler(message: types.Message):
    await message.answer(
        "📜 Список всех доступных скриптов:",
        reply_markup=get_main_menu(),
        parse_mode="Markdown"
    )

# Обработка нажатия на кнопку "Проверить подписку"
@dp.callback_query(F.data.startswith("check_"))
async def check_subscription(callback: types.CallbackQuery):
    script_key = callback.data.split("_")[1]

    if script_key not in SCRIPTS:
        await callback.answer("Скрипт не найден!", show_alert=True)
        return

    if await is_subscribed(callback.from_user.id):
        script_code = SCRIPTS[script_key]["code"]
        await callback.message.edit_text("✅ Вы успешно подписаны!")
        await callback.message.answer(
            f"Вот ваш скрипт:\n\n<pre><code class=\"language-lua\">{script_code}</code></pre>", 
            parse_mode="HTML"
        )
    else:
        await callback.answer("❌ Вы не подписались на канал!", show_alert=True)
        await callback.message.edit_text(
            f"⚠️ !Подпишись чтобы бот выдавал скрипт!\n\nКанал: {CHANNEL_ID}",
            reply_markup=get_sub_keyboard(script_key)
        )

# Хэндлер для веб-сервера (для хостинга Render)
async def handle_ping(request):
    return web.Response(text="Bot is live!")
  async def main():
    app = web.Application()
    app.router.add_get('/', handle_ping)
    runner = web.AppRunner(app)
    await runner.setup()
    
    port = int(os.environ.get("PORT", 8080))
    site = web.TCPSite(runner, '0.0.0.0', port)
    await site.start()

    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if name == "main":
    asyncio.run(main())

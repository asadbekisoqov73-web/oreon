"""Minimal OREON demo-entry Telegram bot. No database or catalog required."""
import asyncio
import logging
from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from config import settings

TEXT = {
    "uz": {
        "welcome": "<b>OREON®</b>\n\nWelcome to OREON®\nDiscover extraordinary cookie experiences.\n\n<i>TIMELESS TASTE. MODERN TWIST.</i>",
        "demo": "✅ Demo muvaffaqiyatli ochildi!\n\nOREON demo botiga xush kelibsiz.",
        "enter": "✨ Demo’ga kirish",
        "language": "🌐 Tilni tanlash",
        "back": "🏠 Bosh sahifa",
        "choose": "Tilni tanlang:",
    },
    "ru": {
        "welcome": "<b>OREON®</b>\n\nWelcome to OREON®\nDiscover extraordinary cookie experiences.\n\n<i>TIMELESS TASTE. MODERN TWIST.</i>",
        "demo": "✅ Демо успешно открыто!\n\nДобро пожаловать в демо-бот OREON.",
        "enter": "✨ Войти в демо",
        "language": "🌐 Выбрать язык",
        "back": "🏠 Главная",
        "choose": "Выберите язык:",
    },
}
user_language: dict[int, str] = {}

def menu(uid: int) -> InlineKeyboardMarkup:
    lang = user_language.get(uid, "uz")
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=TEXT[lang]["enter"], callback_data="demo")],
        [InlineKeyboardButton(text=TEXT[lang]["language"], callback_data="languages")],
    ])

async def main() -> None:
    logging.basicConfig(level=logging.INFO)
    if not settings.BOT_TOKEN:
        raise RuntimeError("Set BOT_TOKEN in Railway Variables or .env")
    bot = Bot(settings.BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher()

    @dp.message(CommandStart())
    @dp.message(Command("home"))
    async def start(message: Message) -> None:
        lang = user_language.get(message.from_user.id, "uz")
        await message.answer(TEXT[lang]["welcome"], reply_markup=menu(message.from_user.id))

    @dp.callback_query(F.data == "demo")
    async def enter_demo(callback: CallbackQuery) -> None:
        lang = user_language.get(callback.from_user.id, "uz")
        await callback.answer()
        await callback.message.edit_text(
            TEXT[lang]["demo"],
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
                InlineKeyboardButton(text=TEXT[lang]["back"], callback_data="home")
            ]]),
        )

    @dp.callback_query(F.data == "home")
    async def show_home(callback: CallbackQuery) -> None:
        lang = user_language.get(callback.from_user.id, "uz")
        await callback.answer()
        await callback.message.edit_text(TEXT[lang]["welcome"], reply_markup=menu(callback.from_user.id))

    @dp.callback_query(F.data == "languages")
    async def choose_language(callback: CallbackQuery) -> None:
        await callback.answer()
        await callback.message.edit_text(
            TEXT[user_language.get(callback.from_user.id, "uz")]["choose"],
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
                InlineKeyboardButton(text="🇺🇿 O‘zbekcha", callback_data="lang:uz"),
                InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang:ru"),
            ]]),
        )

    @dp.callback_query(F.data.startswith("lang:"))
    async def set_language(callback: CallbackQuery) -> None:
        lang = callback.data.split(":", 1)[1]
        if lang not in TEXT:
            return await callback.answer("Unknown language", show_alert=True)
        user_language[callback.from_user.id] = lang
        await callback.answer("Til saqlandi" if lang == "uz" else "Язык сохранён")
        await callback.message.edit_text(TEXT[lang]["welcome"], reply_markup=menu(callback.from_user.id))

    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())

"""OREO-inspired independent demo shop Telegram bot (aiogram polling)."""
import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.types import MenuButtonWebApp, WebAppInfo
from config import settings
from database.db import init_db
from handlers.shop import router as shop_router
from handlers.admin import router as admin_router
from utils.assets import ensure_assets


async def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    if not settings.BOT_TOKEN:
        raise RuntimeError("Set BOT_TOKEN in Railway Variables or .env")
    if settings.MINI_APP_URL and not settings.MINI_APP_URL.startswith("https://"):
        raise RuntimeError("MINI_APP_URL must be the public HTTPS URL of the OREO WORLD Mini App")
    ensure_assets()
    await init_db()
    bot = Bot(settings.BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    if settings.MINI_APP_URL:
        # Configure Telegram's persistent chat-menu launch button as well as /start's inline button.
        await bot.set_chat_menu_button(menu_button=MenuButtonWebApp(
            text="OREO WORLD",
            web_app=WebAppInfo(url=settings.MINI_APP_URL),
        ))
        logging.info("Telegram Mini App menu button configured: %s", settings.MINI_APP_URL)
    else:
        logging.warning("MINI_APP_URL is unset; Mini App launch buttons are omitted")
    dp = Dispatcher()
    dp.include_router(admin_router)
    dp.include_router(shop_router)
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())

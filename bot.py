"""OREO-inspired independent demo shop Telegram bot (aiogram polling)."""
import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from config import settings
from database.db import init_db
from handlers.shop import router as shop_router
from handlers.admin import router as admin_router
from utils.assets import ensure_assets

async def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    if not settings.BOT_TOKEN:
        raise RuntimeError("Set BOT_TOKEN in Railway Variables or .env")
    ensure_assets()
    await init_db()
    bot = Bot(settings.BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher()
    dp.include_router(admin_router)
    dp.include_router(shop_router)
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())

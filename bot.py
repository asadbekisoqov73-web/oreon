"""OREON Telegram demo bot entry point."""
import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from config import settings
from database.db import init_db
from handlers import start, checkout, admin, catalog, cart, orders, profile, promotions, menu
from utils.helpers import ensure_assets

async def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    if not settings.BOT_TOKEN:
        raise RuntimeError("Set BOT_TOKEN in .env")
    ensure_assets()
    await init_db()
    bot = Bot(settings.BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher()
    for router in (start.router, checkout.router, admin.router, catalog.router, cart.router, orders.router, profile.router, promotions.router, menu.router):
        dp.include_router(router)
    await bot.delete_webhook(drop_pending_updates=True)
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())

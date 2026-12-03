# OREO-inspired Cookie & Creme demo shop

An independent, bilingual Uzbek/Russian Telegram demo shop inspired by classic sandwich cookies. **This is not an official OREO store and is not affiliated with the trademark owner or manufacturer.** Product artwork is original illustrative demo art; prices, stock, promotions, and checkout are simulated.

## Existing architecture retained
Python 3.11+, aiogram 3 polling bot, SQLAlchemy async, SQLite, modular `handlers/`, environment config, generated Pillow assets, and Railway `python bot.py` deployment. The existing Mini App/webhook files are kept separately; Railway runs the Telegram polling bot.

## Demo features
- Seven product variants, individual detail cards/artwork, UZS example prices and stock.
- Product catalog, quantity-aware shopping cart, favorites, simulated checkout/payment, order history.
- Uzbek and Russian UI, promotions and special offer pages, flavor quiz, about/contact screens.
- Admin panel guarded by `ADMIN_IDS`: dashboard, customer list, product price/stock editing, order status updates, and opt-in promotional broadcasts with preview and explicit confirmation.
- SQLite persistence. Existing product IDs are reused for compatible catalog items; catalog text is refreshed at startup while admin-edited price/stock remain intact.

## Run locally
1. Install Python 3.11+.
2. `python -m venv .venv && source .venv/bin/activate` (Windows: `.venv\\Scripts\\activate`).
3. `pip install -r requirements.txt`.
4. Copy `.env.example` to `.env`; set a BotFather token and your Telegram numeric ID in `ADMIN_IDS`.
5. Run `python bot.py`, then open your bot and send `/start`.

## Railway
Deploy this repo as a worker/service. Set `BOT_TOKEN`, `ADMIN_IDS` (comma-separated Telegram numeric IDs), and `DATABASE_URL`. Add a volume mounted at `/data` and use `DATABASE_URL=sqlite+aiosqlite:////data/oreon.db` for persistent SQLite storage. The configured start command is `python bot.py`. A public web domain is not required for long polling.

## Demo safety/branding
Do not present this as official or imply affiliation with OREO's rights holder. No official logo/package photos are included. No real payment is processed, and no delivery is arranged. Promotional broadcasts are admin-triggered, previewed, require confirmation, and exclude users who opt out.

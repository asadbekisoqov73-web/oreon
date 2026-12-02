# OREON® Telegram demo shop

Premium black-and-electric-blue cookie shop demo for **@oreon_demo_bot**. Python 3.11+, aiogram 3, SQLAlchemy async and SQLite.

## Features
- Bilingual Uzbek/Russian catalog with eight original demo products, Pillow-generated brand artwork, product details, availability and favorites.
- Persistent cart with quantity/removal, demo checkout, stock decrement, order history and profile.
- Six promotional creative banners; no unsolicited automated campaign delivery.
- Admin dashboard protected by `ADMIN_IDS`: user/order stats, price and inventory editing, order-status progression, and preview-then-confirm broadcast to users who opted in.
- SQLite persistence. Orders are explicitly simulations; no payment or delivery integration is configured.

## Run locally
1. Install Python 3.11 or newer.
2. `python -m venv .venv && source .venv/bin/activate` (Windows: `.venv\\Scripts\\activate`)
3. `pip install -r requirements.txt`
4. Copy `.env.example` to `.env`; set the BotFather token and your numeric Telegram user ID in `ADMIN_IDS`.
5. `python bot.py`

Create the bot with @BotFather and set its username to `@oreon_demo_bot` if available. The bot token is secret: never commit it or share it publicly.

## Railway deployment
1. Deploy this GitHub repository as a **Worker/service**, not a Vercel Python web function. The bot uses Telegram long polling and does not need an HTTP domain or `APP_URL`.
2. Set Railway Variables: `BOT_TOKEN`, `ADMIN_IDS` (comma-separated Telegram numeric user IDs), and `DATABASE_URL`.
3. Add a Railway Volume mounted at `/data`, then set `DATABASE_URL=sqlite+aiosqlite:////data/oreon.db`. Without a mounted volume, local SQLite data may not survive redeploys.
4. Railway uses `railway.toml` to run `python bot.py`. Check deployment logs for missing token or Telegram errors.

## Admin commands and flows
- `/admin` — admin dashboard (only IDs in `ADMIN_IDS`).
- Dashboard → Products → select item → send updated price, then stock.
- Dashboard → Orders → select an order to advance status.
- Dashboard → Compose broadcast → send text or image/caption → preview → explicitly confirm. Users with `promo_enabled=false` are excluded; users can toggle this in Profile.
- `/cancel` cancels the active edit/broadcast flow.

## Demo notes
Prices, product names/descriptions, stock and promotional copy are illustrative. No real company affiliation, payment processing, delivery booking or product images are implied. Generated artwork is created locally on first boot and is intentionally original.

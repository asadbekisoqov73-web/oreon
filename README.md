# OREO WORLD — independent cookie-shop demo

A bilingual-capable Telegram bot project and mobile-first Mini App concept for browsing cookie-inspired products. This is an independent fan-made demo and is **not** an official OREO or Mondelez International product. Product names are used for identification; all displayed prices, stock, promotions and order experiences are illustrative. No real payment, fulfillment or delivery is offered.

## Existing project architecture

The project retains its Python 3.11+, aiogram 3 polling bot, SQLAlchemy async database, SQLite default, modular handlers, generated Pillow artwork, and Railway worker configuration. The existing bot-side catalog, cart, favorites, simulated checkout, order history, quiz and admin tools remain in place. The standalone Telegram Mini App is served from `public/index.html` and uses the Telegram WebApp SDK when opened inside Telegram.

## Mini App

The mobile-first storefront includes 15 demo catalog entries across eight categories, product details and related items, category filtering/search, favorites, persistent local cart, quantity controls, sample delivery and discount calculations, a demo coupon (`COOKIE10`), local-only sample checkout/order history, Telegram profile detection, a flavor quiz, demo spin wheel, and Cookie Club sample points. Navigation and state are stored in browser `localStorage` on the user's device. Telegram `sendData` is used after a sample checkout when available; the feature is not a payment or fulfillment integration.

The storefront's pack illustrations are original CSS artwork, not official package photography. This keeps the demo self-contained and avoids relying on fragile third-party image links. All product content and UZS prices are sample content only.

## Run the bot

1. Install Python 3.11+ and `pip install -r requirements.txt`.
2. Copy `.env.example` to `.env`; configure `BOT_TOKEN` and your Telegram numeric ID in `ADMIN_IDS`.
3. Run `python bot.py` and open the bot in Telegram.
4. Open `public/index.html` from a static HTTPS host and configure its URL as the bot's Telegram Mini App URL in BotFather. Telegram Mini Apps require HTTPS. The bot polling service and static Mini App hosting are separate deployment concerns in the current architecture.

## Railway

Deploy the existing bot as a worker using `railway.toml`. Configure `BOT_TOKEN`, `ADMIN_IDS` and `DATABASE_URL`; for SQLite persistence, attach a Railway volume and use a database path on that volume. The current bot deployment does not by itself publish `public/index.html` as an HTTPS Mini App website. Use an HTTPS static host or deploy a separately configured web service for the storefront.

## Scope and production considerations

This Mini App's browser cart and orders are device-local demo data. The existing bot has its own persistent database-backed cart, favorites, orders, and admin features; those are not yet unified with this storefront. The current demo checkout is not a production order/payment flow. Before a live commerce launch, add a shared authenticated API and server-side cart/order persistence, Telegram `initData` validation, secure admin web authentication/authorization, real inventory and fulfillment workflows, verified product rights and photography, payment provider integration, privacy/consent processes, and operational monitoring. Never trust client-side Telegram user data for authorization.

## Testing

Open `public/index.html` in a modern browser or serve it over HTTPS, then exercise category filters, search, product detail, favorites, cart quantity controls, coupon math, sample checkout, order history, quiz and spin interactions. Use Telegram's Mini App environment to test profile detection and `sendData`. Run the Telegram bot separately to validate its existing bot commands and database-backed/admin features.

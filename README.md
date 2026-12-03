# OREO WORLD — independent cookie-shop demo

A bilingual-capable Telegram bot project and mobile-first Mini App concept for browsing cookie-inspired products. This is an independent fan-made demo and is **not** an official OREO or Mondelez International product. Product names are used for identification; all displayed prices, stock, promotions and order experiences are illustrative. No real payment, fulfillment or delivery is offered.

## Existing project architecture

The project retains its Python 3.11+, aiogram 3 polling bot, SQLAlchemy async database, SQLite default, modular handlers, generated Pillow artwork, and Railway worker configuration. The existing bot-side catalog, cart, favorites, simulated checkout, order history, quiz and admin tools remain in place. The Mini App is served from `public/index.html`; Vercel's `outputDirectory` points at that directory so the public production root serves the actual app, not an API status response.

## Fixing the Telegram/Vercel login screen

The Vercel login page is Deployment Protection on the deployed URL, not a login screen in the storefront. Repository changes cannot change a Vercel project's account-level Deployment Protection or publish a deployment; those are settings in the Vercel dashboard. To make the app public:

1. In Vercel, open the **production** project for this repository and verify the connected Git repository is `asadbekisoqov73-web/oreon` and the production branch is `main`.
2. In **Settings → Deployment Protection**, disable protection for the production deployment/domain (do not expose preview deployments unnecessarily). Confirm public visitors can open the domain in a signed-out/private browser. Keep admin controls in the bot protected by `ADMIN_IDS`; do not make admin features public.
3. In **Settings → Domains**, identify the assigned production HTTPS domain. Test `https://YOUR-PRODUCTION-DOMAIN/` and confirm it shows the OREO WORLD storefront directly. It should not be a preview URL, login-gated URL, or `/api` route.
4. Add that exact root URL to Railway/bot environment as `MINI_APP_URL`, for example `https://your-public-production-domain.example`. It must be HTTPS. Restart/redeploy the bot service after setting it.
5. The bot then exposes an `OREO WORLD Mini App` Web App button in `/start` and sets Telegram's persistent chat-menu button. BotFather's Main Mini App URL, if configured, must use the same public production root URL. The live bot needs a valid `BOT_TOKEN` and must be running for its menu button to be updated.
6. Test the public root logged out on a desktop/mobile browser, then launch it from Telegram on iOS and Android. This repository does not have access to your Vercel account, domain assignment, BotFather, or physical Telegram clients, so those external deployment and device checks must be completed by the project owner.

Vercel builds the static site from `public/`; `/` is explicitly routed to `/index.html`. The bot only creates launch buttons for an `https://` `MINI_APP_URL`. Never point Telegram at a protected deployment URL. If the Vercel domain is unavailable or cannot be made public, publish `public/` on another public HTTPS static host and set `MINI_APP_URL` to that host's root.

## Mini App

The mobile-first storefront includes 15 demo catalog entries across eight categories, product details and related items, category filtering/search, favorites, persistent local cart, quantity controls, sample delivery and discount calculations, a demo coupon (`COOKIE10`), local-only sample checkout/order history, Telegram profile detection, a flavor quiz, demo spin wheel, and Cookie Club sample points. Navigation and state are stored in browser `localStorage` on the user's device. Telegram `sendData` is used after a sample checkout when available; the feature is not a payment or fulfillment integration.

The storefront's pack illustrations are original CSS artwork, not official package photography. This keeps the demo self-contained and avoids relying on fragile third-party image links. All product content and UZS prices are sample content only.

## Run the bot

1. Install Python 3.11+ and `pip install -r requirements.txt`.
2. Copy `.env.example` to `.env`; configure `BOT_TOKEN`, your Telegram numeric ID in `ADMIN_IDS`, and the public HTTPS `MINI_APP_URL`.
3. Run `python bot.py` and open the bot in Telegram.
4. Host `public/index.html` on a public HTTPS static host. Telegram Mini Apps require HTTPS. The polling bot and static storefront deployment are separate services in the current architecture.

## Railway

Deploy the existing bot as a worker using `railway.toml`. Configure `BOT_TOKEN`, `ADMIN_IDS`, `MINI_APP_URL` and `DATABASE_URL`; for SQLite persistence, attach a Railway volume and use a database path on that volume. Railway hosts the bot, while Vercel (or another static host) serves the Mini App. Ensure the Mini App's production deployment is public, with no hosting-provider authentication interstitial.

## Scope and production considerations

This Mini App's browser cart and orders are device-local demo data. The existing bot has its own persistent database-backed cart, favorites, orders, and admin features; those are not yet unified with this storefront. The current demo checkout is not a production order/payment flow. Before a live commerce launch, add a shared authenticated API and server-side cart/order persistence, Telegram `initData` validation, secure admin web authentication/authorization, real inventory and fulfillment workflows, verified product rights and photography, payment provider integration, privacy/consent processes, and operational monitoring. Never trust client-side Telegram user data for authorization.

## Testing

Open the public HTTPS root while signed out and confirm the storefront loads without an authentication redirect. Then exercise category filters, search, product detail, favorites, cart quantity controls, coupon math, sample checkout, order history, quiz and spin interactions. Use Telegram's Mini App environment to test profile detection and `sendData`. Run the Telegram bot separately to validate `/start`, the Web App launch button, menu button, database-backed/admin features, and the menu-button URL. Physical iOS/Android and deployment-protection verification require access to the actual deployment and devices.

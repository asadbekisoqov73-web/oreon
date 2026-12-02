# OREON® minimal Telegram demo

A small Uzbek/Russian OREON demo bot for `@oreon_demo_bot`. It only shows a branded welcome screen and a working demo-entry confirmation. There is no catalog, user data storage, orders, or database dependency.

## Run locally
1. Python 3.11+
2. `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and set `BOT_TOKEN` from @BotFather.
4. Run `python bot.py`.

## Railway
Deploy this repository as a worker/service. Set the Railway variable `BOT_TOKEN` to the bot token. The start command is `python bot.py` (configured in `railway.toml`). No database, volume, `ADMIN_IDS`, or `DATABASE_URL` is needed. This is a Telegram long-polling bot, not a Vercel web app.

Never commit or share the real bot token.

# OREON Mini App demo

The repository includes a static Telegram Mini App at `public/index.html` and a Flask webhook demo. Vercel's Python builder recognizes the root `app.py` entrypoint; `api/index.py` remains available for the API route.

## Vercel deployment
- Set the project Root Directory to the repository root (`.`).
- Framework Preset: Other (or Python, if shown).
- Add `BOT_TOKEN` in Vercel Project Settings → Environment Variables, then redeploy the latest `main` commit.
- Static Mini App: deployed site root. Webhook endpoint: `https://YOUR-DOMAIN/api/webhook`.
- After deploy, configure Telegram webhook with `https://api.telegram.org/bot<YOUR_BOT_TOKEN>/setWebhook?url=https://YOUR-DOMAIN/api/webhook` (keep the token private).

This demo has no database. Never commit the bot token.

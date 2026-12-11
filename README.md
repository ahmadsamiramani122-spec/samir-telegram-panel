# Samir Telegram Panel — prototype

This is a small Telegram **management bot**. It stores an on/off setting and a default reply text for the owner.

## Important limitation
This bot does **not** connect to, read, or send messages from your personal Telegram account. It only responds to you inside the separate BotFather bot. Personal-account auto-replies are not implemented here.

Render's free web service may sleep when idle. This is suitable for testing, not a guarantee of always-on or instant operation.

## Deploy on Render
1. Upload `main.py`, `requirements.txt`, and this `README.md` to the root of your GitHub repository, replacing the old files.
2. In Render, create **New + → Web Service** and connect the repository.
3. Set Runtime to `Python`.
4. Build Command: `pip install -r requirements.txt`
5. Start Command: `python main.py`
6. Add these Environment Variables:
   - `TELEGRAM_BOT_TOKEN` — your BotFather token. Keep it private.
   - `ADMIN_ID` — your numeric Telegram user ID.
   - `APP_URL` — the Render service URL, such as `https://your-service-name.onrender.com`
   - `WEBHOOK_SECRET` — a long random string you create.
7. Deploy, open the service URL, then send `/start` to your BotFather bot.

## Commands
`/status`, `/on`, `/off`, `/setreply your message`, `/reply`, `/help`

Never share your bot token, Telegram login code, password, or account session.

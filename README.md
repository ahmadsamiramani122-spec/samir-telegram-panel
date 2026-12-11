# Samir Telegram Management Panel (prototype)

This is a private Telegram bot that lets its owner manage saved reply templates and a panel on/off setting.

## Important limitation
This prototype is **not connected to your personal Telegram account**. It does not read or send messages as your personal account, detect your personal online/offline status, or run an automatic reply on your behalf. It is only a management panel bot. A separate, permitted integration would be needed for any account-level behavior.

## Replit setup

1. Create a new Python Repl.
2. Upload `main.py` and `requirements.txt`.
3. In Replit, open **Secrets** (lock icon) and add:
   - `TELEGRAM_BOT_TOKEN` = the token from BotFather
   - `ADMIN_ID` = your numeric Telegram user ID
4. Install dependencies from `requirements.txt` if Replit does not do it automatically.
5. Run `python main.py`.
6. Open your bot in Telegram and send `/start`.

Never paste the bot token into chat, source code, screenshots, or public files. If it has been exposed, revoke it with BotFather and create a new one.

## Commands

- `/start` — open the panel
- `/status` — view panel state and default reply
- `/toggle` — toggle the panel setting
- `/setdefault Your message` — change default template
- `/setreply friends | Your message` — save a category template
- `/replies` — list saved templates

Supported categories: `friends`, `family`, `strangers`, `groups`.

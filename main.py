import os
import sqlite3
import logging
import requests
from flask import Flask, request, jsonify

logging.basicConfig(level=logging.INFO)
app = Flask(__name__)

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
ADMIN_ID = os.getenv("ADMIN_ID", "").strip()
APP_URL = os.getenv("APP_URL", "").strip().rstrip("/")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "").strip()
DB_PATH = os.getenv("DB_PATH", "/tmp/samir_panel.db")
API = f"https://api.telegram.org/bot{TOKEN}"

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""CREATE TABLE IF NOT EXISTS settings (
        admin_id TEXT PRIMARY KEY,
        enabled INTEGER NOT NULL DEFAULT 0,
        default_reply TEXT NOT NULL
    )""")
    conn.execute(
        "INSERT OR IGNORE INTO settings(admin_id, enabled, default_reply) VALUES (?, 0, ?)",
        (ADMIN_ID or "unset", "سلام! فعلاً در دسترس نیستم. بعداً جواب می‌دهم.")
    )
    conn.commit()
    return conn

def telegram(method, payload=None):
    if not TOKEN:
        logging.error("TELEGRAM_BOT_TOKEN is missing")
        return None
    try:
        response = requests.post(API + "/" + method, json=payload or {}, timeout=15)
        response.raise_for_status()
        return response.json()
    except requests.RequestException:
        logging.exception("Telegram API request failed")
        return None

def send(chat_id, text):
    telegram("sendMessage", {"chat_id": chat_id, "text": text})

def settings():
    conn = db()
    row = conn.execute(
        "SELECT enabled, default_reply FROM settings WHERE admin_id=?",
        (ADMIN_ID or "unset",)
    ).fetchone()
    conn.close()
    return row or (0, "پاسخی تنظیم نشده است.")

def update_setting(column, value):
    if column not in ("enabled", "default_reply"):
        return
    conn = db()
    conn.execute(f"UPDATE settings SET {column}=? WHERE admin_id=?",
                 (value, ADMIN_ID or "unset"))
    conn.commit()
    conn.close()

def handle_update(update):
    message = update.get("message")
    if not message:
        return
    chat_id = message.get("chat", {}).get("id")
    user_id = str(message.get("from", {}).get("id", ""))
    text = (message.get("text") or "").strip()
    if not chat_id or not text or user_id != ADMIN_ID:
        return

    if text in ("/start", "/help"):
        send(chat_id,
             "سلام! پنل مدیریت آماده است.\n"
             "/status - وضعیت\n/on - فعال\n/off - خاموش\n"
             "/setreply متن - تنظیم متن پاسخ\n/reply - دیدن متن پاسخ\n\n"
             "این ربات فقط پنل مدیریتی است و به پیام‌های حساب شخصی تلگرام وصل نیست.")
    elif text == "/status":
        enabled, reply = settings()
        send(chat_id, "وضعیت: " + ("فعال" if enabled else "خاموش") +
             "\nمتن پاسخ: " + reply)
    elif text == "/on":
        update_setting("enabled", 1)
        send(chat_id, "تنظیم پنل فعال شد. این نسخه هنوز پاسخ‌گوی حساب شخصی نیست.")
    elif text == "/off":
        update_setting("enabled", 0)
        send(chat_id, "تنظیم پنل خاموش شد.")
    elif text.startswith("/setreply "):
        reply = text[len("/setreply "):].strip()
        if reply:
            update_setting("default_reply", reply[:3500])
            send(chat_id, "متن پاسخ ذخیره شد. ✅")
        else:
            send(chat_id, "نمونه: /setreply سلام، بعداً جواب می‌دهم.")
    elif text == "/reply":
        send(chat_id, "متن فعلی پاسخ:\n" + settings()[1])
    else:
        send(chat_id, "دستور نامعتبر است. /help را بفرست.")

@app.get("/")
def home():
    return "Samir Telegram Panel is running.", 200

@app.get("/health")
def health():
    return jsonify({"ok": True})

@app.post("/webhook")
def webhook():
    if WEBHOOK_SECRET:
        supplied = request.headers.get("X-Telegram-Bot-Api-Secret-Token", "")
        if supplied != WEBHOOK_SECRET:
            return "forbidden", 403
    handle_update(request.get_json(silent=True) or {})
    return jsonify({"ok": True})

def configure_webhook():
    if not TOKEN or not APP_URL:
        logging.warning("Set TELEGRAM_BOT_TOKEN and APP_URL in Render environment variables.")
        return
    payload = {"url": APP_URL + "/webhook"}
    if WEBHOOK_SECRET:
        payload["secret_token"] = WEBHOOK_SECRET
    logging.info("Webhook setup: %s", telegram("setWebhook", payload))

if __name__ == "__main__":
    db().close()
    configure_webhook()
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "10000")))

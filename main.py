import os
import sqlite3
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
ADMIN_ID = os.environ.get("ADMIN_ID", "").strip()
DB_PATH = os.environ.get("DB_PATH", "settings.db")

if not TOKEN:
    raise RuntimeError("Set TELEGRAM_BOT_TOKEN in Replit Secrets.")
if not ADMIN_ID.isdigit():
    raise RuntimeError("Set ADMIN_ID to your numeric Telegram user ID in Replit Secrets.")
ADMIN_ID = int(ADMIN_ID)

CATEGORIES = {"friends", "family", "strangers", "groups"}

def db():
    return sqlite3.connect(DB_PATH)

def init_db():
    with db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS replies (
                category TEXT PRIMARY KEY,
                message TEXT NOT NULL
            )
        """)
        conn.execute("INSERT OR IGNORE INTO settings(key, value) VALUES('enabled', '0')")
        conn.execute("INSERT OR IGNORE INTO settings(key, value) VALUES('default_reply', 'سلام! فعلاً در دسترس نیستم. بعداً پاسخ می‌دهم.')")

def is_admin(update: Update) -> bool:
    return bool(update.effective_user and update.effective_user.id == ADMIN_ID)

async def deny(update: Update):
    if update.effective_message:
        await update.effective_message.reply_text("این پنل خصوصی است و فقط مدیر اجازه استفاده دارد.")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        return await deny(update)
    await update.message.reply_text(
        "پنل مدیریت Samir آماده است.\n\n"
        "/status — وضعیت سیستم\n"
        "/toggle — روشن/خاموش‌کردن حالت پاسخ‌گوییِ پنل\n"
        "/setdefault متن — تغییر پیام پیش‌فرض\n"
        "/setreply دسته | متن — ثبت پیام دسته‌بندی\n"
        "/replies — دیدن پیام‌ها\n"
        "/help — راهنما\n\n"
        "توجه: این نسخه فقط تنظیمات پنل را مدیریت می‌کند؛ "
        "به حساب شخصی تلگرام وصل نیست و خودش پیام‌های حساب شخصی را نمی‌خواند یا پاسخ نمی‌دهد."
    )

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        return await deny(update)
    await update.message.reply_text(
        "دستورها:\n"
        "/toggle\n"
        "/status\n"
        "/setdefault سلام، فعلاً در دسترس نیستم.\n"
        "/setreply friends | سلام رفیق، بعداً جواب می‌دهم.\n"
        "/setreply family | فعلاً مصروف هستم.\n"
        "/setreply strangers | پیام‌تان را بعداً می‌خوانم.\n"
        "/setreply groups | فعلاً آنلاین نیستم.\n"
        "/replies\n\n"
        "نام دسته‌ها فقط این‌هاست: friends, family, strangers, groups."
    )

async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        return await deny(update)
    with db() as conn:
        enabled = conn.execute("SELECT value FROM settings WHERE key='enabled'").fetchone()[0]
        default = conn.execute("SELECT value FROM settings WHERE key='default_reply'").fetchone()[0]
    state = "روشن" if enabled == "1" else "خاموش"
    await update.message.reply_text(f"وضعیت پنل: {state}\nپیام پیش‌فرض: {default}")

async def toggle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        return await deny(update)
    with db() as conn:
        current = conn.execute("SELECT value FROM settings WHERE key='enabled'").fetchone()[0]
        new = "0" if current == "1" else "1"
        conn.execute("UPDATE settings SET value=? WHERE key='enabled'", (new,))
    await update.message.reply_text("حالت پنل اکنون " + ("روشن است." if new == "1" else "خاموش است."))

async def setdefault(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        return await deny(update)
    message = " ".join(context.args).strip()
    if not message:
        return await update.message.reply_text("نمونه: /setdefault سلام، فعلاً در دسترس نیستم.")
    with db() as conn:
        conn.execute("UPDATE settings SET value=? WHERE key='default_reply'", (message,))
    await update.message.reply_text("پیام پیش‌فرض ذخیره شد.")

async def setreply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        return await deny(update)
    raw = " ".join(context.args)
    if "|" not in raw:
        return await update.message.reply_text("نمونه: /setreply friends | سلام رفیق، بعداً جواب می‌دهم.")
    category, message = [part.strip() for part in raw.split("|", 1)]
    if category not in CATEGORIES or not message:
        return await update.message.reply_text("دسته معتبر: friends, family, strangers, groups\nبعد از | متن پیام را بنویس.")
    with db() as conn:
        conn.execute(
            "INSERT INTO replies(category, message) VALUES(?, ?) "
            "ON CONFLICT(category) DO UPDATE SET message=excluded.message",
            (category, message)
        )
    await update.message.reply_text(f"پیام دسته {category} ذخیره شد.")

async def replies(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        return await deny(update)
    with db() as conn:
        default = conn.execute("SELECT value FROM settings WHERE key='default_reply'").fetchone()[0]
        rows = conn.execute("SELECT category, message FROM replies ORDER BY category").fetchall()
    lines = [f"پیش‌فرض: {default}"]
    lines.extend(f"{cat}: {msg}" for cat, msg in rows)
    await update.message.reply_text("\n".join(lines))

def main():
    init_db()
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("status", status))
    app.add_handler(CommandHandler("toggle", toggle))
    app.add_handler(CommandHandler("setdefault", setdefault))
    app.add_handler(CommandHandler("setreply", setreply))
    app.add_handler(CommandHandler("replies", replies))
    print("Samir Telegram management panel is running.")
    app.run_polling()

if __name__ == "__main__":
    main()

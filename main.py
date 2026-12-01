
import os
import sqlite3
import logging
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes
)

# SETTINGS
BOT_TOKEN = os.getenv("9225541692:AAGxPKnqjwQDLF-5FB-X4Lq2D7GXYDa5k4E")
ADMIN_ID = int(os.getenv("8273528747", "0"))

logging.basicConfig(level=logging.INFO)

# DATABASE
db = sqlite3.connect("numbers.db", check_same_thread=False)
db.execute("""
CREATE TABLE IF NOT EXISTS numbers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    phone TEXT UNIQUE NOT NULL,
    country TEXT NOT NULL,
    status TEXT DEFAULT 'available'
)
""")
db.commit()


def is_admin(user_id):
    return user_id == ADMIN_ID


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Welcome to My Number OTP Bot!\n\n"
        "Commands:\n"
        "/numbers - Available numbers\n"
        "/help - Help"
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "User commands:\n"
        "/start - Start bot\n"
        "/numbers - Show available numbers\n\n"
        "Admin commands:\n"
        "/addnumber PHONE COUNTRY\n"
        "/delnumber PHONE"
    )


async def numbers(update: Update, context: ContextTypes.DEFAULT_TYPE):
    rows = db.execute(
        "SELECT phone, country FROM numbers WHERE status='available'"
    ).fetchall()

    if not rows:
        await update.message.reply_text("No numbers available right now.")
        return

    message = "Available Numbers:\n\n"
    for phone, country in rows:
        message += f"🌍 {country}\n📱 {phone}\n\n"

    await update.message.reply_text(message)


async def addnumber(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("Access denied. Admin only.")
        return

    if len(context.args) < 2:
        await update.message.reply_text(
            "Usage:\n/addnumber +15551234567 USA"
        )
        return

    phone = context.args[0]
    country = " ".join(context.args[1:])

    try:
        db.execute(
            "INSERT INTO numbers (phone, country) VALUES (?, ?)",
            (phone, country)
        )
        db.commit()
        await update.message.reply_text("Number added successfully!")
    except sqlite3.IntegrityError:
        await update.message.reply_text("This number already exists.")


async def delnumber(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("Access denied. Admin only.")
        return

    if not context.args:
        await update.message.reply_text(
            "Usage:\n/delnumber +15551234567"
        )
        return

    phone = context.args[0]

    cursor = db.execute(
        "DELETE FROM numbers WHERE phone = ?", (phone,)
    )
    db.commit()

    if cursor.rowcount:
        await update.message.reply_text("Number deleted successfully!")
    else:
        await update.message.reply_text("Number not found.")


def main():
    if not BOT_TOKEN or not ADMIN_ID:
        raise ValueError("Set BOT_TOKEN and ADMIN_ID first.")

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("numbers", numbers))
    app.add_handler(CommandHandler("addnumber", addnumber))
    app.add_handler(CommandHandler("delnumber", delnumber))

    print("MyNumberOtp1Bot is running...")
    app.run_polling()


if __name__ == "__main__":
    main()

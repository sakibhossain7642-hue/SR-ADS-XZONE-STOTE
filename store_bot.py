from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes
import os

# 👉 Bot Token Environment থেকে পড়বে
TOKEN = os.getenv("TOKEN")

# প্রোডাক্ট লিস্ট
products = {
    "1": {"name": "T-shirt", "price": 500},
    "2": {"name": "Shoes", "price": 1500},
    "3": {"name": "Watch", "price": 2000},
}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton(f"{p['name']} - {p['price']}৳", callback_data=pid)]
        for pid, p in products.items()
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("🛍 স্বাগতম! আমাদের প্রোডাক্ট থেকে সিলেক্ট করুন:", reply_markup=reply_markup)

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    product = products[query.data]
    await query.edit_message_text(
        text=f"📦 {product['name']}
💵 দাম: {product['price']}৳

✅ অর্ডার করতে আপনার নাম + ঠিকানা লিখে পাঠান।"
    )
    context.user_data["selected_product"] = product

async def order_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if "selected_product" not in context.user_data:
        await update.message.reply_text("⚠️ আগে প্রোডাক্ট সিলেক্ট করুন। /start লিখুন।")
        return
    
    product = context.user_data["selected_product"]
    order_text = f"""
🛒 নতুন অর্ডার:
-------------------------
👤 কাস্টমার: {update.message.from_user.full_name}
📦 প্রোডাক্ট: {product['name']}
💵 দাম: {product['price']}৳
🏠 ঠিকানা: {update.message.text}
"""
    await update.message.reply_text("✅ আপনার অর্ডার নেওয়া হয়েছে। ধন্যবাদ!")

    ADMIN_ID = os.getenv("ADMIN_ID")  # চাইলে নিজের Telegram ID বসাতে পারেন
    if ADMIN_ID:
        try:
            await context.bot.send_message(chat_id=int(ADMIN_ID), text=order_text)
        except:
            pass

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, order_handler))

    print("🤖 Bot চলছে... /start লিখে দেখুন")
    app.run_polling()

if __name__ == "__main__":
    main()

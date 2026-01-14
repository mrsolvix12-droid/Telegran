import asyncio
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, AIORateLimiter

BOT_TOKEN = 8439049288:AAH0UIs1woPk1irhf90bjfX5o-gn_bipmek
MAX_SPAM = 200
DELAY = 0.1

This dictionary will track if a user wants to stop their spam task

active_tasks = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
await update.message.reply_text(
"✅ Bot active\n"
"Commands:\n"
"/spam <count> <message> - Start spamming\n"
"/stop - Stop the current spam"
)

async def spam(update: Update, context: ContextTypes.DEFAULT_TYPE):
chat_id = update.effective_chat.id
user_id = update.effective_user.id

# Admin check  
member = await context.bot.get_chat_member(chat_id, user_id)  
if member.status not in ["administrator", "creator"]:  
    await update.message.reply_text("❌ Only admins can use this.")  
    return  

if len(context.args) < 2:  
    await update.message.reply_text("❌ Use: /spam <1-200> <message>")  
    return  

try:  
    count = int(context.args[0])  
    if count < 1 or count > MAX_SPAM:  
        raise ValueError  
except ValueError:  
    await update.message.reply_text(f"❌ Count must be 1–{MAX_SPAM}.")  
    return  

message_text = " ".join(context.args[1:])  
  
# Mark task as active  
active_tasks[user_id] = True  
await update.message.reply_text(f"🚀 Starting spam of {count} messages...")  

for i in range(count):  
    # Check if the user called /stop  
    if not active_tasks.get(user_id):  
        await update.message.reply_text("🛑 Spam stopped by user.")  
        break  
          
    try:  
        await context.bot.send_message(chat_id=chat_id, text=message_text)  
        await asyncio.sleep(DELAY)  
    except Exception as e:  
        print(f"Error: {e}")  
        break  
  
active_tasks[user_id] = False

async def stop(update: Update, context: ContextTypes.DEFAULT_TYPE):
user_id = update.effective_user.id
if active_tasks.get(user_id):
active_tasks[user_id] = False
await update.message.reply_text("⏳ Stopping...")
else:
await update.message.reply_text("❌ No active spam task to stop.")

if name == "main":
# AIORateLimiter handles "RetryAfter" errors automatically
app = ApplicationBuilder().token(BOT_TOKEN).rate_limiter(AIORateLimiter()).build()

app.add_handler(CommandHandler("start", start))  
app.add_handler(CommandHandler("spam", spam))  
app.add_handler(CommandHandler("stop", stop))  

print("Bot is running...")  
app.run_polling()